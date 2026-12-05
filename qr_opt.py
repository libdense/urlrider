#!/usr/bin/env python3
"""qr_opt.py - generate minimal QR codes for data:text/html URLs.

Exploits ISO/IEC 18004 mixed-mode QR segmentation:
  1. Uppercase "DATA:TEXT/HTML" in QR Alphanumeric mode (5.5 bits/char)
  2. Zopfli deflate-raw payload encoded as a decimal BigInt in QR Numeric mode
     (10 bits per 3 digits = 8.027 bits/byte, only 0.34% overhead vs Base64's 33.3%)
  3. Tiny universal DecompressionStream loader in QR Byte mode (8 bits/char)

Usage:
    python3 qr_opt.py urlriderlite_min_raw.txt -o qr_out.png --ecc L
    python3 qr_opt.py urlriderlite_min_ascii.txt -o qr_raw.png --raw
"""
import argparse
import re
import urllib.parse
import zlib
import qrcode
from qrcode.util import QRData, MODE_NUMBER, MODE_ALPHA_NUM, MODE_8BIT_BYTE

try:
    import zopfli.zlib
    def deflate_raw(data: bytes, iterations: int = 200) -> bytes:
        return zopfli.zlib.compress(data, numiterations=iterations)[2:-4]
except ImportError:
    def deflate_raw(data: bytes, iterations: int = 0) -> bytes:
        c = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
        return c.compress(data) + c.flush()

ECC_MAP = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}


def extract_html(url: str) -> str:
    url = url.strip()
    if not url.lower().startswith("data:text/html"):
        raise ValueError("Expected a data:text/html,... URL")
    return urllib.parse.unquote(url.split(",", 1)[1])


def html_to_eval_js(html: str) -> str:
    """Convert <canvas ...><script>JS</script> into JS that creates the canvas and runs JS."""
    m = re.fullmatch(r"(.*)<script>(.*)</script>", html, re.S)
    if m and "'" not in m.group(1):
        prefix_html, js = m.group(1), m.group(2)
        if prefix_html:
            return f"document.body.innerHTML='{prefix_html}';{js}"
        return js
    return f"document.write({html!r})"


def build_bigint_segments(html: str, iterations: int = 200):
    js = html_to_eval_js(html)
    compressed = deflate_raw(js.encode("utf-8"), iterations=iterations)
    assert zlib.decompress(compressed, -15) == js.encode("utf-8")

    # If leading byte < 0x10, prepend sentinel 0x10 and slice(2) off the hex string
    if compressed[0] < 0x10:
        dec = str(int.from_bytes(b"\x10" + compressed, "big"))
        hex_expr = "n.toString(16).slice(2)"
    else:
        dec = str(int.from_bytes(compressed, "big"))
        hex_expr = "n.toString(16)"

    p1 = "DATA:TEXT/HTML"
    p2 = ',<svg onload="R=Response;new R(new R(Uint8Array.from('
    p3 = (
        f"{hex_expr}.match(/../g),x=>'0x'+x)).body"
        ".pipeThrough(new DecompressionStream('deflate-raw'))).text().then(eval)\">"
    )
    return [(p1, MODE_ALPHA_NUM), (p2, MODE_8BIT_BYTE), (dec, MODE_NUMBER), (p3, MODE_8BIT_BYTE)]


def render_qr(segments, out_path: str, ecc: str = "L", box: int = 10):
    qr = qrcode.QRCode(error_correction=ECC_MAP[ecc], box_size=box, border=4)
    for text, mode in segments:
        qr.add_data(QRData(text.encode("utf-8"), mode=mode))
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(out_path)
    mods = 17 + 4 * qr.version
    url = "".join(t for t, _ in segments)
    print(f"{out_path}: Version {qr.version}-{ecc} ({mods}x{mods} modules, {len(url)} chars)")
    return url


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="Path to a data:text/html,... URL text file")
    ap.add_argument("-o", "--out", default="qr_opt.png", help="Output PNG path")
    ap.add_argument("--ecc", choices=list(ECC_MAP), default="L", help="Error correction level")
    ap.add_argument("--box", type=int, default=10, help="Pixels per QR module")
    ap.add_argument("--raw", action="store_true", help="Encode input URL directly in byte mode")
    ap.add_argument("--save-url", help="Optionally write the generated URL to a text file")
    args = ap.parse_args()

    url = open(args.file, encoding="utf-8").read().strip()
    if args.raw:
        if url.lower().startswith("data:text/html"):
            head, rest = url[:14].upper(), url[14:]
            segs = [(head, MODE_ALPHA_NUM), (rest, MODE_8BIT_BYTE)]
        else:
            segs = [(url, MODE_8BIT_BYTE)]
    else:
        segs = build_bigint_segments(extract_html(url))

    out_url = render_qr(segs, args.out, ecc=args.ecc, box=args.box)
    if args.save_url:
        open(args.save_url, "w", encoding="utf-8").write(out_url)


if __name__ == "__main__":
    main()
