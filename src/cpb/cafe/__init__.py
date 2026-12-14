"""The coffee shop (T02): everything in the coffee-shop bay of `core.layout` (the room, the
storefront, the furnished interior and its lights), the awning in front of it, its own neon
name sign in the `cafe_name` slot, and the chalk board and door plant in the storefront's
first metre of sidewalk. Builds into `CPB_cafe`; every name is `cafe.<name>`.

Seams with the siblings: the figures (T06) sit and stand at the layout's anchors barista,
customer_window_1, customer_window_2 and customer_table on the counter, stools and chair
built here (`places`); the rain (T07) drips from `layout.AWNING_EDGE`, which is the
awning's front edge here.
"""
from . import dressing, furniture, lights, outside, room, sign, storefront


def build(ctx):
    """Build the coffee shop into ctx's collection. Returns the objects made."""
    out = []
    out += room.build(ctx)
    out += storefront.build(ctx)
    out += furniture.build(ctx)
    out += dressing.build(ctx)
    out += lights.build(ctx)
    out += sign.build(ctx)
    out += outside.build(ctx)
    return out
