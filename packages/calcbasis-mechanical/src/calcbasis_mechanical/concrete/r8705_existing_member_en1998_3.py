"""mechanical/R-8705 — Rotation and shear capacity of an existing member (EN 1998-3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    en1998_1,
)
from ._existing_en import (
    CONFIDENCE,
    ELEMENT,
    GAMMA_C,
    GAMMA_S,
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

CALC_ID = "mechanical/R-8705"


def _formula(v, ctx):
    wall = v["member"] != "beam_or_column"
    primary = v["element"] == "primary"
    level = CONFIDENCE[v["knowledge"]]
    fc, fy, fyw = v["concrete_strength"] / level, v["yield_strength"] / level, v["hoop_strength"] / level
    width, height, depth, span = v["width"], v["height"], v["effective_depth"], v["shear_span"] * 1000.0
    if v["compression_cover"] >= depth or depth >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: compression_cover, effective_depth and height must grow in this order.",
            hint="All three start at the compressed edge.",
        )
    if v["pressed_depth"] > height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: pressed_depth is above the height.",
            hint="It is the depth of the pressed part of the section when the bars yield.",
        )
    force = v["axial_force"] * 1000.0
    axial = force / (width * height * fc)
    if axial >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the strength of the concrete.",
            hint="Check axial_force, which is in kN.",
        )
    alpha, ratio = confinement(v, width, CALC_ID)
    pulled = v["steel_area"] / (width * depth)
    pressed = v["compression_steel"] / (width * depth)
    lapped, smooth = v["lap_length"] is not None, v["bars"] == "smooth"
    bar = v["bar_diameter"]
    total_factor = plastic_factor = 1.0
    if v["bar_process"] == "cold_worked":
        total_factor, plastic_factor = 1.0 / 1.6, 0.5
    if wall:
        total_factor, plastic_factor = total_factor * 0.58, plastic_factor * 0.6
    if smooth:
        total_factor, plastic_factor = total_factor * 0.8, plastic_factor * 0.75
    elif v["detailing"] == "old":
        total_factor, plastic_factor = total_factor / 1.2, plastic_factor / 1.2
    short = False
    if lapped:
        if smooth:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: laps of smooth bars are not covered.",
                hint="A.3.2.2 (5) of EN 1998-3 has a rule for smooth bars with hooks.",
            )
        if v["held_bars_share"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: lap_length needs held_bars_share.",
                hint="It is the share of the lapped bars that a link corner or a tie holds.",
            )
        if v["lap_length"] < 0.3 * bar * fy / math.sqrt(fc) * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the lap is too short for the bars to yield.",
                hint="Below 0.3·d_bL·f_y/√f_c use the page for the moment and rotation curve, which lowers the yield moment.",
            )
        held = (
            max(1.0 - v["hoop_spacing"] / (2.0 * v["core_width"]), 0.0)
            * max(1.0 - v["hoop_spacing"] / (2.0 * v["core_height"]), 0.0)
            * v["held_bars_share"]
            / 100.0
        )
        need = bar * fy / ((1.05 + 14.5 * held * ratio * fyw / fc) * math.sqrt(fc))
        short = v["lap_length"] < need
        plastic_factor *= min(v["lap_length"] / need, 1.0)
        pressed *= 2.0
    total, plastic = rotation_powers(
        axial,
        pressed * fy / fc,
        pulled * fy / fc,
        fc,
        span / height,
        alpha * ratio * fyw / fc,
        v["diagonal_ratio"] / 100.0,
    )
    lever = 0.8 * height if v["member"] == "rectangular_wall" else depth - v["compression_cover"]
    shift = lever if v["shear_cracks"] == "yes" else 0.0
    first = sum(yield_rotation(wall, v["yield_curvature"] / 1000.0, span, shift, height, bar, fy, fc))
    whole = total * total_factor / (1.5 if primary else 1.0)
    parts = first + plastic * plastic_factor / (1.8 if primary else 1.0)
    last = parts if short else min(whole, parts)
    demand = v["rotation_demand"]
    ductility = 5.0 if demand is None else max(demand / first - 1.0, 0.0)
    soft = min(ductility, 5.0)
    safe, steel, spare = (fc / GAMMA_C, fyw / GAMMA_S, 1.15) if primary else (fc, fyw, 1.0)
    area = width * depth
    bars = 100.0 * (v["steel_area"] + v["compression_steel"]) / area
    links = v["hoop_area"] / v["hoop_spacing"] * lever * steel
    slim = span / height
    strut = (height - v["pressed_depth"]) / (2.0 * span) * min(force, 0.55 * area * safe)
    web = 0.16 * max(0.5, bars) * (1.0 - 0.16 * min(5.0, slim)) * math.sqrt(safe) * area
    shear = (strut + (1.0 - 0.05 * soft) * (web + links)) / spare
    result = {
        "yield_rotation": first,
        "total_rotation": whole,
        "summed_rotation": parts,
        "collapse_rotation": last,
        "damage_rotation": 0.75 * last,
        "ductility_demand": soft,
    }
    crush = None
    if wall:
        crush = (
            0.85
            * (1.0 - 0.06 * soft)
            * (1.0 + 1.8 * min(0.15, force / (area * safe)))
            * (1.0 + 0.25 * max(1.75, bars))
            * (1.0 - 0.2 * min(2.0, slim))
            * math.sqrt(safe)
            * width
            * lever
            / spare
        )
    elif slim <= 2.0:
        angle = math.atan(height / (2.0 * span))
        crush = (
            4.0
            / 7.0
            * (1.0 - 0.02 * soft)
            * (1.0 + 1.35 * force / (area * safe))
            * (1.0 + 0.45 * bars)
            * math.sqrt(min(40.0, safe))
            * width
            * lever
            * math.sin(2.0 * angle)
            / spare
        )
    if crush is not None:
        result["crushing_shear"] = crush / 1000.0
        shear = min(shear, crush)
    result["shear_strength"] = shear / 1000.0
    uses = []
    if demand is not None:
        uses.append(demand / last)
    if v["shear_force"] is not None:
        uses.append(v["shear_force"] * 1000.0 / shear)
    if uses:
        result["utilization"] = 100.0 * max(uses)
    if last < first:
        ctx.warn(
            "below_yield", "The rotation near collapse is below the rotation at yield. Treat the member as brittle."
        )
    if short:
        ctx.warn("short_lap", "The laps are too short for the full rotation. The capacity is lowered.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rotation and shear capacity of an existing member (EN 1998-3)",
        version="1.0.0",
        summary="Chord rotation at yield, at significant damage and near collapse, and shear strength in an earthquake, of an existing concrete beam, column or wall, to EN 1998-3, Annex A.",
        keywords=(
            "existing building",
            "seismic assessment",
            "chord rotation",
            "cyclic shear",
            "column",
            "wall",
            "old column",
            "smooth bars",
            "lap splice",
            "EN 1998-3",
            "Eurocode 8",
            "欧标",
            "既有结构",
            "抗震鉴定",
            "弦转角",
            "变形能力",
            "受剪承载力",
        ),
        inputs=(
            Param(
                "member",
                "Kind of member. A flanged wall has a T section or thick ends.",
                kind="choice",
                choices=("beam_or_column", "rectangular_wall", "flanged_wall"),
            ),
            ELEMENT,
            KNOWLEDGE,
            MEAN_CONCRETE,
            MEAN_STEEL,
            Param("bars", "Surface of the long bars.", kind="choice", choices=("deformed", "smooth")),
            Param(
                "bar_process",
                "cold_worked: brittle cold worked steel.",
                kind="choice",
                choices=("hot_rolled", "cold_worked"),
                default="hot_rolled",
                default_reason="the usual bars",
            ),
            Param(
                "detailing", "seismic: links made for earthquakes. old: not.", kind="choice", choices=("seismic", "old")
            ),
            positive(
                "shear_span",
                "Shear span: moment over shear at the end of the member. Half the length for a column in a frame.",
                "m",
                "L_V",
            ),
            positive("width", "Width of the section, or thickness of the wall.", "mm", "b"),
            positive("height", "Height of the section, or length of the wall.", "mm", "h"),
            positive("effective_depth", "Depth of the bars in tension.", "mm", "d"),
            positive("compression_cover", "Depth of the bars in compression.", "mm", "d'"),
            positive("steel_area", "Area of the bars in tension, with those in the web.", "mm**2", "A_s"),
            positive("compression_steel", "Area of the bars in compression.", "mm**2", "A_s'"),
            Param(
                "diagonal_ratio",
                "Diagonal bars in each direction over the section.",
                unit="percent",
                symbol="ρ_d",
                default=0.0,
                default_reason="no diagonal bars",
                hard_min=0.0,
                hard_max=5.0,
            ),
            positive("bar_diameter", "Mean diameter of the long bars in tension.", "mm", "d_bL"),
            not_negative("axial_force", "Compression in the member. Give 0 for tension.", "kN", "N"),
            *HOOPS,
            positive(
                "yield_curvature",
                "Curvature of the end section when the bars yield. With laps, count the bars in compression twice.",
                "1/m",
                "φ_y",
            ),
            positive("pressed_depth", "Depth of the pressed part of the section when the bars yield.", "mm", "x"),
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
            not_negative(
                "rotation_demand",
                "Chord rotation from the earthquake. Without it the shear strength is that after large rotations.",
                "rad",
                "θ_E",
                False,
            ),
            not_negative("shear_force", "Shear from the earthquake.", "kN", "V_E", False),
        ),
        outputs=(
            Output("yield_rotation", "Chord rotation at yield, the limit for damage limitation.", "rad", "θ_y"),
            Output("total_rotation", "Rotation near collapse by the rule for the whole rotation.", "rad", "θ_1"),
            Output("summed_rotation", "Rotation near collapse as yield part plus plastic part.", "rad", "θ_2"),
            Output("collapse_rotation", "Limit for the near collapse state.", "rad", "θ_u"),
            Output("damage_rotation", "Limit for the significant damage state.", "rad", "θ_SD"),
            Output(
                "ductility_demand",
                "Plastic part of the ductility that lowers the shear strength, at most 5.",
                "1",
                "μ_pl",
            ),
            Output("crushing_shear", "Shear that crushes the web, for walls and short columns.", "kN", "V_max"),
            Output("shear_strength", "Shear strength in the earthquake.", "kN", "V_R"),
            Output("utilization", "The worse of rotation and shear.", "percent", "η"),
        ),
        formulas=(
            "f_c = f_cm/CF, f_y = f_ym/CF, f_yw = f_ywm/CF; ν = N/(b·h·f_c), ω = A_s·f_y/(b·d·f_c), ω' = A_s'·f_y/(b·d·f_c)",
            "α = [1 − s_h/(2·b_0)]·[1 − s_h/(2·h_0)]·[1 − Σb_i²/(6·h_0·b_0)], ρ_sx = A_sx/(b·s_h)",
            "θ_1 = (k_1/γ_1)·0.016·0.3^ν·[max(0.01, ω')/max(0.01, ω)·f_c]^0.225·min(9, L_V/h)^0.35·25^(α·ρ_sx·f_yw/f_c)·1.25^(100·ρ_d), γ_1 = 1.5 or 1.0",
            "θ_2 = θ_y + (k_2/γ_2)·0.0145·0.25^ν·[max(0.01, ω')/max(0.01, ω)]^0.3·f_c^0.2·min(9, L_V/h)^0.35·25^(α·ρ_sx·f_yw/f_c)·1.275^(100·ρ_d), γ_2 = 1.8 or 1.0",
            "k_1, k_2 = product of: wall 0.58, 0.6; cold worked 1/1.6, 1/2; old links 1/1.2, 1/1.2; smooth bars 0.8, 0.75; lap 1, min(1, l_o/l_ou)",
            "l_ou = d_bL·f_y/[(1.05 + 14.5·α_l·ρ_sx·f_yw/f_c)·√f_c], α_l = [1 − s_h/(2·b_0)]·[1 − s_h/(2·h_0)]·n_r",
            "θ_y = φ_y·(L_V + a_V·z)/3 + 0.0014·(1 + 1.5·h/L_V) + φ_y·d_bL·f_y/(8·√f_c); walls: 0.0013 as second part",
            "θ_u = min(θ_1, θ_2), θ_SD = 0.75·θ_u",
            "V_R = (1/γ_el)·{(h − x)/(2·L_V)·min(N, 0.55·A_c·f_c) + (1 − 0.05·μ_pl)·[0.16·max(0.5, 100·ρ_tot)·(1 − 0.16·min(5, L_V/h))·√f_c·A_c + (A_sx/s_h)·z·f_yw]}",
            "walls: V_max = (0.85/γ_el)·(1 − 0.06·μ_pl)·[1 + 1.8·min(0.15, N/(A_c·f_c))]·[1 + 0.25·max(1.75, 100·ρ_tot)]·[1 − 0.2·min(2, L_V/h)]·√f_c·b·z",
            "L_V/h ≤ 2: V_max = (4/7)/γ_el·(1 − 0.02·μ_pl)·[1 + 1.35·N/(A_c·f_c)]·(1 + 0.45·100·ρ_tot)·√min(40, f_c)·b·z·sin(2·δ), tan δ = h/(2·L_V)",
            "μ_pl = min(5, θ_E/θ_y − 1), A_c = b·d, γ_el = 1.15 (primary) or 1.0; primary: f_c/1.5 and f_yw/1.15 for the shear",
        ),
        assumptions=(
            "z is 0.8·h for a rectangular wall, and d − d' for the others.",
            "The ratios of the bars use b·d.",
            "With short laps only the rule with the plastic part holds, so the page then uses θ_2.",
        ),
        limitations=(
            SCOPE_EXISTING,
            "Also work out the shear strength of the member to EN 1992-1-1, and take the smaller one, A.3.3.1 (4).",
            "The short column rule is for columns. The page uses it for short beams too, which is on the safe side.",
            "For rectangular webs. Round columns have their own rule for the links.",
            "Smooth bars with laps, and laps so short that the bars do not yield, are not covered.",
        ),
        sources=(
            en1998_3(
                "A.3.2 and A.3.3, Expressions (A.1) to (A.3), (A.10b), (A.11b), (A.12), (A.13), (A.15) and (A.16), Table 3.1",
                "Rotations and shear strength.",
            ),
            en1998_1("5.2.4 (3)", "Partial factors of the materials."),
        ),
        related=(
            "mechanical/R-9603",
            "mechanical/R-9605",
            "mechanical/R-8706",
        ),
        formula=_formula,
    )
)
