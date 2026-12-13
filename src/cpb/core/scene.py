"""The module registry, collections, naming, tags and seeded random.

Rules (architecture.md §3): each module writes only into its own collection `CPB_<module>`
and names its objects, materials, images and node groups `<module>.<name>`. Shared
materials and images made by the kit are named `core.<name>`. The scene checks read these
names and the tags below.
"""
import json
import random
import zlib

import bpy
import numpy as np

MODULES = ("atmos", "street", "building", "cafe", "stairway", "signs", "figures", "shots")
"""The registry, in build order. `src/build.py` imports `cpb.<name>` for each and calls
its `build(ctx)`; a name that does not import is reported as not present."""

KIT_PREFIXES = ("core",)
"""Name prefixes of data the kit makes for everyone (shared materials, images)."""

SEED = 20261213
"""The build's seed: every module's random is derived from it and the module's name."""

COLLECTION_PREFIX = "CPB_"

TAGS = {
    "cpb_neon": (bool, "A neon sign or tube (signs, cafe, any module's neon). Read by `neon-present`: "
                       "it counts tagged objects with an emissive material, by their `cpb_slot`."),
    "cpb_slot": (str, "The SIGN_SLOTS name an object fills (signs, cafe). Read by `neon-present`."),
    "cpb_hologram": (bool, "A hologram advertisement made with `materials.hologram` (signs). Read by "
                           "`holo-animated`: its material's frame index must change over the loop and repeat."),
    "cpb_figure": (str, "A figure's root object, valued with its FIGURE_ANCHORS name (figures). Read by "
                        "`figures-placed`: one per anchor, at the anchor's position."),
    "cpb_fog": (bool, "A fog volume object (atmos). Read by `atmosphere-present`."),
    "cpb_rain": (bool, "The rain geometry (atmos). Read by `atmosphere-present` (periodic motion) and "
                       "`low-poly` (exempt from face budgets)."),
    "cpb_instancer": (bool, "An object whose evaluated geometry is instanced or scattered (steam, drips, "
                            "clutter). Read by `low-poly`: exempt from the face budgets, like rain."),
    "cpb_step": (bool, "A stair tread or landing (stairway). Read by `stair-reaches-galleries`: the tops "
                       "of tagged objects must climb from the sidewalk to each gallery without a gap."),
    "cpb_door": (int, "An apartment door, valued with its gallery's level (stairway). Read by "
                      "`stair-reaches-galleries`: at least `Gallery.door_min` doors on each gallery."),
    "cpb_gallery": (int, "A gallery walkway slab, valued with its level (stairway). Read by "
                         "`stair-reaches-galleries`."),
    "cpb_prop": (str, "A street prop, valued with its kind: vending_machine, bicycle, bin, steam_vent, "
                      "trash_bag, hydrant, bollard, crate, cart, cone, newspaper_box, kiosk, scooter, "
                      "street_lamp, chalk_board, plant, mailbox, others. Read by `street-dressing`."),
    "cpb_part": (str, "A structural part a check looks for, valued with its kind: neighbour_left, "
                      "neighbour_right, opposite_wall, cable, sidewalk, road (street); counter, "
                      "window_bar, table (cafe). Read by `street-dressing` and `cafe-structure`."),
    "cpb_shot": (str, "A camera of a still or the loop, valued with its shot name (shots). Read by "
                      "`cameras-render` (every tagged camera) and the picture checks (`hero`, `cafe`)."),
    "cpb_glass": (bool, "A glass pane (cafe, building, stairway). Read by `cafe-structure`: the café's "
                        "panes facing the street, by area."),
    "cpb_module_light": (str, "A light, valued with what it lights (`interior`, `sign_spill`, `lamp`, "
                              "`moon`, `fill`, `window`). Read by `cafe-structure` (warm interior lights)."),
}
"""The tag vocabulary: custom properties on objects that modules set with `tag` and the
checks read. Key to (value type, what it marks and which check reads it)."""


def tag(obj, key, value=True):
    """Set tag `key` (from TAGS) on an object (or any ID) to value, checking its type.

    Returns the object, so `tag(geom.box(...), "cpb_prop", "bin")` reads well.
    """
    if key not in TAGS:
        raise KeyError("unknown tag %r; the vocabulary is core.scene.TAGS" % (key,))
    kind = TAGS[key][0]
    if kind is bool:
        value = bool(value)
    elif kind is int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("tag %s takes an int, not %r" % (key, value))
    elif kind is str:
        if not isinstance(value, str) or not value:
            raise TypeError("tag %s takes a non-empty str, not %r" % (key, value))
    obj[key] = value
    return obj


def tag_value(obj, key, default=None):
    """The value of tag `key` on an object, or default."""
    try:
        return obj[key] if key in obj.keys() else default
    except (TypeError, AttributeError):
        return default


def tagged(key, value=None, objects=None):
    """Objects carrying tag `key` (any value, or equal to value), from objects or every
    object in the file."""
    pool = bpy.data.objects if objects is None else objects
    out = []
    for o in pool:
        if key in o.keys() and (value is None or o[key] == value):
            out.append(o)
    return out


