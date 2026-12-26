"""mechanical/Y-6005 — closed-die forging force with a shape factor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import VSSUT, need, reject_unused

CALC_ID = "mechanical/Y-6005"


FACTORS = {"simple_upsetting": (1.25, 2.5), "flashless_or_coining": (5.0, 8.0), "complex_with_flash": (8.0, 12.0)}


def _formula(v, ctx):
    own = v["own_shape_factor"]
    if v["shape"] == "own_factor":
        need(CALC_ID, v, ("own_shape_factor",), "an own factor")
        low = high = own
    else:
        reject_unused(CALC_ID, v, ("own_shape_factor",), "this kind of forging")
        low, high = FACTORS[v["shape"]]
    if v["shape"] == "complex_with_flash" and v["flash_area"] == 0.0:
        ctx.warn("flash_missing", "The flash land carries the highest pressure: add its area.")
    area = v["projected_area"] + v["flash_area"]
    out = {
        "force_low": low * v["flow_stress"] * area / 10000.0,
        "force_high": high * v["flow_stress"] * area / 10000.0,
        "factor_low": low,
        "factor_high": high,
        "total_area": area,
    }
    if v["press_force"] is not None:
        out["press_use"] = out["force_high"] / v["press_force"]
        if out["press_use"] > 1.0:
            ctx.warn("press_too_small", "The upper end of the force is above the rating of the press.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Closed-die forging force with a shape factor",
        version="1.0.0",
        summary="Range of the force for impression-die forging from flow stress, projected area with flash and the shape factor of Schey for simple, flashless and complex parts.",
        keywords=(
            "closed-die forging",
            "impression die",
            "forging load",
            "shape factor",
            "模锻力",
            "开式模锻",
            "锻压机吨位",
            "形状系数",
        ),
        inputs=(
            Param(
                "shape",
                "Kind of forging.",
                kind="choice",
                choices=("simple_upsetting", "flashless_or_coining", "complex_with_flash", "own_factor"),
            ),
            Param(
                "projected_area",
                "Projected area of the part in the direction of the blow.",
                unit="cm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flash_area",
                "Projected area of the flash land.",
                unit="cm**2",
                symbol="A_f",
                required=False,
                default=0.0,
                default_reason="no flash",
                hard_min=0.0,
            ),
            Param(
                "flow_stress",
                "Flow stress at the temperature and strain rate of forging.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "own_shape_factor",
                "Own shape factor from similar parts.",
                symbol="C_o",
                required=False,
                hard_max=30.0,
                hard_min=1.0,
            ),
            Param(
                "press_force",
                "Rated force of the press.",
                unit="MN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("force_low", "Lower end of the force.", "MN", "F_1"),
            Output("force_high", "Upper end of the force.", "MN", "F_2"),
            Output("factor_low", "Lower shape factor.", "1", "C_1"),
            Output("factor_high", "Upper shape factor.", "1", "C_2"),
            Output("total_area", "Projected area with flash.", "cm**2", "A_t"),
            Output("press_use", "Upper force over the rated force.", "1", "u"),
        ),
        formulas=(
            "F = C·σ_f·(A + A_f)",
            "C = 1.25 to 2.5 simple upsetting, 5 to 8 without flash, 8 to 12 complex with flash",
        ),
        assumptions=("The force is the largest one, reached when the die closes and the flash is thin.",),
        limitations=(
            "This is an estimate with a wide range. Compare with parts that have been forged before and derive an own factor from them.",
            "Thin webs and high ribs lie at the upper end or above.",
        ),
        sources=(VSSUT,),
        related=(
            "mechanical/Y-6001",
            "mechanical/Y-6003",
            "mechanical/Y-6008",
            "mechanical/Y-6009",
        ),
        formula=_formula,
    )
)
