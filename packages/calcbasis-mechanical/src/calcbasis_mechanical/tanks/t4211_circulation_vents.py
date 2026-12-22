"""mechanical/T-4211 — circulation vents of a tank with internal floating roof (API 650, H.5.2.2)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-4211"
PER_METRE = 0.06  # m² of open area for each metre of diameter
WINDOW = 10.0  # m around the shell
WINDOW_AREA = 0.2  # m²
CENTRE = 0.03  # m²


def _formula(v, ctx):
    d = v["diameter"]
    around = math.pi * d
    fewest = max(4, math.ceil(around / WINDOW - 1e-9))
    count = v["vents"] if v["vents"] is not None else fewest
    spacing = around / count
    total = PER_METRE * d
    in_window = max(math.floor(WINDOW / spacing + 1e-9), 1)
    each = max(total / count, WINDOW_AREA / in_window)
    result = {
        "required_total_area": total,
        "fewest_vents": float(fewest),
        "vent_spacing": spacing,
        "required_vent_area": each,
        "required_centre_area": CENTRE,
    }
    if count < fewest:
        ctx.warn("too_few_vents", f"The tank needs at least {fewest} vents, not more than 10 m apart.")
    if v["vent_area"] is not None:
        result |= {"open_area": count * v["vent_area"], "utilization": 100.0 * each / v["vent_area"]}
        if v["vent_area"] < each * (1.0 - 1e-9):
            ctx.warn("vents_too_small", f"Each vent needs {each:.4g} m² of open area.")
    if v["centre_vent_area"] is not None and v["centre_vent_area"] < CENTRE * (1.0 - 1e-9):
        ctx.warn("centre_vent_too_small", "The vent in the centre needs 0.03 m² of open area.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix H circulation vents",
        version="1.0.0",
        summary="Number, distance and open area of the vents that keep air moving above an internal floating roof, by API 650, H.5.2.2.",
        keywords=(
            "API 650 H.5.2.2",
            "internal floating roof circulation vents",
            "peripheral vents tank roof",
            "open area of tank vents",
            "内浮顶通气孔",
            "环向通气孔面积",
            "罐顶通气孔数量",
        ),
        inputs=(
            positive("diameter", "Nominal tank diameter.", "m", "D"),
            positive(
                "vents",
                "Number of equally spaced vents around the shell. Left out, the smallest number counts.",
                None,
                "n",
                required=False,
                whole=True,
                hard_max=1000.0,
            ),
            positive(
                "vent_area",
                "Net open area of one vent, without the wires of the screen.",
                "m**2",
                "A_v",
                required=False,
            ),
            positive(
                "centre_vent_area",
                "Net open area of the vent in the centre of the roof.",
                "m**2",
                "A_c",
                required=False,
            ),
        ),
        outputs=(
            Output("fewest_vents", "Smallest number of vents.", "1", "n_min"),
            Output("required_vent_area", "Net open area each vent needs.", "m**2", "A_req"),
            Output("required_total_area", "Net open area all vents need together.", "m**2", "A_t"),
            Output("vent_spacing", "Distance of the vents along the shell.", "m", "s"),
            Output("required_centre_area", "Net open area of the centre vent.", "m**2", "A_c,min"),
            Output("open_area", "Open area of all given vents.", "m**2", "A_o"),
            Output("utilization", "Needed over given area of a vent.", "percent", "η"),
        ),
        formulas=(
            "n_min = max(4, π·D/10 m, rounded up), s = π·D/n",
            "A_t = 0.06·D, A_t in m², D in m",
            "A_req = max(A_t/n, 0.2 m²/k), k = 10 m/s, rounded down, the vents in any stretch of 10 m",
            "A_c,min = 0.03 m², A_o = n·A_v, η = A_req/A_v",
        ),
        assumptions=("Equal vents at equal distances around the tank.",),
        limitations=(
            OTHER_EDITIONS,
            "Tanks without these vents need a gas blanket and pressure-vacuum vents.",
            "The venting while the roof rests on its legs, and overflow slots, are not covered.",
        ),
        sources=(
            api650(
                "H.5.2.2", "Number, distance and net open area of the vents at the shell, and the vent in the centre."
            ),
        ),
        related=("mechanical/T-4210", "mechanical/T-4207", "mechanical/T-1001"),
        formula=_formula,
    )
)
