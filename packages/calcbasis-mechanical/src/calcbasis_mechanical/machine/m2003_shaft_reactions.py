"""mechanical/M-2003 — bearing reactions, bending moments and torque of a shaft on two bearings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-2003"
STATICS = Source(
    title="Equilibrium of a shaft on two bearings",
    license_status="own_derivation",
    note="Force and moment balance in two planes at right angles. Between two loads the moments in both planes are linear, so "
    "the resultant moment is largest at a load or at a bearing. The equivalent moment follows from the distortion energy.",
)


def _plane(rows, first: float, second: float, force: str, couple: str) -> tuple[float, float]:
    """(reaction at the first bearing, reaction at the second)."""
    total = sum(row[force] for row in rows)
    turning = sum(row[force] * 1e3 * (row["position"] - first) + row[couple] * 1e3 for row in rows)
    far = -turning / (second - first) / 1e3
    return -total - far, far


def _moment(loads, place: float, after: bool) -> float:
    """Bending moment in N·m from (position, force in kN, couple in N·m) left of the place, or up to and with it."""
    moment = 0.0
    for x, force, couple in loads:
        if x < place or (after and x == place):
            moment += force * (place - x) - couple
    return moment


def _formula(v, ctx):
    rows, a, b = v["loads"], v["first_bearing"], v["second_bearing"]
    if a >= b:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the second bearing is not to the right of the first.",
            hint="Give the positions so that first_bearing is smaller than second_bearing.",
        )
    reactions = {k: _plane(rows, a, b, f"force_{k}", f"couple_{k}") for k in "yz"}
    planes = {}
    for k in "yz":
        near, far = reactions[k]
        planes[k] = [(row["position"], row[f"force_{k}"], row[f"couple_{k}"]) for row in rows]
        planes[k] += [(a, near, 0.0), (b, far, 0.0)]
    best = {"moment": (0.0, a), "torque": (0.0, a), "equivalent": (0.0, a)}
    for place in sorted({a, b, *(row["position"] for row in rows)}):
        for after in (False, True):
            bending = math.hypot(*(_moment(planes[k], place, after) for k in "yz"))
            torque = abs(sum(r["torque"] for r in rows if r["position"] < place or (after and r["position"] == place)))
            for name, value in (
                ("moment", bending),
                ("torque", torque),
                ("equivalent", math.hypot(bending, math.sqrt(0.75) * torque)),
            ):
                if value > best[name][0] * (1.0 + 1e-12):
                    best[name] = (value, place)
    out = {
        "reaction_first_y": reactions["y"][0],
        "reaction_first_z": reactions["z"][0],
        "reaction_second_y": reactions["y"][1],
        "reaction_second_z": reactions["z"][1],
        "reaction_first": math.hypot(reactions["y"][0], reactions["z"][0]),
        "reaction_second": math.hypot(reactions["y"][1], reactions["z"][1]),
        "largest_moment": best["moment"][0],
        "moment_position": best["moment"][1],
        "largest_torque": best["torque"][0],
        "largest_equivalent_moment": best["equivalent"][0],
        "equivalent_position": best["equivalent"][1],
    }
    if v["allowable_stress"] is not None:
        out["required_diameter"] = (32.0 * best["equivalent"][0] * 1e3 / (math.pi * v["allowable_stress"])) ** (
            1.0 / 3.0
        )
    left = sum(row["torque"] for row in rows)
    if abs(left) > 1e-6 * max((abs(row["torque"]) for row in rows), default=0.0):
        ctx.warn("torque_not_balanced", f"The torques do not add up to zero; {left:.4g} N·m is left at the right end.")
    return out


def _signed(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="no such load")


register(
    Calculation(
        id=CALC_ID,
        name="Shaft bearing reactions and bending moments in two planes",
        version="1.0.0",
        summary="Reactions of two bearings and the largest bending moment, torque and equivalent moment of a shaft with gears, "
        "pulleys and overhanging loads in two planes.",
        keywords=(
            "shaft reactions",
            "bearing reactions",
            "shaft bending moment",
            "two plane bending",
            "shaft free body",
            "轴承支反力",
            "轴的弯矩",
            "弯扭合成",
            "两平面弯矩",
        ),
        inputs=(
            Param("first_bearing", "Position of the left bearing along the shaft.", unit="mm", symbol="x_A"),
            Param("second_bearing", "Position of the right bearing.", unit="mm", symbol="x_B"),
            Param(
                "loads",
                "Forces and torques of gears, pulleys and weights, one row per place. Bearings are not listed.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("position", "Position along the shaft.", unit="mm", symbol="x_i"),
                    _signed("force_y", "Force in the y direction.", "kN", "F_yi"),
                    _signed("force_z", "Force in the z direction.", "kN", "F_zi"),
                    _signed(
                        "couple_y",
                        "Couple in the x-y plane, for example axial gear force times pitch radius; positive when it turns "
                        "from x to y.",
                        "N*m",
                        "C_yi",
                    ),
                    _signed("couple_z", "Couple in the x-z plane; positive when it turns from x to z.", "N*m", "C_zi"),
                    _signed("torque", "Torque that is put in here (plus) or taken out (minus).", "N*m", "T_i"),
                ),
            ),
            optional("allowable_stress", "Allowable equivalent stress for a first diameter.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("reaction_first", "Load of the left bearing.", "kN", "R_A"),
            Output("reaction_second", "Load of the right bearing.", "kN", "R_B"),
            Output("reaction_first_y", "Force of the left bearing on the shaft, y direction.", "kN", "R_Ay"),
            Output("reaction_first_z", "Force of the left bearing on the shaft, z direction.", "kN", "R_Az"),
            Output("reaction_second_y", "Force of the right bearing on the shaft, y direction.", "kN", "R_By"),
            Output("reaction_second_z", "Force of the right bearing on the shaft, z direction.", "kN", "R_Bz"),
            Output("largest_moment", "Largest resultant bending moment.", "N*m", "M_max"),
            Output("moment_position", "Position of the largest moment.", "mm", "x_M"),
            Output("largest_torque", "Largest torque in the shaft.", "N*m", "T_max"),
            Output("largest_equivalent_moment", "Largest equivalent moment of bending and torsion.", "N*m", "M_v"),
            Output("equivalent_position", "Position of the largest equivalent moment.", "mm", "x_v"),
            Output("required_diameter", "Diameter of a solid shaft for the allowable stress.", "mm", "d_req"),
        ),
        formulas=(
            "R_By = −Σ(F_yi·(x_i − x_A) + C_yi)/(x_B − x_A)",
            "R_Ay = −ΣF_yi − R_By, z direction in the same way",
            "R_A = √(R_Ay² + R_Az²), R_B = √(R_By² + R_Bz²)",
            "M_y(x) = Σ(F_y·(x − x_i) − C_yi) for all loads and reactions left of x",
            "M(x) = √(M_y² + M_z²), M_v(x) = √(M² + ¾·T(x)²)",
            "d_req = (32·M_v/(π·σ_zul))^(1/3)",
        ),
        assumptions=(
            "The bearings carry forces but no moments; the shaft is statically determinate.",
            "Loads act at points, in the middle of the hub.",
        ),
        limitations=(
            "Axial force in the shaft is not included, only the couple that it makes.",
            "The diameter is a first guess without notches and fatigue; check it with a fatigue calculation.",
            "Shafts on three or more bearings are not covered.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-2006", "mechanical/M-2007", "mechanical/M-2009", "mechanical/M-2101"),
        formula=_formula,
    )
)
