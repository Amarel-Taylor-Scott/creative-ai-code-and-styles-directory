# Procedural furniture

Blender → ProcFunc → BlenderProc

A furniture studio can test a chair graph at three back heights and two camera angles. The proposed workflow checks all six rendered masks against the chair outlines and stops if a node cannot be translated.

This is a proposed trial. The counts define a test plan.

## Procedure

Translate a supported chair graph. Vary one dimension per render and carry a stable part identifier through export. Import the meshes for labeled views. Review masks against the outlines at the extreme dimensions.

## Expected outputs

Six labeled renders plus a record of part identifiers and camera poses.

## Acceptance check

Keep mesh export separate from scene labeling. Check units and axis direction after loading the mesh.

## Upstream projects

- [Blender Geometry Nodes](https://github.com/blender/blender)
- [ProcFunc](https://github.com/princeton-vl/procfunc)
- [BlenderProc](https://github.com/DLR-RM/BlenderProc)
