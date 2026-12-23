"""mechanical/G-7198 — eyebars and pin-connected plates of steel bridges, AASHTO LRFD 6.8.6 and 6.8.7."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7198"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_CLEARANCE = 25.4 / 32.0
_DAMAGE = 25.4 / 16.0


def _formula(v, ctx):
    w, t, hole, pin = v["width"], v["thickness"], v["hole_diameter"], v["pin_diameter"]
    end, fy = v["end_distance"], v["yield_strength"]
    if pin > hole:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pin is larger than its hole. No result is returned.",
            hint="Check pin_diameter and hole_diameter.",
        )
    if hole - pin > _CLEARANCE:
        ctx.warn("loose_pin", "The hole is more than 0.8 mm (1/32 in) larger than the pin.")
    ratios = {"width_thickness": w / (8.0 * t)}
    if v["member"] == "eyebar":
        if v["head_diameter"] is None or v["transition_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an eyebar needs head_diameter and transition_radius. No result is returned.",
                hint="Enter the diameter of the head and the radius between head and body.",
            )
        head = v["head_diameter"]
        if not 12.7 <= t <= 50.8:
            ctx.warn(
                "eyebar_thickness", "The thickness of an eyebar must be between 12.7 mm and 50.8 mm (0.5 in and 2 in)."
            )
        ratios["head"] = 1.35 * w / head
        ratios["end"] = 0.75 * w / end
        ratios["transition"] = head / v["transition_radius"]
        total, area = t, w * t
        resistance = {"yield_resistance": v["yield_factor"] * fy * area / 1000.0}
    else:
        if v["tensile_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a pin-connected plate needs tensile_strength. No result is returned.",
                hint="Enter the tensile strength of the main plate.",
            )
        total = t + 2.0 * v["pin_plate_thickness"]
        bolt = v["bolt_hole_diameter"] + _DAMAGE if v["bolt_hole_diameter"] else 0.0
        across = w - (hole + _DAMAGE) - 2.0 * bolt
        along = end - bolt
        if across <= 0.0 or along <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the holes leave no net section. No result is returned.",
                hint="Use a wider plate, a longer end distance or smaller holes.",
            )
        ratios["reinforcement"] = 0.12 * (0.5 * (w - hole - _DAMAGE) - bolt) / total
        strength = v["fracture_factor"] * v["tensile_strength"] / 1000.0
        resistance = {
            "yield_resistance": v["yield_factor"] * fy * w * t / 1000.0,
            "net_resistance": strength * across * total / 1.4,
            "end_resistance": strength * along * total,
        }
    if fy > 485.0:
        ratios["high_strength"] = hole / (5.0 * total)
    resistance["bearing_resistance"] = pin * total * fy / 1000.0
    out = {f"{name}_ratio": value for name, value in ratios.items()}
    out |= resistance
    out["design_resistance"] = min(resistance.values())
    out["dimension_ratio"] = max(ratios.values())
    if out["dimension_ratio"] > 1.0:
        ctx.warn("dimensions", "A dimension rule is not met, so the resistance is not assured.")
    if v["tension"] is not None:
        out["utilisation"] = v["tension"] / out["design_resistance"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The tension is above the design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Eyebar or pin-connected plate of a steel bridge (AASHTO LRFD)",
        version="1.0.0",
        summary="Design tension resistance of an eyebar or of a plate with a pin hole, with or without pin plates, and the dimension rules that keep the hole from tearing.",
        keywords=(
            "eyebar design AASHTO",
            "pin-connected plate pin plates bridge",
            "pin hole net section tear out hanger plate",
            "suspension bridge eyebar chain dimensions",
            "眼杆 设计 桥梁",
            "销接板 销孔 净截面 端距",
            "吊杆 销轴 连接板 AASHTO",
        ),
        inputs=(
            Param("member", "Kind of member.", kind="choice", choices=("eyebar", "pin_plate")),
            Param("width", "Width of the body or of the plate.", unit="mm", symbol="w", **_POS),
            Param("thickness", "Thickness of the eyebar or of the main plate.", unit="mm", symbol="t_m", **_POS),
            Param("pin_diameter", "Pin diameter.", unit="mm", symbol="d_p", **_POS),
            Param("hole_diameter", "Diameter of the pin hole.", unit="mm", symbol="d_h", **_POS),
            Param(
                "end_distance",
                "Distance from the edge of the hole to the end of the member, along the load.",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "tensile_strength",
                "Tensile strength of the main plate. For a pin-connected plate.",
                unit="MPa",
                symbol="F_u",
                required=False,
                **_POS,
            ),
            Param("head_diameter", "Diameter of the eyebar head.", unit="mm", symbol="D", required=False, **_POS),
            Param(
                "transition_radius",
                "Radius between the head and the body of the eyebar.",
                unit="mm",
                symbol="r",
                required=False,
                **_POS,
            ),
            Param(
                "pin_plate_thickness",
                "Thickness of each of two pin plates.",
                unit="mm",
                symbol="t_p",
                default=0.0,
                default_reason="No pin plates.",
                hard_min=0.0,
            ),
            Param(
                "bolt_hole_diameter",
                "Diameter of the bolt holes that fix the pin plates, one on each side of the pin hole and one behind it.",
                unit="mm",
                symbol="d_h2",
                default=0.0,
                default_reason="Welded pin plates or none.",
                hard_min=0.0,
            ),
            Param("tension", "Factored tension.", unit="kN", symbol="P_u", required=False, hard_min=0.0),
            Param(
                "yield_factor",
                "Resistance factor for yielding.",
                unit="1",
                symbol="φ_y",
                default=0.95,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "fracture_factor",
                "Resistance factor for fracture.",
                unit="1",
                symbol="φ_u",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design tension resistance.", "kN", "P_r"),
            Output("utilisation", "Tension over the design resistance.", "1", "U"),
            Output("dimension_ratio", "Largest ratio of the dimension rules.", "1", "U_d"),
            Output("yield_resistance", "Resistance to yielding of the body.", "kN", "P_ry"),
            Output("net_resistance", "Resistance of the net section across the pin hole.", "kN", "P_rn"),
            Output("end_resistance", "Resistance of the net section behind the pin hole.", "kN", "P_re"),
            Output("bearing_resistance", "Bearing resistance on the pin.", "kN", "P_rb"),
            Output("width_thickness_ratio", "Width over 8 thicknesses.", "1", "U_1", intermediate=True),
            Output("head_ratio", "Needed over present head diameter.", "1", "U_2", intermediate=True),
            Output("end_ratio", "Needed over present end distance.", "1", "U_3", intermediate=True),
            Output("transition_ratio", "Head diameter over the transition radius.", "1", "U_4", intermediate=True),
            Output("reinforcement_ratio", "Needed over present total thickness.", "1", "U_5", intermediate=True),
            Output("high_strength_ratio", "Hole diameter over 5 thicknesses.", "1", "U_6", intermediate=True),
        ),
        formulas=(
            "Both: P_ry = 0.95·F_y·w·t_m, P_rb = d_p·T·F_y, w ≤ 8·t_m",
            "Eyebar: D ≥ 1.35·w, a ≥ 0.75·w, r ≥ D, T = t_m",
            "Pin plate: T = t_m + 2·t_p, c = 1.6 mm (1/16 in)",
            "P_rn = 0.80·F_u·[w − (d_h + c) − 2·(d_h2 + c)]·T/1.4",
            "P_re = 0.80·F_u·[a − (d_h2 + c)]·T",
            "T ≥ 0.12·[w/2 − (d_h + c)/2 − (d_h2 + c)]",
            "F_y > 485 MPa: d_h ≤ 5·T",
        ),
        assumptions=(
            "The pin hole is on the axis of the member.",
            "The pin plates have the width and the end distance of the main plate, and the same steel.",
            "The weakest steel is entered for bearing on the pin plates.",
        ),
        limitations=(
            "The welds or bolts of the pin plates, the net section of the main plate at those bolts and the pin itself are separate checks.",
            "Without bolt holes the terms with d_h2 are left out.",
            "Pin-connected plates should be avoided where possible, says the standard.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.1.2 (equation 5.1.2-1, Figures 45 and 46)"),),
        related=(
            "mechanical/G-7197",
            "mechanical/G-7195",
        ),
        formula=_formula,
    )
)
