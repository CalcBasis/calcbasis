"""mechanical/X-2103 — stages from the reflux by three fits of the Gilliland chart."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error

CALC_ID = "mechanical/X-2103"


FITS = Source(
    title="An improvement to the shortcut method for distillation: fits of the Gilliland correlation",
    publisher="Chemical Engineering Education",
    license_status="method_cited",
    url="https://journals.flvc.org/cee/article/view/119093/125190",
    note="Table 1 lists the fits of Liddle, Molokanov and Eduljee with their constants and ranges.",
)
LECTURE = Source(
    title="Distillation, lecture slides (in Chinese)",
    publisher="China University of Petroleum, Beijing",
    license_status="method_cited",
    url="https://www.cup.edu.cn/cgzsw/docs/2021-12/a941725497eb4c97ac5f4736412a88df.pdf",
    note="Same equations of Molokanov and Eduljee, and the range of the chart.",
)


def _formula(v, ctx):
    least, reflux = v["minimum_reflux"], v["reflux_ratio"]
    if reflux <= least:
        raise scope_error(CALC_ID, "the reflux is not above the least one.", "Raise the reflux ratio.")
    x = (reflux - least) / (reflux + 1.0)

    def stages(y):
        return (y + v["minimum_stages"]) / (1.0 - y)

    first = stages(1.0 - math.exp((1.0 + 54.4 * x) / (11.0 + 117.2 * x) * (x - 1.0) / math.sqrt(x)))
    second = stages(0.75 * (1.0 - x**0.5668))
    out = {"abscissa": x, "stages_molokanov": first, "stages_eduljee": second, "reflux_factor": reflux / least}
    counts = [first, second]
    if 0.02 <= x <= 0.8:
        out["stages_liddle"] = stages(0.545827 - 0.591422 * x + 0.002743 / x)
        counts.append(out["stages_liddle"])
    out["spread"] = max(counts) - min(counts)
    if x < 0.02:
        ctx.warn("near_minimum", "So close to the least reflux the fits are not reliable; count the stages.")
    if not 0.53 <= least <= 9.09 or not 3.4 <= v["minimum_stages"] <= 60.3:
        ctx.warn(
            "outside_chart", "The chart was drawn for least reflux ratios of 0.53 to 9.09 and 3.4 to 60.3 least stages."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ideal stages from the reflux: three fits of the Gilliland chart compared",
        version="1.0.0",
        summary=(
            "Ideal stages of a column at a chosen reflux ratio from the least stages and the least reflux, by the "
            "fits of Molokanov, Eduljee and Liddle to the Gilliland chart, with the spread between them."
        ),
        keywords=(
            "Gilliland correlation",
            "Molokanov equation",
            "Eduljee equation",
            "Liddle equation",
            "shortcut distillation stages reflux",
            "吉利兰 关联",
            "Gilliland 图 拟合式",
            "Molokanov 式",
            "Eduljee 式",
            "回流比 理论板数 简捷法",
        ),
        inputs=(
            Param(
                "minimum_stages",
                "Ideal stages at total reflux, with the reboiler.",
                unit="1",
                symbol="N_m",
                hard_min=1.0,
                hard_max=500.0,
            ),
            positive("minimum_reflux", "Least reflux ratio.", "1", "R_m", hard_max=1000.0),
            positive("reflux_ratio", "Reflux ratio of the column.", "1", "R", hard_max=10000.0),
        ),
        outputs=(
            Output("abscissa", "Reflux group of the chart.", "1", "X_G"),
            Output("stages_molokanov", "Ideal stages with the reboiler after Molokanov.", "1", "N_1"),
            Output("stages_eduljee", "The same after Eduljee.", "1", "N_2"),
            Output("stages_liddle", "The same after Liddle, for a reflux group of 0.02 to 0.8.", "1", "N_3"),
            Output("spread", "Largest less smallest number of stages.", "1", "δ_N"),
            Output("reflux_factor", "Reflux over the least reflux.", "1", "f_R"),
        ),
        formulas=(
            "X_G = (R − R_m)/(R + 1), Y_G = (N − N_m)/(N + 1)",
            "Molokanov: Y_G = 1 − exp[(1 + 54.4·X_G)/(11 + 117.2·X_G)·(X_G − 1)/√X_G]",
            "Eduljee: Y_G = 0.75·(1 − X_G^0.5668)",
            "Liddle: Y_G = 0.545827 − 0.591422·X_G + 0.002743/X_G",
            "N = (Y_G + N_m)/(1 − Y_G)",
            "δ_N = max N − min N, f_R = R/R_m",
        ),
        assumptions=(
            (
                "The chart was drawn from 61 cases with 2 to 11 components, least reflux ratios of 0.53 to 9.09 and "
                "3.4 to 60.3 least stages."
            ),
        ),
        limitations=(
            "The chart itself scatters by several stages; the fits are no better than it.",
            "Near the least reflux the fits differ most. Count the stages for a final design.",
            "Take care with mixtures whose volatility changes much between top and bottom.",
        ),
        sources=(
            FITS,
            LECTURE,
        ),
        related=(
            "mechanical/S-4011",
            "mechanical/X-2102",
            "mechanical/X-2003",
            "mechanical/X-2101",
        ),
        formula=_formula,
    )
)
