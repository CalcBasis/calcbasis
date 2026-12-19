"""mechanical/G-3612 — GB 50017 camber of a beam and the deflection left after it."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3612"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.4.3; Annex B.1.1 note 2",
    note="Members under transverse load may be cambered; the camber depends on need and may be taken as the "
    "deflection from the characteristic dead load plus half the characteristic live load. When the camber "
    "only serves appearance, the member deflection is the calculated deflection under characteristic dead "
    "and live load less the camber. In Annex B.1 the limit [v_T] is for the deflection from permanent and "
    "variable loads less any camber, and [v_Q] for the deflection from variable loads. "
    "Method cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 "
    "on 2026-12-19.",
)


def suggested_camber(dead: float, live: float) -> float:
    return dead + 0.5 * live


def _formula(v, ctx):
    dead, live = v["dead_deflection"], v["live_deflection"]
    suggested = suggested_camber(dead, live)
    camber = v["camber"] if v["camber"] is not None else suggested
    total = dead + live
    out = {
        "suggested_camber": suggested,
        "total_deflection": total,
        "net_deflection": total - camber,
    }
    if camber > total:
        ctx.warn("camber_exceeds_deflection", "The camber is larger than the total deflection: the beam stays hogged.")
    limits = [v[n] is not None for n in ("span", "total_limit")]
    if any(limits):
        if not all(limits):
            raise CalcError(
                "invalid_value",
                "The deflection check needs both the span and the limit.",
                hint="Enter span and total_limit (for l/400 enter 400), or neither.",
            )
        out["total_utilisation"] = out["net_deflection"] / (v["span"] / v["total_limit"])
        if out["total_utilisation"] > 1.0 + 1e-12:
            ctx.warn("limit_exceeded", "The deflection after camber exceeds the limit.")
    if v["live_limit"] is not None:
        if v["span"] is None:
            raise CalcError(
                "invalid_value",
                "The live-load deflection check needs the span.",
                hint="Enter span.",
            )
        out["live_utilisation"] = live / (v["span"] / v["live_limit"])
        if out["live_utilisation"] > 1.0 + 1e-12:
            ctx.warn("live_limit_exceeded", "The live-load deflection exceeds its limit; camber does not help here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam camber and deflection after camber (GB 50017)",
        version="1.0.0",
        summary=(
            "Camber of a beam as the dead-load deflection plus half the live-load deflection per GB 50017 "
            "clause 3.4.3, the deflection that remains after a chosen camber, and optional checks against "
            "the limits on total and live-load deflection."
        ),
        keywords=(
            "GB 50017 beam camber",
            "precamber dead load plus half live load",
            "deflection after camber check",
            "camber steel girder truss",
            "起拱 预拱度",
            "恒载加二分之一活载 挠度 起拱值",
            "起拱后挠度验算",
            "钢梁 预起拱",
        ),
        inputs=(
            Param(
                "dead_deflection",
                "Deflection under the characteristic dead load.",
                unit="mm",
                symbol="v_G",
                hard_min=0.0,
            ),
            Param(
                "live_deflection",
                "Deflection under the characteristic live load.",
                unit="mm",
                symbol="v_Q",
                hard_min=0.0,
            ),
            Param(
                "camber",
                "Camber provided; left out, the suggested value is used.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            Param("span", "Span (twice the length for a cantilever).", unit="mm", symbol="l", required=False, **_POS),
            Param(
                "total_limit",
                "Denominator k of the limit l/k on the deflection from dead plus live load.",
                symbol="k_T",
                required=False,
                **_POS,
            ),
            Param(
                "live_limit",
                "Denominator k of the limit l/k on the live-load deflection.",
                symbol="k_Q",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("suggested_camber", "Dead-load deflection plus half the live-load deflection.", "mm", "c_0"),
            Output("net_deflection", "Deflection under dead plus live load less the camber.", "mm", "v_T"),
            Output("total_deflection", "Deflection under dead plus live load before camber.", "mm", "v_G+v_Q"),
            Output("total_utilisation", "Deflection after camber divided by its limit.", "1", "η_T"),
            Output("live_utilisation", "Live-load deflection divided by its limit.", "1", "η_Q"),
        ),
        formulas=(
            "c_0 = v_G + 0.5·v_Q",
            "v_T = v_G + v_Q − c",
            "v_T ≤ l/k_T; v_Q ≤ l/k_Q",
        ),
        assumptions=(
            "Deflections are elastic values under characteristic loads at the same point of the span.",
            "The camber follows the shape of the deflection curve, so subtracting at one point is enough.",
        ),
        limitations=(
            "The camber curve along the span and fabrication tolerances are not given.",
            "The limits themselves are inputs (Annex B.1 of the standard).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-8006", "mechanical/G-8210"),
        formula=_formula,
    )
)
