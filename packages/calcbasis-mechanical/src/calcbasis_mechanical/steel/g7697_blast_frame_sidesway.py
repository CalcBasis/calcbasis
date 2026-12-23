"""mechanical/G-7697 — sidesway of a single-storey steel frame under blast, after UFC 3-340-02, Sections 5-41.6 and 5-42."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import blast_manual, respond

CALC_ID = "mechanical/G-7697"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Table 5-14: girder over column stiffness, factor for fixed and for pinned bases
_FACTORS = ((0.25, 26.7, 3.06), (0.50, 32.0, 4.65), (1.00, 37.3, 6.04))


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
    modulus, out = v["elastic_modulus"], {}
    slope = span / sqrt(span**2 + height**2)  # cosine of the brace angle
    brace = braced * v["brace_area"] * modulus * slope**3 / (span * 1000.0) / 1000.0 if braced > 0 else 0.0  # kN/mm
    if v["frame"] == "pinned_girders":
        if braced == 0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a frame with hinged girders and without braces falls over. No result is returned.",
                hint="Enter the braces, or choose rigid joints.",
            )
        stiffness = frame = 0.0
    else:
        if v["girder_inertia"] is None or v["column_inertia"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rigid frame needs the moments of inertia of girder and columns. No result is returned.",
                hint="For the columns, enter the average of all of them.",
            )
        fixed = v["frame"] == "fixed_bases"
        relative = v["girder_inertia"] / span / (v["column_inertia"] * (1.0 if fixed else 0.75) / height)
        if not 0.25 <= relative <= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stiffness ratio of girder and column is {relative:.2f}, outside 0.25 to 1.0. No result is returned.",
                hint="Use a frame analysis for the sidesway stiffness.",
            )
        column = 1 if fixed else 2
        low, high = _FACTORS[:2] if relative <= 0.5 else _FACTORS[1:]
        factor = low[column] + (high[column] - low[column]) * (relative - low[0]) / (high[0] - low[0])
        frame = modulus * v["column_inertia"] / (height * 1000.0) ** 3 * factor
        frame *= (1.0 + (0.6 if fixed else 0.7) * (n - 1.0)) / 1000.0  # kN/mm
        stiffness = 0.55 * (0.75 if fixed else 1.0) * frame
        out |= {"stiffness_ratio": relative, "stiffness_factor": factor, "frame_stiffness": frame}
    mass = v["roof_mass"] + v["wall_mass"] / 3.0
    period = 2.0 * pi * sqrt(mass / ((stiffness + brace) * 1.0e6)) * 1000.0  # ms
    resistance = v["sway_resistance"]
    limit = resistance / (frame if braced == 0 else stiffness + brace)
    peak = respond(CALC_ID, v["peak_push"] / resistance, v["duration"] / period)
    move = peak["ductility"] * limit
    allowed = height * 1000.0 / v["height_over_sway"]
    out |= {
        "sidesway": move,
        "use": move / allowed,
        "ductility": peak["ductility"],
        "period": period,
        "elastic_limit": limit,
        "peak_time": peak["peak_time"] * period,
    }
    if braced > 0:
        out["brace_stiffness"] = brace
        out["brace_ductility"] = move * slope**2 * modulus / (span * 1000.0 * v["brace_strength"])
        out["least_brace_radius"] = sqrt(span**2 + height**2) * 1000.0 / 2.0 / 300.0
    if move > allowed:
        ctx.warn("too_much_sway", "The sidesway is above the limit. Use stronger members or braces.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sidesway of a single-storey steel frame under blast",
        version="1.0.0",
        summary="Sidesway stiffness, natural period, peak sidesway and ductility of a single-storey rigid or braced steel frame under a triangular horizontal blast pulse, with the limit of 1/25 of the height.",
        keywords=(
            "sidesway steel frame blast load",
            "single-storey frame lateral stiffness natural period",
            "blast frame drift limit H/25",
            "braced frame blast ductility of tension brace",
            "抗爆 钢框架 侧移",
            "单层框架 抗侧刚度 自振周期 爆炸",
            "爆炸荷载 柱间支撑 延性比",
        ),
        inputs=(
            Param(
                "frame",
                "Rigid joints with pinned or fixed column bases, or girders with hinged ends.",
                kind="choice",
                choices=("pinned_bases", "fixed_bases", "pinned_girders"),
            ),
            Param("bays", "Number of bays.", unit="1", symbol="n", whole=True, hard_max=20.0, **_POS),
            Param("bay_width", "Width of one bay.", unit="m", symbol="L", **_POS),
            Param("height", "Height of the columns.", unit="m", symbol="H", **_POS),
            Param(
                "peak_push",
                "Peak horizontal load: reflected pressure times the width times the height.",
                unit="kN",
                symbol="P",
                **_POS,
            ),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param(
                "sway_resistance",
                "Horizontal resistance of the frame, from its sidesway mechanisms, for example G-7696.",
                unit="kN",
                symbol="R_u",
                **_POS,
            ),
            Param(
                "girder_inertia", "Moment of inertia of the girder.", unit="mm^4", symbol="I_g", required=False, **_POS
            ),
            Param(
                "column_inertia",
                "Average moment of inertia of all columns.",
                unit="mm^4",
                symbol="I_c",
                required=False,
                **_POS,
            ),
            Param("roof_mass", "Mass of the roof with its girders on this frame.", unit="kg", symbol="m_r", **_POS),
            Param(
                "wall_mass",
                "Mass of the columns and of the walls that hang on them.",
                unit="kg",
                symbol="m_w",
                default=0.0,
                default_reason="Roof alone.",
                hard_min=0.0,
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
                "height_over_sway",
                "Height over the allowed sidesway.",
                unit="1",
                symbol="k_δ",
                default=25.0,
                default_reason="Limit of the manual to protect people. Its example takes 50 for a frame that is used again.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("sidesway", "Peak sidesway of the roof.", "mm", "δ"),
            Output("use", "Sidesway over its limit. At most 1.", "1", "η"),
            Output("ductility", "Peak sidesway over the elastic limit.", "1", "μ"),
            Output("period", "Natural period of the sidesway.", "ms", "T_N"),
            Output("peak_time", "Time of the peak sidesway.", "ms", "t_m"),
            Output("frame_stiffness", "Sidesway stiffness of the rigid frame under uniform load.", "kN/mm", "K"),
            Output("brace_stiffness", "Horizontal stiffness of the braces.", "kN/mm", "K_b"),
            Output("brace_ductility", "Greatest strain in a brace over its yield strain.", "1", "μ_b"),
            Output(
                "least_brace_radius",
                "Least radius of gyration of crossed braces that are joined where they meet.",
                "mm",
                "r_b",
            ),
            Output("stiffness_ratio", "Girder over column stiffness.", "1", "D", intermediate=True),
            Output("stiffness_factor", "Factor of Table 5-14.", "1", "C_2", intermediate=True),
            Output("elastic_limit", "Sidesway at the elastic limit.", "mm", "X_E", intermediate=True),
        ),
        formulas=(
            "D = (I_g/L)/(I_c·(0.75 + 0.25·β)/H); β = 0 pinned, 1 fixed bases",
            "K = E·I_c·C_2·(1 + (0.7 − 0.1·β)·(n − 1))/H³",
            "C_2 = 3.06, 4.65, 6.04 pinned; 26.7, 32.0, 37.3 fixed, for D = 0.25, 0.5, 1",
            "K_L = 0.55·(1 − 0.25·β); K_b = m·A_b·E·cos³γ/L",
            "T_N = 2·π·√((m_r + m_w/3)/(K·K_L + K_b))",
            "P/R_u and T/T_N give μ and t_m: exact response of an elastic-plastic system",
            "X_E = R_u/K; with braces: X_E = R_u/(K·K_L + K_b); δ = μ·X_E",
            "μ_b = δ·cos²γ·E/(L·f_db); r_b = √(L² + H²)/600",
        ),
        assumptions=(
            "The frame acts as an elastic-plastic system of one degree of freedom without damping. Braces work in tension only.",
            "All bays are equal. The mass of the roof and a third of the walls and columns sits at the roof.",
        ),
        limitations=(
            "C_2 is interpolated between the three lines of the table.",
            "The manual counts the braces with the number of bays. Here the number of braced bays is used.",
            "The second-order effect of the vertical loads and the pressure on the back wall are left out.",
            "This is a check for a first design. Make a dynamic frame analysis for the final one.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Sections 5-41.6 and 5-42 and Table 5-14, pages 1514 to 1523; example 5A-6, pages 1592 and 1593"
            ),
        ),
        related=(
            "mechanical/G-7696",
            "mechanical/G-7690",
        ),
        formula=_formula,
    )
)
