"""mechanical/K-2309 — proportions of a welded crane box girder (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, positive

CALC_ID = "mechanical/K-2309"
KGF = 0.0980665  # MPa per kgf/cm²
FULL = 1235.0 * KGF
WEB = {"none": (81.0, 188.0), "one": (162.0, 376.0), "two": (243.0, 564.0)}


def _formula(v, ctx):
    stress = v["compression_stress"]
    tension = v["tension_stress"] if v["tension_stress"] is not None else stress
    ratios = {
        "span_depth": 1000.0 * v["span"] / v["depth"],
        "span_width": 1000.0 * v["span"] / v["width"],
        "plate_ratio": v["width"] / v["cover_thickness"],
        "web_ratio": v["web_depth"] / v["web_thickness"],
    }
    factor, cap = WEB[v["stiffeners"]]
    by_stress = factor * (tension / stress + 1.0) * math.sqrt(FULL / stress)
    web_limit = min(by_stress, cap)
    plate = ratios["plate_ratio"]
    allowed = FULL * math.sqrt((38.0 / plate) ** 3) if plate > 38.0 else FULL
    use = {
        "span_depth": ratios["span_depth"] / 25.0,
        "span_width": ratios["span_width"] / 60.0,
        "plate": plate / 60.0,
        "web": ratios["web_ratio"] / web_limit,
        "stress": stress / allowed,
    }
    names = {
        "span_depth": ("too_shallow", "The girder is too shallow: span over depth is above 25."),
        "span_width": ("too_narrow", "The girder is too narrow: span over width is above 60."),
        "plate": ("cover_too_thin", "The cover plate is too thin: width over thickness is above 60."),
        "web": ("web_too_thin", "The web is too thin for this stress and these stiffeners."),
        "stress": ("stress_too_high", "The compression is above the allowable stress of the cover plate."),
    }
    for key, value in use.items():
        if value > 1.0 + 1e-9:
            ctx.warn(*names[key])
    if v["web_depth"] > v["depth"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the web is deeper than the girder.", hint="Check web_depth.")
    order = list(use)
    worst = max(order, key=lambda key: use[key])
    return {
        "utilization": 100.0 * use[worst],
        "governing": 1.0 + order.index(worst),
        **ratios,
        "web_limit": web_limit,
        "least_web": v["web_depth"] / web_limit,
        "allowable_compression": allowed,
        "stress_utilization": 100.0 * use["stress"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Proportions of a welded crane box girder",
        version="1.0.0",
        summary="Checks span over depth, span over width, cover plate and web slenderness of a welded box girder of a bridge crane, and gives the allowable compression of the cover plate, by IS 807.",
        keywords=(
            "crane box girder proportions",
            "span to depth ratio crane girder",
            "web height thickness ratio longitudinal stiffener",
            "cover plate width thickness ratio",
            "IS 807",
            "箱形主梁高跨比",
            "主梁腹板高厚比",
            "翼缘板宽厚比",
        ),
        inputs=(
            positive("span", "Span of the crane.", "m", "l"),
            positive("depth", "Depth of the girder.", "mm", "h"),
            positive("width", "Width of the girder.", "mm", "b"),
            positive("cover_thickness", "Thickness of the top cover plate.", "mm", "c"),
            positive("web_depth", "Clear depth of the web.", "mm", "h_w"),
            positive("web_thickness", "Thickness of one web.", "mm", "t"),
            positive("compression_stress", "Largest bending compression in the girder.", "MPa", "f_c"),
            positive(
                "tension_stress",
                "Largest bending tension. Empty: as large as the compression.",
                "MPa",
                "f_t",
                required=False,
            ),
            Param(
                "stiffeners",
                "Longitudinal stiffeners on each web.",
                kind="choice",
                choices=tuple(WEB),
                default="none",
                default_reason="plain web",
            ),
        ),
        outputs=(
            Output("utilization", "Worst of the five checks.", "percent", "η"),
            Output("governing", "Check that counts: 1 depth, 2 width, 3 cover plate, 4 web, 5 stress.", "1", "i"),
            Output("span_depth", "Span over depth, at most 25.", "1", "l/h"),
            Output("span_width", "Span over width, at most 60.", "1", "l/b"),
            Output("plate_ratio", "Cover plate width over thickness, at most 60.", "1", "b/c"),
            Output("web_ratio", "Web depth over thickness.", "1", "h_w/t"),
            Output("web_limit", "Largest web depth over thickness.", "1", "λ_w"),
            Output("least_web", "Smallest web thickness for this depth.", "mm", "t_min"),
            Output("allowable_compression", "Allowable compression of the cover plate.", "MPa", "f_all"),
            Output("stress_utilization", "Compression over allowable compression.", "percent", "η_c"),
        ),
        formulas=(
            "l/h ≤ 25, l/b ≤ 60, b/c ≤ 60",
            "λ_w = C·(f_t/f_c + 1)·√(121.1 MPa/f_c), at most M; C = 81, 162, 243 and M = 188, 376, 564 for no, one, two stiffeners",
            "f_all = 121.1 MPa for b/c ≤ 38, otherwise 121.1 MPa·√((38/(b/c))³)",
            "η = max((l/h)/25, (l/b)/60, (b/c)/60, (h_w/t)/λ_w, f_c/f_all), t_min = h_w/λ_w, η_c = f_c/f_all",
        ),
        assumptions=("121.1 MPa is 1235 kgf/cm², the basic compression of IS 807 for structural steel.",),
        limitations=(
            INDIAN,
            "IS 807 allows a plain web up to 240 at low stress. The page keeps the limit of 188, which is on the safe side.",
            "Position and size of the stiffeners, diaphragms and stress under the wheels are separate checks.",
            "Strength of the steel, fatigue and side bending are not covered.",
        ),
        sources=(
            is807("25.1 to 25.3, table 30", "Proportions of welded box girders and compression in the cover plate."),
        ),
        related=("mechanical/K-2501", "mechanical/G-1206", "mechanical/G-5307"),
        formula=_formula,
    )
)
