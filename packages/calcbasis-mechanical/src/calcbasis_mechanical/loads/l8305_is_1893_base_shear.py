"""mechanical/L-8305 — seismic coefficient, base shear and storey forces to IS 1893 (Part 1):2016."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._in_codes import indian

CALC_ID = "mechanical/L-8305"

ZONES = {"II": 0.10, "III": 0.16, "IV": 0.24, "V": 0.36}
MINIMUM = {"II": 0.007, "III": 0.011, "IV": 0.016, "V": 0.024}  # Table 7
FRAMES = {"rc_moment_frame": 0.075, "composite_moment_frame": 0.080, "steel_moment_frame": 0.085}
# soil: end of the plateau (s) and numerator of the falling branch, 6.4.2 a)
SOILS = {"rock_or_hard": (0.40, 1.00), "medium": (0.55, 1.36), "soft": (0.67, 1.67)}


def response_acceleration(period, soil):
    """Sa/g for the equivalent static method, 5 % damping."""
    corner, numerator = SOILS[soil]
    if period <= corner:
        return 2.5
    return numerator / min(period, 4.0)


def wall_period(walls, h, d):
    """7.6.2 b) with the limits of 7.6.2.1 (amendment 2) for buildings with RC structural walls."""
    area = sum(w["area"] * (0.2 + min(w["length"] / h, 0.9) ** 2) for w in walls)
    bare = 0.075 * h**0.75
    return min(max(bare / area**0.5, 0.09 * h / d**0.5), bare)


def _formula(v, ctx):
    rows = v["floors"]
    heights = [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError("invalid_value", f"{CALC_ID}: floor heights must rise from the base upwards.", hint="List the floors from the bottom.")  # fmt: skip
    period, h = v["period"], v["building_height"] or heights[-1]
    if period is None:
        if v["frame"] in FRAMES:
            period = FRAMES[v["frame"]] * h**0.75
        else:
            if v["base_dimension"] is None:
                raise CalcError("missing_input", f"{CALC_ID}: this kind of building needs base_dimension.", hint="Plan length at the plinth in the direction of the force, or give period.")  # fmt: skip
            if v["frame"] == "rc_structural_walls":
                if not v["walls"]:
                    raise CalcError("missing_input", f"{CALC_ID}: a building with RC structural walls needs walls.", hint="List area and length of the walls of the first storey in the direction of the force, or give period.")  # fmt: skip
                period = wall_period(v["walls"], h, v["base_dimension"])
            else:
                period = 0.09 * h / v["base_dimension"] ** 0.5
    if period > 6.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the design spectrum ends at 6 s.", hint="A longer period needs a dynamic analysis with a site spectrum.")  # fmt: skip
    zone = ZONES[v["zone"]]
    spectral = response_acceleration(period, v["soil"])
    factor = zone / 2.0 * v["importance_factor"] / v["response_reduction"]
    coefficient = factor * spectral
    if coefficient < MINIMUM[v["zone"]]:
        coefficient = MINIMUM[v["zone"]]
        ctx.warn("minimum_force", f"The base shear is raised to the least value of {100.0 * coefficient:.2g} % of the seismic weight (7.2.2, Table 7).")  # fmt: skip
    if v["zone"] != "II" or h >= 15.0:
        ctx.warn("dynamic_analysis", "The code allows the static method alone only for regular buildings lower than 15 m in zone II (7.6, 7.7.1). Here a dynamic analysis is needed; this base shear is then the lower bound for scaling its forces (7.7.3).")  # fmt: skip
    elif period >= 0.4:
        ctx.warn("period_above_static_limit", f"The period is {period:.3g} s. The code allows the equivalent static method for regular buildings with an approximate period below 0.4 s (6.4.3). Here a dynamic analysis is the way to go.")  # fmt: skip
    weight = sum(r["weight"] for r in rows)
    shear = coefficient * weight
    moment = sum(r["weight"] * r["height"] ** 2 for r in rows)
    forces = [shear * r["weight"] * r["height"] ** 2 / moment for r in rows]
    k = int(v["floor"]) if v["floor"] is not None else len(rows)
    if k > len(rows):
        raise CalcError("invalid_value", f"{CALC_ID}: floor {k} is above the top floor {len(rows)}.", hint="floor counts the rows from 1 at the bottom.")  # fmt: skip
    ctx.warn("floor_forces", "Lateral forces from the bottom: " + "; ".join(f"{f:.4g} kN" for f in forces) + ".")
    return {
        "base_shear": shear,
        "horizontal_coefficient": coefficient,
        "spectral_coefficient": spectral,
        "period": period,
        "seismic_weight": weight,
        "floor_force": forces[k - 1],
        "floor_shear": sum(forces[k - 1 :]),
        "vertical_coefficient": 2.0 / 3.0 * 2.5 * factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Base shear and storey forces (IS 1893 Part 1:2016)",
        version="2.1.0",
        summary="Design horizontal seismic coefficient, base shear and lateral floor forces of a building in India by the equivalent static method of IS 1893 (Part 1):2016, with the approximate period and the least design force.",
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
                "Response reduction factor of the lateral load system, from Table 9 of the code.",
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
                "Importance factor: 1.5 for important service and community buildings, 1.2 for residential or commercial buildings with more than 200 occupants, 1.0 for others.",
                symbol="I",
                default=1.0,
                default_reason="All other buildings (Table 8).",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "frame",
                "Kind of building for the approximate period; frames with masonry infill belong to other.",
                kind="choice",
                choices=(
                    "rc_moment_frame",
                    "composite_moment_frame",
                    "steel_moment_frame",
                    "rc_structural_walls",
                    "other",
                ),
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
                "walls",
                "Structural walls of the first storey in the direction of the force, for frame = rc_structural_walls.",
                kind="table",
                fields=(
                    Param(
                        "area",
                        "Effective cross-sectional area of the wall.",
                        unit="m^2",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "length",
                        "Length of the wall in the direction of the force.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                required=False,
                min_rows=1,
                max_rows=60,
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
            Output(
                "horizontal_coefficient",
                "Design horizontal seismic coefficient, not less than the value of Table 7.",
                "1",
                "A_h",
            ),
            Output("spectral_coefficient", "Design acceleration coefficient for 5 % damping.", "1", "S_a/g"),
            Output("period", "Fundamental period used.", "s", "T_a"),
            Output("seismic_weight", "Seismic weight of the building.", "kN", "W"),
            Output("floor_force", "Lateral force at the chosen floor, or at the top.", "kN", "Q_i"),
            Output("floor_shear", "Shear below the chosen floor, or below the top.", "kN", "V_i"),
            Output("vertical_coefficient", "Vertical seismic coefficient.", "1", "A_v"),
        ),
        formulas=(
            "A_h = (Z / 2) (I / R) (S_a / g) ≥ ρ, A_v = (2/3) (Z / 2) (I / R) · 2.5",
            "S_a/g = 2.5 on the plateau from T = 0, then 1.00/T, 1.36/T or 1.67/T up to 4 s, then constant",
            "T_a = 0.075 h^0.75 (RC frame), 0.080 h^0.75 (composite frame), 0.085 h^0.75 (steel frame), 0.09 h / √d (other)",
            "RC walls: T_a = 0.075 h^0.75 / √A_w, not below 0.09 h / √d and not above 0.075 h^0.75; A_w = Σ A_wi [0.2 + (L_wi / h)²], L_wi / h ≤ 0.9",
            "V_B = A_h W",
            "Q_i = V_B W_i h_i² / Σ W_j h_j²",
        ),
        assumptions=(
            "Floors are rigid diaphragms and the building is regular (Tables 5 and 6 of the code).",
            "Z is 0.10, 0.16, 0.24 and 0.36 for zones II, III, IV and V; the plateau ends at 0.40, 0.55 and 0.67 s for hard, medium and soft soil.",
            "The least coefficient ρ is 0.7, 1.1, 1.6 and 2.4 % for zones II, III, IV and V. When it governs, the floor forces are raised with it.",
            "Damping is 5 % for every building, whatever its material (7.2.4).",
        ),
        limitations=(
            "A 2025 edition was published and withdrawn again; the 2016 edition is the one in force.",
            "The code allows the static method alone only for regular buildings lower than 15 m in zone II (7.6, 7.7.1) with an approximate period below 0.4 s (6.4.3). Outside zone II, or from 15 m, a dynamic analysis is required: a warning says so, and the base shear from here is then only the lower bound for scaling its forces (7.7.3).",
            "Whether the building is regular is not checked, nor are torsion, drift and soft storeys.",
            "Table 9 with the factors R is not included.",
        ),
        sources=(
            indian(
                "IS 1893 (Part 1):2016, Criteria for earthquake resistant design of structures, Part 1 General provisions and buildings, with amendments 1 (2017) and 2 (2020)",
                "6.4.2, 6.4.3, 6.4.6, 7.2.1 to 7.2.6, 7.6, 7.7.1, 7.7.3, Tables 3, 7 and 8",
                "Seismic coefficients, design spectrum, least design force, importance factor, approximate periods, base shear and distribution over the height.",
                year=2016,
                url="https://archive.org/details/gov.in.is.1893.1.2016",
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
