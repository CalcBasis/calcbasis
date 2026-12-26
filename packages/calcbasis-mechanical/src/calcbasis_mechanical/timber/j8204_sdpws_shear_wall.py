"""mechanical/J-8204 — shear strength of a wood-frame shear wall (SDPWS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    SDPWS_GRAVITY,
    SDPWS_LOAD,
    SDPWS_METHOD,
    SDPWS_NOMINAL,
    SDPWS_SCOPE,
    missing,
    scope_error,
    sdpws2027,
    sdpws_factor,
)

CALC_ID = "mechanical/J-8204"


# largest height over length, Table 4.3.3
_MAX_RATIO = {
    "panels": 3.5,
    "panels_unblocked": 2.0,
    "high_capacity": 2.0,
    "fiberboard": 3.5,
    "particleboard": 2.0,
    "diagonal_lumber": 2.0,
    "gypsum": 1.5,
    "gypsum_blocked": 2.0,
    "plaster": 1.5,
    "plaster_blocked": 2.0,
}
# Table 4.3.5.3, by the nails on the studs and the spacing of the studs
_UNBLOCKED = {
    "6 in": {"12 in": 1.0, "16 in": 0.8, "20 in": 0.6, "24 in": 0.5},
    "12 in": {"12 in": 0.8, "16 in": 0.6, "20 in": 0.5, "24 in": 0.4},
}


def _narrow(system: str, ratio: float, sharing: str) -> float:
    if system in ("panels", "panels_unblocked", "high_capacity") and ratio > 2.0:
        return 2.0 / ratio if sharing == "capacity" else 1.25 - 0.125 * ratio
    if system == "fiberboard" and ratio > 1.0:
        return 0.1 + 0.9 / ratio if sharing == "capacity" else 1.09 - 0.09 * ratio
    return 1.0


def _both_faces(v, first: float, second: float) -> tuple[float, float]:
    """Nominal capacity and stiffness of the two faces together, 4.3.5.4."""
    kind, g1, g2 = v["other_face"], v["stiffness"], v["other_stiffness"]
    known = g1 is not None and g2 is not None
    if kind == "same":
        if not known:
            raise missing(CALC_ID, "two equal systems need stiffness and other_stiffness.", "Take G_a from the tables.")
        return min(first / g1, second / g2) * (g1 + g2), g1 + g2
    if kind == "gypsum":
        return first + second, g1 + g2 if known else 0.0
    if 2.0 * min(first, second) >= max(first, second):
        weak = g1 if first <= second else g2
        return 2.0 * min(first, second), 2.0 * (weak or 0.0)
    strong = g1 if first > second else g2
    return max(first, second), strong or 0.0


def _formula(v, ctx):
    system, kind = v["system"], v["other_face"]
    ratio = v["height"] / v["length"]
    if ratio > _MAX_RATIO[system] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"h/b is {ratio:.3g}, and {system} allows {_MAX_RATIO[system]}.", "Use a longer wall."
        )
    unblocked = 1.0
    if system == "panels_unblocked":
        if v["height"] > 4.8768 * (1.0 + 1e-9):
            raise scope_error(CALC_ID, "unblocked walls may not be higher than 16 ft.", "Block the panel edges.")
        unblocked = _UNBLOCKED[v["field_nails"]][v["stud_spacing"]]
    wood = min(1.0, 0.5 + v["gravity"]) if system in ("panels", "panels_unblocked", "high_capacity") else 1.0
    nominal, stiffness = v["nominal_shear"] * wood * unblocked, v["stiffness"] or 0.0
    if kind != "none":
        if v["other_nominal"] is None:
            raise missing(CALC_ID, "the other face needs other_nominal.", "Give it, or set other_face to none.")
        if system == "high_capacity":
            raise scope_error(CALC_ID, "the high-capacity walls have one sheathed face.", "Set other_face to none.")
        if kind == "gypsum" and (v["load"] != "wind" or system not in ("panels", "fiberboard")):
            raise scope_error(
                CALC_ID,
                "gypsum adds its full value only in wind, behind blocked panels or fiberboard.",
                "Use other_face = different.",
            )
        second = v["other_nominal"] * (wood * unblocked if kind == "same" else 1.0)
        nominal, stiffness = _both_faces(v, nominal, second)
    narrow = _narrow(system, ratio, v["sharing"])
    nominal *= narrow
    unit = nominal * sdpws_factor(v["load"], v["method"])
    strength = unit * v["length"]
    if v["force"] > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the shear strength.")
    return {
        "utilization": v["force"] / strength,
        "design_shear": strength,
        "unit_strength": unit,
        "nominal_total": nominal,
        "aspect_ratio": ratio,
        "aspect_factor": narrow,
        "unblocked_factor": unblocked,
        "gravity_factor": wood,
        "total_stiffness": stiffness,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a wood-frame shear wall (SDPWS)",
        version="1.0.0",
        summary="ASD or LRFD shear strength of a sheathed wood-frame shear wall for wind or earthquake, with the height-to-length limit and factor, unblocked panels, light framing wood and sheathing on both sides.",
        keywords=(
            "shear wall",
            "aspect ratio",
            "unit shear",
            "wood structural panel",
            "plywood",
            "OSB",
            "gypsum wallboard",
            "fiberboard",
            "unblocked",
            "double-sided",
            "剪力墙",
            "高宽比",
            "单位剪力",
            "木基结构板",
            "石膏板",
            "无封边",
            "SDPWS",
            "SDPWS 2027",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            SDPWS_LOAD,
            SDPWS_METHOD,
            Param(
                "system",
                "Sheathing. panels: wood structural panels with all edges blocked. high_capacity: the one-sided walls of Table 4.3E. _blocked: gypsum or plaster on blocked framing.",
                kind="choice",
                choices=(
                    "panels",
                    "panels_unblocked",
                    "high_capacity",
                    "fiberboard",
                    "particleboard",
                    "diagonal_lumber",
                    "gypsum",
                    "gypsum_blocked",
                    "plaster",
                    "plaster_blocked",
                ),
                required=False,
                default="panels",
                default_reason="wood structural panels, blocked",
            ),
            SDPWS_NOMINAL,
            Param("height", "Height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length of the wall.", unit="m", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            SDPWS_GRAVITY,
            Param(
                "stud_spacing",
                "Unblocked panels: spacing of the studs.",
                kind="choice",
                choices=("12 in", "16 in", "20 in", "24 in"),
                required=False,
                default="24 in",
                default_reason="widest spacing",
            ),
            Param(
                "field_nails",
                "Unblocked panels: nail spacing on the studs between the edges. The edge nails are 6 in apart.",
                kind="choice",
                choices=("6 in", "12 in"),
                required=False,
                default="12 in",
                default_reason="widest spacing",
            ),
            Param(
                "other_face",
                "Sheathing of the other face. same: the same system. gypsum: gypsum wallboard behind panels or fiberboard, wind only. different: any other system.",
                kind="choice",
                choices=("none", "same", "gypsum", "different"),
                required=False,
                default="none",
                default_reason="one face",
            ),
            Param(
                "other_nominal",
                "Nominal unit shear capacity of the other face, with the factors of its own system if that is not the same.",
                unit="kN/m",
                symbol="ν_n2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness",
                "Apparent shear stiffness of the first face from the tables. Needed for the same system on both faces.",
                unit="kN/mm",
                symbol="G_a1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_stiffness",
                "Apparent shear stiffness of the other face.",
                unit="kN/mm",
                symbol="G_a2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sharing",
                "How the walls of a line share the force. stiffness: with equal deflection. capacity: in proportion to their strength, which lowers narrow walls of panels or fiberboard more.",
                kind="choice",
                choices=("stiffness", "capacity"),
                required=False,
                default="stiffness",
                default_reason="equal deflection",
            ),
            Param(
                "force",
                "Shear force on the wall.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1. 0 without a force.", "1", "U"),
            Output("design_shear", "Shear strength of the wall.", "kN", "V_r"),
            Output("unit_strength", "Shear strength per length.", "kN/m", "ν_r"),
            Output("nominal_total", "Nominal unit shear capacity with all factors.", "kN/m", "ν_n'"),
            Output("aspect_ratio", "Height over length.", "1", "h/b"),
            Output("aspect_factor", "Factor for a narrow wall.", "1", "k_b"),
            Output("unblocked_factor", "Factor for unblocked panels.", "1", "C_ub"),
            Output("gravity_factor", "Factor for the framing wood.", "1", "k_G"),
            Output("total_stiffness", "Apparent shear stiffness of both faces. 0 if it was not given.", "kN/mm", "G_a"),
        ),
        formulas=(
            "ν_r = ν_n'/2.8 (seismic, ASD), 0.5·ν_n' (seismic, LRFD), ν_n'/2 (wind, ASD), 0.8·ν_n' (wind, LRFD)",
            "ν_n' = ν_n·k_G·C_ub·k_b, V_r = ν_r·b",
            "k_b = 1.25 - 0.125·h/b for panels with h/b > 2, 1.09 - 0.09·h/b for fiberboard with h/b > 1",
            "sharing by capacity: k_b = 2·b/h for panels, 0.1 + 0.9·b/h for fiberboard",
            "k_G = 1 - (0.5 - G) ≤ 1",
            "same system on both faces: ν_n = min(ν_n1/G_a1, ν_n2/G_a2)·(G_a1 + G_a2)",
            "different systems: ν_n = max(2·min(ν_n1, ν_n2), max(ν_n1, ν_n2)); gypsum behind panels in wind: ν_n1 + ν_n2",
        ),
        assumptions=(
            "The wall has no openings, and collectors bring the force in along its full length.",
            "Framing, nails and edge distances follow 4.3.6 and 4.3.7.",
            "Unblocked panels: nominal_shear is the value for blocked panels with studs at 24 in and edge nails at 6 in.",
        ),
        limitations=(
            SDPWS_SCOPE,
            "The nominal values themselves are not in this calculation; read them from Tables 4.3A to 4.3E.",
            "The two faces must each meet the limit of h/b of their own system. Gypsum behind panels in wind may go to 3.5.",
            "Deflection and tie-downs: J-8207. Walls with openings: J-8206. Cross-laminated timber walls are not covered.",
            "Some seismic design categories do not allow gypsum, plaster, fiberboard or particleboard; check the building code.",
        ),
        sources=(
            sdpws2027(
                "4.1.4, 4.3.3, 4.3.5, Tables 4.3.3, 4.3.5.3",
                "Shear capacities, aspect ratios, unblocked walls and walls sheathed on both faces.",
            ),
        ),
        related=(
            "mechanical/J-8205",
            "mechanical/J-8206",
            "mechanical/J-8207",
            "mechanical/J-8203",
        ),
        formula=_formula,
    )
)
