"""mechanical/Z-9101 — bending and deflection of a conveyor stringer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import POINT_LOADS, STRUCTURE_LOADS, G, idler_loads

CALC_ID = "mechanical/Z-9101"


def _formula(v, ctx):
    span = v["span"]
    for name in ("idler_spacing", "return_spacing"):
        if span / v[name] > 200.0:
            raise CalcError("invalid_value", f"{CALC_ID}: {name} is tiny against the span.", hint="Check the units.")
    belt, load = v["belt_line_mass"], v["load_line_mass"]
    carried = v["load_factor"] * (belt + load) + v["dirt_share"] * load
    carry = G * (carried * v["idler_spacing"] + v["carry_idler_mass"]) / 2.0
    back = G * (v["load_factor"] * belt * v["return_spacing"] + v["return_idler_mass"]) / 2.0
    dead = v["dead_line_mass"] * G
    top = idler_loads(span, v["idler_spacing"], carry)
    low = idler_loads(span, v["return_spacing"], back)
    moment = top[1] + low[1] + dead * span**2 / 8.0
    stiff = v["modulus"] * v["inertia"] * 10.0  # N·m²
    sag = (top[2] + low[2] + 5.0 * dead * span**4 / 384.0) / stiff
    out = {
        "carry_point_load": carry,
        "return_point_load": back,
        "moment": moment / 1000.0,
        "bending_stress": moment / v["section_modulus"],
        "support_force": (top[0] + low[0] + dead * span / 2.0) / 1000.0,
        "deflection": 1000.0 * sag,
        "span_ratio": span / sag,
    }
    if v["allowed_stress"] is not None:
        out["stress_ratio"] = out["bending_stress"] / v["allowed_stress"]
        if out["stress_ratio"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The bending stress is above the allowed one.")
    if v["deflection_ratio"] is not None:
        out["deflection_use"] = v["deflection_ratio"] * sag / span
        if out["deflection_use"] > 1.0 + 1e-9:
            ctx.warn("bends_too_far", "The stringer bends more than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending and deflection of a conveyor stringer",
        version="1.0.0",
        summary="Moment, stress, support force and deflection of one of the two stringers that carry the idlers of a belt conveyor between two stands, with the load factors of IS 11592.",
        keywords=(
            "conveyor stringer",
            "idler support beam",
            "conveyor frame",
            "stringer deflection",
            "stand spacing",
            "中间架",
            "纵梁",
            "支腿间距",
            "机架挠度",
            "托辊架",
        ),
        inputs=(
            Param("span", "Distance between two stands.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "idler_spacing",
                "Spacing of the carrying idlers.",
                unit="m",
                symbol="a_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_spacing",
                "Spacing of the return idlers.",
                unit="m",
                symbol="a_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_line_mass",
                "Mass of the belt per length.",
                unit="kg/m",
                symbol="q_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_line_mass",
                "Mass of the material per length.",
                unit="kg/m",
                symbol="q_G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carry_idler_mass", "Mass of one carrying idler with its frame.", unit="kg", symbol="m_o", hard_min=0.0
            ),
            Param(
                "return_idler_mass",
                "Mass of one return idler with its brackets.",
                unit="kg",
                symbol="m_u",
                hard_min=0.0,
            ),
            Param(
                "dead_line_mass",
                "Mass per length of one stringer with its share of deck plates and covers.",
                unit="kg/m",
                symbol="q_s",
                hard_min=0.0,
            ),
            Param(
                "load_factor",
                "Factor on belt and material for their movement.",
                symbol="γ",
                required=False,
                default=1.1,
                default_reason="IS 11592:2000, clause 8.14.2.2; 1.5 for trippers",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "dirt_share",
                "Material stuck to the structure over the material carried.",
                symbol="k_i",
                required=False,
                default=0.1,
                default_reason="IS 11592:2000, clause 8.14.2.2 c",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "section_modulus",
                "Section modulus of one stringer.",
                unit="cm**3",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inertia",
                "Second moment of area of one stringer.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=210.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Allowed bending stress.",
                unit="MPa",
                symbol="σ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deflection_ratio",
                "Span over the allowed deflection; the code has 325 for a gantry and 900 for a stringer that carries a tripper.",
                symbol="n_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("carry_point_load", "Load of one carrying idler on one stringer.", "N", "P_o"),
            Output("return_point_load", "Load of one return idler on one stringer.", "N", "P_u"),
            Output("moment", "Greatest bending moment.", "kN*m", "M"),
            Output("bending_stress", "Bending stress.", "MPa", "σ_b"),
            Output("stress_ratio", "Stress over the allowed one.", "1", "u_σ"),
            Output("support_force", "Greatest force of one stringer on a stand from this span.", "kN", "R"),
            Output("deflection", "Deflection at mid span.", "mm", "f"),
            Output("span_ratio", "Span over deflection.", "1", "n"),
            Output("deflection_use", "Deflection over the allowed one.", "1", "u_f"),
        ),
        formulas=(
            "P_o = g·((γ·(q_B + q_G) + k_i·q_G)·a_o + m_o)/2, P_u = g·(γ·q_B·a_u + m_u)/2",
            "M = M(P_o) + M(P_u) + q_s·g·L²/8, σ_b = M/W",
            "f = Σ P·b·(3·L² − 4·b²)/(48·E·I) + 5·q_s·g·L⁴/(384·E·I)",
        ),
        assumptions=(
            "Each stringer is a simply supported beam between two stands and takes half of every idler.",
            "Carrying idlers, return idlers and even load are each taken at their worst position and added: this is on the safe side.",
        ),
        limitations=(
            "Sideways buckling of the stringer, wind and the pull of the belt in curves need their own check.",
            "Walkway loads belong here only if the walkway hangs on the stringer: add them to the even load.",
        ),
        sources=(
            STRUCTURE_LOADS,
            POINT_LOADS,
        ),
        related=(
            "mechanical/Z-9104",
            "mechanical/Z-9103",
            "mechanical/Z-4001",
            "mechanical/G-3601",
        ),
        formula=_formula,
    )
)
