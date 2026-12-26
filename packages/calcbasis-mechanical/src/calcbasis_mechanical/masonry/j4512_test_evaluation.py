"""mechanical/J-4512 — characteristic strength and outliers from masonry tests (GB/T 50315)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import gb50315, on_line

CALC_ID = "mechanical/J-4512"


_FACTOR = (  # number of zones and k, Table 15.0.8
    (6, 1.947),
    (7, 1.908),
    (8, 1.880),
    (9, 1.858),
    (10, 1.841),
    (12, 1.816),
    (15, 1.790),
    (18, 1.773),
    (20, 1.764),
    (25, 1.748),
    (30, 1.736),
    (35, 1.728),
    (40, 1.721),
    (45, 1.716),
    (50, 1.712),
)


def _tail(t: float, degrees: int) -> float:
    """Chance that Student's t with a whole number of degrees of freedom is above t > 0."""
    angle = math.atan(t / math.sqrt(degrees))
    cosine, term, total = math.cos(angle), 1.0, 0.0
    if degrees % 2:
        term = cosine
        for k in range(1, (degrees - 1) // 2 + 1):
            total += term
            term *= cosine**2 * 2 * k / (2 * k + 1)
        inside = 2.0 / math.pi * (angle + math.sin(angle) * total)
    else:
        for k in range(1, degrees // 2 + 1):
            total += term
            term *= cosine**2 * (2 * k - 1) / (2 * k)
        inside = math.sin(angle) * total
    return 0.5 * (1.0 - inside)


def _grubbs_limit(n: int, level: float) -> float:
    low, high = 0.0, 1e6
    for _ in range(200):
        t = 0.5 * (low + high)
        low, high = (t, high) if _tail(t, n - 2) > level / n else (low, t)
    return (n - 1) / math.sqrt(n) * math.sqrt(low**2 / (n - 2 + low**2))


def _formula(v, ctx):
    values = [row["strength"] for row in v["zones"]]
    n, least = len(values), min(values)
    mean = sum(values) / n
    out = {"mean": mean, "estimate": least}
    enough = n >= 6
    if not enough:
        ctx.warn("few_zones", "Fewer than 6 zones: the lowest one counts.")
    if n > 1:
        spread = math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1))
        out |= {"deviation": spread, "variation": spread / mean}
        if v["property"] != "mortar":
            top = 0.2 if v["property"] == "compression" else 0.25
            if spread / mean > top * (1.0 + 1e-9):
                ctx.warn(
                    "scatter",
                    f"The coefficient of variation is above {top:g}. Look for a mix of different masonry and judge each kind on its own.",
                )
            if enough and v["large_scatter"] == "no":
                out["factor"] = on_line(_FACTOR, n)
                out["estimate"] = mean - out["factor"] * spread
                if out["estimate"] <= 0.0:
                    ctx.warn("no_strength", "The scatter is so large that no characteristic strength is left.")
        if n > 2 and spread > 1e-9 * mean:
            side = {"both": abs, "low": lambda x: -x, "high": lambda x: x}[v["outlier_side"]]
            far = [side(x - mean) for x in values]
            at = max(range(n), key=far.__getitem__)
            share = 0.5 if v["outlier_side"] == "both" else 1.0
            out |= {
                "grubbs": far[at] / spread,
                "grubbs_detect": _grubbs_limit(n, 0.05 * share),
                "grubbs_reject": _grubbs_limit(n, 0.01 * share),
                "suspect_zone": at + 1,
            }
            if out["grubbs"] > out["grubbs_reject"]:
                ctx.warn(
                    "outlier",
                    f"Zone {at + 1} is an outlier at the level 0.01. Look for the cause; it may be left out only as 15.0.1 allows.",
                )
            elif out["grubbs"] > out["grubbs_detect"]:
                ctx.warn("suspect", f"Zone {at + 1} is suspect at the level 0.05. Look for a cause before you use it.")
    if v["property"] == "mortar" and enough:
        out["estimate"] = min(0.91 * mean, 1.18 * least) if v["built_to"] == "new" else min(mean, 1.33 * least)
    if v["property"] == "mortar" and not 2.0 <= out["estimate"] <= 15.0:
        ctx.warn(
            "outside_range",
            "Below 2 MPa or above 15 MPa. The standard says to report only that, without a number (15.0.6).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Characteristic strength and outliers from masonry tests (GB/T 50315)",
        version="1.0.0",
        summary="Characteristic compressive or shear strength of masonry, or the strength of the mortar, of one part of a building from the results of its test zones, with their scatter and the Grubbs test for outliers.",
        keywords=(
            "evaluation of tests",
            "characteristic strength from tests",
            "outlier",
            "Grubbs test",
            "coefficient of variation",
            "检测单元",
            "强度标准值",
            "砂浆强度推定值",
            "变异系数",
            "离群值",
            "格拉布斯",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "property",
                "compression or shear of masonry: characteristic value. mortar: strength of the mortar.",
                kind="choice",
                choices=("compression", "shear", "mortar"),
            ),
            Param(
                "zones",
                "Mean strength of each test zone.",
                kind="table",
                fields=(
                    Param(
                        "strength",
                        "Mean strength of the zone.",
                        unit="MPa",
                        symbol="f_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "built_to",
                "Rules for the work on site, for mortar only. new: GB 50203-2011, also new buildings. old: GB 50203-2002 or earlier.",
                kind="choice",
                choices=("new", "old"),
                required=False,
                default="new",
                default_reason="the lower result",
            ),
            Param(
                "large_scatter",
                "yes: the scatter is real, not a mix of different masonry. Then the lowest zone counts.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="not looked into yet",
            ),
            Param(
                "outlier_side",
                "Side for the outlier test. both: largest and smallest. low or high: one side that was chosen before the test.",
                kind="choice",
                choices=("both", "low", "high"),
                required=False,
                default="both",
                default_reason="no reason to look at one side only",
            ),
        ),
        outputs=(
            Output("estimate", "Characteristic strength of the masonry, or strength of the mortar.", "MPa", "f_k"),
            Output("mean", "Mean of the zones.", "MPa", "f_m"),
            Output("deviation", "Standard deviation.", "MPa", "s"),
            Output("variation", "Coefficient of variation.", "1", "δ"),
            Output("factor", "Factor k for the characteristic value.", "1", "k"),
            Output("grubbs", "Largest distance from the mean over s.", "1", "G"),
            Output("grubbs_detect", "Limit at the level 0.05. Above it the value is suspect.", "1", "G_5"),
            Output("grubbs_reject", "Limit at the level 0.01. Above it the value is an outlier.", "1", "G_1"),
            Output("suspect_zone", "Row of the value furthest from the mean.", "1", "j"),
        ),
        formulas=(
            "δ = s/f_m",
            "masonry: f_k = f_m - k·s for 6 zones or more, else the lowest zone",
            "mortar, new: min(0.91·f_m, 1.18·f_min); old: min(f_m, 1.33·f_min); below 6 zones f_min",
            "G = max|f_i - f_m|/s",
            "G_p = (n - 1)/√n·√(t²/(n - 2 + t²)), t: Student, n - 2 degrees, level p/n, or p/(2n) for both sides",
        ),
        assumptions=(
            "The strengths follow a normal distribution.",
            "The limits of the Grubbs test come from Student's distribution, not from a printed table.",
            "Between the printed numbers of zones the factor k follows a straight line.",
        ),
        limitations=(
            "GB/T 50315-2011 is in force. Read the requirements for the number and the place of the tests there.",
            "All zones belong to one part of the building with the same units, mortar and age (3.1).",
            "The standard names GB/T 4883 for outliers. Its text was not read for this calculation; the Grubbs test here is the general one.",
            "Test again after a value is taken out. An outlier without a cause on site or in the test stays in.",
        ),
        sources=(
            gb50315(
                "15.0.1 to 15.0.8",
                "Outliers, scatter, strength of the mortar and characteristic values with Table 15.0.8.",
            ),
        ),
        related=(
            "mechanical/J-4506",
            "mechanical/J-4507",
            "mechanical/J-4510",
            "mechanical/J-1007",
        ),
        formula=_formula,
    )
)
