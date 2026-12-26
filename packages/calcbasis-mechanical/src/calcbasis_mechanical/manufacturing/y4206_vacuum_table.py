"""mechanical/Y-4206 — holding force of a vacuum table."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, scope_error

CALC_ID = "mechanical/Y-4206"


def _formula(v, ctx):
    hold = v["vacuum"] * v["sealed_area"] / 10.0
    down = hold + v["mass"] * GRAVITY
    side, lift, wanted = v["side_force"], v["lift_force"], v["wanted_safety"]
    if side <= 0.0 and lift <= 0.0:
        raise scope_error(CALC_ID, "there is no force to hold.", "Give the cutting forces.")
    if lift >= down:
        raise scope_error(CALC_ID, "the cut lifts the part off the table.", "Enlarge the area or lower the force.")
    needed = max(wanted * side / v["friction"] + lift, wanted * lift) - v["mass"] * GRAVITY
    out = {"holding_force": hold, "needed_area": max(0.0, 10.0 * needed / v["vacuum"])}
    checks = []
    if side > 0.0:
        out["slip_safety"] = v["friction"] * (down - lift) / side
        checks.append(out["slip_safety"])
        if v["force_height"] is not None and v["tipping_arm"] is not None:
            out["tipping_safety"] = (down - lift) * v["tipping_arm"] / (side * v["force_height"])
            checks.append(out["tipping_safety"])
    if lift > 0.0:
        out["lift_safety"] = down / lift
        checks.append(out["lift_safety"])
    if min(checks) < wanted:
        ctx.warn("weak_hold", "One safety is below the value wanted: enlarge the area, use stops or cut lighter.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Holding force of a vacuum table",
        version="1.0.0",
        summary="Force of a vacuum table on a flat part, safety against slip, lift and tipping under the cutting forces, and the sealed area needed for a wanted safety.",
        keywords=(
            "vacuum table",
            "vacuum chuck",
            "vacuum clamping",
            "holding force",
            "slip",
            "真空吸附台",
            "真空夹具",
            "吸附力",
            "真空装夹",
        ),
        inputs=(
            Param(
                "sealed_area", "Area inside the seal.", unit="cm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "vacuum",
                "Pressure below the air outside.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=101.325,
            ),
            Param(
                "friction",
                "Friction coefficient of the part on the table.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "mass",
                "Mass of the part.",
                unit="kg",
                symbol="m",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param("side_force", "Cutting force along the table.", unit="N", symbol="F_x", hard_min=0.0),
            Param(
                "lift_force",
                "Cutting force away from the table.",
                unit="N",
                symbol="F_z",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "force_height",
                "Height of the side force over the table, for tipping.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tipping_arm",
                "Distance from the centre of the sealed area to the edge about which it would tip.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wanted_safety", "Safety wanted.", symbol="S_w", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("holding_force", "Force of the vacuum.", "N", "F_v"),
            Output("slip_safety", "Safety against slip.", "1", "S_1"),
            Output("lift_safety", "Safety against lifting.", "1", "S_2"),
            Output("tipping_safety", "Safety against tipping.", "1", "S_3"),
            Output("needed_area", "Sealed area for the safety wanted against slip and lifting.", "cm**2", "A_n"),
        ),
        formulas=(
            "F_v = Δp·A",
            "S_1 = μ·(F_v + m·g − F_z)/F_x",
            "S_2 = (F_v + m·g)/F_z",
            "S_3 = (F_v + m·g − F_z)·a/(F_x·h)",
            "A_n = max(S_w·F_x/μ + F_z, S_w·F_z) − m·g over Δp",
        ),
        assumptions=("The vacuum acts evenly over the sealed area and the part lies flat.",),
        limitations=(
            "Leaks, warped parts and cuts through the part lower the vacuum.",
            "Stops at the side take the side force much better than friction.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/Y-4203",
            "mechanical/Y-4205",
            "mechanical/F-9501",
        ),
        formula=_formula,
    )
)
