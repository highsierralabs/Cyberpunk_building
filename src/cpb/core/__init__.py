"""The shared kit and the contracts of Cyberpunk Building (owned by T00).

Submodules: `layout` (where everything is), `palette` (named colours), `pixel` (numpy pixel
canvases, the bitmap font, packed Closest-sampled images), `materials` (get-or-create
material factories), `geom` (low-poly mesh builders), `anim` (loop timing, periodic
keyframes, the F-curve reader), `scene` (the module registry, collections, tags, `Ctx`),
`render` (device and colour setup), `runner` (the build loop shared by `src/build.py`,
`src/harness.py` and `scripts/mcp_rebuild.py`), `stage` (the harness's neutral stage).

`layout`, `palette` and `pixel` import without Blender; the rest need `bpy`.
"""
