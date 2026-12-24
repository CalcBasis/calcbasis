"""mechanical/C-5003 — Modulus of subgrade reaction from the settlement (UFC 3-220-20, IS 2950)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._bearing import ufc_mechanics
from ._gb import positive, zero
from ._raft import SPRINGS, is2950

CALC_ID = "mechanical/C-5003"
SCOPE = "The definition of the modulus, for the mean pressure and the mean settlement of one footing."


def _formula(v, ctx):
    pressure = v["pressure"]
    if (pressure is None) == (v["load"] is None or v["area"] is None):
        raise CalcError(
            "missing_input" if pressure is None else "invalid_value",
            f"{CALC_ID}: give either pressure, or load and area.",
            hint="The pressure must belong to the same load as the settlement.",
        )
    if pressure is None:
        pressure = v["load"] / v["area"]
    elif v["load"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: load and pressure are given together.", hint="Leave one of them out."
        )
    quick, slow = v["settlement"], v["later_settlement"]
    k, lasting = pressure / quick, pressure / (quick + slow)
    result = {"subgrade_modulus": k, "lasting_modulus": lasting, "pressure": pressure, "total_settlement": quick + slow}
    if v["spring_area"] is not None:
        result["spring"] = k * 1000.0 * v["spring_area"]
        result["lasting_spring"] = lasting * 1000.0 * v["spring_area"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Modulus of subgrade reaction from the settlement (UFC 3-220-20, IS 2950)",
        version="1.0.0",
        summary="Modulus of subgrade reaction as the pressure below a footing over its settlement, for quick loads and with the settlement that comes with time, and the stiffness of single springs for a structural model.",
        keywords=(
            "modulus of subgrade reaction",
            "coefficient of subgrade reaction",
            "spring stiffness",
            "settlement",
            "mat foundation",
            "soil spring",
            "基床系数",
            "沉降反算",
            "地基弹簧刚度",
            "筏板",
            "基底压力",
            "UFC 3-220-20",
        ),
        inputs=(
            positive("pressure", "Mean pressure on the soil that causes the settlement.", "kPa", "q", False),
            positive("load", "Load on the footing, in place of pressure.", "kN", "N", False),
            positive("area", "Area of the base, together with load.", "m**2", "A", False),
            positive("settlement", "Mean settlement that comes at once.", "mm", "s_i"),
            zero(
                "later_settlement",
                "Mean settlement that comes with time, for example from consolidation.",
                "mm",
                "s_c",
                "no slow settlement",
            ),
            positive("spring_area", "Area of the base that one spring of a model stands for.", "m**2", "A_n", False),
        ),
        outputs=(
            Output("subgrade_modulus", "Modulus for quick loads.", "MPa/m", "k_s"),
            Output("lasting_modulus", "Modulus for lasting loads, with all settlement.", "MPa/m", "k_sc"),
            Output("pressure", "Mean pressure used.", "kPa", "q_m"),
            Output("total_settlement", "All settlement.", "mm", "s_t"),
            Output("spring", "Stiffness of one spring for quick loads.", "kN/m", "K_n"),
            Output("lasting_spring", "Stiffness of one spring for lasting loads.", "kN/m", "K_nc"),
        ),
        formulas=(
            "q_m = q, or N/A",
            "k_s = q_m/s_i",
            "k_sc = q_m/(s_i + s_c), s_t = s_i + s_c",
            "K_n = k_s·A_n, K_nc = k_sc·A_n",
        ),
        assumptions=(
            SPRINGS,
            "The settlement comes from the same pressure. For a deep pit this is the pressure above that of the old soil.",
        ),
        limitations=(
            SCOPE,
            "One modulus for a whole raft gives an even settlement under an even load. A real raft on clay sinks more in the middle; use softer springs there.",
            "Calculate the settlement first, for example with mechanical/C-3001 or mechanical/C-3101.",
        ),
        sources=(
            ufc_mechanics("5-4.5 and Appendix B, B-4.5", "Definition, and an example with quick and slow settlement."),
            is2950("Appendix B, B-4.1", "Mean pressure over mean settlement of a stiff raft."),
        ),
        related=(
            "mechanical/C-5001",
            "mechanical/C-5002",
            "mechanical/C-5004",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
