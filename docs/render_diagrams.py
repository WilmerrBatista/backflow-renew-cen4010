"""Render version-controlled PlantUML sources with the official renderer.

Only architecture labels are sent to the public PlantUML server. Application
records, uploaded notices, credentials and test data are never sent.
"""
from pathlib import Path
import base64
import urllib.request
import zlib
import sys
from io import BytesIO
from PIL import Image

ROOT = Path(__file__).resolve().parent / "diagrams"

def encode(source):
    compressed = zlib.compress(source.encode("utf-8"))[2:-4]
    normal = base64.b64encode(compressed).decode().rstrip("=")
    return normal.translate(str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"))

def main():
    for src in sorted(ROOT.glob("*.puml")):
        if sys.argv[1:] and src.stem not in sys.argv[1:]:
            continue
        url = "https://www.plantuml.com/plantuml/svg/" + encode(src.read_text(encoding="utf-8"))
        req = urllib.request.Request(url, headers={"User-Agent": "Backflow-Renew-Coursework/1.0"})
        with urllib.request.urlopen(req, timeout=45) as response:
            svg = response.read()
        if b"Syntax Error" in svg or b"<svg" not in svg:
            raise RuntimeError(f"Diagram failed: {src.name}")
        src.with_suffix(".svg").write_bytes(svg)
        png_url = "https://www.plantuml.com/plantuml/png/" + encode(src.read_text(encoding="utf-8"))
        png_req = urllib.request.Request(png_url, headers={"User-Agent": "Backflow-Renew-Coursework/1.0"})
        with urllib.request.urlopen(png_req, timeout=45) as response:
            png = response.read()
        Image.open(BytesIO(png)).verify()
        src.with_suffix(".png").write_bytes(png)
        print(src.name, "rendered", len(svg), "bytes")

if __name__ == "__main__":
    main()
