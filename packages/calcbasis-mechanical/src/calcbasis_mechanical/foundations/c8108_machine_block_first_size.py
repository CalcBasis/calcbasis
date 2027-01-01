"""mechanical/C-8108 — First size of a machine foundation block (GB 50040 and IS 2974)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, is2974_1, is2974_4, not_negative, positive, zero
from ._machine import SCOPE

CALC_ID = "mechanical/C-8108"


def _formula(v, ctx):
    size = [v["frame_x"], v["frame_y"]]
    size = [s + 2.0 * v["margin"] / 1000.0 for s in size]
    bolt = v["bolt_diameter"]
    result, depth = {}, 0.0
    if bolt is not None:
        edge = max(5.0 * bolt, 150.0)
        length = (20.0 if v["bolt_type"] == "III" else 25.0) * bolt
        depth = (length + (100.0 if v["bolt_setting"] == "in_holes" else 50.0)) / 1000.0
        result = {"bolt_length": length, "bolt_edge_distance": edge}
        for i, name in enumerate(("bolt_spacing_x", "bolt_spacing_y")):
            if v[name] is not None:
                size[i] = max(size[i], v[name] + 2.0 * edge / 1000.0)
    elif v["bolt_spacing_x"] is not None or v["bolt_spacing_y"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the spacing of the bolts needs bolt_diameter.",
            hint="The distance to the edge follows from the diameter.",
        )
    needed = v["mass_ratio"] * v["machine_mass"]
    by_mass = needed / (v["concrete_density"] * size[0] * size[1])
    height = max(by_mass, depth, v["least_height"])
    if v["shaft_height"] is not None:
        width = height + v["shaft_height"]
        if width > size[1]:
            size[1] = width
            ctx.warn("wider_for_shaft", "The height of the shaft sets the width across the shaft.")
    mass = v["concrete_density"] * size[0] * size[1] * height
    return {
        "size_x": size[0],
        "size_y": size[1],
        "height": height,
        "foundation_mass": mass,
        "mass_ratio_reached": mass / v["machine_mass"],
        "height_by_mass": by_mass,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="First size of a machine foundation block (GB 50040 and IS 2974)",
        version="1.0.0",
        summary="Starting size of a block foundation from the mass and the base frame of the machine, the anchor bolts and the height of the shaft, by the rules of GB 50040-2020, 3.2, and IS 2974.",
        keywords=(
            "设备下面的混凝土基础",
            "设备基础要做多大",
            "concrete block below a machine",
            "machine foundation",
            "block foundation",
            "foundation size",
            "mass ratio",
            "anchor bolt",
            "preliminary design",
            "动力机器基础",
            "块式基础尺寸",
            "基础定尺寸",
            "质量比",
            "地脚螺栓",
            "锚固长度",
            "边缘距离",
            "经验尺寸",
            "GB 50040",
            "IS 2974",
        ),
        inputs=(
            positive("machine_mass", "Mass of the machine with its frame.", "t", "m_m"),
            positive("frame_x", "Length of the base frame, along the shaft.", "m", "a_m"),
            positive("frame_y", "Width of the base frame, across the shaft.", "m", "b_m"),
            Param(
                "margin",
                "Distance from the frame to the edge of the block.",
                unit="mm",
                symbol="c",
                default=100.0,
                default_reason="least value of GB 50040, 3.2.4",
                hard_min=100.0,
            ),
            Param(
                "mass_ratio",
                "Mass of the foundation over that of the machine.",
                unit="1",
                symbol="r_m",
                default=2.5,
                default_reason="guide value of IS 2974-4 for rotating machines",
                hard_min=1.0,
                soft_max=10.0,
                range_reason="IS 2974-1 asks for more than the mass of the machine",
            ),
            positive("bolt_diameter", "Diameter of the anchor bolts.", "mm", "d", False, metric_thread=True),
            Param(
                "bolt_type",
                "Type of anchor bolt in GB 50040. Type III needs 20 diameters, types I and II need 25.",
                kind="choice",
                choices=("I_or_II", "III"),
                default="I_or_II",
                default_reason="the longer embedment",
            ),
            Param(
                "bolt_setting",
                "Bolts cast into the block, or set in holes.",
                kind="choice",
                choices=("cast_in", "in_holes"),
                default="cast_in",
                default_reason="bolts are cast in",
            ),
            positive("bolt_spacing_x", "Distance between the outer bolts along x.", "m", "s_x", False),
            positive("bolt_spacing_y", "Distance between the outer bolts along y.", "m", "s_y", False),
            not_negative(
                "shaft_height",
                "Height of the shaft above the top of the block, for vertical machines.",
                "m",
                "h_s",
                False,
            ),
            zero(
                "least_height",
                "Least height of the block for other reasons, such as frost or pipes.",
                "m",
                "h_min",
                "no other reason",
            ),
            positive(
                "concrete_density",
                "Density of the reinforced concrete.",
                "t/m**3",
                "ρ_c",
                default=2.5,
                default_reason="usual value for reinforced concrete",
            ),
        ),
        outputs=(
            Output("size_x", "Length of the block.", "m", "a"),
            Output("size_y", "Width of the block.", "m", "b"),
            Output("height", "Height of the block.", "m", "h"),
            Output("foundation_mass", "Mass of the block.", "t", "m_f"),
            Output("mass_ratio_reached", "Mass of the block over that of the machine.", "1", "r_f"),
            Output("height_by_mass", "Height that the mass needs.", "m", "h_m"),
            Output("bolt_length", "Embedment of the bolts.", "mm", "l_a"),
            Output("bolt_edge_distance", "Least distance from the axis of a bolt to the edge.", "mm", "c_b"),
        ),
        formulas=(
            "a = max(a_m + 2·c, s_x + 2·c_b), b = max(b_m + 2·c, s_y + 2·c_b)",
            "c_b = max(5·d, 150 mm)",
            "l_a = 25·d, type III: 20·d",
            "h_m = r_m·m_m/(ρ_c·a·b)",
            "h_b = l_a + 50 mm, in_holes: l_a + 100 mm",
            "h = max(h_m, h_b, h_min)",
            "vertical machines: b ≥ h + h_s",
            "m_f = ρ_c·a·b·h, r_f = m_f/m_m",
        ),
        assumptions=(
            "The sizes are a start for the vibration calculation, not its result.",
            "The rule for vertical machines makes the block at least as wide as the shaft is high above the bottom (IS 2974-1).",
            "The hole of a bolt is taken as deep as the bolt.",
        ),
        limitations=(
            SCOPE,
            "Leave at least 50 mm for the grout below the frame, and at least 100 mm from the edge of a bolt hole to the edge of the block.",
            "Sharp sizes come out. Round them up.",
            "Check soil pressure (C-8006), eccentricity (C-8007) and vibration (C-8101, C-8103) afterwards.",
        ),
        sources=(
            gb50040("3.2.4, 3.2.5", "Distance from the frame to the edge, grout, and anchor bolts."),
            is2974_1("5.4.2", "Mass above that of the machine, and width of the block."),
            is2974_4("5.2.3", "Guide value of 2.5 for the mass ratio."),
        ),
        related=(
            "mechanical/C-8007",
            "mechanical/C-8006",
            "mechanical/C-8101",
            "mechanical/C-8405",
        ),
        formula=_formula,
    )
)
