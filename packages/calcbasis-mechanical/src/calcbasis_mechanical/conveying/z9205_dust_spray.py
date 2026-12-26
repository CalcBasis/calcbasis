"""mechanical/Z-9205 — water spray against dust: moisture, wet flow and nozzles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import WETTING, one_of, scope_error

CALC_ID = "mechanical/Z-9205"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("wanted_moisture", "water_flow"))
    flow, before = v["mass_flow"], v["moisture"]
    if v["water_flow"] is not None:
        water = v["water_flow"]
    else:
        after = v["wanted_moisture"]
        if after < before:
            raise scope_error(CALC_ID, "the wanted moisture is below the present one.", "A spray can only add water.")
        if after >= 1.0:
            raise CalcError("invalid_value", f"{CALC_ID}: the moisture must stay below 1.", hint="Moisture is a share.")
        water = 1000.0 * flow * (after - before) / (1.0 - after) / 60.0
    tonnes = 0.06 * water
    out = {
        "water_needed": water,
        "water_share": 60.0 * water / flow,
        "new_moisture": (flow * before + tonnes) / (flow + tonnes),
        "wet_flow": flow + tonnes,
    }
    if v["bulk_density"] is not None:
        out["wet_density"] = v["bulk_density"] * (flow + tonnes) / flow
    given = [v[k] is not None for k in ("nozzle_flow", "rated_pressure", "water_pressure")]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nozzles need nozzle_flow, rated_pressure and water_pressure.",
            hint="Give all three.",
        )
    if all(given):
        each = v["nozzle_flow"] * math.sqrt(v["water_pressure"] / v["rated_pressure"])
        out["flow_per_nozzle"] = each
        out["nozzles"] = float(math.ceil(water / each * (1.0 - 1e-9)))
    if v["hours"] is not None:
        out["yearly_water"] = 0.06 * water * v["hours"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water spray against dust: moisture, wet flow and nozzles",
        version="1.0.0",
        summary="Water to raise the moisture of a bulk material by a wanted amount, the wet flow and density after it, the number of nozzles at a given pressure, and the moisture that a given water flow brings.",
        keywords=(
            "dust suppression",
            "water spray",
            "moisture content",
            "nozzle",
            "wet basis",
            "transfer point dust",
            "抑尘",
            "喷水量",
            "含水率",
            "喷嘴",
            "喷雾降尘",
            "增湿",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Flow of material before the spray, with its moisture.",
                unit="t/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moisture", "Moisture before the spray, water over wet mass.", symbol="w_1", hard_min=0.0, hard_max=0.99
            ),
            Param(
                "wanted_moisture",
                "Wanted moisture after the spray.",
                symbol="w_2",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "water_flow", "Water flow, if it is given.", unit="L/min", symbol="q_w", required=False, hard_min=0.0
            ),
            Param(
                "nozzle_flow",
                "Water flow of one nozzle at its rated pressure.",
                unit="L/min",
                symbol="q_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_pressure",
                "This rated pressure.",
                unit="bar",
                symbol="p_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_pressure",
                "Water pressure at the nozzles.",
                unit="bar",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_density",
                "Bulk density before the spray.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hours", "Hours of spraying per year.", symbol="h_a", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("water_needed", "Water flow.", "L/min", "q"),
            Output("water_share", "Water over material, in litres per tonne.", "1", "k_w"),
            Output("new_moisture", "Moisture after the spray.", "1", "w"),
            Output("wet_flow", "Flow of material after the spray.", "t/h", "Q_w"),
            Output("wet_density", "Bulk density after the spray if the volume does not change.", "kg/m**3", "ρ_w"),
            Output("flow_per_nozzle", "Flow of one nozzle at this pressure.", "L/min", "q_n"),
            Output("nozzles", "Number of nozzles.", "1", "n"),
            Output("yearly_water", "Water per year.", "m**3", "V_a"),
        ),
        formulas=(
            "q = 1000·Q·(w_2 − w_1)/(60·(1 − w_2))",
            "w = (Q·w_1 + 0.06·q)/(Q + 0.06·q), Q_w = Q + 0.06·q",
            "q_n = q_r·√(p/p_r), n = ⌈q/q_n⌉",
        ),
        assumptions=(
            "All water stays on the material: none evaporates or runs off.",
            "One litre of water weighs one kilogram.",
        ),
        limitations=(
            "How much moisture stops the dust depends on the material: find it with a trial.",
            "Fog systems work with far less water than wetting sprays, and this balance does not describe how they catch dust.",
            "Wet material may stick in chutes and freeze. Check the angles again.",
        ),
        sources=(WETTING,),
        related=(
            "mechanical/Z-1101",
            "mechanical/Z-4406",
            "mechanical/Z-2006",
        ),
        formula=_formula,
    )
)
