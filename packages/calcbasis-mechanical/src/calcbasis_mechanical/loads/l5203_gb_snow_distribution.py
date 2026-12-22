"""mechanical/L-5203 — roof snow distribution coefficient μ_r, GB 50009-2012 Table 7.2.1 items 1 to 3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-5203"

# roof slope deg -> μ_r, Table 7.2.1 item 1
SLOPE_POINTS = (
    (25.0, 1.0),
    (30.0, 0.85),
    (35.0, 0.7),
    (40.0, 0.55),
    (45.0, 0.4),
    (50.0, 0.25),
    (55.0, 0.1),
    (60.0, 0.0),
)

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Table 7.2.1 items 1 to 3 and the commentary to 7.2.1",
    note="Single-pitch roof: μ_r = 1.0 up to 25°, 0.85, 0.7, 0.55, 0.4, 0.25, 0.1 at 30° to 55°, 0 from "
    "60°. Duopitch: uniform μ_r, non-uniform 0.75 μ_r and 1.25 μ_r on the two sides. Arch: uniform "
    "μ_r = l/(8f) between 0.4 and 1.0, non-uniform peak μ_r,m = 0.2 + 10 f/l not above 2.0. Read from the "
    "table image of a public full-text copy of the 2012 edition (yuanlin8.com building code library). "
    "Linear interpolation between the tabulated slopes is our choice.",
)
GB_55001 = Source(
    title="GB 55001-2021, General code for engineering structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.5.4",
    note="μ_r = 0 for roof slopes of 60° and more where the snow can slide off freely; both uniform and "
    "non-uniform distributions shall be considered. Read from a public full-text copy (yuanlin8.com).",
)


def slope_coefficient(angle: float) -> float:
    if angle <= SLOPE_POINTS[0][0]:
        return 1.0
    for (x0, y0), (x1, y1) in zip(SLOPE_POINTS[:-1], SLOPE_POINTS[1:], strict=True):
        if angle <= x1:
            return y0 + (y1 - y0) * (angle - x0) / (x1 - x0)
    return 0.0


def roof_coefficients(roof: str, angle, rise, span) -> dict:
    if roof in ("single_pitch", "duopitch"):
        if angle is None:
            raise CalcError("missing_input", f"{CALC_ID}: a pitched roof needs roof_angle.", hint="The slope α of the roof in degrees.")  # fmt: skip
        mu = slope_coefficient(angle)
        if roof == "single_pitch":
            return {"uniform_coefficient": mu, "maximum_coefficient": mu, "minimum_coefficient": mu}
        return {"uniform_coefficient": mu, "maximum_coefficient": 1.25 * mu, "minimum_coefficient": 0.75 * mu}
    if rise is None or span is None:
        raise CalcError("missing_input", f"{CALC_ID}: an arch roof needs rise and span.", hint="f is the rise of the arch, l its span.")  # fmt: skip
    mu = min(max(span / (8.0 * rise), 0.4), 1.0)
    peak = min(0.2 + 10.0 * rise / span, 2.0)
    return {"uniform_coefficient": mu, "maximum_coefficient": peak, "minimum_coefficient": 0.5 * peak}


def _formula(v, ctx):
    out = roof_coefficients(v["roof_shape"], v["roof_angle"], v["rise"], v["span"])
    if v["roof_shape"] == "arch" and v["rise"] / v["span"] > 0.5:
        ctx.warn("deep_arch", "f/l above 0.5 is outside the shallow arches Table 7.2.1 item 3 was written for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roof snow distribution coefficient μ_r (GB 50009)",
        version="1.0.0",
        summary=(
            "Roof snow distribution coefficient μ_r of GB 50009-2012 Table 7.2.1 for single-pitch, duopitch "
            "and arch roofs: uniform μ_r from the slope (1.0 up to 25°, 0 from 60°) or from the span-to-rise "
            "ratio of an arch, and the non-uniform values, 0.75 and 1.25 μ_r on a duopitch roof and the drift "
            "peak 0.2 + 10 f/l on an arch. Multiply by the basic snow pressure (mechanical/L-5202)."
        ),
        keywords=(
            "GB 50009",
            "GB 55001",
            "snow distribution coefficient",
            "roof snow",
            "roof shape coefficient",
            "unbalanced snow",
            "arch roof snow",
            "积雪分布系数",
            "屋面积雪分布系数",
            "μr",
            "不均匀积雪",
            "拱形屋面雪荷载",
            "国标雪荷载",
        ),
        inputs=(
            Param(
                "roof_shape",
                "single_pitch, duopitch or arch.",
                kind="choice",
                choices=("single_pitch", "duopitch", "arch"),
            ),
            Param(
                "roof_angle",
                "Roof slope α, for pitched roofs.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "rise",
                "Rise f of an arch roof.",
                unit="m",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span l of an arch roof.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("uniform_coefficient", "Snow distribution coefficient, uniform case.", "1", "μ_r"),
            Output("maximum_coefficient", "Largest coefficient of the non-uniform case.", "1", "μ_r,max"),
            Output("minimum_coefficient", "Smallest coefficient of the non-uniform case.", "1", "μ_r,min"),
        ),
        formulas=(
            "μ_r = 1.0 (α ≤ 25°) … 0 (α ≥ 60°), linear between the tabulated slopes",
            "duopitch non-uniform: 0.75·μ_r and 1.25·μ_r",
            "arch: μ_r = l/(8f), 0.4 ≤ μ_r ≤ 1.0; μ_r,m = 0.2 + 10·f/l ≤ 2.0",
        ),
        assumptions=("Snow can slide off the roof freely; no parapets, rooflights or adjoining higher roofs.",),
        limitations=(
            "Only items 1 to 3 of Table 7.2.1; roofs with rooflights, multi-span roofs, roofs next to higher "
            "roofs and parapets are other items.",
            "Where each coefficient acts on the roof (which half, which quarter of the arch) follows Table 7.2.1.",
        ),
        sources=(GB_50009, GB_55001),
        related=("mechanical/L-5202",),
        formula=_formula,
    )
)
