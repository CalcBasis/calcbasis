"""mechanical/F-6114 — accumulator with gas bottles behind it."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._accumulator import HIGH, LOW, PRECHARGE, yield_ratio
from ._common import MECHANICS
from ._oil import ATMOSPHERE, EXPONENT, positive

CALC_ID = "mechanical/F-6114"


def _formula(v, ctx):
    share = yield_ratio(CALC_ID, v, v["polytropic_exponent"])
    size, patm = v["accumulator_volume"], v["atmospheric_pressure"]
    held = 1.0 - ((v["precharge_pressure"] + patm) / (v["maximum_pressure"] + patm)) ** (1.0 / v["polytropic_exponent"])
    room = v["largest_fill"] * size
    bottles = v["bottle_volume"] * v["bottle_count"]
    gas = size + bottles
    out = {
        "usable_volume": gas * share,
        "oil_at_maximum": gas * held,
        "fill_share": gas * held / size,
        "largest_bottle_volume": max(0.0, room / held - size),
        "without_bottles": size * share,
        "gas_volume": gas,
    }
    wanted = v["wanted_volume"]
    if wanted is not None:
        need = wanted / share
        out["needed_bottle_volume"] = max(0.0, need - size)
        out["needed_accumulator_volume"] = need * held / v["largest_fill"]
        if gas * share < wanted * (1.0 - 1e-9):
            ctx.warn("too_little_oil", "The accumulator with its bottles gives less oil than wanted.")
    if gas * held > room * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at the maximum pressure {gas * held:.4g} L of oil would have to fit, but the accumulator takes "
            f"{room:.4g} L. No result is returned.",
            hint=f"At most {max(0.0, room / held - size):.4g} L of bottles go with it; or raise the precharge.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulator with back-up gas bottles: usable oil and bottle volume",
        version="1.0.0",
        summary=(
            "Oil a piston or transfer-type accumulator gives when nitrogen bottles enlarge its gas side, whether "
            "the oil still fits into the accumulator at the maximum pressure, and the bottle volume for a wanted "
            "amount of oil."
        ),
        keywords=(
            "accumulator back-up bottles",
            "gas side volume enlarged accumulator",
            "gas bottle volume piston accumulator",
            "transfer accumulator with gas bottles",
            "increase usable volume small pressure difference",
            "蓄能器 后备气瓶",
            "蓄能器 加气瓶",
            "氮气瓶组 活塞蓄能器",
            "气瓶容积 蓄能器",
            "小压差 大容量 蓄能器",
        ),
        inputs=(
            positive("accumulator_volume", "Gas volume of the accumulator alone when it holds no oil.", "L", "V_A"),
            positive("bottle_volume", "Volume of one gas bottle.", "L", "V_B"),
            Param(
                "bottle_count",
                "Number of bottles.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one bottle",
                hard_min=0.0,
                whole=True,
            ),
            PRECHARGE,
            LOW,
            HIGH,
            EXPONENT,
            Param(
                "largest_fill",
                "Largest share of the accumulator that may fill with oil, from its maker.",
                symbol="x_f",
                required=False,
                default=1.0,
                default_reason="piston may go to its end; enter less for a bladder",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("wanted_volume", "Oil wanted between the two pressures.", "L", "ΔV_s", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("usable_volume", "Oil given between the two pressures.", "L", "ΔV"),
            Output("oil_at_maximum", "Oil in the accumulator at the maximum pressure.", "L", "V_f"),
            Output("fill_share", "That oil over the volume of the accumulator.", "1", "x_2"),
            Output("largest_bottle_volume", "Bottle volume at which the accumulator is just full.", "L", "V_Bmax"),
            Output("without_bottles", "Oil the accumulator would give without bottles.", "L", "ΔV_A"),
            Output("gas_volume", "Gas volume of accumulator and bottles.", "L", "V_G"),
            Output("needed_bottle_volume", "Bottle volume for the wanted oil.", "L", "V_Bs"),
            Output("needed_accumulator_volume", "Least accumulator volume that takes the oil for it.", "L", "V_As"),
        ),
        formulas=(
            "V_G = V_A + z·V_B",
            "y = (p_0/p_1)^(1/n) − (p_0/p_2)^(1/n), h = 1 − (p_0/p_2)^(1/n)",
            "ΔV = y·V_G, ΔV_A = y·V_A",
            "V_f = h·V_G ≤ x_f·V_A, x_2 = V_f/V_A",
            "V_Bmax = x_f·V_A/h − V_A",
            "V_Bs = ΔV_s/y − V_A, V_As = h·ΔV_s/(y·x_f)",
        ),
        assumptions=(
            (
                "The gas in the bottles and in the accumulator has the same pressure and changes state together; "
                "pressures are absolute."
            ),
            ("The volume of the gas pipes counts as part of the bottles."),
        ),
        limitations=(
            (
                "Gas in the bottles does not follow the oil temperature: a fast change is nearer to an exponent "
                "of 1.4 or more."
            ),
            ("Above about 200 bar nitrogen is stiffer than the ideal gas, see mechanical/F-6003."),
            ("A bladder accumulator needs a transfer type for this, and its maker limits the oil it may take."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-6101",
            "mechanical/F-6102",
            "mechanical/F-6003",
        ),
        formula=_formula,
    )
)
