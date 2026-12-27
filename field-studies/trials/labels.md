# Retail price cards

Zint → ScribusGenerator → Plakativ

A retailer can proof two shelf cards from a fictional 12-row CSV before printing the full set. The test pairs product codes with barcode image files, checks each price and splits one promotional PDF across four sheets.

This is a proposed trial. The counts define a test plan.

## Procedure

Use a CSV of fictional stock codes and prices. Render a barcode for each row. Merge paths into a print template and proof two rows. Tile the promotional page separately. Verify every price and scan the printed code.

## Expected outputs

One proof PDF, a price comparison and a tiled sign.

## Acceptance check

Stop on an empty identifier, duplicate code, mismatched price or unreadable proof. The sample in the retail directory tests a separate direct SVG approach.

## Upstream projects

- [Zint Barcode Studio](https://github.com/zint/zint)
- [ScribusGenerator](https://github.com/berteh/ScribusGenerator)
- [Plakativ](https://github.com/josch/plakativ)
