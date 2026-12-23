"""mechanical/G-7691 — flat steel plate of a blast door under a blast pulse, after UFC 3-340-02, Chapter 5."""

from __future__ import annotations

from math import atan, cosh, degrees, pi, sqrt, tanh

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import average_factor, blast_manual, respond

CALC_ID = "mechanical/G-7691"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _yield_line(ratio: float) -> float:
    """Distance x of the corner yield lines over the short side, for long side over short side."""
    # 5 M/x^2 = 8 M (3 L - x)/(H^2 (3 L - 4 x))
    low, high = 0.0, ratio / 2.0
    for _ in range(100):
        x = (low + high) / 2.0
        if 5.0 * (3.0 * ratio - 4.0 * x) > 8.0 * x * x * (3.0 * ratio - x):
            low = x
        else:
            high = x
    return (low + high) / 2.0


def _deflection(ratio: float) -> float:
    """Centre deflection of a simply supported plate times D/(p H^4), H = short side."""
    total = 5.0 / 384.0
    for m in range(1, 40, 2):
        a = m * pi * ratio / 2.0
        if a > 300.0:
            break
        total -= 4.0 / pi**5 * (-1.0) ** ((m - 1) // 2) / m**5 * (a * tanh(a) + 2.0) / (2.0 * cosh(a))
    return total


def _formula(v, ctx):
    short, thick = v["short_side"], v["thickness"]
    strength = (
        v["dynamic_factor"] * average_factor(v["yield_strength"], v["average_strength_factor"]) * v["yield_strength"]
    )
    moment = strength * (thick**2 / 6.0 + thick**2 / 4.0) / 2.0  # N mm per mm
    out = {}
    if v["supports"] == "two_edges":
        resistance = 8.0 * moment / short**2  # MPa
        stiffness = 384.0 / 5.0 * v["elastic_modulus"] * thick**3 / 12.0 / short**4  # MPa per mm
        factor = (0.78 + 0.66) / 2.0
        share = 0.5
    else:
        if v["long_side"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a plate on four edges needs its long side. No result is returned.",
                hint="Enter both clear sides of the opening.",
            )
        ratio = v["long_side"] / short
        if ratio < 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the long side is shorter than the short side. No result is returned.",
                hint="Swap the two sides.",
            )
        x = _yield_line(ratio)
        resistance = 5.0 * moment / (x * short) ** 2
        rigidity = v["elastic_modulus"] * thick**3 / (12.0 * (1.0 - v["poisson_ratio"] ** 2))
        stiffness = rigidity / (_deflection(ratio) * short**4)
        elastic = min(0.63 + 0.16 * (ratio - 1.0), 0.79)
        # Rigid sectors that turn about their edges: two triangles and two trapezoids
        plastic = (x / 2.0 + (ratio - x) * (2.0 * ratio - 3.0 * x) / (3.0 * ratio - 4.0 * x)) / ratio
        factor = (elastic + plastic) / 2.0
        share = max(0.6 * x, 1.5 * (1.0 - x / ratio) / (3.0 - x / ratio))
        out["yield_line_distance"] = x * short
    mass = v["density"] * thick * 1.0e-3 + v["attached_mass"]  # kg/m^2
    period = 2.0 * pi * sqrt(factor * mass / (stiffness * 1.0e9)) * 1000.0
    peak = respond(CALC_ID, v["peak_pressure"] / 1000.0 / resistance, v["duration"] / period)
    limit = resistance / stiffness
    move = peak["ductility"] * limit
    turn = degrees(atan(2.0 * move / short))
    turn_limit, stretch_limit = (2.0, 10.0) if v["protection"] == "personnel" else (12.0, 20.0)
    reached = min(1.0, peak["ductility"])
    shear, web = share * resistance * reached * short, 0.55 * strength * thick
    yield_time = peak["yield_time"] or peak["peak_time"]
    out |= {
        "deformation_use": max(turn / turn_limit, peak["ductility"] / stretch_limit),
        "shear_use": shear / web,
        "ductility": peak["ductility"],
        "rotation": turn,
        "peak_deflection": move,
        "moment": moment / 1000.0,
        "resistance": resistance * 1000.0,
        "period": period,
        "peak_time": peak["peak_time"] * period,
        "strain_rate": strength * reached / v["elastic_modulus"] / (yield_time * period / 1000.0),
        "shear": shear,
        "shear_resistance": web,
        "rebound_resistance": max(0.5, peak["rebound"] / reached) * reached * resistance * 1000.0,
        "load_mass_factor": factor,
        "stiffness": stiffness * 1000.0,
        "elastic_limit": limit,
    }
    if out["deformation_use"] > 1.0:
        ctx.warn(
            "too_much_movement",
            "The rotation or the ductility is above the limit of this protection level. Use a thicker plate.",
        )
    if peak["ductility"] > 1.0:
        ctx.warn(
            "bent_door",
            "The plate stays bent after the blast. Check that seals still hold and that the door still opens.",
        )
    if shear > web:
        ctx.warn("shear_governs", "The edge shear is above the shear strength of the plate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel plate of a blast door: thickness check under a blast pulse",
        version="1.0.0",
        summary="Peak movement, ductility, edge rotation, edge shear and rebound load of a flat steel plate that covers an opening, held along two or four edges, under a triangular blast pulse.",
        keywords=(
            "steel plate blast door design",
            "blast door plate thickness",
            "steel plate explosion pressure yield line",
            "blast resistant plate support rotation",
            "抗爆门 钢板 厚度",
            "防爆门 钢板 爆炸荷载 计算",
            "钢板 爆炸 延性比 屈服线",
        ),
        inputs=(
            Param(
                "supports",
                "Edges that rest on the frame: all four, or only the two long ones. The plate can turn freely there.",
                kind="choice",
                choices=("four_edges", "two_edges"),
            ),
            Param(
                "protection",
                "personnel: people are protected, 2 degrees and ductility 10. collapse: collapse is prevented, 12 degrees and ductility 20.",
                kind="choice",
                choices=("personnel", "collapse"),
            ),
            Param("peak_pressure", "Peak pressure of the blast on the surface.", unit="kPa", symbol="p", **_POS),
            Param("duration", "Duration of the pressure, which falls linearly to zero.", unit="ms", symbol="T", **_POS),
            Param(
                "short_side",
                "Clear short side of the opening. It is the span for two edges.",
                unit="mm",
                symbol="H",
                **_POS,
            ),
            Param(
                "long_side",
                "Clear long side of the opening, for four edges.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Minimum yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "dynamic_factor",
                "Dynamic increase factor of the yield strength. The manual gives A36 steel in bending 1.29 at low and 1.36 at high pressure, and A588 1.19 and 1.24.",
                unit="1",
                symbol="c",
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "average_strength_factor",
                "Average over minimum yield strength. Left out: 1.1 up to 345 MPa (50 ksi), else 1.0.",
                unit="1",
                symbol="a",
                required=False,
                hard_max=1.5,
                **_POS,
            ),
            Param(
                "attached_mass",
                "Mass of parts fixed to the plate, per area.",
                unit="kg/m^2",
                symbol="m_c",
                default=0.0,
                default_reason="Plate alone.",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of steel.",
                unit="kg/m^3",
                symbol="ρ",
                default=7850.0,
                default_reason="Structural steel, 490 lb/ft³.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=204000.0,
                default_reason="29,600 ksi, the value of the manual for plates.",
                **_POS,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                unit="1",
                symbol="ν",
                default=0.3,
                default_reason="Steel.",
                hard_max=0.5,
                **_POS,
            ),
        ),
        outputs=(
            Output("deformation_use", "Greater of rotation and ductility over their limits. At most 1.", "1", "η_D"),
            Output("shear_use", "Edge shear over the shear strength. At most 1.", "1", "η_V"),
            Output("ductility", "Peak movement over the elastic limit.", "1", "μ"),
            Output("rotation", "Rotation at the edges.", "deg", "Θ"),
            Output("peak_deflection", "Peak movement at the centre.", "mm", "X_m"),
            Output("moment", "Design plastic moment per metre.", "kN*m/m", "M_p"),
            Output("resistance", "Ultimate resistance.", "kPa", "r_u"),
            Output("period", "Natural period.", "ms", "T_N"),
            Output("peak_time", "Time of the peak movement.", "ms", "t_m"),
            Output(
                "strain_rate",
                "Average strain rate up to yield, per second. Compare it with the one behind the dynamic increase factor.",
                "1/s",
                "ε_r",
            ),
            Output("shear", "Greatest edge shear.", "kN/m", "V"),
            Output("shear_resistance", "Shear strength of the plate.", "kN/m", "V_p"),
            Output(
                "rebound_resistance",
                "Load on the latches and hinges from the rebound, at least half of the peak response.",
                "kPa",
                "r_r",
            ),
            Output(
                "yield_line_distance",
                "Distance from the short edge to the end of the middle yield line.",
                "mm",
                "x",
                intermediate=True,
            ),
            Output("load_mass_factor", "Load-mass factor.", "1", "K_LM", intermediate=True),
            Output("stiffness", "Stiffness: pressure per movement of the centre.", "kPa/mm", "K_E", intermediate=True),
            Output("elastic_limit", "Movement at the elastic limit.", "mm", "X_E", intermediate=True),
        ),
        formulas=(
            "f_ds = c·a·f_y; M_p = f_ds·(t²/6 + t²/4)/2",
            "Two edges: r_u = 8·M_p/H²; K_E = 384·E·t³/(60·H⁴); K_LM = 0.72",
            "Four edges: r_u = 5·M_p/x² = 8·M_p·(3·L − x)/(H²·(3·L − 4·x)), solved for x",
            "K_E = E·t³/(12·(1 − ν²)·γ·H⁴); γ = centre deflection factor of the plate",
            "K_e = 0.63 + 0.16·(L/H − 1) ≤ 0.79",
            "K_p = x/(2·L) + (L − x)·(2·L − 3·x)/(L·(3·L − 4·x)); K_LM = (K_e + K_p)/2",
            "T_N = 2·π·√(K_LM·(ρ·t + m_c)/K_E)",
            "P/r_u and T/T_N give μ, t_m and t_E: exact response of an elastic-plastic system",
            "X_m = μ·r_u/K_E; tan Θ = 2·X_m/H",
            "Two edges: V = r_u·H/2; four: V = max(3·r_u·x/5; 3·r_u·H·(1 − x/L)/(2·(3 − x/L)))",
            "V_p = 0.55·f_ds·t",
        ),
        assumptions=(
            "The plate is flat, has one thickness and lies on its frame without being clamped.",
            "The plate acts as an elastic-plastic system of one degree of freedom without damping.",
        ),
        limitations=(
            "The pressure jumps to its peak and falls in a straight line. A long gas pressure after it needs a step-by-step analysis.",
            "The example in the manual takes 0.72 as load-mass factor for four edges too. Here it follows from the turning sectors, which gives a slightly shorter period.",
            "Membrane action, stiffeners, fragments, latches, hinges and the frame are not covered.",
            "Above a ductility of 10, the manual allows a higher stress from strain hardening. It is left out here, on the safe side.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Sections 5-16.7 and 5-27 to 5-36, pages 1454 to 1501; Tables 3-2, 3-10 and 3-13 and equations 3-55 to 3-59, pages 573 to 595"
            ),
        ),
        related=(
            "mechanical/G-7690",
            "mechanical/G-7695",
        ),
        formula=_formula,
    )
)
