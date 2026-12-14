"""figures (T06): the low-poly people at `core.layout.FIGURE_ANCHORS` and a cat.

Each figure is a root empty at its anchor, tagged `cpb_figure = <anchor name>` and turned
to the anchor's heading, with its parts (lathed, faceted, flat-shaded, pixel-textured)
parented under it, posed by joint angles. Small periodic motions are keyframed through
`core.anim` (breathing, a cup lifted, heads turning, an umbrella bobbing, the cat's tail).

`build(ctx)` builds everything into `CPB_figures`; every name starts `figures.`.
"""
from . import cat, people


def build(ctx):
    """Build the six people and the cat. Returns {anchor name: kit.Figure}."""
    figs = people.build_all(ctx)
    figs.append(cat.build(ctx))
    return {f.key: f for f in figs}
