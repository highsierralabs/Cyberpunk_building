"""T01, the building: a six-storey tenement over the coffee shop and the stair bay.

`build(ctx)` makes, into `CPB_building` with every name prefixed `building.`:

- the ground floor's frame only (`core.layout.PIERS`, `SLAB_EDGE`, a slab behind it); the
  café bay, the stair bay's ground floor and the gallery zone are left empty for T02/T03;
- the upper facade (tile, plaster and concrete panels) with 27 openings in `plan.OPENINGS`,
  belt courses, the cornice, the side and back walls;
- window frames, glass (`cpb_glass`), a pixel room backdrop behind every glazed opening
  (states in `rooms.STATES`, the object's `building_window` property), curtains and
  blinds; two television rooms and one switching light animated over the loop
  (`building_anim`);
- balconies with railings and clutter, air-conditioners with drip stains, downpipes, a
  gas line, cable runs, posters and tags on the piers;
- the roof: parapet, water tanks on legs, stair hut, mast with a blinking light, aerials,
  dishes, vents, planters, washing, string lights.

Every other module's sign slot is kept clear (`plan.slot_volumes`), and the wall behind the
facade hologram is kept plain (a painted ghost sign, flush).
"""
from . import clutter, facade, roof
from .mats import Mats, standard


def build(ctx):
    M = Mats(ctx)
    S = standard(M)
    S["glass"] = M.glass()
    facade.ground_frame(ctx, S)
    facade.envelope(ctx, S)
    facade.belts_and_cornice(ctx, S)
    made = facade.windows(ctx, S)
    clutter.balconies(ctx, S)
    clutter.ac_units(ctx, S)
    clutter.pipes(ctx, S)
    clutter.cables(ctx, S)
    clutter.street_level(ctx, S)
    clutter.wall_dishes(ctx, S)
    roof.build_roof(ctx, S)
    return made