def seeded(name, seed=SEED):
    """A random.Random seeded from the build's seed and a name: stable across runs."""
    return random.Random((zlib.crc32(name.encode("utf-8")) ^ seed) & 0xFFFFFFFF)


def np_seeded(name, seed=SEED):
    """A numpy Generator seeded like `seeded`."""
    return np.random.default_rng((zlib.crc32(name.encode("utf-8")) ^ seed) & 0xFFFFFFFF)


def collection_name(module):
    """`CPB_<module>`."""
    return COLLECTION_PREFIX + module


def module_collection(module, scene=None):
    """The module's collection `CPB_<module>`, created and linked under the scene's root if
    it does not exist."""
    scene = scene or bpy.context.scene
    name = collection_name(module)
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    return col


def prefix_of(name):
    """The module prefix of a data name ('cafe.counter' -> 'cafe'), or None."""
    if "." not in name:
        return None
    return name.split(".", 1)[0]


class Ctx:
    """What a module's `build(ctx)` gets.

    scene: the scene. module: the module's name. collection: `CPB_<module>`. prefix:
    "<module>.". rng: random.Random, np_rng: numpy Generator, both seeded from the module's
    name. options: a dict of build options (e.g. {"atmos": True}); modules may ignore it.
    """

    def __init__(self, module, scene=None, seed=SEED, options=None):
        self.scene = scene or bpy.context.scene
        self.module = module
        self.prefix = module + "."
        self.collection = module_collection(module, self.scene)
        self.rng = seeded(module, seed)
        self.np_rng = np_seeded(module, seed)
        self.options = dict(options or {})

    def name(self, s):
        """`<module>.<s>`, unless s already carries the prefix."""
        return s if s.startswith(self.prefix) else self.prefix + s

    def link(self, obj):
        """Link an object into the module's collection (and nowhere else); returns it."""
        for c in list(obj.users_collection):
            if c != self.collection:
                c.objects.unlink(obj)
        if obj.name not in self.collection.objects:
            self.collection.objects.link(obj)
        return obj

    def child_rng(self, name):
        """A random.Random for a named part of the module, stable whatever else changes."""
        return seeded(self.prefix + name)

    def objects(self):
        """The objects in the module's collection."""
        return list(self.collection.all_objects)

    def __repr__(self):
        return "Ctx(%s)" % self.module


def make_ctx(module, scene=None, seed=SEED, options=None):
    """A `Ctx` for a module (tests use their own module's name)."""
    return Ctx(module, scene, seed, options)


_WIPE_COLLECTIONS = ("objects", "meshes", "materials", "images", "node_groups", "actions", "lights",
                     "cameras", "curves", "textures", "worlds", "particles", "volumes", "pointclouds",
                     "grease_pencils", "lattices", "metaballs", "fonts")


def wipe(scene=None):
    """Empty the scene and the file's data so a build starts from nothing.

    Removes every object, every collection under the scene, and every mesh, material,
    image (except render results), node group, action, light, camera, curve, world and the
    like; clears the scene's custom properties and its compositor group. The scene itself
    (and the window showing it) stays, and text blocks are left alone. Safe in the live
    Blender.
    """
    scene = scene or bpy.context.scene
    for child in list(scene.collection.children):
        scene.collection.children.unlink(child)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for attr in _WIPE_COLLECTIONS:
        pool = getattr(bpy.data, attr, None)
        if pool is None:
            continue
        for idb in list(pool):
            if attr == "images" and idb.type in {"RENDER_RESULT", "COMPOSITING"}:
                continue
            try:
                pool.remove(idb)
            except (RuntimeError, ReferenceError):
                pass
    for k in list(scene.keys()):
        del scene[k]
    if hasattr(scene, "compositing_node_group"):
        scene.compositing_node_group = None
    scene.world = None
    scene.camera = None
    try:
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except TypeError:
        bpy.data.orphans_purge()


def setup_scene(scene=None):
    """Units, frame range and frame rate of the loop (`core.anim`), and a dark default
    world `core.world` (atmos replaces it). Returns the scene."""
    from . import anim, palette
    scene = scene or bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.fps = anim.FPS
    scene.render.fps_base = 1.0
    scene.frame_start = anim.FRAME_START
    scene.frame_end = anim.FRAME_END
    scene.frame_set(anim.FRAME_START)
    if scene.world is None:
        w = bpy.data.worlds.get("core.world") or bpy.data.worlds.new("core.world")
        bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            bg.inputs["Color"].default_value = palette.rgba("night_black")
            bg.inputs["Strength"].default_value = 1.0
        scene.world = w
    return scene


def build_info(scene=None):
    """The build's record stored on the scene by the runner (a dict), or {}."""
    scene = scene or bpy.context.scene
    raw = scene.get("cpb_build")
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except ValueError:
        return {}


def modules_present(scene=None):
    """The modules the saved build ran (from `build_info`)."""
    return list(build_info(scene).get("present", []))
