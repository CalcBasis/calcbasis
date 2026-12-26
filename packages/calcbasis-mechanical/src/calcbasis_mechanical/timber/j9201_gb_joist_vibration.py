"""mechanical/J-9201 — floor joist span limited by vibration (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing

CALC_ID = "mechanical/J-9201"


_BRACING = {  # Table Q.0.2
    "none": 1.0,
    "blocking": 1.10,
    "cross": 1.04,
    "strap": 1.05,
    "blocks": 1.08,
    "cross_strap": 1.08,
    "strap_blocks": 1.10,
}


def _formula(v, ctx):
    pitch, tall = v["joist_spacing"] / 1000.0, v["joist_depth"] / 1000.0
    panel, top = v["panel_thickness"] / 1000.0, v["topping_thickness"] / 1000.0
    if v["joist_bending"] is not None and v["joist_axial"] is not None:
        bend_j, axial_j = 1e6 * v["joist_bending"], 1e6 * v["joist_axial"]
    elif v["joist_width"] is not None and v["joist_modulus"] is not None:
        axial_j = v["joist_modulus"] * v["joist_width"] * v["joist_depth"]
        bend_j = axial_j * tall**2 / 12.0
    else:
        raise missing(
            CALC_ID, "give joist_width and joist_modulus, or joist_bending and joist_axial.", "The joist needs both."
        )
    axial_t = bend_t = heavy = 0.0
    if top > 0.0:
        if v["topping_modulus"] is None or v["topping_density"] is None or v["axial_across"] is None:
            raise missing(
                CALC_ID, "a topping needs topping_modulus, topping_density and axial_across.", "See Table Q.0.1-2."
            )
        axial_t = 1e9 * v["topping_modulus"] * top
        bend_t = axial_t * top**2 / 12.0
        heavy = v["topping_density"] * top
    axial_s = 1e6 * v["axial_along"]
    across = 1000.0 * v["bending_across"] + bend_t
    if top > 0.0:
        side = 1e6 * v["axial_across"]
        across += side * axial_t / (side + axial_t) * ((panel + top) / 2.0) ** 2
    grip = 1e8 if v["glued"] == "yes" and top == 0.0 else 5e6
    sheet = pitch * (axial_s + axial_t)
    arm = tall / 2.0 + (axial_s * panel / 2.0 + axial_t * (panel + top / 2.0)) / (axial_s + axial_t)
    mass = v["joist_mass"] + pitch * (v["panel_density"] * panel + heavy)

    def reach(span: float) -> tuple[float, float, float]:
        joined = sheet / (1.0 + 10.0 * sheet / (grip * (span if top > 0.0 else v["panel_gap"]) ** 2))
        stiff = bend_j + pitch * (1000.0 * v["bending_along"] + bend_t) + joined * axial_j / (joined + axial_j) * arm**2
        joist = stiff / span**3
        ratio = joist / (joist + 0.585 * span * across / pitch**3)
        factor = 0.0294 + 0.536 * ratio**0.25 + 0.516 * ratio**0.5 - 0.31 * ratio**0.75
        return stiff**0.284 / (8.22 * factor**0.14 * mass**0.15), stiff, factor

    low, high = 0.05, 100.0
    for _ in range(80):
        middle = (low + high) / 2.0
        if reach(middle)[0] > middle:
            low = middle
        else:
            high = middle
    _, stiff, factor = reach(low)
    raised = _BRACING[v["bracing"]]
    use = 0.0 if v["span"] is None else v["span"] / (raised * low)
    if use > 1.0 + 1e-9:
        ctx.warn("too_long", "The floor will feel lively: the span is above the limit for vibration.")
    return {
        "longest_span": raised * low,
        "basic_span": low,
        "utilization": use,
        "composite_stiffness": stiff / 1e6,
        "line_mass": mass,
        "side_factor": factor,
        "bracing_factor": raised,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Floor joist span limited by vibration (GB 50005)",
        version="1.0.0",
        summary="Longest span of the joists of a light timber floor that keeps footsteps from shaking it, from the stiffness and mass of joist, panel and topping.",
        keywords=(
            "vibration",
            "joist",
            "floor",
            "span",
            "footstep",
            "搁栅",
            "振动控制",
            "楼盖",
            "跨度",
            "舒适度",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "joist_spacing", "Spacing of the joists.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "joist_width",
                "Width of a solid joist.",
                unit="mm",
                symbol="b_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("joist_depth", "Depth of the joist.", unit="mm", symbol="h_j", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "joist_modulus",
                "Modulus of elasticity of a solid joist.",
                unit="MPa",
                symbol="E_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joist_mass",
                "Mass of the joist per length.",
                unit="kg/m",
                symbol="m_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joist_bending",
                "Bending stiffness of an I-joist or truss, in place of width and modulus.",
                unit="MN*m**2",
                symbol="EI_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joist_axial",
                "Axial stiffness of an I-joist or truss, for the same case.",
                unit="MN",
                symbol="EA_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "panel_thickness",
                "Thickness of the floor panel.",
                unit="mm",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "panel_density",
                "Density of the floor panel.",
                unit="kg/m**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_along",
                "Axial stiffness of the panel along the joists, from Table Q.0.1-1. Panels that lie across the joists, as usual, have the 90° value here.",
                unit="MN/m",
                symbol="E_sA_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_along",
                "Bending stiffness of the panel along the joists, in kN·m²/m, from the same column.",
                unit="kN*m**2/m",
                symbol="E_sI_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_across",
                "Axial stiffness of the panel across the joists. Needed with a topping.",
                unit="MN/m",
                symbol="E_sA_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_across",
                "Bending stiffness of the panel across the joists, in kN·m²/m, from the other column.",
                unit="kN*m**2/m",
                symbol="E_sI_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "topping_thickness",
                "Thickness of the topping.",
                unit="mm",
                symbol="h_t",
                required=False,
                default=0.0,
                default_reason="no topping",
                hard_min=0.0,
            ),
            Param(
                "topping_modulus",
                "Modulus of the topping: 22 GPa for concrete, 18 GPa for gypsum concrete.",
                unit="GPa",
                symbol="E_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "topping_density",
                "Density of the topping: 2300 kg/m³ for concrete, 1670 kg/m³ for gypsum concrete.",
                unit="kg/m**3",
                symbol="ρ_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "glued",
                "yes: the panel is nailed and glued to the joists.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="nails only",
            ),
            Param(
                "panel_gap",
                "Distance between the panel joints that cross the joists. Not needed with a topping.",
                unit="m",
                symbol="l_1",
                required=False,
                default=1.22,
                default_reason="panels of 1.22 m width",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bracing",
                "Bracing between the joists at most 2 m apart: blocking 40 x 150, cross braces 40 x 40, a strap 20 x 90, full-depth blocks, cross braces with a strap, or a strap with full-depth blocks.",
                kind="choice",
                choices=("none", "blocking", "cross", "strap", "blocks", "cross_strap", "strap_blocks"),
                required=False,
                default="none",
                default_reason="no bracing",
            ),
            Param(
                "span",
                "Span of your joists. Brings the utilization.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("longest_span", "Longest span, with the bracing.", "m", "l_v"),
            Output("basic_span", "Longest span without bracing.", "m", "l_b"),
            Output("utilization", "Your span over the longest one, 0 without it.", "1", "U"),
            Output("composite_stiffness", "Bending stiffness of joist and floor together.", "MN*m**2", "EI_e"),
            Output("line_mass", "Mass of joist and floor per length.", "kg/m", "m"),
            Output("side_factor", "Factor for the stiffness across the joists.", "1", "K_s"),
            Output("bracing_factor", "Factor for the bracing.", "1", "k_b"),
        ),
        formulas=(
            "l ≤ EI_e^0.284/(8.22·K_s^0.14·m^0.15) (N, m, kg)",
            "EI_e = EI_j + b·(E_sI_s + E_tI_t) + EA_f·h² - (EA_j + EA_f)·y²",
            "EA_f = B/(1 + 10·B/(S_n·l_1²)), B = b·(E_sA_s + E_tA_t)",
            "h = h_j/2 + (E_sA_s·h_s/2 + E_tA_t·(h_s + h_t/2))/(E_sA_s + E_tA_t)",
            "y = EA_f·h/(EA_j + EA_f)",
            "K_s = 0.0294 + 0.536·r^0.25 + 0.516·r^0.5 - 0.31·r^0.75",
            "r = K_j/(K_j + K_f), K_j = EI_e/l³",
            "K_f = 0.585·l·EI_f/b³, EI_f of panel and topping across the joists",
        ),
        assumptions=(
            "Simple spans with evenly spaced joists.",
            "The span stands on both sides of the equation, so it is found by trial.",
        ),
        limitations=(
            GB_SCOPE,
            "Tables Q.0.1-1 to Q.0.1-3 give the stiffness of panels, toppings and nailed joints. With a topping the joint counts as nailed.",
            "Strength and deflection need checks of their own.",
        ),
        sources=(gb50005("9.2.3, Q.0.1, Q.0.2", "Equations Q.0.1-1 to Q.0.1-9 and Table Q.0.2."),),
        related=(
            "mechanical/J-6104",
            "mechanical/J-9202",
            "mechanical/J-8501",
        ),
        formula=_formula,
    )
)
