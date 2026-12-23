"""mechanical/C-3204 — Consolidation with vertical drains (sand drains, PVD)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drains import ALPHA, diameter_ratio, radial_rate, spacing_factor, vertical_rate
from ._gb import is15284_2, jgj79, positive

CALC_ID = "mechanical/C-3204"
SCOPE = "Follows JGJ 79-2012. The standard asks for measured settlement and pore pressure during preloading."
PATTERNS = {"triangle": 1.05, "square": 1.13}


def _formula(v, ctx):
    if v["drain_width"] is not None and v["drain_thickness"] is not None and v["drain_diameter"] is None:
        drain = 2.0 * (v["drain_width"] + v["drain_thickness"]) / math.pi / 1000.0
    elif v["drain_diameter"] is not None and v["drain_width"] is None and v["drain_thickness"] is None:
        drain = v["drain_diameter"] / 1000.0
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give drain_diameter, or drain_width and drain_thickness.",
            hint="The two sizes of a band drain are turned into a diameter. Do not give both kinds.",
        )
    served = PATTERNS[v["pattern"]] * v["spacing"]
    n = diameter_ratio(served, drain, CALC_ID)
    s, ratio = v["smear_ratio"], v["permeability_ratio"]
    if s >= n:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smear zones overlap.",
            hint="smear_ratio must be below the ratio of the served diameter to the drain diameter.",
        )
    plain = math.log(n) - 0.75 if n >= 15.0 else spacing_factor(n)
    smear = (ratio - 1.0) * math.log(s)
    resistance = 0.0
    well = (v["drain_length"], v["soil_permeability"], v["drain_capacity"])
    if any(x is not None for x in well):
        if any(x is None for x in well):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: drain_length, soil_permeability and drain_capacity go together.",
                hint="Leave all three out to neglect the well resistance.",
            )
        resistance = math.pi**2 * well[0] ** 2 / 4.0 * well[1] / well[2]
    else:
        ctx.warn(
            "no_well_resistance",
            "The resistance of the drain itself is not counted. It matters for long drains with a small discharge capacity.",
        )
    factor = plain + smear + resistance
    speed = radial_rate(v["radial_coefficient"], factor, served)
    vertical = (v["vertical_coefficient"], v["drainage_path"])
    if (vertical[0] is None) != (vertical[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: vertical_coefficient and drainage_path go together.",
            hint="Leave both out to count the flow to the drains only.",
        )
    upward = 0.0 if vertical[0] is None else vertical_rate(vertical[0], vertical[1])

    def left(t):
        return math.exp(-speed * t) * (min(ALPHA * math.exp(-upward * t), 1.0) if upward else 1.0)

    t, wanted = v["time"], 1.0 - v["wanted_degree"] / 100.0
    start = ALPHA if upward else 1.0
    waiting = max(math.log(start / wanted) / (speed + upward), 0.0)
    if upward and (1.0 - ALPHA * math.exp(-upward * t)) < 0.3:
        ctx.warn(
            "early_vertical_flow",
            "The vertical degree is below 30 %, where the formula of the standard gives too much. Leave the vertical flow out to stay on the safe side.",
        )
    low, high = (6.0, 8.0) if drain > 0.15 else (15.0, 22.0)
    if not low * (1.0 - 1e-9) <= n <= high * (1.0 + 1e-9):
        ctx.warn(
            "unusual_spacing",
            f"The ratio of the diameters is {n:.3g}. The standard uses {low:g} to {high:g} for this kind of drain.",
        )
    return {
        "degree": 100.0 * (1.0 - left(t)),
        "radial_degree": 100.0 * (1.0 - math.exp(-speed * t)),
        "time_for_degree": waiting,
        "drain_factor": factor,
        "spacing_part": plain,
        "smear_part": smear,
        "resistance_part": resistance,
        "served_diameter": served,
        "used_drain_diameter": 1000.0 * drain,
        "diameter_ratio": n,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Consolidation with vertical drains (sand drains, PVD)",
        version="1.0.0",
        summary="Degree of consolidation of clay with sand drains or band drains, with smear and well resistance, by JGJ 79-2012, 5.2.8, and the time to reach a wanted degree.",
        keywords=(
            "vertical drains",
            "prefabricated vertical drain",
            "PVD",
            "wick drain",
            "sand drain",
            "radial consolidation",
            "Barron",
            "Hansbo",
            "smear zone",
            "well resistance",
            "塑料排水带",
            "砂井",
            "袋装砂井",
            "径向固结",
            "井阻",
            "涂抹",
            "井径比",
            "JGJ 79",
            "IS 15284",
        ),
        inputs=(
            Param("pattern", "Pattern of the drains in plan.", kind="choice", choices=("triangle", "square")),
            positive("spacing", "Distance between the drains.", "m", "l"),
            positive("drain_diameter", "Diameter of a round sand drain.", "mm", "d_s", False),
            positive("drain_width", "Width of a band drain.", "mm", "b_d", False),
            positive("drain_thickness", "Thickness of a band drain.", "mm", "δ_d", False),
            positive("radial_coefficient", "Coefficient of consolidation for horizontal flow.", "m**2/day", "c_h"),
            positive("time", "Time since the load was put on at once.", "day", "t"),
            Param(
                "smear_ratio",
                "Diameter of the smeared soil over the drain diameter: 2 for clay of medium sensitivity, 3 for very sensitive clay, 1 for drains placed without pushing the soil aside.",
                unit="1",
                symbol="s_r",
                hard_min=1.0,
                hard_max=6.0,
            ),
            Param(
                "permeability_ratio",
                "Permeability of the soil over that of the smeared soil, 3 to 5 by the standard; 1 without smear.",
                unit="1",
                symbol="k_r",
                hard_min=1.0,
                hard_max=20.0,
            ),
            positive("drain_length", "Length of the drain.", "m", "L", False),
            positive("soil_permeability", "Horizontal permeability of the soil.", "m/day", "k_h", False),
            positive("drain_capacity", "Discharge capacity of the drain at a gradient of 1.", "m**3/day", "q_w", False),
            positive(
                "vertical_coefficient",
                "Coefficient of consolidation for vertical flow, to count this flow as well.",
                "m**2/day",
                "c_v",
                False,
            ),
            positive("drainage_path", "Longest vertical way of the water.", "m", "H", False),
            Param(
                "wanted_degree",
                "Degree of consolidation for which the time is wanted.",
                unit="percent",
                symbol="U_w",
                default=90.0,
                default_reason="the usual aim before the load is taken off",
                hard_min=30.0,
                hard_max=99.9,
            ),
        ),
        outputs=(
            Output("degree", "Degree of consolidation at the time.", "percent", "U"),
            Output("radial_degree", "Degree from the flow to the drains alone.", "percent", "U_r"),
            Output("time_for_degree", "Time to reach the wanted degree.", "day", "t_w"),
            Output("drain_factor", "Factor of the drains, for C-3203.", "1", "F"),
            Output("spacing_part", "Part of the spacing.", "1", "F_n"),
            Output("smear_part", "Part of the smeared soil.", "1", "F_s"),
            Output("resistance_part", "Part of the resistance of the drain.", "1", "F_r"),
            Output("served_diameter", "Diameter of the ground that one drain serves.", "m", "d_e"),
            Output("used_drain_diameter", "Diameter of the drain that is used.", "mm", "d_w"),
            Output("diameter_ratio", "Served diameter over drain diameter.", "1", "n"),
        ),
        formulas=(
            "d_w = d_s, or 2·(b_d + δ_d)/π for a band drain",
            "d_e = 1.05·l in triangles, 1.13·l in squares, n = d_e/d_w",
            "F_n = ln n − 3/4 for n ≥ 15",
            "F_n = n²/(n² − 1)·ln n − (3·n² − 1)/(4·n²) for n < 15",
            "F_s = (k_r − 1)·ln s_r, F_r = π²·L²·k_h/(4·q_w)",
            "F = F_n + F_s + F_r, β_r = 8·c_h/(F·d_e²)",
            "U_r = 1 − exp(−β_r·t)",
            "U = 1 − (8/π²)·exp(−(β_r + π²·c_v/(4·H²))·t) with vertical flow, else U_r",
            "t_w from U(t_w) = U_w",
        ),
        assumptions=(
            "The load is put on at once. For stages take F and d_e to C-3203.",
            "All points of the surface settle by the same amount.",
        ),
        limitations=(
            SCOPE,
            "The capacity of a band drain falls with depth, bending and time. Use a value from a test under soil pressure.",
            "The layer below the tips of the drains is not included.",
            "The radial part agrees with Table 3 of IS 15284 (Part 2) for drains without smear.",
        ),
        sources=(
            jgj79("5.2.3 to 5.2.5, 5.2.7 and 5.2.8", "Drain diameter, pattern, smear and well resistance."),
            is15284_2("Table 3", "Time factors of drains without smear, used as a check."),
        ),
        related=(
            "mechanical/C-3203",
            "mechanical/C-3201",
            "mechanical/C-9302",
        ),
        formula=_formula,
    )
)
