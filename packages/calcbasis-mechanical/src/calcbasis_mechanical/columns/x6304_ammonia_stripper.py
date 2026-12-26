"""mechanical/X-6304 — ammonia stripping tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._ammonia import EPA_AMMONIA, NITROGEN, SANDER, free_share, state, volatility
from ._common import own, positive, value_error
from ._stripping import strip_stages, strip_units

CALC_ID = "mechanical/X-6304"


BALANCE = own("Balance of a counterflow stripper", "As in mechanical/X-6303, with the volatility of all ammonia.")


def _formula(v, ctx):
    start, end, t = v["inlet_nitrogen"], v["outlet_nitrogen"], v["temperature"]
    if end >= start:
        raise value_error(CALC_ID, "the water must lose ammonia.", "outlet_nitrogen is the lower one.")
    share = free_share(t, v["ph"])
    slope = share * volatility(t)
    least = (1.0 - end / start) / slope
    ratio = v["air_ratio"] if v["air_ratio"] is not None else 1.5 * least
    factor = slope * ratio
    units = strip_units(CALC_ID, start / end, factor)
    stages = strip_stages(CALC_ID, start / end, factor)
    removed = v["water_flow"] * (start - end) * 17.031 / NITROGEN / 1000.0
    if share < 0.9:
        ctx.warn("low_ph", "Less than 90 % of the ammonia is free: a higher pH saves air.")
    air = ratio * v["water_flow"]
    return {
        "free_share": share,
        "volatility": slope,
        "least_ratio": least,
        "air_ratio_used": ratio,
        "air_flow": air,
        "stripping_factor": factor,
        "transfer_units": units,
        "ideal_stages": stages,
        "ammonia_removed": removed,
        "exhaust_ammonia": 1e6 * removed / air,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ammonia stripping: pH, temperature and least air to water ratio",
        version="1.0.0",
        summary=(
            "Air that is needed to strip ammonia from water at a pH and temperature, the removal that is "
            "possible, transfer units and ideal stages, and the ammonia in the exhaust air."
        ),
        keywords=(
            "ammonia stripping tower",
            "air to water ratio ammonia",
            "ammonia removal pH temperature",
            "ammonia stripper design",
            "air stripping of ammonia nitrogen",
            "氨吹脱塔",
            "氨氮吹脱",
            "吹脱 pH 温度",
            "氨吹脱 气水比",
            "高氨氮废水",
        ),
        inputs=(
            positive("water_flow", "Water flow.", "m**3/h", "Q_W"),
            *state(),
            positive(
                "inlet_nitrogen",
                "Ammonia and ammonium in the water at the inlet, as nitrogen.",
                "mg/L",
                "c_1",
                hard_max=5000.0,
            ),
            positive("outlet_nitrogen", "The same wanted at the outlet.", "mg/L", "c_2"),
            positive(
                "air_ratio",
                "Air over water, both as volumes; without it 1.5 times the least one.",
                "1",
                "r_V",
                required=False,
            ),
        ),
        outputs=(
            Output("free_share", "Free ammonia over all ammonia.", "1", "f"),
            Output("volatility", "Ammonia in air over all ammonia in water.", "1", "H_a"),
            Output("least_ratio", "Least air over water.", "1", "r_m"),
            Output("air_ratio_used", "Air over water used.", "1", "r_u"),
            Output("air_flow", "Air flow.", "m**3/h", "Q_G"),
            Output("stripping_factor", "Stripping factor.", "1", "S"),
            Output("transfer_units", "Overall transfer units of the water.", "1", "N_OL"),
            Output("ideal_stages", "Ideal stages.", "1", "N"),
            Output("ammonia_removed", "Ammonia stripped, as NH₃.", "kg/h", "m_A"),
            Output("exhaust_ammonia", "Ammonia in the exhaust air.", "mg/m**3", "c_G"),
        ),
        formulas=(
            "f, H and H_a = f·H as in mechanical/X-1507",
            "r_m = (1 − c_2/c_1)/H_a",
            "r_u = r_V or 1.5·r_m, Q_G = r_u·Q_W",
            "S = H_a·r_u",
            "N = ln[(c_1/c_2)·(1 − 1/S) + 1/S]/ln S",
            "N_OL = S/(S − 1)·ln[(c_1/c_2)·(1 − 1/S) + 1/S]",
            "m_A = Q_W·(c_1 − c_2)·17.031/14.007, c_G = m_A/Q_G",
        ),
        assumptions=(
            "pH and temperature stay constant in the tower and the air enters without ammonia.",
            "Dilute fresh water.",
        ),
        limitations=(
            (
                "Without alkali the pH falls while ammonia leaves, and dry or cold air cools the water: both make the "
                "tower worse. Check the state at the outlet."
            ),
            "Lime forms scale in the packing, and the tower does not work in frost.",
            "The exhaust air often must be washed with acid.",
        ),
        sources=(
            EPA_AMMONIA,
            SANDER,
            BALANCE,
        ),
        related=(
            "mechanical/X-1507",
            "mechanical/X-6303",
            "mechanical/X-4101",
            "mechanical/X-6310",
        ),
        formula=_formula,
    )
)
