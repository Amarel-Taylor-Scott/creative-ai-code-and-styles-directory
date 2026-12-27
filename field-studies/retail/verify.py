"""Optional independent read-back test of each printed position."""
import argparse
from io import BytesIO
from pathlib import Path
from PIL import Image
import resvg_py
import zxingcpp
from cards import read_products

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("csv", type=Path)
parser.add_argument("svg", type=Path)
args = parser.parse_args()
rows = read_products(args.csv)
for dpi in (150, 300):
    page = Image.open(BytesIO(resvg_py.svg_to_bytes(svg_path=str(args.svg), dpi=dpi))).convert("RGB")
    if page.size != (round(8.5*dpi), 11*dpi):
        raise ValueError(f"Unexpected page size {page.size}")
    for i, row in enumerate(rows):
        x, y = i % 2, i // 2
        box = (x*page.width//2, y*page.height//4, (x+1)*page.width//2, (y+1)*page.height//4)
        symbols = zxingcpp.read_barcodes(page.crop(box), formats=zxingcpp.BarcodeFormat.Code128)
        if [result.text for result in symbols] != [row[0]]:
            raise ValueError(f"Wrong or unreadable Code 128 at card {i+1} at {dpi} dpi")
    print(f"{dpi} dpi {page.size}: {len(rows)}/{len(rows)} matching Code 128 symbols")
