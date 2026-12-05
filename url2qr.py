#!/usr/bin/env python3
"""url2qr.py - render a very long data: URL as QR code(s).

    pip install "qrcode[pil]"

    python3 url2qr.py urlrider.txt              # single QR, only if it fits
    python3 url2qr.py urlrider.txt --compact    # shrink losslessly, then QR
    python3 url2qr.py urlrider.txt --multi      # numbered chunks + assembler

Capacity: QR byte mode, version 40 -> L 2953 / M 2331 / Q 1663 / H 1273 bytes.
"""
import argparse, sys, textwrap
from urllib.parse import unquote, quote

import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M

CAP_L = 2953
# chars we let stay bare in the output URL; everything else gets %XX'd
SAFE = "!$'()*+,/:;=?@~-._"


def load(path):
    url = open(path, encoding="ascii").read().strip()
    if not url.startswith("data:text/html,"):
        sys.exit("expected a data:text/html URL")
    return url


def compact(url):
    """base64 -> base64url, drop padding, patch atob. Reversible, same page."""
    html = unquote(url)
    head, blob = html.split('atob("', 1)
    b64, tail = blob.split('")', 1)
    b64 = b64.rstrip("=").replace("+", "-").replace("/", "_")
    # atob() chokes on base64url; route it through a shim instead
    head = head.replace("atob(", "A(")
    head = head.replace("<script>", "<script>A=s=>atob(s.replace(/-/g,'+')"
                        ".replace(/_/g,'/'));", 1)
    out = quote(head + b64 + tail, safe=SAFE)
    return "data:text/html," + out


def make(url, path, ecc, box):
    qr = qrcode.QRCode(error_correction=ecc, box_size=box, border=4)
    qr.add_data(url)          # byte mode; alphanumeric won't do, it's lowercase
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(path)
    print(f"  {path}  version {qr.version}, ECC {'LMQH'[qr.version and ecc]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--compact", action="store_true")
    ap.add_argument("--multi", action="store_true")
    ap.add_argument("--box", type=int, default=10, help="px per module (print: 20+)")
    a = ap.parse_args()

    url = load(a.file)
    print(f"input: {len(url)} chars")
    if a.compact:
        url = compact(url)
        print(f"compacted: {len(url)} chars (base64url, unpadded)")

    if not a.multi and len(url) <= CAP_L:
        print(f"fits a single QR at ECC L ({len(url)}/{CAP_L})")
        make(url, "qr_single.png", ERROR_CORRECT_L, a.box)
        return

    if not a.multi:
        print(f"too long for one QR ({len(url)}/{CAP_L}) - use --compact or --multi")

    # chunked: smaller QRs scan far more reliably than a v40 wall of modules
    parts = textwrap.wrap(url, 1100, break_long_words=True, break_on_hyphens=False)
    n = len(parts)
    print(f"\n{len(url)} chars -> {n} chunks")
    open("parts.txt", "w").write("\n\n".join(f"[{i+1}/{n}] {p}"
                                            for i, p in enumerate(parts)))
    for i, p in enumerate(parts, 1):
        make(p, f"qr_{i:02d}of{n:02d}.png", ERROR_CORRECT_M, a.box)
    open("assemble.html", "w").write(ASSEMBLER % "\n".join(
        "  " + repr(p) + "," for p in parts))
    print(f"\n  parts.txt      the pieces, in order")
    print(f"  assemble.html  paste-in page that stitches them and opens the result")


ASSEMBLER = """<!doctype html><meta charset=utf-8><title>assemble</title>
<p>Scan the QRs in order into the box, or paste <code>parts.txt</code> with the
[n/m] prefixes stripped. Then:</p>
<textarea id=t rows=20 cols=90></textarea><br>
<button onclick="go()">open</button>
<script>
const parts=[%s];
function go(){
  const box=document.getElementById('t').value.trim();
  let u = box.includes('data:text/html,') ? box.replace(/\\s*\\[\\d+\\/\\d+\\]\\s*/g,'')
                                          : parts.join('');
  location.href = u;
}
</script>"""

if __name__ == "__main__":
    main()
