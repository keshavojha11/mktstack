"""Opens a page in the Chrome, Edge or Brave already on this computer. Standard library only.

It uses a fresh, empty profile, so it never sees the person's logins or cookies.
"""
import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

PHONE, DESKTOP = (390, 844, 2, True), (1280, 800, 1, False)

# What a visitor can see: text, headlines and things to press. Runs inside the page and changes nothing.
VISIBLE = r"""(() => {
  const seen = el => el.checkVisibility ? el.checkVisibility({checkVisibilityCSS: true, checkOpacity: true}) : el.getClientRects().length > 0;
  const words = el => (el.innerText || "").replace(/\s+/g, " ").trim();
  const press = [];
  for (const el of document.querySelectorAll("a[href], button, input[type=submit], [role=button]")) {
    const box = el.getBoundingClientRect();
    if (!seen(el) || box.width < 8 || box.height < 8) continue;
    const picture = el.querySelector("img[alt]");
    const label = words(el) || el.value || el.getAttribute("aria-label") || (picture && picture.alt) || "";
    press.push({label: label.trim().slice(0, 200), href: el.getAttribute("href") || "", top: Math.round(box.top + scrollY), area: Math.round(box.width * box.height)});
    if (press.length >= 1500) break;
  }
  const said = [...document.querySelectorAll("blockquote, q, figure:has(figcaption), [class*=estimonial], [class*=review], [id*=estimonial]")]
    .filter(seen).map(words).filter(Boolean).slice(0, 200);
  return JSON.stringify({text: document.body ? document.body.innerText : "", h1: [...document.querySelectorAll("h1")].filter(seen).map(words), press, said});
})()"""


class NoBrowser(Exception):
    pass


def find():
    chosen = os.environ.get("MKT_CHROME")
    if chosen:
        return chosen
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
        if shutil.which(name):
            return shutil.which(name)
    places = []
    if sys.platform == "darwin":
        for root in ("/Applications", str(Path.home() / "Applications")):
            places += [f"{root}/{app}.app/Contents/MacOS/{app}" for app in
                       ("Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser")]
    elif os.name == "nt":
        for root in filter(None, map(os.environ.get, ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
            places += [rf"{root}\Google\Chrome\Application\chrome.exe", rf"{root}\Microsoft\Edge\Application\msedge.exe",
                       rf"{root}\BraveSoftware\Brave-Browser\Application\brave.exe"]
    for place in places:
        if Path(place).exists():
            return place
    raise NoBrowser("no Chrome, Edge or Brave found on this computer")


class Socket:
    """Just enough WebSocket to talk to Chrome on this computer."""

    def __init__(self, port, path):
        self.raw = socket.create_connection(("127.0.0.1", port), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.raw.sendall((f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                          f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            head += self.read(1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise OSError("the browser refused the connection")
        self.count, self.events = 0, []

    def read(self, size):
        data = bytearray()
        while len(data) < size:
            chunk = self.raw.recv(size - len(data))
            if not chunk:
                raise OSError("the browser closed")
            data += chunk
        return bytes(data)

    def message(self):
        whole = b""
        while True:
            first, second = self.read(2)
            size = second & 127
            if size == 126:
                size = struct.unpack(">H", self.read(2))[0]
            elif size == 127:
                size = struct.unpack(">Q", self.read(8))[0]
            data = self.read(size)
            if first & 15 == 8:
                raise OSError("the browser closed")
            if first & 15 in (9, 10):
                continue
            whole += data
            if first & 128:
                return json.loads(whole)

    def call(self, method, **params):
        self.count += 1
        data = json.dumps({"id": self.count, "method": method, "params": params}).encode()
        mask = os.urandom(4)
        size = len(data)
        head = bytes([129, 128 | size]) if size < 126 else b"\x81\xfe" + struct.pack(">H", size)
        self.raw.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
        while True:
            reply = self.message()
            if reply.get("id") == self.count:
                if "error" in reply:
                    raise OSError(reply["error"].get("message", "browser error"))
                return reply["result"]
            self.events.append(reply)

    def wait(self, name, seconds):
        self.raw.settimeout(seconds)
        try:
            while not any(event.get("method") == name for event in self.events):
                self.events.append(self.message())
            return True
        except (TimeoutError, socket.timeout):
            return False
        finally:
            self.raw.settimeout(30)


def visit(url, picture=None, size=PHONE, settle=2.0, seen=None, parts=None):
    """Open url. Save a JPEG of the first screen if picture is given. Return (HTTP status or 0, HTML).

    A list passed as seen is filled with the address of every request that the page made.
    A dict passed as parts is filled with what a visitor can see: text, h1, press and said.
    """
    width, height, scale, mobile = size
    folder = tempfile.mkdtemp(prefix="mktstack-")
    options = ["--headless=new", "--remote-debugging-port=0", f"--user-data-dir={folder}", "--no-first-run",
               "--no-default-browser-check", "--disable-background-networking", "--disable-component-update", "--disable-extensions", "--mute-audio", "--hide-scrollbars"]
    if hasattr(os, "geteuid") and os.geteuid() == 0:  # Chrome refuses to start as root otherwise (containers)
        options.append("--no-sandbox")
    page = None
    process = subprocess.Popen([find(), *options, "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        note = Path(folder) / "DevToolsActivePort"
        ends = time.time() + 20
        while not (note.exists() and len(note.read_text().split()) == 2):
            if time.time() > ends or process.poll() is not None:
                raise NoBrowser("the browser did not start")
            time.sleep(0.1)
        port = int(note.read_text().split()[0])
        local = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with local.open(f"http://127.0.0.1:{port}/json", timeout=10) as reply:
            tab = next(item for item in json.load(reply) if item["type"] == "page")
        page = Socket(port, "/" + tab["webSocketDebuggerUrl"].split("/", 3)[3])
        page.call("Page.enable")
        page.call("Network.enable")
        page.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=scale, mobile=mobile)
        if mobile:
            page.call("Emulation.setUserAgentOverride", userAgent=(
                "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36"))
        opened = page.call("Page.navigate", url=url)
        if opened.get("errorText"):
            raise OSError(opened["errorText"])
        page.wait("Page.loadEventFired", 20)
        time.sleep(settle)
        html = page.call("Runtime.evaluate", expression="document.documentElement.outerHTML", returnByValue=True)["result"].get("value", "")
        if parts is not None:
            found = page.call("Runtime.evaluate", expression=VISIBLE, returnByValue=True)["result"].get("value")
            parts.update(json.loads(found) if found else {})
        if picture:
            shot = page.call("Page.captureScreenshot", format="jpeg", quality=82)
            Path(picture).write_bytes(base64.b64decode(shot["data"]))
        status = next((event["params"]["response"]["status"] for event in reversed(page.events)
                       if event.get("method") == "Network.responseReceived"
                       and event["params"].get("loaderId") == opened.get("loaderId")
                       and event["params"].get("type") == "Document"), 0)
        if seen is not None:
            seen += [event["params"]["request"]["url"] for event in page.events if event.get("method") == "Network.requestWillBeSent"]
        return status, html
    finally:
        if page:
            page.raw.close()
        process.terminate()
        try:
            process.wait(5)
        except subprocess.TimeoutExpired:
            process.kill()
        shutil.rmtree(folder, ignore_errors=True)
