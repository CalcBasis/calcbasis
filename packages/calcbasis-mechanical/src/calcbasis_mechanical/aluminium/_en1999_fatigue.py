"""Shared parts of the aluminium fatigue calculations to EN 1999-1-3:2007 with amendment A1:2011. The tables were read
from the page images of a public online copy."""

from __future__ import annotations

from calcbasis import CalcError, Output, Source

from ._gb50429 import EPS, bad, choice, load, need, outside, passes, positive  # noqa: F401  (re-exported)

EN_FATIGUE_NOTE = (
    "Based on EN 1999-1-3:2007 with amendment A1:2011. A newer edition (EN 1999-1-3:2023) exists, and national annexes "
    "may give other categories and partial factors. Check which edition applies to your project."
)
QUALITY = (
    "The category holds only for the weld quality, inspection and finish that the table asks for. The levels are those of "
    "EN ISO 10042."
)
LOW_ALLOYS = "Not for EN AW-3005, 3103, 5005, 8011A in any temper and 6060-T5: the code has no fatigue data for them."

STEPS = (140, 125, 112, 100, 90, 80, 71, 63, 56, 50, 45, 40, 36, 32, 28, 25, 23, 20, 18, 16, 14, 12)  # table 6.1
CUT_OFF = 1.0e8
# second slope less first slope, and cycles at the constant amplitude limit
CURVES = {"welded": (2.0, 5.0e6), "plain": (0.0, 2.0e6), "bolted": (0.0, 5.0e6)}

# Table 6.2: steps to go down; the environments without an entry need none
ENVIRONMENTS = ("mild", "industrial_severe", "marine_severe", "fresh_water", "sea_water")
DOWN = {
    "marine_severe": {"6xxx": 1, "7xxx": 2},
    "fresh_water": {"7xxx": 1},
    "sea_water": {"5xxx_AlMgMn": 1, "6xxx": 2, "7xxx": 3},
}
SERIES = ("3xxx", "5xxx_AlMg", "5xxx_AlMgMn", "6xxx", "7xxx")


def en1999_fatigue(section: str, note: str) -> Source:
    return Source(
        title="EN 1999-1-3:2007+A1:2011, Eurocode 9: Design of aluminium structures, structures susceptible to fatigue",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read from page images of a public online copy on 2026-12-23.",
    )


class Curve:
    """Fatigue strength curve of figure 6.1."""

    def __init__(self, category, slope, kind, second=None, knee=None):
        extra, own_knee = CURVES[kind]
        self.category, self.slope = category, slope
        self.second = second or slope + extra
        self.knee = knee or own_knee
        self.limit = category * (2.0e6 / self.knee) ** (1.0 / slope)
        self.cut_off = self.limit * (self.knee / CUT_OFF) ** (1.0 / self.second)

    def strength(self, cycles):
        if cycles <= self.knee:
            return self.category * (2.0e6 / cycles) ** (1.0 / self.slope)
        return self.limit * (self.knee / min(cycles, CUT_OFF)) ** (1.0 / self.second)

    def life(self, stress):
        """Cycles to failure; None below the cut-off limit."""
        if stress < self.cut_off * (1.0 - EPS):
            return None
        if stress < self.limit:
            return self.knee * (self.limit / stress) ** self.second
        return 2.0e6 * (self.category / stress) ** self.slope


def step(category, down):
    """Move down (or up, if negative) in table 6.1."""
    place = STEPS.index(category) + down
    return STEPS[min(len(STEPS) - 1, max(0, place))]


EXPOSURE = (
    choice(
        "alloy_series",
        "Series of the alloy, for the effect of the environment. AlMgMn alloys are 5xxx with manganese, such as 5083.",
        *SERIES,
        default="6xxx",
        default_reason="Most extrusions are 6xxx. It matters only in wet or marine surroundings.",
    ),
    choice(
        "environment",
        "mild for rural, urban and moderate industrial or marine air; otherwise the harsher surroundings.",
        *ENVIRONMENTS,
        default="mild",
        default_reason="Conditions for which the categories of annex J hold.",
    ),
)

CATEGORY_OUT = (
    Output("category", "Fatigue strength at 2 million cycles after all changes.", "MPa", "Δσ_C"),
    Output("slope_1", "Slope of the first part of the curve.", "1", "m_1"),
    Output("slope_2", "Slope beyond the constant amplitude limit.", "1", "m_2"),
    Output("limit", "Constant amplitude fatigue limit.", "MPa", "Δσ_D"),
    Output("cut_off", "Cut-off limit at 100 million cycles.", "MPa", "Δσ_L"),
    Output("knee_cycles", "Cycles at the constant amplitude limit.", "1", "N_D", intermediate=True),
    Output("table_category", "Category of the table.", "MPa", "Δσ_tab", intermediate=True),
)
CATEGORY_FORMULAS = (
    "Δσ_C = Δσ_tab moved n_s steps in the row 140, 125, 112, 100, 90, 80, 71, 63, 56, …, 12",
    "Δσ_D = Δσ_C·(2·10⁶/N_D)^(1/m_1)",
    "Δσ_L = Δσ_D·(N_D/10⁸)^(1/m_2)",
)
WET = (
    "Marine_severe, fresh_water and sea_water lower the category by the steps of table 6.2 and, for severe marine air "
    "and sea water, move the knee of the curve to 10 million cycles. Categories below 25 are not lowered."
)


def detail_result(v, ctx, category, slope, kind, up=0):
    """Category of a detail after the changes for bending and for the environment."""
    place, series = v["environment"], v["alloy_series"]
    down = DOWN.get(place, {}).get(series, 0)
    final = step(category, -up)
    if final >= 25:
        final = step(final, down)
    if place == "industrial_severe":
        ctx.warn(
            "exposure_open",
            "Severe industrial air: the code gives no number. Protect the metal and look after the protection.",
        )
    knee = 1.0e7 if place in ("marine_severe", "sea_water") else None
    curve = Curve(float(final), slope, kind, knee=knee)
    return {
        "category": float(final),
        "slope_1": slope,
        "slope_2": curve.second,
        "limit": curve.limit,
        "cut_off": curve.cut_off,
        "knee_cycles": curve.knee,
        "table_category": float(category),
    }


def missing(message, hint):
    return CalcError("missing_input", message, hint=hint)


GAMMA_LOAD = positive(
    "gamma_ff",
    "Partial factor for the fatigue loads.",
    "1",
    "γ_Ff",
    default=1.0,
    default_reason="Recommended value of EN 1999-1-3, 2.4, for loads two standard deviations above the mean.",
)
CATEGORY = positive("category", "Fatigue strength at 2 million cycles (A-7001 to A-7005).", "MPa", "Δσ_C")
SLOPE = positive("slope", "Slope of the curve, the number behind the dash of the category, such as 3.4.", "1", "m_1")
CURVE_KIND = choice(
    "curve_type",
    "welded: the slope grows by 2 beyond the knee at 5 million cycles. plain: one slope, knee at 2 million cycles. "
    "bolted: one slope, knee at 5 million cycles; also for bonded joints.",
    *CURVES,
)
