"""mechanical/R-9605 — Moment and rotation curve of a member in an earthquake (EN 1998-3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    ES,
    en1992,
)
from ._beam import (
    statics,
)
from ._existing_en import (
    CONFIDENCE,
    ELEMENT,
    HOOPS,
    KNOWLEDGE,
    MEAN_CONCRETE,
    MEAN_STEEL,
    SCOPE_EXISTING,
    confinement,
    en1998_3,
    rotation_powers,
    yield_rotation,
)

CALC_ID = "mechanical/R-9605"


def _yield(v, fy, fc, pressed_steel):
    """Pressed depth, curvature, moment about mid depth and strain at the edge when the bars in tension reach fy."""
    width, depth, top = v["width"], v["effective_depth"], v["compression_cover"]
    force = v["axial_force"] * 1000.0

    def state(x):
        bend = fy / ES / (depth - x)
        upper = min(max(ES * bend * (x - top), -fy), fy) * pressed_steel
        u = bend * x / 0.002
        if u <= 1.0:
            squeeze, turn = u - u**2 / 3.0, 2.0 * u / 3.0 - u**2 / 4.0
        else:
            squeeze, turn = 1.0 - 1.0 / (3.0 * u), 0.5 - 1.0 / (12.0 * u**2)
        return bend, upper, width * x * fc * squeeze, width * x**2 * fc * turn

    low, high = 0.0, depth * (1.0 - 1e-9)
    for _ in range(200):
        x = (low + high) / 2.0
        _, upper, squeeze, _ = state(x)
        if squeeze + upper - v["steel_area"] * fy < force:
            low = x
        else:
            high = x
    bend, upper, squeeze, turn = state(x)
    middle = v["height"] / 2.0
    moment = turn + squeeze * (middle - x) + upper * (middle - top) + v["steel_area"] * fy * (depth - middle)
    return x, bend, moment, bend * x


def _formula(v, ctx):
    level = CONFIDENCE[v["knowledge"]]
    fc, fy, fyw = v["concrete_strength"] / level, v["yield_strength"] / level, v["hoop_strength"] / level
    width, height, depth, top, span = (
        v["width"],
        v["height"],
        v["effective_depth"],
        v["compression_cover"],
        v["shear_span"] * 1000.0,
    )
    if top >= depth or depth >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: compression_cover, effective_depth and height must grow in this order.",
            hint="All three start at the compressed edge.",
        )
    modulus = 22000.0 * (fc / 10.0) ** 0.3
    bar, lap = v["bar_diameter"], v["lap_length"]
    x, bend, plain, strain = _yield(v, fy, fc, v["compression_steel"])
    used, moment, doubled = 1.0, plain, 1.0
    if lap is not None:
        if v["held_bars_share"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: lap_length needs held_bars_share.",
                hint="It is the share of the lapped bars that a link corner or a tie holds.",
            )
        doubled = 2.0
        used = min(lap * math.sqrt(fc) / (0.3 * bar * fy), 1.0)
        x, bend, moment, strain = _yield(v, used * fy, fc, 2.0 * v["compression_steel"])
    if strain > 0.0035:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete crushes before the bars yield.",
            hint="The axial force or the steel is too high for a member that yields. This page does not fit it.",
        )
    lever = depth - top
    turn, slide, slip = yield_rotation(
        False, bend, span, lever if v["shear_cracks"] == "yes" else 0.0, height, bar, fy, fc
    )
    first = turn + slide * moment / plain + slip
    alpha, ratio = confinement(v, width, CALC_ID)
    axial = v["axial_force"] * 1000.0 / (width * height * fc)
    hoops = ratio * fyw / fc
    _, plastic = rotation_powers(
        axial,
        doubled * v["compression_steel"] / (width * depth) * fy / fc,
        v["steel_area"] / (width * depth) * fy / fc,
        fc,
        span / height,
        alpha * hoops,
        0.0,
    )
    if v["detailing"] == "old":
        plastic /= 1.2
    if lap is not None:
        held = (
            max(1.0 - v["hoop_spacing"] / (2.0 * v["core_width"]), 0.0)
            * max(1.0 - v["hoop_spacing"] / (2.0 * v["core_height"]), 0.0)
            * v["held_bars_share"]
            / 100.0
        )
        need = bar * fy / ((1.05 + 14.5 * held * hoops) * math.sqrt(fc))
        plastic *= min(lap / need, 1.0)
        if used < 1.0:
            ctx.warn("short_lap", "The laps slip before the bars yield. The yield moment is lowered.")
    last = first + plastic / (1.8 if v["element"] == "primary" else 1.0)
    stiffness = moment * span / (3.0 * first)
    whole = modulus * width * height**3 / 12.0
    return {
        "pressed_depth": x,
        "yield_curvature": 1000.0 * bend,
        "concrete_strain": 1000.0 * strain,
        "yield_moment": moment / 1e6,
        "yield_shear": moment / span / 1000.0,
        "yield_rotation": first,
        "damage_rotation": 0.75 * last,
        "collapse_rotation": last,
        "mean_rotation": first + plastic,
        "ductility": last / first,
        "effective_stiffness": stiffness / 1e9,
        "stiffness_share": 100.0 * stiffness / whole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moment and rotation curve of a member in an earthquake (EN 1998-3)",
        version="1.0.0",
        summary="Yield moment, stiffness and the points of the moment and rotation curve of a rectangular concrete beam or column under loads that swing back and forth, also with short laps, to EN 1998-3, Annex A.",
        keywords=(
            "backbone curve",
            "skeleton curve",
            "moment rotation",
            "effective stiffness",
            "yield moment",
            "lap splice",
            "pushover",
            "hinge properties",
            "precast",
            "EN 1998-3",
            "Eurocode 8",
            "欧标",
            "骨架线",
            "弯矩转角曲线",
            "有效刚度",
            "屈服弯矩",
            "塑性铰参数",
        ),
        inputs=(
            ELEMENT,
            KNOWLEDGE,
            MEAN_CONCRETE,
            MEAN_STEEL,
            Param(
                "detailing", "seismic: links made for earthquakes. old: not.", kind="choice", choices=("seismic", "old")
            ),
            positive(
                "shear_span",
                "Shear span: moment over shear at the end of the member. Half the length for a column in a frame.",
                "m",
                "L_V",
            ),
            positive("width", "Width of the section.", "mm", "b"),
            positive("height", "Height of the section in the plane of bending.", "mm", "h"),
            positive("effective_depth", "Depth of the bars in tension.", "mm", "d"),
            positive("compression_cover", "Depth of the bars in compression.", "mm", "d'"),
            positive("steel_area", "Area of the bars in tension.", "mm**2", "A_s"),
            positive("compression_steel", "Area of the bars in compression.", "mm**2", "A_s'"),
            positive("bar_diameter", "Mean diameter of the long bars in tension.", "mm", "d_bL"),
            not_negative("axial_force", "Compression in the member.", "kN", "N"),
            *HOOPS,
            Param(
                "shear_cracks",
                "yes: shear cracks form before the long bars yield, that is M_y is above L_V times the shear strength without links.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="common in old members; it gives a larger rotation at yield",
            ),
            positive(
                "lap_length",
                "Length of straight laps that start at the end section. Leave out without laps.",
                "mm",
                "l_o",
                False,
            ),
            Param(
                "held_bars_share",
                "Share of the lapped bars that a link corner or a tie holds.",
                unit="percent",
                symbol="n_r",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("pressed_depth", "Depth of the pressed part of the section at yield.", "mm", "x"),
            Output("yield_curvature", "Curvature at yield.", "1/m", "φ_y"),
            Output("concrete_strain", "Strain at the pressed edge at yield.", "mm/m", "ε_c"),
            Output("yield_moment", "Yield moment, the flat top of the curve.", "kN*m", "M_y"),
            Output("yield_shear", "Shear in the member at the yield moment.", "kN", "V_y"),
            Output("yield_rotation", "Chord rotation at yield, the first corner of the curve.", "rad", "θ_y"),
            Output("damage_rotation", "Limit for the significant damage state.", "rad", "θ_SD"),
            Output("collapse_rotation", "Limit for the near collapse state, the end of the curve.", "rad", "θ_u"),
            Output("mean_rotation", "Mean value of the ultimate rotation.", "rad", "θ_m"),
            Output("ductility", "Ultimate rotation over the rotation at yield.", "1", "μ_θ"),
            Output("effective_stiffness", "Stiffness of the cracked member for the analysis.", "kN*m**2", "K_e"),
            Output("stiffness_share", "This stiffness over that of the whole concrete section.", "percent", "k_e"),
        ),
        formulas=(
            "f_c = f_cm/CF, f_y = f_ym/CF, f_yw = f_ywm/CF, E_c = 22000·(f_c/10)^0.3 MPa",
            "N = ∫σ_c·b·dy + A_s'·σ_s' − A_s·f_y, φ_y = f_y/[E_s·(d − x)], σ_s' = E_s·φ_y·(x − d') ≤ f_y",
            "σ_c = f_c·[2·ε/0.002 − (ε/0.002)²], σ_c = f_c above 0.002; ε = φ_y·y, y from the neutral axis; ε_c = φ_y·x ≤ 0.0035",
            "M_y = ∫σ_c·b·(h/2 − x + y)·dy + A_s'·σ_s'·(h/2 − d') + A_s·f_y·(d − h/2)",
            "θ_y = φ_y·(L_V + a_V·z)/3 + 0.0014·(1 + 1.5·h/L_V)·M_y/M_y0 + φ_y·d_bL·f_y/(8·√f_c), z = d − d'",
            "θ_m = θ_y + k·0.0145·0.25^ν·[max(0.01, ω')/max(0.01, ω)]^0.3·f_c^0.2·min(9, L_V/h)^0.35·25^(α·ρ_sx·f_yw/f_c)",
            "θ_u = θ_y + (θ_m − θ_y)/γ_el, γ_el = 1.8 (primary) or 1.0; θ_SD = 0.75·θ_u",
            "laps: A_s' and ω' count twice; f_y·min[1, l_o/(0.3·d_bL·f_y/√f_c)] in φ_y and M_y; k = min(1, l_o/l_ou)",
            "l_ou = d_bL·f_y/[(1.05 + 14.5·α_l·ρ_sx·f_yw/f_c)·√f_c], α_l = [1 − s_h/(2·b_0)]·[1 − s_h/(2·h_0)]·n_r",
            "K_e = M_y·L_V/(3·θ_y)",
        ),
        assumptions=(
            "At yield the section stays plane. The concrete follows the curve of a parabola and a flat top, with its mean strength, and takes no tension.",
            "The moment stays at the yield moment up to the ultimate rotation. The same curve holds for both directions when the bars are the same on both sides.",
            "E_s = 200 GPa.",
        ),
        limitations=(
            SCOPE_EXISTING,
            "For deformed bars that are not brittle. Old links lower the plastic part by 1.2.",
            "The curve is the outer line of the swings. It does not give the shape of the loops, their pinching or the drop after the ultimate rotation.",
            "A precast member may use it only when its joint is as strong and as stiff as a member cast in one piece. A dry or bolted joint has its own curve from tests.",
            "Bars in the middle of the depth are left out.",
        ),
        sources=(
            en1998_3("A.3.2.2 (2) to (4), A.3.2.3, A.3.2.4, Table 3.1", "Rotations, laps and stiffness."),
            en1992("3.1.7 and Table 3.1", "Stress curve and modulus of the concrete."),
            statics,
        ),
        related=(
            "mechanical/R-8705",
            "mechanical/R-9603",
            "mechanical/R-9601",
        ),
        formula=_formula,
    )
)
