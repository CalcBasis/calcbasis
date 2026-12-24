"""mechanical/C-6204 — Driven pile capacity from a cone sounding (FHWA GEC 12)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, not_negative, positive
from ._piles import FACTOR, FS, LOAD, solid, usable

CALC_ID = "mechanical/C-6204"
SCOPE = "Follows FHWA GEC 12 (2016). The AASHTO specifications decide for a bridge in the United States."
_CONE = {"precast_concrete": 0.012, "timber": 0.018, "steel_closed": 0.012, "steel_open": 0.008}


class _Sounding:
    """Readings with straight lines between them."""

    def __init__(self, rows: list[tuple[float, float]]) -> None:
        self.rows = rows

    def at(self, z: float) -> float:
        rows = self.rows
        if z <= rows[0][0]:
            return rows[0][1]
        for (a, p), (b, q) in zip(rows, rows[1:], strict=False):
            if z <= b:
                return p + (q - p) * (z - a) / (b - a)
        return rows[-1][1]

    def area(self, low: float, high: float) -> float:
        """Integral over the depth."""
        if high <= low:
            return 0.0
        cuts = [low, *(z for z, _ in self.rows if low < z < high), high]
        return sum((self.at(a) + self.at(b)) / 2.0 * (b - a) for a, b in zip(cuts, cuts[1:], strict=False))


def _minimum_path(cone: _Sounding, tip: float, size: float) -> tuple[float, float, float]:
    """q_c1, q_c2 of Figure 7-21 and the depth factor x that decides."""
    step = size / 40.0
    down = [cone.at(tip + step * (i + 0.5)) for i in range(150)]
    best = None
    for count in range(28, 151, 2):
        path, low = 0.0, math.inf
        for value in reversed(down[:count]):
            low = min(low, value)
            path += low
        mean = (sum(down[:count]) + path) / (2.0 * count)
        if best is None or mean < best[0]:
            best = mean, low, count / 40.0
    first, low, reach = best
    steps = max(int(round(min(8.0 * size, tip) / step)), 1)
    above = 0.0
    for i in range(steps):
        low = min(low, cone.at(tip - step * (i + 0.5)))
        above += low
    return first, above / steps, reach


def _formula(v, ctx):
    size, tip, method = v["pile_size"], v["pile_length"], v["method"]
    around, area = solid(v["shape"], size)
    if v["toe_area"] is not None:
        area = v["toe_area"]
    rows = v["readings"]
    depths = [r["depth"] for r in rows]
    if any(b <= a for a, b in zip(depths, depths[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the depths must grow from row to row.",
            hint="Sort the readings from the top down.",
        )
    below = 4.0 if method == "eslami" else 3.75
    if depths[-1] < tip + below * size * (1.0 - 1e-9):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the sounding must reach {tip + below * size:.4g} m, {below:g} pile widths below the tip.",
            hint="Without these readings the toe resistance is not known.",
        )
    bottom, parts = 0.0, []
    for r in v["layers"] or []:
        parts.append((bottom, min(bottom + r["thickness"], tip), r["factor"], r["clay"]))
        bottom += r["thickness"]
    if method != "schmertmann_cone" and bottom < tip * (1.0 - 1e-9):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the layers end at {bottom:.4g} m, the pile at {tip:.4g} m.",
            hint="layers gives the shaft factor of each soil from the ground to the tip.",
        )
    result = {}
    if method == "eslami":
        a = v["cone_area_ratio"]
        net = [r["cone_resistance"] * 1e3 - r["pore_pressure"] * a for r in rows]
        cone = _Sounding([(z, max(q, 0.0)) for z, q in zip(depths, net, strict=True)])
        shaft = sum(f / 100.0 * cone.area(low, high) for low, high, f, _ in parts if high > low) * around
        reach = 8.0 if v["toe_zone"] == "weak_above" else 2.0
        top = max(tip - reach * size, 0.0)
        end, count = tip + 4.0 * size, 600
        values = [cone.at(top + (end - top) * (i + 0.5) / count) for i in range(count)]
        if min(values) <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: near the tip the pore pressure is as large as the cone resistance.",
                hint="Check the readings. The geometric mean needs positive values.",
            )
        mean = math.exp(sum(math.log(q) for q in values) / count)
        factor = 0.3048 / size if size > 0.4064 * (1.0 + 1e-9) else 1.0
        unit = factor * mean
        result |= {"toe_factor": factor, "mean_cone": mean / 1000.0}
    else:
        cone = _Sounding([(z, r["cone_resistance"] * 1e3) for z, r in zip(depths, rows, strict=True)])
        sleeve = _Sounding([(z, r["sleeve_friction"]) for z, r in zip(depths, rows, strict=True)])
        if method == "schmertmann_cone":
            if v["pile_kind"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: schmertmann_cone needs pile_kind.",
                    hint="Table 7-12 gives the factor C_f for each kind of pile.",
                )
            shaft = _CONE[v["pile_kind"]] * cone.area(0.0, tip) * around
        else:
            shaft, near = 0.0, 8.0 * size
            for low, high, f, clay in parts:
                if high <= low:
                    continue
                whole = sleeve.area(low, high)
                if clay < 0.5:
                    whole -= 0.5 * sleeve.area(low, min(high, near))
                shaft += f * whole * around
        first, second, depth = _minimum_path(cone, tip, size)
        unit = (first + second) / 2.0
        if v["mechanical_cone_in_clay"] == "yes":
            unit *= 0.6
        most = v["toe_limit"] * 1000.0
        if unit > most:
            unit = most
            ctx.warn("toe_limited", f"The toe resistance is held at {most / 1000.0:.4g} MPa.")
        result |= {"cone_below": first / 1000.0, "cone_above": second / 1000.0, "path_depth": depth}
    toe = unit * area
    total = shaft + toe
    return {
        "nominal_resistance": total,
        **usable(v, total, ctx, CALC_ID),
        "shaft_resistance": shaft,
        "toe_resistance": toe,
        "unit_toe": unit / 1000.0,
        "mean_unit_shaft": shaft / (around * tip),
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Driven pile capacity from a cone sounding (FHWA GEC 12)",
        version="1.0.0",
        summary="Shaft and toe resistance of a driven pile from the readings of a cone penetration test, by the method of Eslami and Fellenius or of Nottingham and Schmertmann, to FHWA GEC 12, 7.2.1.3.6 and 7.2.1.3.7.",
        keywords=(
            "用静力触探数据算桩的承载力",
            "静力触探数据 打入桩承载力",
            "cone penetration test",
            "CPT",
            "driven pile",
            "Eslami",
            "Fellenius",
            "Nottingham",
            "Schmertmann",
            "minimum path",
            "toe resistance",
            "静力触探",
            "打入桩承载力",
            "CPT 法",
            "锥尖阻力",
            "侧摩阻力",
            "最小路径法",
            "美标桩基",
        ),
        inputs=(
            Param(
                "method",
                "eslami: cone resistance less pore pressure, layers with C_s. schmertmann_sleeve: sleeve friction, layers with K_s or α'. schmertmann_cone: sand without sleeve readings, needs pile_kind.",
                kind="choice",
                choices=("eslami", "schmertmann_sleeve", "schmertmann_cone"),
            ),
            Param(
                "readings",
                "Readings of the cone from the ground down to four pile widths below the tip.",
                kind="table",
                min_rows=2,
                max_rows=200,
                fields=(
                    not_negative("depth", "Depth of the reading.", "m", "z_i"),
                    not_negative("cone_resistance", "Cone resistance q_c.", "MPa", "q_ci"),
                    not_negative(
                        "sleeve_friction", "Sleeve friction. Use 0 when the method does not need it.", "kPa", "f_si"
                    ),
                    Param(
                        "pore_pressure",
                        "Pore pressure at the shoulder of the cone. Use 0 when the method does not need it.",
                        unit="kPa",
                        symbol="u_2i",
                    ),
                ),
            ),
            Param(
                "layers",
                "Shaft factors of the soil from the ground to the tip. Not used by schmertmann_cone.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "l_i"),
                    not_negative(
                        "factor",
                        "eslami: C_s in percent (Table 7-11: 8 soft sensitive soil, 5 clay, 2.5 silty or stiff clay and silt, 1.5 sandy silt, 1 silty or fine sand, 0.4 sand). schmertmann_sleeve: K_s of Figure 7-19 for sand, α' of Figure 7-20 for clay.",
                        "1",
                        "C_i",
                    ),
                    Param(
                        "clay",
                        "1 for clay, 0 for sand. Only schmertmann_sleeve uses it.",
                        unit="1",
                        symbol="k_i",
                        hard_min=0.0,
                        hard_max=1.0,
                        whole=True,
                    ),
                ),
            ),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive("pile_length", "Depth of the tip.", "m", "D"),
            positive(
                "toe_area",
                "Area of the toe that carries, for open pipes and H-piles. Without it, the full area.",
                "m**2",
                "A_p",
                False,
            ),
            Param(
                "cone_area_ratio",
                "Net area ratio a of the cone, for eslami.",
                unit="1",
                symbol="a",
                default=1.0,
                default_reason="no gap behind the cone; this gives the lower resistance",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "toe_zone",
                "For eslami: does the pile go through weak soil into dense soil (mean over 8 widths above the tip) or through dense soil into weak soil (2 widths)?",
                kind="choice",
                choices=("weak_above", "dense_above"),
                default="weak_above",
                default_reason="the usual case; the weak soil above lowers the mean",
            ),
            Param(
                "pile_kind",
                "Kind of pile, for schmertmann_cone.",
                kind="choice",
                choices=("precast_concrete", "timber", "steel_closed", "steel_open"),
                required=False,
            ),
            Param(
                "mechanical_cone_in_clay",
                "Was the sounding made with a mechanical cone in clay at the tip? The toe then counts 60 %.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="electric cones are the rule today",
            ),
            Param(
                "toe_limit",
                "Largest unit toe resistance for both Schmertmann methods. The manual names 105 to 315 ksf (5 to 15 MPa).",
                unit="MPa",
                symbol="q_lim",
                default=5.03,
                default_reason="the low end, 105 ksf",
                hard_min=1.0,
                hard_max=15.1,
            ),
            FACTOR,
            FS,
            LOAD,
        ),
        outputs=(
            Output("nominal_resistance", "Nominal resistance of the pile.", "kN", "R_n"),
            Output(
                "usable_resistance",
                "Resistance that may be used, with the resistance factor or the safety factor.",
                "kN",
                "R_a",
            ),
            Output("utilization", "Load over the usable resistance.", "percent", "η"),
            Output("shaft_resistance", "Shaft resistance.", "kN", "R_s"),
            Output("toe_resistance", "Toe resistance.", "kN", "R_p"),
            Output("unit_toe", "Unit toe resistance.", "MPa", "q_p"),
            Output("mean_unit_shaft", "Mean unit shaft resistance.", "kPa", "f_m"),
            Output("toe_factor", "Toe factor for large piles (eslami).", "1", "C_p"),
            Output("mean_cone", "Geometric mean of the cone stress near the toe (eslami).", "MPa", "q_Eg"),
            Output("cone_below", "Mean along the path below the toe (Schmertmann).", "MPa", "q_c1"),
            Output("cone_above", "Mean along the path above the toe (Schmertmann).", "MPa", "q_c2"),
            Output("path_depth", "Depth of the path below the toe that decides, in pile widths.", "1", "x"),
        ),
        formulas=(
            "eslami: q_E = q_c + u_2·(1 − a) − u_2 = q_c − a·u_2",
            "R_s = U·Σ C_i/100·∫ q_E dz",
            "q_Eg = exp(mean of ln q_E) from 4·d below to 8·d above the tip",
            "q_p = C_p·q_Eg, C_p = 1, above 16 in: 12 in/d",
            "schmertmann_sleeve: sand R_s = K_s·U·(½·∫ f_s dz to 8·d + ∫ f_s dz below)",
            "clay R_s = α'·U·∫ f_s dz",
            "schmertmann_cone: R_s = C_f·U·∫ q_c dz, C_f = 0.012, 0.018, 0.012, 0.008",
            "q_p = (q_c1 + q_c2)/2 ≤ q_lim, both along the lowest path",
            "q_c1: least mean for x from 0.7 to 3.75, R_n = R_s + q_p·A_p",
        ),
        assumptions=(
            "Between two readings the values change in a straight line.",
            "The path above the toe starts with the lowest value at the end of the path below it.",
            "Negative values of the cone stress less pore pressure count as zero.",
        ),
        limitations=(
            SCOPE,
            "Figures 7-19 and 7-20 are charts. Read K_s and α' there; this calculation does not hold them.",
            "The factor C_p jumps from 1 to 0.75 at a width of 16 in, as the manual prints it.",
            "For open pipes decide whether a plug forms, and enter toe_area.",
            "The AASHTO specification gives a resistance factor for the Schmertmann method, but none for the Eslami method.",
        ),
        sources=(
            gec12(
                "7.2.1.3.6 and 7.2.1.3.7, equations 7-24 to 7-33, Tables 7-11 and 7-12",
                "Two methods with the cone penetration test.",
            ),
        ),
        related=(
            "mechanical/C-6202",
            "mechanical/C-6205",
            "mechanical/C-6107",
            "mechanical/C-1204",
        ),
        formula=_formula,
    )
)
