"""mechanical/C-9306 — Soil cement and jet grouted columns in soft ground (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive, zero
from ._treated import PATTERN, SCOPE, depth_gain, replacement

CALC_ID = "mechanical/C-9306"


def _formula(v, ctx):
    d, soil = v["diameter"], v["soil_capacity"]
    served, share = replacement(d, v["pattern"], v["spacing"], v["spacing_2"], CALC_ID)
    area = math.pi * d**2 / 4.0
    mixed = v["method"] != "jet_grouting"
    shaft = math.pi * d * sum(r["shaft_resistance"] * r["thickness"] for r in v["layers"])
    ground = shaft + v["tip_factor"] * v["tip_resistance"] * area
    if ground <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the column has no resistance.", hint="Check layers and tip_resistance."
        )
    length = sum(r["thickness"] for r in v["layers"])
    longest = {"dry_mixing": 15.0, "wet_mixing": 20.0, "jet_grouting": None}[v["method"]]
    if longest is not None and length > longest * (1.0 + 1e-9):
        ctx.warn("too_long", f"This method should not go deeper than {longest:.4g} m.")
    strength = v["cube_strength"] * 1000.0
    gain = depth_gain(v["depth"], v["soil_unit_weight"], CALC_ID)
    lam = v["column_factor"]

    def composite(one: float) -> float:
        return lam * share * one / area + v["soil_factor"] * (1.0 - share) * soil

    if mixed:
        body = v["strength_factor"] * strength * area
        used = min(ground, body)
        needed = ground / (v["strength_factor"] * area)
    else:
        # 4·λ·R/A·(1 + gain/f_spa) = f_cu, with f_spa from R itself, so R is the root of a square equation
        slope, rest = lam * share / area, v["soil_factor"] * (1.0 - share) * soil + gain
        wanted = strength * area / (4.0 * lam)
        half = 0.5 * (rest + gain - slope * wanted)
        body = (math.sqrt(half**2 + slope * wanted * rest) - half) / slope
        used = min(ground, body)
        needed = 4.0 * lam * ground / area * (1.0 + gain / (composite(ground) + gain))
    if body < ground * (1.0 - 1e-9):
        ctx.warn(
            "material_governs",
            f"The column material limits the capacity. The soil would allow {ground:.4g} kN, which needs {needed / 1000.0:.4g} MPa.",
        )
    capacity = composite(used)
    result = {
        "composite_capacity": capacity,
        "corrected_capacity": capacity + gain,
        "column_capacity": used,
        "capacity_from_soil": ground,
        "capacity_from_strength": body,
        "needed_strength": needed / 1000.0,
        "replacement_ratio": share,
        "area_per_column": area / share,
        "modulus_factor": capacity / v["natural_capacity"] if v["natural_capacity"] is not None else capacity / soil,
        "column_length": length,
    }
    if v["pressure"] is not None:
        use = result["utilization"] = 100.0 * v["pressure"] / (capacity + gain)
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "overloaded",
                f"The pressure of {v['pressure']:.4g} kPa is above the capacity of {capacity + gain:.4g} kPa.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soil cement and jet grouted columns in soft ground (JGJ 79)",
        version="1.0.0",
        summary="Capacity of one deep mixed or jet grouted column from the soil and from its own strength, and the capacity of the ground with these columns, to JGJ 79-2012, 7.1.5, 7.1.6, 7.3.3 and 7.4.3.",
        keywords=(
            "soil cement column",
            "deep mixing",
            "jet grouting",
            "composite ground",
            "soil mixing",
            "cement strength",
            "area replacement ratio",
            "JGJ 79",
            "水泥土搅拌桩",
            "旋喷桩",
            "高压旋喷",
            "深层搅拌桩",
            "复合地基承载力",
            "桩身强度折减系数",
            "水泥土试块强度",
            "单桩承载力",
        ),
        inputs=(
            Param(
                "method",
                "How the columns are made. dry_mixing: cement powder. wet_mixing: cement slurry. jet_grouting: high-pressure jet.",
                kind="choice",
                choices=("dry_mixing", "wet_mixing", "jet_grouting"),
            ),
            positive("diameter", "Diameter of the columns.", "m", "d"),
            PATTERN,
            positive("spacing", "Distance between the columns, along the length for a rectangle.", "m", "s"),
            positive("spacing_2", "Distance across, for a rectangle only.", "m", "s_2", False),
            positive(
                "soil_capacity",
                "Characteristic capacity of the soil between the columns. The natural one may be used for mixed columns.",
                "kPa",
                "f_sk",
            ),
            Param(
                "soil_factor",
                "Share of its capacity that the soil reaches. Mixing: 0.1 to 0.4 in mud and very soft soil, 0.4 to 0.8 in other soil.",
                unit="1",
                symbol="β",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "column_factor",
                "Share of its capacity that the column reaches.",
                unit="1",
                symbol="λ",
                hard_min=0.1,
                hard_max=1.0,
                default=1.0,
                default_reason="the value for mixed columns (7.3.3); for jet grouted ones use local records",
            ),
            Param(
                "layers",
                "Soil along the column, one row for each layer.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param(
                        "thickness",
                        "Length of the column in the layer.",
                        unit="m",
                        symbol="l_pi",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "shaft_resistance",
                        "Characteristic shaft resistance of the layer.",
                        unit="kPa",
                        symbol="q_si",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive(
                "tip_resistance",
                "Characteristic capacity of the soil at the tip, without depth correction.",
                "kPa",
                "q_p",
            ),
            Param(
                "tip_factor",
                "Share of the tip resistance that the column reaches. 0.4 to 0.6 for mixed columns.",
                unit="1",
                symbol="α_p",
                hard_min=0.0,
                hard_max=1.0,
                default=0.4,
                default_reason="the lower end for mixed columns (7.3.3)",
            ),
            positive(
                "cube_strength",
                "Mean strength of cubes. Mixing: 70.7 mm cubes after 90 days. Jet grouting: 150 mm cubes after 28 days.",
                "MPa",
                "f_cu",
            ),
            Param(
                "strength_factor",
                "Factor on the cube strength of mixed columns: 0.20 to 0.25 dry, 0.25 wet.",
                unit="1",
                symbol="η_c",
                hard_min=0.05,
                hard_max=0.25,
                default=0.2,
                default_reason="the lower end for dry mixing, on the safe side for wet mixing",
            ),
            zero(
                "depth",
                "Depth of the base below the ground.",
                "m",
                "d_b",
                "the gain from the depth is left out, on the safe side",
            ),
            positive(
                "soil_unit_weight",
                "Mean unit weight of the soil above the base, below water the effective one.",
                "kN/m**3",
                "γ_m",
                False,
            ),
            positive(
                "natural_capacity",
                "Capacity of the natural soil below the base, for the modulus factor. Leave out when it equals soil_capacity.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "pressure",
                "Mean pressure below the base, characteristic combination, for the check.",
                "kPa",
                "p_k",
                False,
            ),
        ),
        outputs=(
            Output("composite_capacity", "Capacity of the ground with columns.", "kPa", "f_spk"),
            Output("corrected_capacity", "The same with the gain from the depth of the base.", "kPa", "f_spa"),
            Output("column_capacity", "Capacity of one column.", "kN", "R_a"),
            Output("capacity_from_soil", "Capacity of one column from shaft and tip.", "kN", "R_s"),
            Output("capacity_from_strength", "Capacity of one column from its strength.", "kN", "R_m"),
            Output("needed_strength", "Cube strength that uses the soil fully.", "MPa", "f_n"),
            Output("replacement_ratio", "Share of the area that the columns take.", "1", "m"),
            Output("area_per_column", "Area that one column serves.", "m**2", "A_e"),
            Output("modulus_factor", "Factor on the modulus of the soil for the settlement.", "1", "ζ"),
            Output("column_length", "Length of the column.", "m", "L_p"),
            Output("utilization", "Pressure over the corrected capacity.", "percent", "η"),
        ),
        formulas=(
            "m = d²/d_e², d_e = 1.05·s triangle, 1.13·s square, 1.13·√(s·s_2) rectangle",
            "A_p = π·d²/4, A_e = A_p/m",
            "R_s = π·d·Σ(q_si·l_pi) + α_p·q_p·A_p",
            "mixing: R_m = η_c·f_cu·A_p",
            "jet grouting: f_cu = 4·λ·R_m/A_p·[1 + γ_m·(d_b − 0.5 m)/f_spa]",
            "R_a = min(R_s, R_m)",
            "f_spk = λ·m·R_a/A_p + β·(1 − m)·f_sk, f_spa = f_spk + γ_m·(d_b − 0.5 m)",
            "ζ = f_spk/f_ak",
        ),
        assumptions=(
            "For jet grouting f_spa belongs to the same column capacity R_m, so R_m is solved from a square equation.",
        ),
        limitations=(
            SCOPE,
            "A single foundation needs at least four columns.",
            "Put a cushion of 200 to 300 mm on mixed columns below a stiff foundation, and of 150 to 300 mm on jet grouted ones.",
            "In peat, organic soil, plastic clay with a plasticity index above 25 and aggressive water, tests decide if soil cement works at all.",
            "Check a weak layer below the columns with C-2105, and the settlement with C-9304.",
        ),
        sources=(
            jgj79(
                "7.1.5 to 7.1.8, 7.3.3, 7.4.3",
                "Capacity of the ground and of one column, and the strength of soil cement.",
            ),
        ),
        related=(
            "mechanical/C-9303",
            "mechanical/C-9302",
            "mechanical/C-9304",
            "mechanical/C-9305",
        ),
        formula=_formula,
    )
)
