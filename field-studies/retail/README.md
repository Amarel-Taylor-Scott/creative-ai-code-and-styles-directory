# Shelf cards from a price list

[Open the eight-card proof](proof.svg) or edit a copy of [the fictional garden shop catalog](sample.csv). Each of the eight 90 × 55 mm cards includes one Code 128 symbol for an internal SKU. The price is printed separately, so a price change can leave the symbol unchanged. These sample SKUs are not registered product identifiers.

For printing, select US Letter portrait, 100% actual size, no extra margins and no browser headers or footers. The reference line below the cards should measure 50 mm. Verify the stock codes on an actual store scanner and check prices against the register before making copies.

## Observed on 2026-12-27

- The CSV produced a two-column, four-row SVG with 6 mm gutters. Two independent runs produced identical bytes.
- All six input tests passed. They cover a valid row, duplicate SKUs, invalid prices, malformed SKUs, empty or overflowing pages, and missing or long text.
- An independent decoder read all 8 of 8 SKUs in their expected positions from a rasterized 150 dpi page (1275 × 1650 pixels) and all 8 again at 300 dpi (2550 × 3300 pixels). These were digital tests only. Printer scaling, ink spread, actual labels and checkout hardware remain untested.
- Each symbol occupies a 44 × 12.8 mm area including blank margins. Its narrowest bar is 0.4 mm. The code retains the blank margins supplied by Zint. Font substitution and unusually wide text can change the fit, so inspect each new proof.

## Generate a sheet

The generator uses Python's standard library and the Zint CLI. CSV headers must match the example. A sheet holds one to eight rows. Each SKU uses two uppercase ASCII letters and four digits. The item, pack and section fields allow up to 20, 28 and 12 printable characters. Prices must be positive USD amounts from 0.01 through 99.99 with two decimal places and no dollar sign.

From this directory, with Zint 2.16.0 on the executable path, run the following. The output filename must be new. The included proof stays untouched.

```sh
python3 -B -m unittest test_cards
python3 -B cards.py sample.csv new-proof.svg
```

For an isolated build, the following shell commands require Git, CMake, Ninja and a C/C++ compiler. They clone the [Zint 2.16.0 source](https://github.com/zint/zint/tree/55541e139e62b9209b71cd9b0ba9010cec28b1d9), check its revision and build the CLI in a temporary directory without installing it. All product processing is local.

```sh
(
  set -eu
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  git clone --depth 1 --branch 2.16.0 --single-branch https://github.com/zint/zint.git "$work/zint"
  test "$(git -C "$work/zint" rev-parse HEAD)" = 55541e139e62b9209b71cd9b0ba9010cec28b1d9
  cmake -S "$work/zint" -B "$work/build" -G Ninja -DZINT_SHARED=OFF -DZINT_STATIC=ON \
    -DZINT_USE_QT=OFF -DZINT_USE_PNG=OFF -DZINT_USE_GS1SE=OFF -DCMAKE_BUILD_TYPE=Release
  cmake --build "$work/build" --parallel 4
  python3 -B cards.py sample.csv local-proof.svg --zint "$work/build/frontend/zint"
  cmp proof.svg local-proof.svg
)
```

## Optional scan check

The separate checker used Python 3.10.13 and binary wheels in a temporary environment. It renders the whole proof and checks the SKU of each expected card in reading order. Use this checker on trusted, locally generated SVGs.

```sh
(
  set -eu
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  uv --no-cache venv --python python3.10 "$work/verify"
  uv --no-cache pip install --python "$work/verify/bin/python" --only-binary :all: \
    zxing-cpp==3.1.1 Pillow==12.3.0 resvg-py==0.6.0
  "$work/verify/bin/python" -B verify.py sample.csv proof.svg
)
```

## Upstream software

Generation used Python 3.15.0 (PSF license), CMake 4.4.4 and [Zint 2.16.0](https://github.com/zint/zint/blob/2.16.0/LICENSE) (CLI GPL-3.0-or-later, encoding library BSD-3-Clause). The optional checker used resvg-py 0.6.0 (MIT), Pillow 12.3.0 (MIT-CMU) and zxing-cpp 3.1.1 (Apache-2.0), according to the installed wheel metadata. This folder contains no upstream executable or dependency installation.
