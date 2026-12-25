"""mechanical/Q-6303 — Fan energy index (FEI)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FAN_ENERGY_INDEX, FAN_INDEX_CODE, scope_error

CALC_ID = "mechanical/Q-6303"


STANDARD_DENSITY = 1.199  # kg/m³
MOTOR = (-0.003812, 0.025834, -0.072577, 0.125559, 0.850274)


def _formula(v, ctx):
    if v["input_power"] is not None and v["shaft_power"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the electric power and the shaft power are both given.",
            hint="Give input_power, or shaft_power with drive_efficiency.",
        )
    if (v["shaft_power"] is None) != (v["drive_efficiency"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: shaft_power and drive_efficiency belong together.",
            hint="Give both of them, or input_power alone.",
        )
    best = 0.66 if v["pressure_basis"] == "total" else 0.60
    ratio = v["density"] / STANDARD_DENSITY
    shaft = (v["flow"] / 3600.0 + 0.118) * (v["pressure"] + 100.0 * ratio) / (1000.0 * best)
    belt = 0.96 * (shaft / (shaft + 1.64)) ** 0.05
    size = shaft / belt
    if size < 0.1:
        raise scope_error(
            CALC_ID,
            f"the motor of the reference fan would give only {size:.3g} kW; this calculation stops at 0.1 kW.",
            "Check the units of flow and pressure.",
        )
    motor = 0.962
    if size < 185.0:
        x, motor = math.log10(size), 0.0
        for term in MOTOR:
            motor = motor * x + term
    reference = shaft / (belt * motor)
    out = {
        "reference_shaft_power": shaft,
        "reference_belt_efficiency": belt,
        "reference_motor_efficiency": motor,
        "reference_power": reference,
        "largest_power": reference / v["wanted_index"],
    }
    actual = v["input_power"]
    if v["shaft_power"] is not None:
        actual = v["shaft_power"] / v["drive_efficiency"]
    if actual is not None:
        air = v["flow"] / 3600.0 * v["pressure"] / 1000.0
        if air >= actual:
            raise scope_error(
                CALC_ID, "the air would take up more power than the fan draws.", "Check the units and the power."
            )
        out["electric_power"] = actual
        out["index"] = reference / actual
        out["saving"] = 1.0 - actual / reference
        if out["index"] < v["wanted_index"] * (1.0 - 1e-9):
            ctx.warn("below_index", f"The index of {out['index']:.3g} is below the wanted {v['wanted_index']:g}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fan energy index (FEI)",
        version="1.0.0",
        summary="Fan energy index at one duty point: the electric power of the reference fan of ANSI/AMCA 208 for the same flow and pressure over the electric power of the fan, with the shaft power, belt and motor efficiency of the reference fan and the largest power for a wanted index.",
        keywords=(
            "FEI",
            "fan energy index",
            "FEP",
            "fan electrical power",
            "reference fan",
            "AMCA 208",
            "AMCA 214",
            "10 CFR 431",
            "风机能效指数",
            "参考风机",
            "风机电功率",
            "美国风机能效",
        ),
        inputs=(
            Param(
                "flow", "Air flow at the duty point.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pressure",
                "Fan pressure at that point and at the density of the air there, total or static as chosen.",
                unit="Pa",
                symbol="p_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_basis",
                "Total pressure for a fan with a duct at the outlet, static pressure for a fan that blows freely.",
                kind="choice",
                choices=("total", "static"),
                required=False,
                default="total",
                default_reason="fan with a duct at the outlet",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.199,
                default_reason="standard air",
                hard_min=0.3,
                hard_max=3.0,
            ),
            Param(
                "input_power",
                "Electric power of the fan with motor and controller.",
                unit="kW",
                symbol="P_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_power",
                "Shaft power of the fan, when the electric power is not known.",
                unit="kW",
                symbol="P_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of belt, motor and controller together, with the shaft power.",
                symbol="η_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "wanted_index",
                "Index that the fan has to reach.",
                symbol="FEI_w",
                required=False,
                default=1.0,
                default_reason="as good as the reference fan",
                hard_min=0.1,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("reference_shaft_power", "Shaft power of the reference fan.", "kW", "P_r"),
            Output("reference_belt_efficiency", "Efficiency of its belt drive.", "1", "η_t"),
            Output("reference_motor_efficiency", "Efficiency of its motor.", "1", "η_m"),
            Output("reference_power", "Electric power of the reference fan, FEP_ref.", "kW", "P_0"),
            Output("largest_power", "Largest electric power for the wanted index.", "kW", "P_x"),
            Output("electric_power", "Electric power of the fan, FEP.", "kW", "P_a"),
            Output("index", "Fan energy index.", "1", "FEI"),
            Output("saving", "Power saved against the reference fan.", "1", "s_p"),
        ),
        formulas=(
            "P_r = (Q + 0.118)·(p_f + 100·ρ/1.199)/(1000·η_0), Q in m³/s, η_0 = 0.66 total, 0.60 static",
            "η_t = 0.96·[P_r/(P_r + 1.64)]^0.05",
            "η_m = −0.003812·x⁴ + 0.025834·x³ − 0.072577·x² + 0.125559·x + 0.850274, x = log10(P_r/η_t); 0.962 from 185 kW on",
            "P_0 = P_r/(η_t·η_m), FEI = P_0/P_a, P_a = P_e or P_s/η_d, P_x = P_0/FEI_w",
        ),
        assumptions=(
            "The reference fan has a V-belt drive, a four pole 60 Hz motor of efficiency class IE3 and no speed control.",
            "Flow, pressure and power belong to the same duty point and the same density.",
        ),
        limitations=(
            "The index holds for one duty point; the same fan has another index at another point.",
            "The test procedure of the United States (10 CFR 431, subpart J) refers to ANSI/AMCA 214-21 and has rules of its own for test, scope and rounding; this is no certified rating.",
            "Circulating fans, jet fans and laboratory exhaust fans use total pressure even without a duct.",
        ),
        sources=(
            FAN_ENERGY_INDEX,
            FAN_INDEX_CODE,
        ),
        related=(
            "mechanical/Q-6302",
            "mechanical/Q-6001",
            "mechanical/Q-9101",
        ),
        formula=_formula,
    )
)
