"""mechanical/L-8305 — seismic coefficient, base shear and storey forces to IS 1893 (Part 1):2002."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._in_codes import indian, warn_edition

CALC_ID = "mechanical/L-8305"

ZONES = {"II": 0.10, "III": 0.16, "IV": 0.24, "V": 0.36}
# soil: end of the plateau (s) and numerator of the falling branch, 6.4.5
SOILS = {"rock_or_hard": (0.40, 1.00), "medium": (0.55, 1.36), "soft": (0.67, 1.67)}


def response_acceleration(period, soil):
    """Sa/g for 5 % damping."""
    corner, numerator = SOILS[soil]
    if period <= 0.10:
        return 1.0 + 15.0 * period
    return 2.5 if period <= corner else numerator / period


def _formula(v, ctx):
    rows = v["floors"]
    heights = [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError("invalid_value", f"{CALC_ID}: floor heights must rise from the base upwards.", hint="List the floors from the bottom.")  # fmt: skip
    if v["importance_factor"] > v["response_reduction"]:
        raise CalcError("invalid_value", f"{CALC_ID}: I/R must not be greater than 1.", hint="Take R at least as large as I (6.4.2).")  # fmt: skip
    period, h = v["period"], v["building_height"] or heights[-1]
    if period is None:
        if v["frame"] == "rc_moment_frame":
            period = 0.075 * h**0.75
        elif v["frame"] == "steel_moment_frame":
            period = 0.085 * h**0.75
        else:
            if v["base_dimension"] is None:
                raise CalcError("missing_input", f"{CALC_ID}: this kind of building needs base_dimension.", hint="Plan length at the plinth in the direction of the force, or give period.")  # fmt: skip
            period = 0.09 * h / v["base_dimension"] ** 0.5
    if period > 4.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the response curve ends at 4 s.", hint="A longer period needs a dynamic analysis with a site spectrum.")  # fmt: skip
    zone = ZONES[v["zone"]]
    spectral = response_acceleration(period, v["soil"]) * v["damping_factor"]
    coefficient = zone / 2.0 * v["importance_factor"] / v["response_reduction"] * spectral
    if period < 0.1 and coefficient < zone / 2.0:
        ctx.warn("minimum_coefficient", "Below 0.1 s the coefficient is not less than Z/2 (6.4.2).")
        coefficient = zone / 2.0
    weight = sum(r["weight"] for r in rows)
    shear = coefficient * weight
    moment = sum(r["weight"] * r["height"] ** 2 for r in rows)
    forces = [shear * r["weight"] * r["height"] ** 2 / moment for r in rows]
    k = int(v["floor"]) if v["floor"] is not None else len(rows)
    if k > len(rows):
        raise CalcError("invalid_value", f"{CALC_ID}: floor {k} is above the top floor {len(rows)}.", hint="floor counts the rows from 1 at the bottom.")  # fmt: skip
    ctx.warn("floor_forces", "Lateral forces from the bottom: " + "; ".join(f"{f:.4g} kN" for f in forces) + ".")
    warn_edition(ctx, "IS 1893 (Part 1):2002")
    return {
        "base_shear": shear,
        "horizontal_coefficient": coefficient,
        "spectral_coefficient": spectral,
        "period": period,
        "seismic_weight": weight,
        "floor_force": forces[k - 1],
        "floor_shear": sum(forces[k - 1 :]),
        "vertical_coefficient": 2.0 / 3.0 * coefficient,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Base shear and storey forces (IS 1893 Part 1:2002)",
        version="1.0.0",
        summary="Design horizontal seismic coefficient, base shear and lateral floor forces of a building in India by the static method of IS 1893 (Part 1):2002, with the approximate period.",
        keywords=(
            "IS 1893",
            "Indian seismic code",
            "seismic coefficient method India",
            "zone factor Z",
            "response reduction factor R",
            "average response acceleration coefficient",
            "印度地震作用",
            "印度规范 IS 1893",
            "地震分区系数",
            "响应折减系数",
        ),
        inputs=(
            Param("zone", "Seismic zone of the site.", kind="choice", choices=("II", "III", "IV", "V")),
            Param(
                "soil",
                "Type of the soil under the foundation.",
                kind="choice",
                choices=("rock_or_hard", "medium", "soft"),
            ),
            Param(
                "response_reduction",
                "Response reduction factor of the lateral load system, from Table 7 of the code.",
                symbol="R",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "floors",
                "Floors from the bottom to the roof.",
                kind="table",
                fields=(
                    Param(
                        "weight",
                        "Seismic weight of the floor: dead load and the part of the imposed load that counts.",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height", "Height of the floor above the base.", unit="m", hard_min=0.0, hard_min_exclusive=True
                    ),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "importance_factor",
                "Importance factor: 1.5 for important service and community buildings, 1.0 for others.",
                symbol="I",
                default=1.0,
                default_reason="Other buildings.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "frame",
                "Kind of building for the approximate period; frames with brick infill belong to other.",
                kind="choice",
                choices=("rc_moment_frame", "steel_moment_frame", "other"),
                default="other",
                default_reason="Infilled frames and all other buildings.",
            ),
            Param(
                "base_dimension",
                "Plan length of the building at the plinth in the direction of the force.",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_height",
                "Height for the approximate period, if it is not the top floor height.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "period",
                "Fundamental period, if known.",
                unit="s",
                symbol="T_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "damping_factor",
                "Factor for damping other than 5 %, from Table 3 of the code.",
                symbol="k_ζ",
                default=1.0,
                default_reason="5 % damping.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.2,
            ),
            Param(
                "floor",
                "Floor, counted from 1 at the bottom, whose force and shear are wanted.",
                symbol="i",
                required=False,
                whole=True,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("base_shear", "Design base shear.", "kN", "V_B"),
            Output("horizontal_coefficient", "Design horizontal seismic coefficient.", "1", "A_h"),
            Output("spectral_coefficient", "Response acceleration coefficient with the damping factor.", "1", "S_a/g"),
            Output("period", "Fundamental period used.", "s", "T_a"),
            Output("seismic_weight", "Seismic weight of the building.", "kN", "W"),
            Output("floor_force", "Lateral force at the chosen floor, or at the top.", "kN", "Q_i"),
            Output("floor_shear", "Shear below the chosen floor, or below the top.", "kN", "V_i"),
            Output(
                "vertical_coefficient", "Vertical seismic coefficient, two thirds of the horizontal one.", "1", "A_v"
            ),
        ),
        formulas=(
            "A_h = (Z / 2) (I / R) (S_a / g), A_v = 2/3 A_h",
            "S_a/g = 1 + 15 T (T ≤ 0.1 s), 2.5 on the plateau, then 1.00/T, 1.36/T or 1.67/T",
            "T_a = 0.075 h^0.75 (RC frame), 0.085 h^0.75 (steel frame), 0.09 h / √d (other)",
            "V_B = A_h W",
            "Q_i = V_B W_i h_i² / Σ W_j h_j²",
        ),
        assumptions=(
            "Floors are rigid diaphragms and the building is regular enough for the static method.",
            "Z is 0.10, 0.16, 0.24 and 0.36 for zones II, III, IV and V; the plateau ends at 0.40, 0.55 and 0.67 s for hard, medium and soft soil.",
        ),
        limitations=(
            "The code has a later edition with other rules; the values here are those of 2002.",
            "Torsion, drift, soft storeys and the limits of the static method are not checked.",
            "Table 7 with the factors R is not included.",
        ),
        sources=(
            indian(
                "IS 1893 (Part 1):2002, Criteria for earthquake resistant design of structures, Part 1 General provisions and buildings",
                "6.4.2, 6.4.5, 7.5.3, 7.6, 7.7.1, Table 2, Table 6",
                "Seismic coefficient, response curves, base shear, approximate periods and distribution over the height.",
            ),
        ),
        related=(
            "mechanical/L-6104",
            "mechanical/L-7104",
            "mechanical/L-8101",
        ),
        formula=_formula,
    )
)
