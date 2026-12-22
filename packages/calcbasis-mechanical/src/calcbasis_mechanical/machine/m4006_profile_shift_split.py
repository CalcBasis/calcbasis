"""mechanical/M-4006 — division of the profile shift between pinion and gear."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._gear import HELIX, IS_3756, PRESSURE, gear, virtual_teeth

CALC_ID = "mechanical/M-4006"


def conventional(teeth: float) -> tuple[float, float]:
    """Lower and upper conventional limit of one gear, IS 3756, 7.1 (teeth ≥ 6)."""
    upper = 0.6 if teeth <= 10.0 else min(0.5 + 0.01 * teeth, 1.0)
    if teeth <= 12.0:
        return 0.05 * (18.0 - teeth), upper
    if teeth <= 20.0:
        return 0.0375 * (20.0 - teeth), upper
    return max((20.0 - teeth) / 60.0, -0.5), upper


def recommended(teeth: float) -> tuple[float, float]:
    """Lower and upper recommended limit of one gear, IS 3756, 7.2 (teeth ≥ 6)."""
    return max(0.025 * (30.0 - teeth), -0.5), 0.6


def _formula(v, ctx):
    data = {**v, "profile_shift": 0.0, "module": 1.0}
    first, second = gear(CALC_ID, data, "teeth_1"), gear(CALC_ID, data, "teeth_2")
    if first.z > second.z:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pinion ({first.z} teeth) has more teeth than the gear ({second.z}).",
            hint="Swap the two numbers of teeth; gear 1 is the smaller one.",
        )
    ratio, total = second.z / first.z, v["shift_sum"]
    used = min(ratio, 5.0)
    small = v["distribution_factor"] * (used - 1.0) / (used + 1.0) + total / (used + 1.0)
    shifts = (small, total - small)
    result = {"profile_shift_1": shifts[0], "profile_shift_2": shifts[1], "ratio_used": used}
    for i, (g, x) in enumerate(zip((first, second), shifts, strict=True), 1):
        teeth, name = virtual_teeth(g), "pinion" if i == 1 else "gear"
        result[f"virtual_teeth_{i}"] = teeth
        if teeth < 6.0 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the {name} has {teeth:.3g} virtual teeth; the rules of IS 3756 start at 6.",
                hint="Take more teeth.",
            )
        low, high = conventional(teeth)
        least, most = recommended(teeth)
        result[f"lower_limit_{i}"], result[f"upper_limit_{i}"] = low, high
        if not low - 1e-9 <= x <= high + 1e-9:
            ctx.warn(
                f"shift_{i}_out_of_limits",
                f"x_{i} = {x:.4g} of the {name} is outside {low:.3g} to {high:.3g} (IS 3756, 7.1): expect undercut or a "
                "pointed tooth.",
            )
        elif not least - 1e-9 <= x <= most + 1e-9:
            ctx.warn(
                f"shift_{i}_needs_check",
                f"x_{i} = {x:.4g} of the {name} is outside the recommended {least:.3g} to {most:.3g} (IS 3756, 7.2): "
                "check the gear with mechanical/M-4003 and the pair with mechanical/M-4007.",
            )
    return result


def _limits(i: int, what: str) -> tuple[Output, ...]:
    return (
        Output(f"lower_limit_{i}", f"Lower limit for the {what}, IS 3756, 7.1.", "1", f"x_{i},low"),
        Output(f"upper_limit_{i}", f"Upper limit for the {what}, IS 3756, 7.1.", "1", f"x_{i},up"),
        Output(f"virtual_teeth_{i}", f"Virtual teeth of the {what}.", "1", f"z_v{i}", intermediate=True),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Profile shift divided between pinion and gear",
        version="1.0.0",
        summary=(
            "Profile shift coefficients of pinion and gear for a given sum after IS 3756 (based on DIN 3992 and ISO/TR "
            "4467), with the limits against undercut and pointed teeth."
        ),
        keywords=(
            "profile shift coefficient",
            "addendum modification coefficient",
            "x1 x2 gear",
            "DIN 3992",
            "ISO/TR 4467",
            "undercut limit",
            "变位系数分配",
            "变位系数",
            "齿轮变位",
        ),
        inputs=(
            positive("teeth_1", "Number of teeth of the pinion, the smaller gear.", None, "z_1"),
            positive("teeth_2", "Number of teeth of the gear.", None, "z_2"),
            Param(
                "shift_sum",
                "Sum of the two coefficients, for example from mechanical/M-4005.",
                unit="1",
                symbol="Σx",
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "distribution_factor",
                "Factor of the rule: 0.5 to 0.75 when the pinion drives, 0 to 0.5 when the gear drives.",
                unit="1",
                symbol="λ",
                default=0.5,
                default_reason="value common to both ranges of IS 3756",
                hard_min=0.0,
                hard_max=0.75,
            ),
            HELIX,
            PRESSURE,
        ),
        outputs=(
            Output("profile_shift_1", "Profile shift coefficient of the pinion.", "1", "x_1"),
            Output("profile_shift_2", "Profile shift coefficient of the gear.", "1", "x_2"),
            *_limits(1, "pinion"),
            *_limits(2, "gear"),
            Output("ratio_used", "Gear ratio used in the rule, at most 5.", "1", "u", intermediate=True),
        ),
        formulas=(
            "u = z_2/z_1, at most 5",
            "x_1 = λ·(u − 1)/(u + 1) + Σx/(u + 1)",
            "x_2 = Σx − x_1",
            "z_v = z/(cos²β_b·cos β)",
        ),
        assumptions=("20° basic rack with addendum 1·m and dedendum 1.25·m, for which the limits were set up.",),
        limitations=(
            "The rule gives balanced sliding and strength in the usual case, not an optimum for one criterion.",
            "Outside the recommended range the standard asks for a check of tip thickness, contact ratio and "
            "interference.",
            "External gears with parallel axes.",
        ),
        sources=(IS_3756,),
        related=("mechanical/M-4005", "mechanical/M-4003", "mechanical/M-4011"),
        formula=_formula,
    )
)
