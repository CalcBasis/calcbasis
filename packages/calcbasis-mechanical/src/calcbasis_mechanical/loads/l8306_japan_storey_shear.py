"""mechanical/L-8306 — seismic storey shear coefficients in Japan, Building Standard Law Enforcement Order Article 88."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-8306"
CORNER = {"type_1_hard": 0.4, "type_2_normal": 0.6, "type_3_soft": 0.8}  # T_c in s


def vibration_factor(period: float, corner: float) -> float:
    if period < corner:
        return 1.0
    if period < 2.0 * corner:
        return 1.0 - 0.2 * (period / corner - 1.0) ** 2
    return 1.6 * corner / period


def distribution_factor(share: float, period: float) -> float:
    return 1.0 + (1.0 / sqrt(share) - share) * 2.0 * period / (1.0 + 3.0 * period)


def _formula(v, ctx):
    rows = v["floors"]
    weights, heights = [r["weight"] for r in rows], [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights[:-1], heights[1:], strict=True)):
        raise CalcError("invalid_value", f"{CALC_ID}: the floor heights must rise from the ground upwards.", hint="List the floors from the bottom.")  # fmt: skip
    chosen = 1 if v["storey"] is None else int(v["storey"])
    if chosen > len(rows):
        raise CalcError("invalid_value", f"{CALC_ID}: storey {chosen} is above the top storey {len(rows)}.", hint="storey counts the rows from 1 at the bottom.")  # fmt: skip
    height = v["building_height"] or heights[-1]
    period = v["period"] or height * (0.02 + 0.01 * v["steel_wood_ratio"])
    factor = vibration_factor(period, CORNER[v["ground_type"]])
    total = sum(weights)
    carried = [sum(weights[k:]) for k in range(len(rows))]
    base = v["zone_factor"] * factor * v["standard_shear_coefficient"]
    spread = [distribution_factor(w / total, period) for w in carried]
    shears = [base * a * w for a, w in zip(spread, carried, strict=True)]
    forces = [q - above for q, above in zip(shears, [*shears[1:], 0.0], strict=True)]
    levels = [0.0, *heights[:-1]]
    k = chosen - 1
    moment = sum(q * (top - low) for q, top, low in zip(shears[k:], heights[k:], levels[k:], strict=True))
    ctx.warn(
        "storey_values",
        "From the bottom, C_i and Q_i: "
        + "; ".join(f"{base * a:.4g}, {q:.4g} kN" for a, q in zip(spread, shears, strict=True))
        + ".",  # fmt: skip
    )
    out = {
        "storey_shear": shears[k],
        "storey_shear_coefficient": base * spread[k],
        "base_shear": shears[0],
        "floor_force": forces[k],
        "storey_moment": moment,
        "period": period,
        "vibration_factor": factor,
        "distribution_factor": spread[k],
        "weight_ratio": carried[k] / total,
        "total_weight": total,
    }
    if v["basement_depth"] is not None:
        out["basement_coefficient"] = 0.1 * (1.0 - min(v["basement_depth"], 20.0) / 40.0) * v["zone_factor"]
        if v["basement_weight"] is not None:
            out["basement_force"] = out["basement_coefficient"] * v["basement_weight"]
    elif v["basement_weight"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: basement_weight needs basement_depth.", hint="Give the depth of that part below the ground.")  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic storey shear (Building Standard Law, Japan)",
        version="1.0.0",
        summary="Storey shear coefficients C_i = Z R_t A_i C_0, storey shears and floor forces of a building in Japan by Article 88 of the Enforcement Order of the Building Standard Law, with the seismic coefficient of basements.",
        keywords=(
            "Building Standard Law Japan seismic",
            "Ci Z Rt Ai Co",
            "Ai distribution",
            "story shear coefficient Japan",
            "vibration characteristic coefficient Rt",
            "standard shear coefficient C0 0.2",
            "日本地震作用",
            "日本建筑基准法",
            "地震层剪力系数",
            "Ai 分布",
        ),
        inputs=(
            Param(
                "ground_type",
                "Ground under the foundation: type 1 rock or hard gravel, type 3 deep soft alluvium or recent fill, type 2 all others.",
                kind="choice",
                choices=tuple(CORNER),
            ),
            Param(
                "floors",
                "Floors above the ground from the bottom to the roof; row 1 is the floor carried by the first storey.",
                kind="table",
                fields=(
                    Param(
                        "weight",
                        "Dead and live load of the floor, with snow in heavy snow areas.",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of the floor above the ground.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=80,
            ),
            Param(
                "zone_factor",
                "Earthquake region coefficient of the place, 0.7 to 1.0.",
                symbol="Z",
                default=1.0,
                default_reason="The largest value; it holds for most of the country.",
                hard_min=0.7,
                hard_max=1.0,
            ),
            Param(
                "standard_shear_coefficient",
                "Standard shear coefficient: 0.2 for allowable stresses, 0.3 for timber on very soft ground, 1.0 for the required ultimate strength.",
                symbol="C_0",
                default=0.2,
                default_reason="Least value for allowable stresses and storey drift.",
                hard_min=0.2,
                hard_max=2.0,
            ),
            Param(
                "steel_wood_ratio",
                "Share of the height in storeys whose columns and beams are mainly steel or timber: 1 for a steel building, 0 for concrete.",
                symbol="α",
                default=0.0,
                default_reason="Concrete building; gives the shortest period.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "building_height",
                "Height for the period, if it is not the top floor height.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "period",
                "First natural period, if known. Left out, h (0.02 + 0.01 α).",
                unit="s",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "storey",
                "Storey, counted from 1 at the ground, whose values are wanted. Left out, the first.",
                symbol="i",
                required=False,
                whole=True,
                hard_min=1.0,
            ),
            Param(
                "basement_depth",
                "Depth of a basement part below the ground, for its seismic coefficient.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "basement_weight",
                "Dead and live load of that basement part.",
                unit="kN",
                symbol="W_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("storey_shear", "Shear of the chosen storey.", "kN", "Q_i"),
            Output("storey_shear_coefficient", "Shear coefficient of the chosen storey.", "1", "C_i"),
            Output("base_shear", "Shear of the first storey.", "kN", "Q_1"),
            Output("floor_force", "Force at the floor above the chosen storey.", "kN", "P_i"),
            Output("storey_moment", "Overturning moment at the foot of the chosen storey.", "kN*m", "M_i"),
            Output("period", "Period used.", "s", "T"),
            Output("vibration_factor", "Vibration characteristic coefficient.", "1", "R_t"),
            Output("distribution_factor", "Distribution factor of the chosen storey.", "1", "A_i"),
            Output(
                "basement_coefficient", "Seismic coefficient at the basement depth, when a depth is given.", "1", "k"
            ),
            Output("basement_force", "Earthquake force on the basement part, when its weight is given.", "kN", "P_B"),
            Output("weight_ratio", "Weight carried by the storey over the total weight.", "1", "α_i", True),
            Output("total_weight", "Weight above the ground.", "kN", "W", True),
        ),
        formulas=(
            "Q_i = C_i Σ W_j (j ≥ i), C_i = Z R_t A_i C_0",
            "T = h (0.02 + 0.01 α)",
            "R_t = 1 (T < T_c), 1 − 0.2 (T/T_c − 1)² (T < 2 T_c), 1.6 T_c / T",
            "A_i = 1 + (1/√α_i − α_i) 2 T / (1 + 3 T)",
            "P_i = Q_i − Q_{i+1}",
            "k = 0.1 (1 − H/40) Z, H ≤ 20 m",
        ),
        assumptions=(
            "T_c is 0.4, 0.6 and 0.8 s for ground types 1, 2 and 3.",
            "The forces act at the floors, so the moment is the sum of the storey shears times the storey heights.",
        ),
        limitations=(
            "Penthouses, water tanks and other parts on the roof follow separate rules.",
            "The factors for the required ultimate strength, D_s and F_es, are not applied.",
            "The map of the region coefficient Z is not included.",
            "R_t from a special survey, not less than 3/4 of this value, is not covered.",
        ),
        sources=(
            Source(
                title="Building Standard Law Enforcement Order, Article 88, with commentary (Japan, 2024 text)",
                publisher="Building Research Institute, IISEE, worldwide list of seismic codes",
                license_status="method_cited",
                section="5.5, Article 88 and explanations (1) to (4)",
                note="Storey shear coefficient, period, ground types, distribution over the height and basements. Read from the English text at iisee.kenken.go.jp.",
            ),
        ),
        related=("mechanical/L-6104", "mechanical/L-7104", "mechanical/L-8101", "mechanical/L-8305"),
        formula=_formula,
    )
)
