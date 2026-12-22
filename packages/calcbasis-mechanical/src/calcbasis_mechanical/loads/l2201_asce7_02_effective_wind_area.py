"""mechanical/L-2201 — effective wind area of components and cladding, ASCE 7-02 6.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-2201"

LARGE_AREA = 700.0 * FT**2  # 6.5.12.1.3


def _formula(v, ctx):
    warn_edition(ctx)
    span, spacing = v["span"], v["tributary_width"]
    width = max(spacing, span / 3.0)
    out = {
        "effective_area": span * width,
        "effective_width": width,
        "tributary_area": span * spacing,
    }
    if v["fastener_area"] is not None:
        out["fastener_area"] = min(v["fastener_area"], out["effective_area"])
    if out["tributary_area"] > LARGE_AREA:
        ctx.warn(
            "main_frame_rules", "The tributary area exceeds 700 ft² (65 m²): the rules for the main frame may be used."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective wind area of cladding and components (ASCE 7-02)",
        version="1.0.0",
        summary="Effective wind area of a component, cladding element or fastener to ASCE 7-02: span times a width of at least one third of the span, to read the coefficient GC_p.",
        keywords=(
            "ASCE 7-02",
            "effective wind area",
            "components and cladding",
            "GCp area",
            "one third of span",
            "girt purlin mullion wind area",
            "美标风荷载",
            "有效受风面积",
            "围护结构",
            "檩条墙梁受风面积",
        ),
        inputs=(
            Param(
                "span",
                "Span of the component between supports.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tributary_width",
                "Width from which the component takes load, such as the spacing.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fastener_area",
                "Area tributary to one fastener.",
                unit="m^2",
                symbol="A_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_area", "Effective wind area of the component.", "m^2", "A_eff"),
            Output("effective_width", "Effective width.", "m", "b_eff"),
            Output("tributary_area", "Tributary area: the area the pressure acts on.", "m^2", "A"),
            Output("fastener_area", "Effective wind area of the fastener.", "m^2", "A_f,eff"),
        ),
        formulas=(
            "b_eff = max(s, L/3)",
            "A_eff = L b_eff",
            "fastener: A_f,eff = A_t, not more than A_eff",
        ),
        assumptions=("The effective area only selects GC_p. The load is the pressure times the tributary area.",),
        limitations=(
            "The coefficients GC_p of Figures 6-11 to 6-17 are not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.2 (effective wind area), 6.5.12.1.3",
                "Definition of the effective wind area and the limit of 700 ft² for the tributary area.",
            ),
        ),
        related=(
            "mechanical/L-2212",
            "mechanical/L-2108",
        ),
        formula=_formula,
    )
)
