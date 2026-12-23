"""mechanical/C-8107 — When a machine foundation needs no dynamic calculation (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8107"
_POWER = {"reciprocating": 80.0, "balanced_opposed": 500.0}


def _formula(v, ctx):
    kind = v["machine"]
    names = (
        ("exciting_force",)
        if kind == "rotating_compressor"
        else ("power", "machine_mass", "foundation_mass", "pressure", "bearing_capacity")
    )
    if kind == "vertical_compressor":
        ctx.warn("calculation_needed", "Foundations of vertical compressors always need a dynamic calculation.")
        return {"calculation_needed": 1.0}
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {kind} needs {', '.join(missing)}.", hint=f"Give {', '.join(names)}."
        )
    if kind == "rotating_compressor":
        uses = {"force_use": 100.0 * v["exciting_force"] / 20.0}
    else:
        uses = {
            "power_use": 100.0 * v["power"] / _POWER[kind],
            "mass_use": 100.0 * 5.0 * v["machine_mass"] / v["foundation_mass"],
            "pressure_use": 100.0 * v["pressure"] / (0.5 * v["bearing_capacity"]),
        }
    needed = max(uses.values()) >= 100.0 * (1.0 - 1e-12)
    if needed:
        ctx.warn("calculation_needed", "At least one condition is not met: calculate the vibration.")
    return {"calculation_needed": 1.0 if needed else 0.0, **uses}


register(
    Calculation(
        id=CALC_ID,
        name="When a machine foundation needs no dynamic calculation (GB 50040)",
        version="1.0.0",
        summary="Conditions under which the foundation of a small reciprocating machine or of a rotating compressor needs no vibration calculation, to GB 50040-2020, 5.1.4 and 4.2.6.",
        keywords=(
            "machine foundation",
            "small machine",
            "dynamic calculation",
            "reciprocating compressor",
            "rotating compressor",
            "动力机器基础",
            "不做动力计算",
            "可不进行动力计算",
            "往复式压缩机",
            "对称平衡型",
            "旋转式压缩机",
            "功率",
            "GB 50040",
        ),
        inputs=(
            Param(
                "machine",
                "Kind of machine. A balanced opposed machine has its cylinders on both sides of the crankshaft.",
                kind="choice",
                choices=("reciprocating", "balanced_opposed", "vertical_compressor", "rotating_compressor"),
            ),
            positive("power", "Power of the machine.", "kW", "P", False),
            positive("machine_mass", "Mass of the machine.", "t", "m_m", False),
            positive("foundation_mass", "Mass of the foundation.", "t", "m_f", False),
            positive("pressure", "Mean static pressure below the base, characteristic value.", "kPa", "p", False),
            positive("bearing_capacity", "Bearing capacity of the soil, characteristic value.", "kPa", "f_a", False),
            positive("exciting_force", "Total exciting force of a rotating compressor.", "kN", "F_v", False),
        ),
        outputs=(
            Output("calculation_needed", "1 when a dynamic calculation is needed, 0 when not.", "1", "c"),
            Output("power_use", "Power over its limit.", "percent", "η_P"),
            Output("mass_use", "Five times the mass of the machine over the mass of the foundation.", "percent", "η_m"),
            Output("pressure_use", "Pressure over half of the bearing capacity.", "percent", "η_p"),
            Output("force_use", "Exciting force over 20 kN.", "percent", "η_F"),
        ),
        formulas=(
            "reciprocating: η_P = P/80 kW; balanced_opposed: η_P = P/500 kW",
            "η_m = 5·m_m/m_f",
            "η_p = p/(0.5·f_a)",
            "rotating_compressor: η_F = F_v/20 kN",
            "c = 0 when all values stay below 100 %, else c = 1",
            "vertical_compressor: c = 1",
        ),
        assumptions=("All conditions must hold at the same time, and each value must stay below its limit.",),
        limitations=(
            SCOPE,
            "For rotating compressors the rule is for frame foundations with the sizes of 4.2.12, and when neither the maker nor the process sets special limits.",
            "The other checks stay: soil pressure (C-8006), eccentricity (C-8007) and settlement.",
        ),
        sources=(gb50040("5.1.4, 4.2.6", "Conditions for reciprocating machines and for rotating compressors."),),
        related=(
            "mechanical/C-8006",
            "mechanical/C-8101",
            "mechanical/C-8108",
            "mechanical/C-8405",
        ),
        formula=_formula,
    )
)
