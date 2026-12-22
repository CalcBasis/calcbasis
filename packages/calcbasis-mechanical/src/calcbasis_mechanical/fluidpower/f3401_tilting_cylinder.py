"""mechanical/F-3401 — force, lever arm and stroke of a cylinder that swings an arm."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3401"

TRIANGLE = Source(
    title="CalcBasis derivation from the triangle of the three pins (law of cosines) and the balance of moments",
    license_status="own_derivation",
    note="No empirical coefficient is involved.",
)


def _angle(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="deg", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def _position(base: float, arm: float, angle: float) -> tuple[float, float]:
    """Pin distance of the cylinder and its lever arm about the pivot, in mm."""
    t = math.radians(angle)
    length = math.sqrt(base**2 + arm**2 - 2.0 * base * arm * math.cos(t))
    return length, base * arm * math.sin(t) / length


def _compare(ctx, where: str, available: float, needed: float | None) -> None:
    if needed is not None and needed > available * (1.0 + 1e-9):
        ctx.warn(
            f"force_too_small_{where}_angle",
            f"At the {where} angle the cylinder gives {available:.4g} kN·m, less than the {needed:.4g} kN·m of the load.",
        )


def _formula(v, ctx):
    base, arm = v["base_distance"], v["arm_distance"]
    if v["load_moment"] is None and v["end_load_moment"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: end_load_moment needs load_moment, the moment at the first angle.",
            hint="Give both moments, or only load_moment when it stays the same.",
        )
    if v["end_load_moment"] is not None and v["end_angle"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: end_load_moment needs end_angle.",
            hint="Give the angle at the other end of the movement.",
        )
    length, lever = _position(base, arm, v["angle"])
    out = {"pin_distance": length, "lever_arm": lever}
    moment, force = v["load_moment"], v["cylinder_force"]
    if moment is not None:
        out["required_force"] = 1000.0 * moment / lever
    if force is not None:
        out["available_moment"] = force * lever / 1000.0
        _compare(ctx, "first", force * lever / 1000.0, moment)
    if v["end_angle"] is not None:
        end, end_lever = _position(base, arm, v["end_angle"])
        out.update({"end_pin_distance": end, "end_lever_arm": end_lever, "stroke": abs(end - length)})
        if moment is not None:
            end_moment = moment if v["end_load_moment"] is None else v["end_load_moment"]
            out["end_required_force"] = 1000.0 * end_moment / end_lever
            if force is not None:
                _compare(ctx, "end", force * end_lever / 1000.0, end_moment)
        fixed = v["fixed_length"]
        if fixed is not None:
            room = min(end, length) - abs(end - length) - fixed
            out["spare_length"] = room
            if room < 0.0:
                ctx.warn(
                    "cylinder_does_not_fit",
                    f"A cylinder with this stroke is {-room:.4g} mm longer than the shortest distance between the "
                    "pins. Move a pin or use a shorter movement.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder on a swinging arm: force, lever arm and stroke",
        version="1.0.0",
        summary=(
            "A cylinder that tilts or lifts an arm about a pivot: the lever arm at an angle, the cylinder force for a "
            "load moment or the moment for a force, and the stroke between two angles. Checks whether the retracted "
            "cylinder fits between its pins."
        ),
        keywords=(
            "tilting cylinder",
            "lever arm",
            "boom cylinder",
            "dump bed hoist",
            "swinging arm",
            "cylinder mounting geometry",
            "clevis mounted",
            "摆动缸力臂",
            "举升力矩",
            "动臂油缸",
            "翻斗",
            "三铰点",
            "安装距",
            "油缸行程",
        ),
        inputs=(
            positive(
                "base_distance", "Distance from the pivot of the arm to the fixed pin of the cylinder.", "mm", "a"
            ),
            positive("arm_distance", "Distance from the pivot to the cylinder pin on the arm.", "mm", "c"),
            _angle("angle", "Angle at the pivot between the lines to the two cylinder pins, below 180°.", "θ_1"),
            _angle("end_angle", "The same angle at the other end of the movement.", "θ_2", required=False),
            Param(
                "load_moment",
                "Moment of the load about the pivot at the first angle.",
                unit="kN*m",
                symbol="M_1",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "end_load_moment",
                "Moment of the load at the end angle; left out, it is taken as at the first angle.",
                unit="kN*m",
                symbol="M_2",
                hard_min=0.0,
                required=False,
            ),
            positive("cylinder_force", "Force of the cylinder, to get the moment it gives.", "kN", "F", required=False),
            positive(
                "fixed_length",
                "Pin distance of the retracted cylinder less its stroke, from the catalogue.",
                "mm",
                "L_f",
                required=False,
            ),
        ),
        checks=(
            Check(
                "angles_below_180",
                "hard",
                "The angles must be below 180°: at 180° the cylinder has no lever arm.",
                lambda v: v["angle"] < 180.0 and (v["end_angle"] is None or v["end_angle"] < 180.0),
                hint="Measure the angle inside the triangle of the three pins.",
            ),
        ),
        outputs=(
            Output("lever_arm", "Lever arm of the cylinder about the pivot at the first angle.", "mm", "h_1"),
            Output("required_force", "Cylinder force for the load at the first angle.", "kN", "F_1"),
            Output("available_moment", "Moment the cylinder force gives at the first angle.", "kN*m", "M"),
            Output("pin_distance", "Distance between the cylinder pins at the first angle.", "mm", "L_1"),
            Output("end_lever_arm", "Lever arm at the end angle.", "mm", "h_2"),
            Output("end_required_force", "Cylinder force for the load at the end angle.", "kN", "F_2"),
            Output("end_pin_distance", "Distance between the cylinder pins at the end angle.", "mm", "L_2"),
            Output("stroke", "Stroke between the two angles.", "mm", "s"),
            Output("spare_length", "Room left between the pins with the cylinder retracted.", "mm", "Δ"),
        ),
        formulas=(
            "L = √(a² + c² − 2·a·c·cos θ)",
            "h = a·c·sin θ/L",
            "F_1 = M_1/h_1, F_2 = M_2/h_2",
            "M = F·h_1",
            "s = |L_2 − L_1|",
            "Δ = min(L_1, L_2) − s − L_f",
        ),
        assumptions=("All pins are parallel and without friction; the weight of the cylinder is not counted.",),
        limitations=(
            "Only the two angles are evaluated. The force can be larger in between when the load moment has its "
            "maximum there; check a few angles.",
            "Buckling of the rod is not checked, see mechanical/F-3202.",
        ),
        sources=(TRIANGLE,),
        related=("mechanical/F-3002", "mechanical/F-3006", "mechanical/F-3202"),
        formula=_formula,
    )
)
