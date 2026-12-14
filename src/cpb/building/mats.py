"""The building's materials, made once per build from the textures in `tex`."""
from cpb.core import materials, palette

from . import tex


class Mats:
    """Get-or-create of the module's materials by short key (`building.<key>`)."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.cache = {}

    def surf(self, key, draw, roughness=0.85, metallic=0.0, alpha=False, emission=0.0, rough_mask=None):
        """A pixel surface from a canvas made by draw() (called once)."""
        name = self.ctx.name(key)
        if name in self.cache:
            return self.cache[name]
        out = draw()
        if isinstance(out, tuple):
            cv, mask = out
        else:
            cv, mask = out, None
        img = cv.to_image(name)
        rimg = mask.to_image(name + "_rough", data=True) if mask is not None else None
        m = materials.pixel_surface(name, img, roughness=roughness, metallic=metallic,
                                    emission_image=img if emission else None, emission_strength=emission,
                                    roughness_image=rimg, alpha=alpha)
        self.cache[name] = m
        return m

    def metal(self, key, draw, roughness=0.45):
        name = self.ctx.name(key)
        if name in self.cache:
            return self.cache[name]
        img = draw().to_image(name)
        m = materials.metal(name, image=img, roughness=roughness)
        self.cache[name] = m
        return m

    def plain(self, key, color, roughness=0.7, metallic=0.0):
        name = self.ctx.name(key)
        if name not in self.cache:
            self.cache[name] = materials.plain(name, color, roughness, metallic)
        return self.cache[name]

    def glow(self, key, color, strength):
        """A module-owned emissive (lamps, lantern, warning light)."""
        name = self.ctx.name(key)
        if name not in self.cache:
            self.cache[name] = materials.neon(color, strength, name=name)
        return self.cache[name]

    def glass(self):
        name = self.ctx.name("glass")
        if name not in self.cache:
            self.cache[name] = materials.glass(name, tint="#c4d2da", roughness=0.06)
        return self.cache[name]


def standard(M):
    """The shared set, keyed for the builders."""
    s = {}
    s["tile"] = M.surf("facade_tile", lambda: tex.facade_tile(101), roughness=0.55)
    s["plaster"] = M.surf("facade_plaster", lambda: tex.facade_plaster(202), roughness=0.9)
    s["panel"] = M.surf("facade_panel", lambda: tex.facade_panel(303), roughness=0.85)
    s["side"] = M.surf("side_wall", lambda: tex.side_wall(404), roughness=0.9)
    s["brick"] = M.surf("brick", lambda: tex.brick(405), roughness=0.9)
    s["slab"] = M.surf("slab_edge", lambda: tex.slab_edge(505), roughness=0.8)
    s["cornice"] = M.surf("cornice", lambda: tex.cornice(606), roughness=0.85)
    s["coping"] = M.surf("coping", lambda: tex.coping(607), roughness=0.8)
    s["pier"] = M.surf("pier", lambda: tex.pier(707), roughness=0.4)
    s["roof"] = M.surf("roof", lambda: tex.roof(808), roughness=0.75, rough_mask=True)
    s["frame_a"] = M.surf("frame_white", lambda: tex.frame_paint(11, "#8c8a82"), roughness=0.5)
    s["frame_b"] = M.surf("frame_green", lambda: tex.frame_paint(12, "#2f4a3a"), roughness=0.5)
    s["frame_c"] = M.surf("frame_alu", lambda: tex.frame_paint(13, "#5c6470"), roughness=0.4)
    s["sill"] = M.surf("sill", lambda: tex.coping(14), roughness=0.85)
    s["steel"] = M.metal("steel", lambda: tex.metal(21, "steel_dark", 0.35), roughness=0.5)
    s["rusty"] = M.metal("rusty", lambda: tex.metal(22, "#4a3a32", 0.8), roughness=0.7)
    s["pipe"] = M.surf("pipe", lambda: tex.metal(23, "#4c5058", 0.4), roughness=0.5)
    s["gas"] = M.surf("gas_pipe", lambda: tex.metal(24, "#a08a2a", 0.3), roughness=0.5)
    s["ac_body"] = M.surf("ac_body", lambda: tex.metal(25, "#7c7e78", 0.3), roughness=0.6)
    s["railing"] = M.metal("railing", lambda: tex.railing(31), roughness=0.55)
    s["railing_alpha"] = M.surf("railing_bars", lambda: tex.railing(31), roughness=0.55, alpha=True)
    s["laundry"] = M.surf("laundry", lambda: tex.laundry(41), roughness=0.9, alpha=True)
    s["laundry2"] = M.surf("laundry_2", lambda: tex.laundry(42), roughness=0.9, alpha=True)
    s["wood"] = M.surf("wood", lambda: tex.wood(51), roughness=0.85)
    s["crate"] = M.surf("crate", lambda: tex.wood(52, "#6a5236"), roughness=0.85)
    s["foliage"] = M.surf("foliage", lambda: tex.foliage(61), roughness=0.8)
    s["tarp"] = M.surf("tarp", lambda: tex.tarp(71), roughness=0.6)
    s["tank_wood"] = M.surf("tank_wood", lambda: tex.wood_tank(81), roughness=0.85)
    s["corrugated"] = M.metal("corrugated", lambda: tex.corrugated(82), roughness=0.55)
    s["dish"] = M.surf("dish", lambda: tex.dish(83), roughness=0.55)
    s["cable"] = M.plain("cable", "#0c0c0e", roughness=0.6)
    s["pot"] = M.surf("pot", lambda: tex.pot(91), roughness=0.8)
    s["plastic"] = M.plain("plastic", "#c8c8bc", roughness=0.6)
    s["plastic_g"] = M.plain("plastic_green", "#2a6a4a", roughness=0.6)
    s["black"] = M.plain("black", "#08080a", roughness=0.9)
    s["lamp"] = M.glow("lamp_warm", "#ffb36b", 12.0)
    s["lantern"] = M.glow("lantern", "#ff7a3c", 6.0)
    s["bulb"] = M.glow("bulb", "#ffd890", 20.0)
    s["porch"] = M.glow("porch_bulb", "#ffc878", 150.0)
    return s
