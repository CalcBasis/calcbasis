"""mechanical/G-7694 — cold-formed steel panel under a blast pulse, after UFC 3-340-02, Section 5-34."""

from __future__ import annotations

from math import atan, degrees, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import blast_manual, respond

CALC_ID = "mechanical/G-7694"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

KSI = 6.894757293168361  # MPa


def _formula(v, ctx):
    single = v["spans"] == "single"
    if not single and v["hogging_modulus"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a continuous panel also needs its section modulus over the support. No result is returned.",
            hint="Take the value for negative bending from the table of the panel maker.",
        )
    strength = v["average_strength_factor"] * v["dynamic_factor"] * v["yield_strength"]
    span = v["span"]  # m
    sagging = strength * v["sagging_modulus"] / 1.0e6  # kN m per metre width
    if single:
        resistance, shape = 7.2 * sagging / span**2, 0.0130
    else:
        hogging = strength * v["hogging_modulus"] / 1.0e6
        resistance, shape = 3.6 * (hogging + 2.0 * sagging) / span**2, 0.0062
    rigidity = v["elastic_modulus"] * v["inertia"] / 1.0e6  # N m^2 per metre width
    limit = shape * resistance * 1000.0 * span**4 / rigidity * 1000.0  # mm
    period = 2.0 * pi * sqrt(0.74 * v["panel_mass"] * shape * span**4 / rigidity) * 1000.0  # ms
    peak = respond(CALC_ID, v["peak_pressure"] / resistance, v["duration"] / period)
    move = peak["ductility"] * limit
    turn = degrees(atan(move / (span * 500.0)))
    turn_limit, stretch_limit = (4.0, 6.0) if v["end_anchorage"] == "membrane" else (1.25, 1.75)
    out = {
        "deformation_use": max(turn / turn_limit, peak["ductility"] / stretch_limit),
        "ductility": peak["ductility"],
        "rotation": turn,
        "peak_deflection": move,
        "resistance": resistance,
        "period": period,
        "rebound_resistance": peak["rebound"] * resistance,
        "dynamic_strength": strength,
        "elastic_limit": limit,
    }
    end = (0.5 if single else 0.45) * resistance * span  # kN per metre width
    inner = 0.55 * resistance * span
    out["end_shear"] = end
    if not single:
        out["inner_shear"] = inner
    height, sheet, webs = v["web_height"], v["sheet_thickness"], v["webs_per_metre"]
    slender = height / sheet
    if slender > 150.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the webs have a height of {slender:.0f} times their thickness, above the limit of 150. No result is returned.",
            hint="Choose a panel with thicker webs.",
        )
    ksi = strength / KSI
    simple = min(0.5 * ksi, 190.0 * sqrt(ksi) / slender, 107000.0 / slender**2) * KSI
    area = height * sheet * webs / 1000.0  # kN per MPa and metre width
    uses = [end / (simple * area)]
    if not single and v["combined_shear_strength"] is not None:
        uses.append(inner / (v["combined_shear_strength"] * area))
    out["shear_use"] = max(uses)
    out["shear_strength"] = simple

    def crippling(first, second, bearing):
        return 1.5 * strength * sheet**2 * (first + second * sqrt(bearing / sheet)) / 1000.0 * webs

    uses = []
    if v["end_bearing"] is not None:
        out["end_crippling"] = crippling(4.44, 0.558, v["end_bearing"])
        uses.append(end / out["end_crippling"])
    if not single and v["inner_bearing"] is not None:
        out["inner_crippling"] = crippling(6.66, 1.446, v["inner_bearing"]) / 2.0
        uses.append(inner / out["inner_crippling"])
    if uses:
        out["crippling_use"] = max(uses)
    if not single and v["combined_shear_strength"] is None:
        ctx.warn(
            "inner_support_open",
            "Shear with bending over the inner support is not checked. Enter its strength from Tables 5-5 to 5-7 of the manual.",
        )
    if out["deformation_use"] > 1.0:
        ctx.warn(
            "too_much_movement",
            "The rotation or the ductility is above the limit. Choose a stronger panel or a shorter span.",
        )
    if max(out["shear_use"], out.get("crippling_use", 0.0)) > 1.0:
        ctx.warn("web_fails", "The webs fail at a support before the panel reaches its bending resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel roof or wall panel under blast load",
        version="1.0.0",
        summary="Resistance, ductility, support rotation, web shear and web crippling of a cold-formed steel deck or wall panel under a triangular blast pulse, for one span or a continuous panel.",
        keywords=(
            "cold-formed steel panel blast design",
            "metal deck explosion pressure",
            "steel siding blast resistance ductility",
            "blast web crippling panel",
            "抗爆 压型钢板 墙板",
            "压型钢板 屋面 爆炸荷载 延性比",
            "爆炸 薄壁 钢板 腹板压跛",
        ),
        inputs=(
            Param(
                "spans",
                "single: one span on two supports. continuous: end span of a panel over two or more equal spans.",
                kind="choice",
                choices=("single", "continuous"),
            ),
            Param(
                "end_anchorage",
                "nominal: usual fasteners. membrane: the ends are anchored so that the panel can hang like a membrane.",
                kind="choice",
                choices=("nominal", "membrane"),
            ),
            Param("peak_pressure", "Peak pressure of the blast on the surface.", unit="kPa", symbol="p", **_POS),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param("span", "Span of the panel.", unit="m", symbol="L", **_POS),
            Param(
                "sagging_modulus",
                "Effective section modulus for bending between supports, per metre width.",
                unit="mm^3/m",
                symbol="S_p",
                **_POS,
            ),
            Param(
                "hogging_modulus",
                "Effective section modulus for bending over supports, per metre width.",
                unit="mm^3/m",
                symbol="S_n",
                required=False,
                **_POS,
            ),
            Param(
                "inertia",
                "Effective moment of inertia at a service stress of 20 ksi (138 MPa), per metre width.",
                unit="mm^4/m",
                symbol="I_20",
                **_POS,
            ),
            Param("panel_mass", "Mass of the panel and what is fixed to it.", unit="kg/m^2", symbol="m", **_POS),
            Param("web_height", "Flat height of a web between the flanges.", unit="mm", symbol="h", **_POS),
            Param("sheet_thickness", "Thickness of the sheet.", unit="mm", symbol="t", **_POS),
            Param("webs_per_metre", "Number of webs per metre width.", unit="1/m", symbol="n_w", **_POS),
            Param("end_bearing", "Bearing length at an end support.", unit="mm", symbol="N_e", required=False, **_POS),
            Param(
                "inner_bearing", "Bearing length at an inner support.", unit="mm", symbol="N_i", required=False, **_POS
            ),
            Param(
                "combined_shear_strength",
                "Dynamic shear stress for shear with bending over the inner support, from Tables 5-5 to 5-7 of the manual.",
                unit="MPa",
                symbol="f_vb",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Minimum yield strength of the sheet.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "average_strength_factor",
                "Average over minimum yield strength.",
                unit="1",
                symbol="a",
                default=1.21,
                default_reason="Value of the manual for cold-formed panels.",
                hard_max=1.5,
                **_POS,
            ),
            Param(
                "dynamic_factor",
                "Dynamic increase factor.",
                unit="1",
                symbol="c",
                default=1.1,
                default_reason="Value of the manual for cold-formed panels at any strain rate.",
                hard_max=2.0,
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
            Output("deformation_use", "Greater of rotation and ductility over their limits. At most 1.", "1", "η_D"),
            Output("shear_use", "Web shear over its strength. At most 1.", "1", "η_V"),
            Output("crippling_use", "Support force over the crippling strength. At most 1.", "1", "η_Q"),
            Output("ductility", "Peak movement over the elastic limit.", "1", "μ"),
            Output("rotation", "Rotation at the supports.", "deg", "Θ"),
            Output("peak_deflection", "Peak movement.", "mm", "X_m"),
            Output("resistance", "Ultimate resistance.", "kPa", "r_u"),
            Output("period", "Natural period.", "ms", "T_N"),
            Output("end_shear", "Shear at an end support, per metre width.", "kN/m", "V_e"),
            Output("inner_shear", "Shear beside the inner support, per metre width.", "kN/m", "V_i"),
            Output("shear_strength", "Shear stress that the webs can take without bending.", "MPa", "f_dv"),
            Output("end_crippling", "Crippling strength at an end support, per metre width.", "kN/m", "Q_e"),
            Output(
                "inner_crippling",
                "Crippling strength for one side of an inner support, per metre width.",
                "kN/m",
                "Q_i",
            ),
            Output("rebound_resistance", "Uplift that the fasteners must hold in the rebound.", "kPa", "r_r"),
            Output("dynamic_strength", "Dynamic design stress.", "MPa", "f_ds", intermediate=True),
            Output("elastic_limit", "Movement at the elastic limit.", "mm", "X_E", intermediate=True),
        ),
        formulas=(
            "f_ds = a·c·f_y; M_up = f_ds·S_p; M_un = f_ds·S_n",
            "Single: r_u = 7.2·M_up/L²; continuous: r_u = 3.6·(M_un + 2·M_up)/L²",
            "X_E = k·r_u·L⁴/(E·I_20); k = 0.0130 single, 0.0062 continuous",
            "T_N = 2·π·√(0.74·m·X_E/r_u)",
            "P/r_u and T/T_N give μ, t_m and t_E: exact response of an elastic-plastic system",
            "tan Θ = 2·μ·X_E/L; limits 1.25° and μ = 1.75; membrane: 4° and μ = 6",
            "V_e = 0.5·r_u·L single, 0.45·r_u·L continuous; V_i = 0.55·r_u·L",
            "f_dv = min(0.5·f_ds; 190·√f_ds·t/h; 107 000·t²/h²), in ksi",
            "Q_e = 1.5·f_ds·t²·(4.44 + 0.558·√(N_e/t))·n_w",
            "Q_i = 1.5·f_ds·t²·(6.66 + 1.446·√(N_i/t))·n_w/2",
        ),
        assumptions=(
            "The section values are the effective ones of the panel maker.",
            "The webs are held against turning, as in a deck or a panel with a flat sheet.",
        ),
        limitations=(
            "The pressure jumps to its peak and falls in a straight line. A long gas pressure after it needs a step-by-step analysis.",
            "The manual gives the web shear stress for 44, 66 and 88 ksi only. The formula here matches all three tables. The last line of those tables misses the square on h/t, which the figure shows.",
            "Half of the crippling strength of an inner support is set against the shear of one side, as in the example.",
            "Fasteners need a check of their own for the rebound and for membrane forces.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Section 5-34, Tables 5-5 to 5-8 and Figures 5-12 to 5-16, pages 1480 to 1496; example 5A-3, pages 1558 to 1563"
            ),
        ),
        related=("mechanical/G-7690",),
        formula=_formula,
    )
)
