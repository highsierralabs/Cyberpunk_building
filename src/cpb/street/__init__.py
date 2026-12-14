"""The street (T04): sidewalk, curb, gutter, wet road with puddles and markings, the
neighbours' walls and the opposite wall, poles, cables and lamps, and the props.

`build(ctx)` builds everything into `CPB_street`, every name `street.<...>`. Parts:
`ground` (with the steam vents `street.vent_<n>`), `walls`, `wires`, `props`; the shared
pieces are `kit` (mesh accumulator, keep-clear zones), `tex` (pixel textures) and `mats`.
"""
from . import ground, props, walls, wires


def build(ctx):
    ground.build(ctx)
    walls.build(ctx)
    wires.build(ctx)
    props.build(ctx)
    walls.neighbour_fill(ctx)
