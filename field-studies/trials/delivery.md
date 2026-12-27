# Delivery estimates

QNEAT3 → qgis2web

A delivery team can compare 10, 20 and 30 minute travel zones from two fictional depot locations before publishing a browser map. The proposed test checks ten boundary trips and removes any internal columns before export.

This is a proposed trial. The counts define a test plan.

## Procedure

Build travel-time polygons from public road data and depot locations. Keep only customer-facing attributes. Export a web layer and compare boundary cases with known trips. Recheck the public map for unintended data.

## Expected outputs

A local map with three time bands per depot, an attribute allowlist and a trip comparison.

## Acceptance check

Use a routable network with travel costs in known units. A reachable road segment does not establish a promised delivery time.

## Upstream projects

- [QNEAT3](https://github.com/root676/QNEAT3)
- [qgis2web](https://github.com/qgis2web/qgis2web)
