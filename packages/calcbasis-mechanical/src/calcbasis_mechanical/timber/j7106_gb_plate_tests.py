"""mechanical/J-7106 — design strength of truss plates from tests (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, between, gb50005, missing

CALC_ID = "mechanical/J-7106"


_TEETH = {("no", "dry"): 2.89, ("no", "damp"): 3.61, ("yes", "dry"): 3.23, ("yes", "damp"): 4.54}  # Table M.0.2-2
_SLIP = {"dry": 1.40, "damp": 1.75}  # M.0.3
_STEEL = 1.75  # M.0.4 and M.0.5


def _lowest(rows, name: str, count: int) -> float:
    return sum(sorted(row[name] for row in rows)[:count]) / count


def _formula(v, ctx):
    if v["check"] == "plate":
        if not v["plate_tests"]:
            raise missing(CALC_ID, "the steel needs its test results.", "Give plate_tests.")
        return {"divisor": _STEEL, "plate_strength": _lowest(v["plate_tests"], "strength", 2) / _STEEL}
    if not v["tests"]:
        raise missing(CALC_ID, "the teeth need their test results.", "Give tests.")
    divisor = _TEETH[(v["fire_retardant"], v["moisture"])] if v["check"] == "teeth" else _SLIP[v["moisture"]]
    angle = math.radians(v["grain_angle"])
    ends = []
    for along, across in (("grain_plate", "cross_plate"), ("grain_cross", "cross_cross")):
        one, two = _lowest(v["tests"], along, 3) / divisor, _lowest(v["tests"], across, 3) / divisor
        ends.append(one * two / (one * math.sin(angle) ** 2 + two * math.cos(angle) ** 2))
    return {
        "strength": between(ends[0], ends[1], v["plate_angle"] / 90.0),
        "along_plate": ends[0],
        "across_plate": ends[1],
        "divisor": divisor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of truss plates from tests (GB 50005)",
        version="1.0.0",
        summary="Design strength of the teeth, slip strength, and tension or shear strength of a toothed metal plate from the results of tests, at any angle to grain and plate.",
        keywords=(
            "truss plate",
            "nail plate",
            "tooth strength",
            "slip",
            "test",
            "齿板",
            "板齿强度",
            "抗滑移",
            "试验",
            "强度设计值",
            "timber",
            "木结构",
            "GB 50005",
        ),
        inputs=(
            Param(
                "check",
                "teeth: ultimate strength of the teeth. slip: strength at the slip limit. plate: tension or shear of the steel.",
                kind="choice",
                choices=("teeth", "slip", "plate"),
            ),
            Param(
                "tests",
                "Corrected test results of the teeth, 10 rows, one test of each kind in a row.",
                kind="table",
                fields=(
                    Param(
                        "grain_plate",
                        "Load along grain and plate.",
                        unit="MPa",
                        symbol="n_1",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "cross_plate",
                        "Load across the grain, along the plate.",
                        unit="MPa",
                        symbol="n_2",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "grain_cross",
                        "Load along the grain, across the plate.",
                        unit="MPa",
                        symbol="n'_1",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "cross_cross",
                        "Load across grain and plate.",
                        unit="MPa",
                        symbol="n'_2",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=10,
                max_rows=100,
                required=False,
            ),
            Param(
                "plate_tests",
                "Corrected test results of the steel, 3 rows.",
                kind="table",
                fields=(
                    Param(
                        "strength",
                        "Load for each metre of width.",
                        unit="kN/m",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=3,
                max_rows=50,
                required=False,
            ),
            Param(
                "grain_angle",
                "Angle of the load to the grain.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="load along the grain",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "plate_angle",
                "Angle of the load to the long axis of the plate.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="load along the plate",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "moisture",
                "Moisture of the wood: dry up to 15 %, damp up to 19 %.",
                kind="choice",
                choices=("dry", "damp"),
                required=False,
                default="dry",
                default_reason="kiln-dried lumber",
            ),
            Param(
                "fire_retardant",
                "yes: wood with a fire retardant. Only for the teeth.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain lumber",
            ),
        ),
        outputs=(
            Output("strength", "Design strength of the teeth at the angles.", "MPa", "n_r"),
            Output("along_plate", "The same with the load along the plate.", "MPa", "n_r0"),
            Output("across_plate", "The same with the load across the plate.", "MPa", "n_r90"),
            Output("divisor", "Factor that the test results are divided by.", "1", "k"),
            Output("plate_strength", "Design strength of the steel for each metre of width.", "kN/m", "t_r"),
        ),
        formulas=(
            "n_r0 = n_1·n_2/(n_1·sin²α + n_2·cos²α), the same with n'_1, n'_2 for n_r90",
            "n_1, n_2, ... = mean of the three lowest results/k",
            "n_r = n_r0 + (n_r90 - n_r0)·β/90; t_r = mean of the two lowest/1.75",
        ),
        assumptions=(
            "The results are already corrected for thickness and strength of the steel and density of the wood, as GB/T 50329 asks (M.0.1).",
            "With more tests than the standard asks for, still the three lowest results count for the teeth and the two lowest for the steel.",
        ),
        limitations=(
            GB_SCOPE,
            "For angles of the steel between those tested, interpolate between two results of this calculation (M.0.5).",
        ),
        sources=(
            gb50005(
                "M.0.1 to M.0.5",
                "Equations M.0.2-1, M.0.2-2, M.0.3-1 and M.0.3-2, Table M.0.2-2 and the divisors for slip and steel.",
            ),
        ),
        related=(
            "mechanical/J-7101",
            "mechanical/J-7102",
            "mechanical/J-7301",
        ),
        formula=_formula,
    )
)
