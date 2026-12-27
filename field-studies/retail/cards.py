"""Make a one-page price-card proof with Zint and Python's standard library."""
import argparse
import csv
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape


def read_products(filename):
    with open(filename, encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file, strict=True)
        if next(rows, None) != ["sku", "item", "pack", "section", "usd"]:
            raise ValueError("Expected columns sku,item,pack,section,usd in that order")
        products = []
        seen = set()
        for n, row in enumerate(rows, 2):
            if len(row) != 5:
                raise ValueError(f"Row {n} needs five fields")
            code, item, pack, section, price = (v.strip() for v in row)
            if not re.fullmatch(r"[A-Z]{2}[0-9]{4}", code):
                raise ValueError(f"Invalid SKU at row {n}")
            if code in seen:
                raise ValueError(f"Duplicate SKU at row {n}")
            seen.add(code)
            if not re.fullmatch(r"(0|[1-9][0-9]?)\.[0-9]{2}", price) or price == "0.00":
                raise ValueError(f"Row {n} price must be 0.01 to 99.99 with two decimals")
            for value, limit in [(item, 20), (pack, 28), (section, 12)]:
                if not 1 <= len(value) <= limit or not value.isprintable():
                    raise ValueError(f"Invalid or overlong label text at row {n}")
            products.append((code, item, pack, section, price))
    if not 1 <= len(products) <= 8:
        raise ValueError("One page holds 1 to 8 products")
    return products


def barcode(code, exe, temp):
    path = temp / (code + ".svg")
    subprocess.run([exe, "-b", "CODE128", "--notext", "--quietzones",
                    "--height=32", "-d", code, "-o", str(path)], check=True, timeout=10)
    root = ET.parse(path).getroot()
    parts = root.findall(".//{*}path")
    if (root.get("width"), root.get("height"), len(parts)) != ("220", "64", 1):
        raise ValueError("Unexpected Zint geometry. Check the version and SKU format.")
    # Preserve 10 modules of white space on each side, including the outer edges.
    return escape(parts[0].attrib["d"], {'"': '&quot;'})


def render(products, exe):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="215.9mm" height="279.4mm" '
           'viewBox="0 0 215.9 279.4" font-family="Arial, sans-serif" fill="#103d34">',
           '<title>Field Supply sample shelf cards</title>',
           '<rect width="215.9" height="279.4" fill="white"/>',
           '<text x="14.95" y="13" font-size="4.7" font-weight="bold">Field Supply</text>',
           '<text x="200.95" y="13" text-anchor="end" font-size="3.2">SHELF CARDS   /   SAMPLE   /   USD</text>']
    with TemporaryDirectory() as tmp:
        for i, (code, item, pack, section, price) in enumerate(products):
            bars = barcode(code, exe, Path(tmp))
            x, y = 14.95 + 96 * (i % 2), 20.7 + 61 * (i // 2)
            size = min(5.7, 80 / len(item))
            out.append(f"""<g transform="translate({x:g} {y:g})">
  <rect width="90" height="55" stroke="#a2b6af" stroke-width=".16" fill="white"/>
  <rect x="0.15" y=".15" width="89.7" height="11" fill="#e6f1e7"/>
  <path d="M5 8C5 5 6 3 10 3C10 6 9 8 5 8ZM5 8C3.5 8 3 7 3 5C4.5 5 5 6 5 8Z"/>
  <text x="13" y="7.1" font-size="3.5" font-weight="bold">Field Supply</text>
  <text x="85" y="7" text-anchor="end" font-size="3.1">{escape(section)}</text>
  <text x="5" y="20.5" font-size="{size:.2f}" font-weight="bold">{escape(item)}</text>
  <text x="5" y="27" font-size="3.6" fill="#496058">{escape(pack)}</text>
  <path transform="translate(2 33) scale(.2)" d="{bars}" fill="black"/>
  <text x="24" y="50.3" text-anchor="middle" font-size="3.3" letter-spacing=".65" fill="black">{code}</text>
  <text x="85" y="44" text-anchor="end" font-size="10.4" font-weight="bold">${price}</text>
  <text x="85" y="50.3" text-anchor="end" font-size="3">USD</text>
</g>""")
    out.append('<path d="M14.95 265v3m0-1.5h50m0-1.5v3" stroke="#103d34" stroke-width=".25"/>'
               '<text x="68" y="267.5" font-size="3.1">50 mm</text>'
               '<text x="200.95" y="267.5" text-anchor="end" font-size="3.1">90 × 55 mm   /   US Letter   /   100%</text></svg>')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("svg", type=Path)
    parser.add_argument("--zint", default="zint")
    args = parser.parse_args()
    try:
        products = read_products(args.csv)
        proof = render(products, args.zint)
        with args.svg.open("x", encoding="utf-8") as file:
            file.write(proof)
        print(f"{len(products)} cards written to {args.svg}")
    except (ValueError, OSError, csv.Error, ET.ParseError, subprocess.SubprocessError) as err:
        parser.error(str(err))
