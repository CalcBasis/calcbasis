"""mechanical/G-7696 — trial design of a single-storey rigid frame under blast, after UFC 3-340-02, Sections 5-41 and 5-42."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import blast_manual

CALC_ID = "mechanical/G-7696"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

NAMES = ("1", "2", "3", "4", "5", "6")


def _formula(v, ctx):
    n, span, height = v["bays"], v["bay_width"], v["height"]
    braced = v["braced_bays"]
    if braced > v["bays"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there are more braced bays than bays. No result is returned.",
            hint="Count one tension brace per braced bay.",
        )
    if braced > 0 and (v["brace_area"] is None or v["brace_strength"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: braces need their area and their dynamic design stress. No result is returned.",
            hint="Enter the area of the brace in tension only, not of the pair.",
        )
    outer, inner = v["outer_column_ratio"], v["inner_column_ratio"]
    fixed = v["bases"] == "fixed"
    if fixed and braced > 0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the manual gives braced frames with pinned bases only. No result is returned.",
            hint="Choose pinned bases, or leave out the braces, on the safe side.",
        )
    local = v["local_factor"] * v["roof_load"]
    sway = v["sway_factor"] * v["roof_load"]
    ratio = v["wall_load"] / v["roof_load"]
    push = ratio * sway * height  # kN
    force = lift = 0.0
    if braced > 0:
        diagonal = sqrt(span**2 + height**2)
        force = v["brace_area"] * v["brace_strength"] / 1000.0
        force, lift = force * span / diagonal, force * height / diagonal
    hold = braced * force * height
    joint = (n - 1.0) * min(inner, 2.0)  # inner joints: the column or the two girder ends yield
    base = (2.0 * outer + (n - 1.0) * inner) if fixed else 0.0
    base_bent = (3.0 * outer + (n - 1.0) * inner) if fixed else 0.0
    side = push * height
    # Work of the loads over the sum of the turning hinges, both per unit rotation
    moments = (
        local * span**2 / 16.0,
        ratio * local * height**2 / 4.0 / ((3.0 if fixed else 2.0) * outer + 1.0),
        (side / 2.0 - hold) / (2.0 + joint + base),
        (side / 2.0 - hold + n * sway * span**2 / 4.0) / (4.0 * n + base),
        (0.75 * side - hold) / (2.0 * outer + 1.0 + joint + base_bent),
        (0.75 * side - hold + (n - 1.0) * sway * span**2 / 4.0) / (2.0 * outer + 4.0 * n - 3.0 + base_bent),
    )
    moment = max(moments)
    governing = moments.index(moment) + 1
    out = {"girder_moment": moment, "governing_mechanism": float(governing)}
    out |= {f"moment_{k}": max(0.0, m) for k, m in zip(NAMES, moments, strict=True)}
    out |= {"outer_column_moment": outer * moment, "sway_resistance": push}
    if n > 1:
        out["inner_column_moment"] = inner * moment
    if braced > 0:
        tie = moment / height
        out["blast_column_shear"] = push / 2.0 + tie
        out["girder_axial"] = max(0.0, push / 2.0 - tie)
        out["other_column_shear"] = max(0.0, push / 2.0 - tie) / n
        out["brace_uplift"] = lift
    elif n == 1:
        out["blast_column_shear"] = (0.8 if fixed else 0.75) * push
        out["other_column_shear"] = out["girder_axial"] = (0.2 if fixed else 0.25) * push
    elif n == 2:
        out["blast_column_shear"] = (0.7 if fixed else 0.625) * push
        out["girder_axial"] = (0.3 if fixed else 0.375) * push
        out["other_column_shear"] = (0.15 if fixed else 0.25) * push
    else:
        out["blast_column_shear"] = (2.0 / 3.0 if fixed else 0.5) * push
        out["girder_axial"] = (1.0 / 3.0 if fixed else 0.5) * push
        out["other_column_shear"] = push / ((3.0 if fixed else 2.0) * n)
    out["girder_shear"] = local * span / 2.0
    out["outer_column_axial"] = local * span / 2.0 + lift
    if n > 1:
        out["inner_column_axial"] = local * span + lift
    if governing <= 2:
        ctx.warn(
            "local_mechanism",
            "One girder or the front column alone governs. A frame mechanism that governs is usually cheaper, so try other moment ratios.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single-storey steel frame under blast: plastic moments for a first design",
        version="1.0.0",
        summary="Plastic moment that the girders and columns of a single-storey rigid frame need under blast on the roof and the front wall, from six collapse mechanisms, with first values of the member forces.",
        keywords=(
            "blast resistant steel frame trial design",
            "collapse mechanism single-storey frame blast",
            "rigid frame plastic moment horizontal and vertical blast load",
            "UFC 3-340-02 frame design",
            "抗爆 门式刚架 塑性弯矩",
            "单层钢框架 爆炸荷载 破坏机构",
            "抗爆 钢框架 初步设计",
        ),
        inputs=(
            Param("bases", "Column bases.", kind="choice", choices=("pinned", "fixed")),
            Param("bays", "Number of bays.", unit="1", symbol="n", whole=True, hard_max=20.0, **_POS),
            Param("bay_width", "Width of one bay.", unit="m", symbol="L", **_POS),
            Param("height", "Height of the columns.", unit="m", symbol="H", **_POS),
            Param(
                "roof_load",
                "Peak blast load on the roof girder: roof pressure times the width that loads it.",
                unit="kN/m",
                symbol="q_v",
                **_POS,
            ),
            Param(
                "wall_load",
                "Peak blast load on the front column: reflected pressure times the width that loads it.",
                unit="kN/m",
                symbol="q_h",
                **_POS,
            ),
            Param(
                "outer_column_ratio",
                "Plastic moment of an outer column over that of the girder. The manual advises more than 1, and to start above 2.",
                unit="1",
                symbol="C",
                hard_min=1.0,
            ),
            Param(
                "inner_column_ratio",
                "Plastic moment of an inner column over that of the girder. The manual starts with 2.",
                unit="1",
                symbol="C_1",
                default=2.0,
                default_reason="Start value of the manual.",
                **_POS,
            ),
            Param(
                "braced_bays",
                "Number of bays with tension braces.",
                unit="1",
                symbol="m",
                default=0,
                default_reason="No braces.",
                hard_min=0.0,
                whole=True,
            ),
            Param("brace_area", "Area of one tension brace.", unit="mm^2", symbol="A_b", required=False, **_POS),
            Param(
                "brace_strength",
                "Dynamic design stress of the braces.",
                unit="MPa",
                symbol="f_db",
                required=False,
                **_POS,
            ),
            Param(
                "local_factor",
                "Dynamic load factor for a mechanism of one girder or column.",
                unit="1",
                symbol="D_1",
                default=1.25,
                default_reason="Start value of the manual.",
                **_POS,
            ),
            Param(
                "sway_factor",
                "Dynamic load factor for a mechanism with sidesway.",
                unit="1",
                symbol="D_2",
                default=0.625,
                default_reason="Start value of the manual.",
                **_POS,
            ),
        ),
        outputs=(
            Output("girder_moment", "Plastic moment that the girder needs.", "kN*m", "M_p"),
            Output("outer_column_moment", "Plastic moment that an outer column needs.", "kN*m", "M_o"),
            Output("inner_column_moment", "Plastic moment that an inner column needs.", "kN*m", "M_i"),
            Output("governing_mechanism", "Mechanism that governs, 1 to 6.", "1", "k"),
            Output("moment_1", "Mechanism 1, girder alone.", "kN*m", "M_1"),
            Output("moment_2", "Mechanism 2, front column alone.", "kN*m", "M_2"),
            Output("moment_3", "Mechanism 3, sidesway.", "kN*m", "M_3"),
            Output("moment_4", "Mechanism 4, sidesway with bent girders.", "kN*m", "M_4"),
            Output("moment_5", "Mechanism 5, sidesway with a bent front column.", "kN*m", "M_5"),
            Output("moment_6", "Mechanism 6, sidesway with bent girders and front column.", "kN*m", "M_6"),
            Output(
                "sway_resistance",
                "Horizontal load of the sidesway mechanisms. It is the resistance for the sidesway check.",
                "kN",
                "R_u",
            ),
            Output("girder_axial", "Axial force in the first girder.", "kN", "P_g"),
            Output("girder_shear", "Shear in a girder.", "kN", "V_g"),
            Output("blast_column_shear", "Shear in the front column.", "kN", "V_1"),
            Output("other_column_shear", "Shear in each other column.", "kN", "V_2"),
            Output("outer_column_axial", "Axial force in an outer column.", "kN", "P_o"),
            Output("inner_column_axial", "Axial force in an inner column.", "kN", "P_i"),
            Output("brace_uplift", "Vertical part of the force in a brace.", "kN", "F_v"),
        ),
        formulas=(
            "w_1 = D_1·q_v; w_2 = D_2·q_v; α = q_h/q_v; R_u = α·w_2·H",
            "F = m·A_b·f_db·cos γ·H; j = (n − 1)·min(C_1; 2)",
            "Pinned: b = b_2 = 0; fixed: b = 2·C + (n − 1)·C_1; b_2 = b + C",
            "M_1 = w_1·L²/16; M_2 = α·w_1·H²/(4·(2·C + 1)); fixed base: 3·C + 1",
            "M_3 = (R_u·H/2 − F)/(2 + j + b)",
            "M_4 = (R_u·H/2 − F + n·w_2·L²/4)/(4·n + b)",
            "M_5 = (3·R_u·H/4 − F)/(2·C + 1 + j + b_2)",
            "M_6 = (3·R_u·H/4 − F + (n − 1)·w_2·L²/4)/(2·C + 4·n − 3 + b_2)",
            "M_p = max(M_1…M_6); M_o = C·M_p; M_i = C_1·M_p",
            "V_g = w_1·L/2; P_o = w_1·L/2 + F_v; P_i = w_1·L + F_v; F_v = A_b·f_db·sin γ",
        ),
        assumptions=(
            "All bays are equal, all girders have the same plastic moment, and girders and columns are joined rigidly.",
            "The front wall loads the front column directly. The peaks of roof and wall load act together.",
        ),
        limitations=(
            "This gives a first choice of sections. Then check the members, the sidesway with G-7697, and the frame with a dynamic analysis.",
            "The table for braced frames in the manual prints mechanism 6 without the squares on H and L. The squares follow from the work of the loads.",
            "The forces of girders and columns from the horizontal load are the estimates of Figures 5-24 and 5-25.",
            "Permanent loads are left out, as in the example.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Sections 5-41 and 5-42, Tables 5-13 and 5-15 and Figures 5-24 and 5-25, pages 1512 to 1524; example 5A-6, pages 1587 to 1595"
            ),
        ),
        related=(
            "mechanical/G-7697",
            "mechanical/G-7692",
        ),
        formula=_formula,
    )
)
