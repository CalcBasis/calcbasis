"""mechanical/X-6204 — circulation of triethylene glycol."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, value_error

CALC_ID = "mechanical/X-6204"


SNU = Source(
    title="Dehydration process (lecture slides)",
    publisher="Seoul National University Open Courseware",
    license_status="method_cited",
    url="https://ocw.snu.ac.kr/sites/default/files/NOTE/9%20Dehydration%20process_slides.pdf",
    note="Usual circulation, strength and density of the glycol.",
)
GALLON_PER_POUND = 3.785411784 / 0.45359237  # in L/kg


def _formula(v, ctx):
    wet, dry = v["inlet_water"], v["outlet_water"]
    if dry >= wet:
        raise value_error(CALC_ID, "the dry gas must hold less water than the wet one.", "Exchange the contents.")
    water = v["gas_flow"] * (wet - dry) / 1e6
    volume = v["circulation_ratio"] * water / 1000.0
    lean = volume * v["glycol_density"]
    rich = v["lean_fraction"] * lean / (lean + water)
    ratio = v["circulation_ratio"] / GALLON_PER_POUND
    if not 2.0 * (1.0 - 1e-9) <= ratio <= 7.0 * (1.0 + 1e-9):
        ctx.warn("unusual_circulation", "Usual are 16.7 to 58.4 L of glycol per kg of water.")
    return {
        "water_removed": water,
        "removed_share": 1.0 - dry / wet,
        "circulation": volume,
        "lean_flow": lean,
        "rich_fraction": rich,
        "strength_drop": v["lean_fraction"] - rich,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Glycol dehydration: water removed, circulation and rich strength",
        version="1.0.0",
        summary=(
            "Water that a glycol dryer takes out of natural gas, the lean glycol to circulate for a chosen amount "
            "per kilogram of water, and the strength of the rich glycol."
        ),
        keywords=(
            "TEG circulation rate",
            "glycol dehydration unit",
            "gallons TEG per pound water",
            "rich glycol concentration",
            "gas dryer glycol flow",
            "三甘醇循环量",
            "甘醇脱水装置",
            "富甘醇浓度",
            "脱水量",
            "甘醇循环比",
        ),
        inputs=(
            positive("gas_flow", "Gas flow, at the conditions that the water contents refer to.", "m**3/h", "Q"),
            positive("inlet_water", "Water in the wet gas, for example from mechanical/X-6201.", "mg/m**3", "W_1"),
            positive("outlet_water", "Water allowed in the dry gas.", "mg/m**3", "W_2"),
            Param(
                "lean_fraction",
                "Mass fraction of glycol in the lean solution.",
                symbol="w_1",
                default=0.985,
                default_reason="reached without stripping gas",
                hard_min=0.9,
                hard_max=0.99999,
            ),
            positive(
                "circulation_ratio",
                "Lean glycol per kilogram of water removed.",
                "L/kg",
                "r_C",
                default=25.0,
                default_reason="about 3 US gallons per pound, the usual design",
                hard_max=500.0,
            ),
            positive(
                "glycol_density",
                "Density of the lean glycol.",
                "kg/m**3",
                "ρ_G",
                default=1121.0,
                default_reason="70 lb/ft³ (source)",
            ),
        ),
        outputs=(
            Output("water_removed", "Water removed.", "kg/h", "m_W"),
            Output("removed_share", "Share of the water removed.", "1", "η"),
            Output("circulation", "Lean glycol.", "m**3/h", "V_G"),
            Output("lean_flow", "The same as mass.", "kg/h", "m_G"),
            Output("rich_fraction", "Mass fraction of glycol in the rich solution.", "1", "w_2"),
            Output("strength_drop", "Lean less rich strength.", "1", "d_w"),
        ),
        formulas=(
            "m_W = Q·(W_1 − W_2), η = 1 − W_2/W_1",
            "V_G = r_C·m_W, m_G = V_G·ρ_G",
            "w_2 = w_1·m_G/(m_G + m_W)",
            "d_w = w_1 − w_2",
        ),
        assumptions=(
            "No glycol is lost and no hydrocarbon is taken up.",
            "Circulation outside 2 to 7 US gallons per pound (16.7 to 58.4 L/kg) gives a warning.",
        ),
        limitations=(
            (
                "If the outlet water can be reached depends on the lean strength and the stages: see "
                "mechanical/X-6203 and mechanical/X-6205."
            ),
            "A large depression of the dew point needs more glycol than the usual ratio.",
        ),
        sources=(SNU,),
        related=(
            "mechanical/X-6201",
            "mechanical/X-6203",
            "mechanical/X-6205",
            "mechanical/X-6207",
        ),
        formula=_formula,
    )
)
