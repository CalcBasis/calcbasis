"""mechanical/Y-8001 — martensite start temperature from the composition."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MS_CAMBRIDGE, scope_error

CALC_ID = "mechanical/Y-8001"


# constant, then the factors of C, Mn, Cr, Ni, Si, Mo, W in °F per percent
FAHRENHEIT = {
    "payson_savage": (930.0, 570.0, 60.0, 50.0, 30.0, 20.0, 20.0, 20.0),
    "rowland_lyle": (930.0, 600.0, 60.0, 50.0, 30.0, 20.0, 20.0, 20.0),
    "grange_stewart": (1000.0, 650.0, 70.0, 70.0, 35.0, 0.0, 50.0, 0.0),
    "nehrenberg": (930.0, 540.0, 60.0, 40.0, 30.0, 20.0, 20.0, 0.0),
}


def _formula(v, ctx):
    c, mn, cr, ni = v["carbon"], v["manganese"], v["chromium"], v["nickel"]
    si, mo, w, co = v["silicon"], v["molybdenum"], v["tungsten"], v["cobalt"]
    amounts = (c, mn, cr, ni, si, mo, w)
    out = {}
    for name, (start, *factors) in FAHRENHEIT.items():
        out[name] = (start - sum(f * x for f, x in zip(factors, amounts, strict=True)) - 32.0) / 1.8
    product = 925.0 * (1.0 - 0.620 * c) * (1.0 - 0.092 * mn) * (1.0 - 0.033 * si) * (1.0 - 0.045 * ni)
    product *= (1.0 - 0.070 * cr) * (1.0 - 0.029 * mo) * (1.0 - 0.018 * w) * (1.0 + 0.120 * co)
    out["carapella"] = (product - 32.0) / 1.8
    out["steven_haynes"] = 561.0 - 474.0 * c - 33.0 * mn - 17.0 * cr - 17.0 * ni - 21.0 * mo
    out["andrews_linear"] = 539.0 - 423.0 * c - 30.4 * mn - 12.1 * cr - 17.7 * ni - 7.5 * mo
    out["andrews_product"] = (
        512.0 - 453.0 * c - 16.9 * ni + 15.0 * cr - 9.5 * mo + 217.0 * c**2 - 71.5 * c * mn - 67.6 * c * cr
    )
    values = list(out.values())
    if min(values) < -273.15:
        raise scope_error(CALC_ID, "the formulae do not hold for so much alloy.", "They were made for low alloy steel.")
    if max(values) - min(values) > 60.0:
        ctx.warn("formulae_disagree", "The formulae differ by more than 60 K: this composition is outside their data.")
    return out | {"mean_temperature": sum(values) / 8.0, "lowest": min(values), "highest": max(values)}


register(
    Calculation(
        id=CALC_ID,
        name="Martensite start temperature from the composition",
        version="1.0.0",
        summary="Martensite start temperature of a steel by eight published formulae from its composition, with their mean and spread.",
        keywords=(
            "martensite start temperature",
            "Ms temperature",
            "Andrews",
            "Steven Haynes",
            "quench cracking",
            "马氏体开始温度",
            "Ms点",
            "马氏体转变点",
        ),
        inputs=(
            Param(
                "carbon",
                "Carbon dissolved in the austenite.",
                unit="percent",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.2,
            ),
            Param("manganese", "Manganese.", unit="percent", symbol="Mn", hard_min=0.0, hard_max=3.0),
            Param(
                "silicon",
                "Silicon.",
                unit="percent",
                symbol="Si",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "nickel",
                "Nickel.",
                unit="percent",
                symbol="Ni",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=6.0,
            ),
            Param(
                "chromium",
                "Chromium.",
                unit="percent",
                symbol="Cr",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=6.0,
            ),
            Param(
                "molybdenum",
                "Molybdenum.",
                unit="percent",
                symbol="Mo",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "tungsten",
                "Tungsten.",
                unit="percent",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "cobalt",
                "Cobalt.",
                unit="percent",
                symbol="Co",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("mean_temperature", "Mean of the eight formulae.", "degC", "M_s"),
            Output("lowest", "Lowest of the eight.", "degC", "M_1"),
            Output("highest", "Highest of the eight.", "degC", "M_2"),
            Output("payson_savage", "Formula of Payson and Savage.", "degC", "M_PS"),
            Output("carapella", "Formula of Carapella.", "degC", "M_C"),
            Output("rowland_lyle", "Formula of Rowland and Lyle.", "degC", "M_RL"),
            Output("grange_stewart", "Formula of Grange and Stewart.", "degC", "M_GS"),
            Output("nehrenberg", "Formula of Nehrenberg.", "degC", "M_N"),
            Output("steven_haynes", "Formula of Steven and Haynes.", "degC", "M_SH"),
            Output("andrews_linear", "Formula of Andrews, linear.", "degC", "M_AL"),
            Output("andrews_product", "Formula of Andrews with products.", "degC", "M_AP"),
        ),
        formulas=(
            "M_SH = 561 − 474·C − 33·Mn − 17·Cr − 17·Ni − 21·Mo",
            "M_AL = 539 − 423·C − 30.4·Mn − 12.1·Cr − 17.7·Ni − 7.5·Mo",
            "M_AP = 512 − 453·C − 16.9·Ni + 15·Cr − 9.5·Mo + 217·C² − 71.5·C·Mn − 67.6·C·Cr",
            "M_GS = (1000 − 650·C − 70·Mn − 70·Cr − 35·Ni − 50·Mo − 32)/1.8, others alike",
            "M_s = mean of the eight",
        ),
        assumptions=(
            "All carbon and alloy given is dissolved in the austenite.",
            "The effect of the grain size is not included.",
        ),
        limitations=(
            "The source gives no range and no accuracy for the formulae; the spread is only a hint.",
            "For low and medium alloy steel. Stainless and tool steels need their own relations.",
            "If carbides stay undissolved, give the carbon of the austenite and not that of the steel.",
        ),
        sources=(MS_CAMBRIDGE,),
        related=(
            "mechanical/Y-8003",
            "mechanical/Y-8010",
            "mechanical/H-8202",
        ),
        formula=_formula,
    )
)
