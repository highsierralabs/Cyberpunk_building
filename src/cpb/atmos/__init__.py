"""atmos (T07): the night that holds the scene together.

`build(ctx)` makes, into `CPB_atmos`, every name prefixed `atmos.`:

- the world `atmos.world` (near-black blue, a faint city skyglow and clouds low in the sky)
  and the moon `atmos.moon` (a dim cold sun lamp, `cpb_module_light = "moon"`): `sky`;
- the fog `atmos.haze` and `atmos.ground_fog` (volume boxes, `cpb_fog`): `fog`;
- rain `atmos.rain` (`cpb_rain`), splashes, and drips from the awning's edge, all
  Geometry Nodes on the loop clock: `rain`;
- steam from the street vents and a roof exhaust stack: `steam`;
- the look: AgX and the compositor group `atmos.look` (bloom, grade, chromatic
  aberration, vignette) as `scene.compositing_node_group`: `look`.

Everything animated is exactly periodic over `core.anim.LOOP_FRAMES`; there is no driver.
"""
from . import fog, look, rain, sky, steam


def build(ctx):
    sky.build(ctx)
    fog.build(ctx)
    rain.build(ctx)
    steam.build(ctx)
    look.build(ctx)
