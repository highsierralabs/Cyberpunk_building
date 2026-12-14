"""The look: AgX, and the compositor node group `atmos.look` set as
`scene.compositing_node_group` (Blender 5: no `scene.use_nodes`).

Render Layers -> Glare (Bloom: the neon bleeds) -> colour grade (shadows toward teal,
highlights toward magenta, a touch more saturation) -> Lens Distortion (dispersion only: a
little chromatic aberration that grows toward the edges) -> vignette (a radial falloff from
the Image Coordinates node, so it is the same at any resolution) -> Group Output.

Resolution and samples are T08's; this sets only the view transform and what the
atmosphere needs to render right (transparent bounces for rain and steam cards).
"""
import bpy

from cpb.core.materials import sock

BLOOM_THRESHOLD = 0.9
BLOOM_STRENGTH = 0.7
BLOOM_SIZE = 0.62
DISPERSION = 0.012
VIGNETTE_INNER = 0.55
VIGNETTE_OUTER = 1.45
VIGNETTE_EDGE = 0.58
"""What the corners keep of their light."""
SHADOW_TINT = (0.9, 1.0, 1.05)
"""Multiplier on the dark end: red pulled down, blue and green kept: teal shadows."""
HIGHLIGHT_TINT = (1.06, 0.93, 1.07)
"""Multiplier on the bright end: green pulled down: magenta highlights."""
SATURATION = 1.18
TRANSPARENT_BOUNCES = 32


def _menu(node, socket, value):
    s = node.inputs[socket]
    try:
        s.default_value = value
    except TypeError as ex:
        raise ValueError("%s.%s refused %r: %s" % (node.bl_idname, socket, value, ex))


def build_compositor(ctx):
    name = ctx.name("look")
    old = bpy.data.node_groups.get(name)
    if old is not None:
        bpy.data.node_groups.remove(old)
    ng = bpy.data.node_groups.new(name, "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = ng.nodes, ng.links
    x = [0]

    def new(kind):
        n = N.new(kind)
        n.location = (x[0], 0)
        x[0] += 220
        return n

    rl = new("CompositorNodeRLayers")
    rl.scene = ctx.scene
    glare = new("CompositorNodeGlare")
    _menu(glare, "Type", "Bloom")
    _menu(glare, "Quality", "High")
    glare.inputs["Threshold"].default_value = BLOOM_THRESHOLD
    glare.inputs["Strength"].default_value = BLOOM_STRENGTH
    glare.inputs["Size"].default_value = BLOOM_SIZE
    L.new(rl.outputs["Image"], glare.inputs["Image"])

    # grade: a luminance key picks shadows from highlights; each end gets its tint
    bw = new("CompositorNodeRGBToBW")
    L.new(glare.outputs["Image"], bw.inputs[0])
    key = new("ShaderNodeMapRange")
    key.interpolation_type = "SMOOTHSTEP"
    key.inputs["From Min"].default_value = 0.02
    key.inputs["From Max"].default_value = 0.6
    L.new(bw.outputs[0], key.inputs["Value"])
    tint = new("ShaderNodeMix")
    tint.data_type = "RGBA"
    L.new(key.outputs["Result"], sock(tint.inputs, "Factor_Float"))
    sock(tint.inputs, "A_Color").default_value = SHADOW_TINT + (1.0,)
    sock(tint.inputs, "B_Color").default_value = HIGHLIGHT_TINT + (1.0,)
    graded = new("ShaderNodeMix")
    graded.data_type = "RGBA"
    graded.blend_type = "MULTIPLY"
    sock(graded.inputs, "Factor_Float").default_value = 1.0
    L.new(glare.outputs["Image"], sock(graded.inputs, "A_Color"))
    L.new(sock(tint.outputs, "Result_Color"), sock(graded.inputs, "B_Color"))
    hs = new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = SATURATION
    L.new(sock(graded.outputs, "Result_Color"), hs.inputs["Image"])

    lens = new("CompositorNodeLensdist")
    lens.inputs["Distortion"].default_value = 0.0
    lens.inputs["Dispersion"].default_value = DISPERSION
    L.new(hs.outputs["Image"], lens.inputs["Image"])

    # vignette: 1 in the middle, VIGNETTE_EDGE in the corners
    co = new("CompositorNodeImageCoordinates")
    L.new(lens.outputs["Image"], co.inputs["Image"])
    ln = new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L.new(co.outputs["Normalized"], ln.inputs[0])
    vg = new("ShaderNodeMapRange")
    vg.interpolation_type = "SMOOTHSTEP"
    vg.inputs["From Min"].default_value = VIGNETTE_INNER
    vg.inputs["From Max"].default_value = VIGNETTE_OUTER
    vg.inputs["To Min"].default_value = 1.0
    vg.inputs["To Max"].default_value = VIGNETTE_EDGE
    L.new(ln.outputs["Value"], vg.inputs["Value"])
    vig = new("ShaderNodeMix")
    vig.data_type = "RGBA"
    vig.blend_type = "MULTIPLY"
    sock(vig.inputs, "Factor_Float").default_value = 1.0
    L.new(lens.outputs["Image"], sock(vig.inputs, "A_Color"))
    gray = new("CompositorNodeCombineColor")
    for ch in ("Red", "Green", "Blue"):
        L.new(vg.outputs["Result"], gray.inputs[ch])
    gray.inputs["Alpha"].default_value = 1.0
    L.new(gray.outputs[0], sock(vig.inputs, "B_Color"))

    go = new("NodeGroupOutput")
    L.new(sock(vig.outputs, "Result_Color"), go.inputs[0])
    ctx.scene.compositing_node_group = ng
    ctx.scene.render.use_compositing = True
    return ng


def build(ctx):
    sc = ctx.scene
    try:
        sc.view_settings.view_transform = "AgX"
    except TypeError as ex:
        print("[atmos] AgX refused: %s" % ex)
    if hasattr(sc, "cycles"):
        sc.cycles.transparent_max_bounces = max(sc.cycles.transparent_max_bounces, TRANSPARENT_BOUNCES)
    return build_compositor(ctx)
