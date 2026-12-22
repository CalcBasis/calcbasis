"""mechanical/M-2113 — correction masses in two planes for a rigid rotor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-2113"
STATICS = Source(
    title="Unbalances of a rigid rotor carried to two planes",
    license_status="own_derivation",
    note="The centrifugal forces of all unbalances have a resultant force and a resultant moment. Two correction unbalances cancel both when "
    "U_A = −Σ U_i·(z_B − z_i)/(z_B − z_A) and U_B = −Σ U_i·(z_i − z_A)/(z_B − z_A), added as vectors. The bearing forces follow alike.",
)


def _place(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required)


def _share(rows, first: float, second: float) -> tuple[complex, complex]:
    """Vector sums carried to two planes at first and second."""
    left = right = 0j
    for place, vector in rows:
        right += vector * (place - first) / (second - first)
        left += vector * (second - place) / (second - first)
    return left, right


def _angle(vector: complex) -> float:
    return math.degrees(math.atan2(vector.imag, vector.real)) % 360.0


def _formula(v, ctx):
    a, b = v["plane_a"], v["plane_b"]
    if a == b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both correction planes are at the same place.",
            hint="Two planes some distance apart are needed to cancel a moment.",
        )
    rows = []
    for row in v["unbalances"]:
        turn = math.radians(row["angle"])
        size = row["mass"] * row["radius"]
        rows.append((row["position"], size * complex(math.cos(turn), math.sin(turn))))
    left, right = _share(rows, a, b)
    fix_a, fix_b = -left, -right
    scale = sum(abs(u) for _, u in rows)
    total = sum(u for _, u in rows)
    middle = sum(p * abs(u) for p, u in rows) / scale if scale else 0.0
    out = {
        "correction_a": abs(fix_a),
        "correction_b": abs(fix_b),
        "correction_mass_a": abs(fix_a) / v["radius_a"],
        "correction_mass_b": abs(fix_b) / v["radius_b"],
        "static_unbalance": abs(total),
    }
    if abs(fix_a) > 1e-9 * scale:
        out["angle_a"] = _angle(fix_a)
    if abs(fix_b) > 1e-9 * scale:
        out["angle_b"] = _angle(fix_b)
    places = (v["bearing_1"], v["bearing_2"])
    if None not in places:
        if places[0] == places[1]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: both bearings are at the same place.",
                hint="Give the two bearing positions along the shaft.",
            )
        if v["speed"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the speed is needed for the bearing forces.",
                hint="Give speed, or leave out the bearing positions.",
            )
        omega = 2.0 * math.pi * v["speed"] / 60.0
        one, two = _share(rows, *places)
        out["bearing_force_1"] = abs(one) * 1e-6 * omega**2
        out["bearing_force_2"] = abs(two) * 1e-6 * omega**2
    if v["permissible_unbalance"] is not None:
        out["utilization"] = 100.0 * max(abs(fix_a), abs(fix_b)) / v["permissible_unbalance"]
        if out["utilization"] <= 100.0:
            ctx.warn("already_balanced", "Both planes are within the permissible unbalance. No correction is needed.")
    if not min(a, b) <= middle <= max(a, b):
        ctx.warn(
            "planes_beside",
            "The unbalance lies outside the two planes. One correction is then larger than the unbalance itself.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-plane balancing: correction masses of a rigid rotor",
        version="1.0.0",
        summary="Masses and angles in two planes that balance a rotor with known unbalances, for example crank webs, keys or eccentric parts, "
        "and the bearing forces before balancing.",
        keywords=(
            "two-plane balancing",
            "dynamic balancing",
            "correction mass",
            "balance weights angle",
            "couple unbalance",
            "rotating unbalance",
            "crankshaft counterweight",
            "双面平衡",
            "动平衡",
            "校正质量",
            "配重角度",
            "不平衡量分配",
            "平衡块",
            "转子平衡",
        ),
        inputs=(
            Param(
                "unbalances",
                "Unbalanced masses, one row each.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("mass", "Unbalanced mass.", "g", "m_i"),
                    positive("radius", "Distance of its centre of gravity from the axis.", "mm", "r_i"),
                    Param("angle", "Angle around the axis.", unit="deg", symbol="φ_i"),
                    _place("position", "Position along the axis.", "z_i"),
                ),
            ),
            _place("plane_a", "Position of correction plane A.", "z_A"),
            _place("plane_b", "Position of correction plane B.", "z_B"),
            positive("radius_a", "Radius at which mass is added in plane A.", "mm", "r_A"),
            positive("radius_b", "Radius at which mass is added in plane B.", "mm", "r_B"),
            _place("bearing_1", "Position of the first bearing.", "z_1", required=False),
            _place("bearing_2", "Position of the second bearing.", "z_2", required=False),
            optional("speed", "Speed, for the bearing forces.", "rpm", "n"),
            optional("permissible_unbalance", "Permissible residual unbalance in each plane.", "g*mm", "U_zul"),
        ),
        outputs=(
            Output("correction_mass_a", "Mass to add in plane A.", "g", "m_A"),
            Output("angle_a", "Angle of this mass. To remove material instead, go to the opposite side.", "deg", "φ_A"),
            Output("correction_mass_b", "Mass to add in plane B.", "g", "m_B"),
            Output("angle_b", "Angle of this mass.", "deg", "φ_B"),
            Output("correction_a", "Correction unbalance in plane A.", "g*mm", "U_A"),
            Output("correction_b", "Correction unbalance in plane B.", "g*mm", "U_B"),
            Output("static_unbalance", "Sum of the unbalances as vectors.", "g*mm", "U_s"),
            Output("bearing_force_1", "Rotating force on bearing 1 before balancing.", "N", "F_1"),
            Output("bearing_force_2", "Rotating force on bearing 2 before balancing.", "N", "F_2"),
            Output("utilization", "Larger unbalance over the permissible one.", "percent", "U"),
        ),
        formulas=(
            "U_i = m_i·r_i as a vector at the angle φ_i",
            "U_A = −Σ U_i·(z_B − z_i)/(z_B − z_A), U_B = −Σ U_i·(z_i − z_A)/(z_B − z_A)",
            "m_A = |U_A|/r_A, m_B = |U_B|/r_B, U_s = |Σ U_i|",
            "F_1 = |Σ U_i·(z_2 − z_i)/(z_2 − z_1)|·ω², F_2 = |Σ U_i·(z_i − z_1)/(z_2 − z_1)|·ω²",
            "ω = 2·π·n, U = max(|U_A|, |U_B|)/U_zul",
        ),
        assumptions=("The rotor is rigid: it runs well below its first bending critical speed.",),
        limitations=(
            "The grades of ISO 21940-11 are not included; enter the permissible unbalance per plane.",
            "Unknown unbalances have to be measured on a balancing machine first.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-2104", "mechanical/M-8105"),
        formula=_formula,
    )
)
