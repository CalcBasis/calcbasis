"""mechanical/C-9312 — Dynamic compaction: depth, energy and grid (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive

CALC_ID = "mechanical/C-9312"
SCOPE = "Follows JGJ 79-2012. A trial on site decides on depth, energy and number of blows."
# energy of one blow in kN·m, improved depth in m from the first drop level: coarse soil, fine soil (Table 6.3.3-1)
_DEPTH = (
    (1000.0, (4.0, 5.0), (3.0, 4.0)),
    (2000.0, (5.0, 6.0), (4.0, 5.0)),
    (3000.0, (6.0, 7.0), (5.0, 6.0)),
    (4000.0, (7.0, 8.0), (6.0, 7.0)),
    (5000.0, (8.0, 8.5), (7.0, 7.5)),
    (6000.0, (8.5, 9.0), (7.5, 8.0)),
    (8000.0, (9.0, 9.5), (8.0, 8.5)),
    (10000.0, (9.5, 10.0), (8.5, 9.0)),
    (12000.0, (10.0, 11.0), (9.0, 10.0)),
)


def _between(x: float, points: list[tuple[float, float]]) -> float:
    for (a, fa), (b, fb) in zip(points, points[1:], strict=False):
        if x <= b:
            return fa + (fb - fa) * (x - a) / (b - a)
    return points[-1][1]


def _formula(v, ctx):
    column = 1 if v["soil"] == "coarse" else 2
    low = [(r[0], r[column][0]) for r in _DEPTH]
    high = [(r[0], r[column][1]) for r in _DEPTH]
    mass, drop = v["hammer_mass"], v["drop_height"]
    if (v["energy"] is None) == (mass is None or drop is None):
        raise CalcError(
            "missing_input" if v["energy"] is None else "invalid_value",
            f"{CALC_ID}: give either energy or hammer_mass with drop_height.",
            hint="Energy of one blow is weight times drop.",
        )
    energy = v["energy"] if v["energy"] is not None else mass * 9.80665 * drop
    if not 1000.0 * (1.0 - 1e-9) <= energy <= 12000.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {energy:.5g} kN·m is outside the table from 1000 to 12000 kN·m.",
            hint="Above 12000 kN·m the depth comes from trials.",
        )
    least, most = _between(energy, low), _between(energy, high)
    result = {
        "least_depth": least,
        "most_depth": most,
        "energy_used": energy,
        "last_blow_settlement": 50.0
        if energy < 4000.0
        else 100.0
        if energy < 6000.0
        else 150.0
        if energy < 8000.0
        else 200.0,
    }
    wanted = v["wanted_depth"]
    if wanted is not None:
        if wanted > low[-1][1] * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table reaches {low[-1][1]:.4g} m for sure.",
                hint="Deeper treatment needs trials or another method.",
            )
        result["energy_needed"] = 1000.0 if wanted <= low[0][1] else _between(wanted, [(z, e) for e, z in low])
        if least < wanted * (1.0 - 1e-9):
            ctx.warn("too_shallow", f"One blow needs {result['energy_needed']:.5g} kN·m for {wanted:.4g} m.")
    treated = least if wanted is None else wanted
    reach = max(2.0 / 3.0 * treated, 3.0)
    if v["liquefiable"] == "yes":
        reach = max(reach, 5.0)
    result["edge_extension"] = reach
    if v["hammer_diameter"] is not None:
        size = v["hammer_diameter"]
        result |= {"least_spacing": 2.5 * size, "most_spacing": 3.5 * size}
        if mass is not None:
            pressure = mass * 9.80665 / (math.pi * size**2 / 4.0)
            result["hammer_pressure"] = pressure
            if not 25.0 <= pressure <= 80.0:
                ctx.warn("hammer_shape", f"The static pressure of {pressure:.4g} kPa is outside 25 to 80 kPa.")
    if mass is not None and not 10.0 <= mass <= 60.0:
        ctx.warn("hammer_mass", "Usual hammers weigh 10 to 60 t.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic compaction: depth, energy and grid (JGJ 79)",
        version="1.0.0",
        summary="Depth that dynamic compaction improves, energy of one blow for a wanted depth, distance of the drop points, extent of the treatment and the rule for the last blows, to JGJ 79-2012, 6.3.3.",
        keywords=(
            "dynamic compaction",
            "heavy tamping",
            "drop weight",
            "improvement depth",
            "compaction energy",
            "drop point spacing",
            "ground improvement",
            "JGJ 79",
            "强夯",
            "强夯法",
            "有效加固深度",
            "单击夯击能",
            "夯点间距",
            "夯锤",
            "夯沉量",
            "强夯处理范围",
        ),
        inputs=(
            Param(
                "soil",
                "coarse: gravel, sand and similar. fine: silt, clay, loess and similar.",
                kind="choice",
                choices=("coarse", "fine"),
            ),
            positive("energy", "Energy of one blow.", "kJ", "E", False),
            positive("hammer_mass", "Mass of the hammer.", "t", "M", False),
            positive("drop_height", "Drop height.", "m", "h", False),
            positive("hammer_diameter", "Diameter of the bottom of the hammer.", "m", "D", False),
            positive("wanted_depth", "Depth to improve, from the first drop level.", "m", "z_w", False),
            Param(
                "liquefiable",
                "yes: sand or silt that may liquefy lies in the depth to improve.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the wider edge is only needed in such ground",
            ),
        ),
        outputs=(
            Output("least_depth", "Lower value of the improved depth.", "m", "z_1"),
            Output("most_depth", "Upper value of the improved depth.", "m", "z_2"),
            Output("energy_used", "Energy of one blow.", "kJ", "E_u"),
            Output("energy_needed", "Energy of one blow for the wanted depth.", "kJ", "E_w"),
            Output("last_blow_settlement", "Largest mean settlement of the last two blows.", "mm", "s_2"),
            Output("least_spacing", "Least distance of the drop points in the first pass.", "m", "s_l"),
            Output("most_spacing", "Largest distance of the drop points in the first pass.", "m", "s_m"),
            Output("edge_extension", "Treatment beyond the edge of the foundations.", "m", "a_e"),
            Output("hammer_pressure", "Static pressure below the hammer.", "kPa", "p_h"),
        ),
        formulas=(
            "E_u = M·g·h",
            "z_1, z_2 from Table 6.3.3-1 by energy and soil",
            "E_w: energy at which z_1 = z_w",
            "s_l = 2.5·D, s_m = 3.5·D",
            "a_e = max(2/3·z, 3 m), at least 5 m in ground that may liquefy",
            "p_h = M·g/(π·D²/4)",
            "s_2 = 50 mm below 4000 kN·m, 100 mm below 6000, 150 mm below 8000, 200 mm up to 12000",
        ),
        assumptions=(
            "Between the rows of the table the depth is interpolated, which the standard does not say.",
            "The edge uses two thirds of the depth, the upper end of the range from one half to two thirds.",
        ),
        limitations=(
            SCOPE,
            "Do not use it next to buildings that vibration can harm without a trench or measurements.",
            "Saturated soft clay needs other methods, such as replacement with stone.",
            "Wait between passes until the pore pressure falls: at least two to three weeks in clay, no wait in ground that drains well.",
        ),
        sources=(
            jgj79(
                "6.3.3", "Improved depth, last blows, distance of the drop points, hammer, and extent of the treatment."
            ),
        ),
        related=(
            "mechanical/C-9307",
            "mechanical/C-2502",
            "mechanical/C-9208",
        ),
        formula=_formula,
    )
)
