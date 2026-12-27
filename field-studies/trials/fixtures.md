# Made-to-order fixture

CadQuery → Optuna → FreeCAD

A fixture shop can compare 12 candidate plates using three thicknesses and four hole spacings. The proposed test rejects interfering geometry before scoring volume and reopens the best STEP file to measure bore positions.

This is a proposed trial. The counts define a test plan.

## Procedure

Vary hole spacing and thickness. Reject interference before scoring mass. Reopen the lightest valid STEP and measure bore centers. Independent engineering review is required before production use.

## Expected outputs

A dimension table, candidate STEP files and a recorded reason for each rejection.

## Acceptance check

Keep units fixed. Lower volume is only an optimization objective. Fabrication and load suitability need separate review.

## Upstream projects

- [CadQuery](https://github.com/CadQuery/cadquery)
- [Optuna](https://github.com/optuna/optuna)
- [FreeCAD](https://github.com/FreeCAD/FreeCAD)
