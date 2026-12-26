"""mechanical/N-4106 — coefficient of a natural smoke vent from its test."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CECS_884, scope_error

CALC_ID = "mechanical/N-4106"


def _formula(v, ctx):
    area, runs = v["vent_area"], v["runs"]
    values = [run["mass_flow"] / (area * math.sqrt(2.0 * v["air_density"] * run["pressure"])) for run in runs]
    if max(values) > 1.2:
        raise scope_error(
            CALC_ID,
            f"a run gives a coefficient of {max(values):.2f}.",
            "More air than an ideal nozzle passes: check the flow, the pressure and the area.",
        )
    mean = sum(values) / len(values)
    if len(runs) < 6:
        ctx.warn("few_runs", "The standard asks for at least six runs.")
    if any(not 3.0 <= run["pressure"] <= 12.0 for run in runs):
        ctx.warn("pressure_range", "The pressure of a run lies outside the 3 to 12 Pa of the standard.")
    if area > 3.0:
        ctx.warn("large_vent", "One vent should not be larger than 3 m² (clause 3.0.6).")
    rounded = float(f"{mean:.1e}")
    out = {
        "coefficient": rounded,
        "mean_coefficient": mean,
        "lowest": min(values),
        "highest": max(values),
        "effective_area": rounded * area,
    }
    if v["required_area"] is not None:
        out["vents"] = math.ceil(v["required_area"] / out["effective_area"] - 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coefficient and effective area of a smoke vent from its test (T/CECS 884)",
        version="1.0.0",
        summary=(
            "Discharge coefficient of a natural smoke vent from the test in annex A of T/CECS 884, its effective "
            "area, and the number of vents of this kind that a smoke zone needs."
        ),
        keywords=(
            "smoke vent coefficient",
            "effective aerodynamic area",
            "natural smoke exhaust ventilator test",
            "EN 12101-2",
            "number of smoke vents",
            "自然排烟窗",
            "有效排烟面积",
            "排烟系数",
            "排烟窗试验",
            "排烟窗数量",
        ),
        inputs=(
            Param(
                "vent_area",
                "Clear opening of the vent, without its frame.",
                unit="m**2",
                symbol="A_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "runs",
                "Runs of the test; the standard asks for six or more.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "mass_flow",
                        "Air into the chamber.",
                        unit="kg/s",
                        symbol="M_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "pressure",
                        "Pressure in the chamber above that around it.",
                        unit="Pa",
                        symbol="Δp_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        soft_min=3.0,
                        soft_max=12.0,
                        range_reason="3 to 12 Pa in the standard",
                    ),
                ),
            ),
            Param(
                "air_density",
                "Density of the air in the test.",
                unit="kg/m**3",
                symbol="ρ_0",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at 20 °C",
            ),
            Param(
                "required_area",
                "Effective area that the smoke zone needs, for example from mechanical/N-4105.",
                unit="m**2",
                symbol="A_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("coefficient", "Coefficient of the vent, to two digits as the standard asks.", "1", "C_v"),
            Output("mean_coefficient", "Mean of all runs before rounding.", "1", "C_m"),
            Output("lowest", "Lowest value of a run.", "1", "C_min"),
            Output("highest", "Highest value of a run.", "1", "C_max"),
            Output("effective_area", "Effective area of one vent.", "m**2", "A_e"),
            Output("vents", "Vents needed.", "1", "n_v"),
        ),
        formulas=(
            "C_i = M_i/(A_v·√(2·ρ_0·Δp_i))",
            "C_m = mean of all C_i, C_min and C_max are the extremes",
            "C_v = C_m rounded to two digits",
            "A_e = C_v·A_v",
            "n_v = A_r/A_e, rounded up",
        ),
        assumptions=(
            "The vent stands on the chamber of the test without wind.",
            "The coefficient holds for vents of the same series and similar size.",
        ),
        limitations=(
            (
                "A roof vent up to 2.5 m long, no more than 5 times as long as wide, at least 300 mm above the roof "
                "and opening 140° (double 90° each) may be taken with 1.0 without a test."
            ),
            "One vent should not be larger than 3 m². GB 51251 has its own rules for the area of tilted windows.",
        ),
        sources=(CECS_884,),
        related=("mechanical/N-4105",),
        formula=_formula,
    )
)
