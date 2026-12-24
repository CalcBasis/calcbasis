"""mechanical/R-6408 — Hooks, compression anchorage and compression laps (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._aci import (
    FC,
    FY,
    INCH,
    PSI,
    SCOPE_CODES,
    aci318,
    check_range,
    root_psi,
)

CALC_ID = "mechanical/R-6408"
BUNDLES = {"single": 1.0, "three": 1.2, "four": 1.33}
LAP_TIES = {"none": 1.0, "ties": 0.83, "spiral": 0.75}


def _formula(v, ctx):
    f, fy, bar = v["concrete_strength"], v["yield_strength"], v["bar_diameter"]
    check_range("aci318_95", f, None, CALC_ID)
    if fy > 80000.0 * PSI * (1.0 + 1e-3):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the code allows bars up to 80000 psi (551.6 MPa).",
            hint="Enter the strength of the bars that the code covers (9.4).",
        )
    root, steel = root_psi(f), fy / PSI
    thick = bar > 36.0 * (1.0 + 1e-9)
    if thick and (v["hook_cover"] == "yes" or v["hook_ties"] == "yes"):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: cover and ties only shorten the hooks of bars up to No. 11 (36 mm).",
            hint="Choose no for hook_cover and hook_ties.",
        )
    part = v["needed_share"] / 100.0
    basic = 1200.0 * bar / root
    factor = steel / 60000.0 * part
    factor *= 0.7 if v["hook_cover"] == "yes" else 1.0
    factor *= 0.8 if v["hook_ties"] == "yes" else 1.0
    factor *= 1.3 if v["lightweight"] == "yes" else 1.0
    factor *= 1.2 if v["epoxy"] == "yes" else 1.0
    hook = max(basic * factor, 8.0 * bar, 6.0 * INCH)
    bend = 6.0 if bar <= 26.0 * (1.0 + 1e-9) else 10.0 if thick else 8.0
    more = BUNDLES[v["bundle"]]
    pressed = max(0.02 * steel / root, 0.0003 * steel) * bar * part * more
    pressed *= 0.75 if v["dense_ties"] == "yes" else 1.0
    result = {
        "basic_hook": basic,
        "hook_factor": factor,
        "hook_length": hook,
        "bend_diameter": bend * bar,
        "right_angle_tail": 12.0 * bar,
        "half_circle_tail": max(4.0 * bar, 2.5 * INCH),
        "compression_length": max(pressed, 8.0 * INCH),
    }
    if thick:
        ctx.warn(
            "no_lap",
            "Bars above No. 11 (36 mm) must not be lapped with each other. No lap length is given (12.14.2.1).",
        )
    else:
        lap = (0.0005 * steel if steel <= 60000.0 * (1.0 + 2e-3) else 0.0009 * steel - 24.0) * bar * more
        lap *= 4.0 / 3.0 if f < 3000.0 * PSI * (1.0 - 1e-3) else 1.0
        result["compression_lap"] = max(lap * LAP_TIES[v["lap_ties"]], 12.0 * INCH)
    if v["available_length"] is not None:
        result["utilization"] = 100.0 * hook / v["available_length"]
        if hook > v["available_length"] * (1.0 + 1e-9):
            ctx.warn(
                "hook_too_short",
                "There is not enough room for the hook. Use thinner bars, more bars or more cover and ties.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hooks, compression anchorage and compression laps (ACI 318-95)",
        version="1.0.0",
        summary="Development length of a standard hook, of a bar in compression, and the lap of bars in compression, to ACI 318-95, 7.1, 12.3 to 12.5, 12.16 and 12.17.",
        keywords=(
            "standard hook",
            "hooked bar",
            "development length",
            "compression development length",
            "compression lap splice",
            "column splice",
            "bend diameter",
            "ACI 318",
            "弯钩锚固",
            "标准弯钩",
            "受压锚固长度",
            "受压搭接",
            "弯弧内径",
            "美标锚固",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the bar.", "mm", "d_b"),
            FC,
            FY,
            Param(
                "hook_cover",
                "Whether the side cover of the hook is at least 2.5 in (64 mm), and the cover behind a 90 degree hook at least 2 in (51 mm).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the longer hook",
            ),
            Param(
                "hook_ties",
                "Whether ties at most 3 bar diameters apart enclose the hook over its whole length.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the longer hook",
            ),
            Param(
                "lightweight",
                "Whether the concrete has light aggregate.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="normal weight concrete",
            ),
            Param(
                "epoxy",
                "Whether the bar has an epoxy coating.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="plain bars",
            ),
            Param(
                "bundle",
                "Single bar, or bar in a bundle of three or four. For compression only.",
                kind="choice",
                choices=("single", "three", "four"),
                default="single",
                default_reason="single bars",
            ),
            Param(
                "dense_ties",
                "Compression: whether a spiral of at least 1/4 in with a pitch up to 4 in, or No. 4 ties up to 4 in apart, enclose the bar.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the longer anchorage",
            ),
            Param(
                "lap_ties",
                "Ties around a compression lap. ties: at least 0.0015·h·s of tie area. spiral: column with a spiral.",
                kind="choice",
                choices=("none", "ties", "spiral"),
                default="none",
                default_reason="the longer lap",
            ),
            Param(
                "needed_share",
                "Needed over given area of the bars. Use 100 % where the bars must reach their yield strength.",
                unit="percent",
                symbol="p",
                default=100.0,
                default_reason="fully used bars",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive(
                "available_length",
                "Room for the hook, from the critical section to the outside of the bend.",
                "mm",
                "l_av",
                False,
            ),
        ),
        outputs=(
            Output(
                "hook_length",
                "Development length of the hook, from the critical section to the outside of the bend.",
                "mm",
                "l_dh",
            ),
            Output("basic_hook", "Basic length for Grade 60.", "mm", "l_hb"),
            Output("hook_factor", "Product of the factors of 12.5.3.", "1", "k_h"),
            Output("bend_diameter", "Least inside diameter of the bend.", "mm", "D"),
            Output("right_angle_tail", "Straight end of a 90 degree hook.", "mm", "l_90"),
            Output("half_circle_tail", "Straight end of a 180 degree hook.", "mm", "l_180"),
            Output("compression_length", "Development length of the bar in compression.", "mm", "l_dc"),
            Output("compression_lap", "Lap of bars in compression. Not given above No. 11.", "mm", "l_s"),
            Output("utilization", "Length of the hook over the room for it.", "percent", "η"),
        ),
        formulas=(
            "l_dh = k_h·l_hb ≥ max(8·d_b, 6 in), l_hb = 1200·d_b/√f_ck in psi",
            "k_h = f_yk/60000·p, times 0.7 for cover, 0.8 for ties, 1.3 for light concrete, 1.2 for epoxy",
            "D = 6·d_b up to No. 8, 8·d_b up to No. 11, else 10·d_b",
            "l_90 = 12·d_b, l_180 = 4·d_b ≥ 2.5 in",
            "l_dc = max(0.02·f_yk/√f_ck, 0.0003·f_yk)·d_b·p ≥ 8 in, times 0.75 in dense ties",
            "l_s = 0.0005·f_yk·d_b, or (0.0009·f_yk − 24)·d_b above 60000 psi",
            "l_s times 4/3 for f_ck < 3000 psi, 0.83 for ties, 0.75 for a spiral, l_s ≥ 12 in",
            "bundles: l_dc and l_s times 1.2 for three bars, 1.33 for four",
        ),
        assumptions=("√f_ck counts up to 100 psi.",),
        limitations=(
            SCOPE_CODES,
            "Hooks do not help bars in compression (12.5.5).",
            "At a free end of a member with cover below 2.5 in the hook needs ties at most 3 bar diameters apart, and the factor 0.8 does not count (12.5.4).",
            "Straight bars in tension and their laps are in C-1412. Laps of bars of different size are not covered.",
        ),
        sources=(
            aci318("7.1 and 7.2", "Hooks and bends."),
            aci318("12.3 and 12.4", "Bars in compression and bundles."),
            aci318("12.5", "Hooks."),
            aci318("12.16 and 12.17", "Laps in compression."),
        ),
        related=(
            "mechanical/C-1412",
            "mechanical/R-2607",
            "mechanical/R-4603",
            "mechanical/R-6008",
        ),
        formula=_formula,
    )
)
