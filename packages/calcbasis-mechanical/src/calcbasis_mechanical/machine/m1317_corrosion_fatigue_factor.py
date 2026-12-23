"""mechanical/M-1317 — reduction of the fatigue limit of steel by corrosion, plating and cold straightening."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1317"
SHAFTS = Source(
    title="Loewenthal, S. H.: Design of Power-Transmitting Shafts (NASA Reference Publication 1123)",
    publisher="NASA, 1984",
    license_status="public_domain",
    section="Residual stress factor and corrosion fatigue factor, pages 14 and 15",
    url="https://ntrs.nasa.gov/api/citations/19840018973/downloads/19840018973.pdf",
    note="Read on 2026-12-23. Rotating or plane bending at 1450 cycles per minute and 2·10^7 cycles; it takes the values "
    "from P. G. Forrest, Fatigue of Metals.",
)
STRENGTHS = (275.0, 550.0, 1240.0)
WATER = {"freshwater": (0.80, 0.40, 0.20), "saltwater": (0.50, 0.30, 0.15)}
PROCESSES = {"none": (1.0, 1.0), "cold_straightened": (0.5, 0.8), "nickel_or_chromium_plated": (0.4, 1.0)}


def _between(x: float, values: tuple[float, ...]) -> float:
    if x <= STRENGTHS[0]:
        return values[0]
    k = 0 if x <= STRENGTHS[1] else 1
    share = (x - STRENGTHS[k]) / (STRENGTHS[k + 1] - STRENGTHS[k])
    return values[k] + share * (values[k + 1] - values[k])


def _formula(v, ctx):
    tensile, where, limit = v["tensile_strength"], v["environment"], v["fatigue_limit"]
    if tensile > STRENGTHS[-1]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tests go up to a tensile strength of 1240 MPa.",
            hint="Stronger steels lose even more in water. Use test results for them.",
        )
    if where == "air":
        low = high = 1.0
        if v["protected"] == "yes":
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: the surface treatment is counted only in water.",
                hint="Choose freshwater or saltwater, or set protected to no.",
            )
    else:
        low = high = _between(tensile, WATER[where])
        if v["protected"] == "yes":
            low, high = max(0.6, low), 0.9
    made = PROCESSES[v["process"]]
    out = {
        "lowest_factor": low * made[0],
        "highest_factor": high * made[1],
        "corrosion_factor": low,
        "process_factor": made[0],
    }
    if limit is not None:
        if limit >= tensile:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the fatigue limit is not below the tensile strength.",
                hint="Check the two values.",
            )
        out["reduced_strength"] = limit * out["lowest_factor"]
        out["highest_strength"] = limit * out["highest_factor"]
    if where != "air":
        ctx.warn(
            "no_endurance_limit",
            "Steel has no true fatigue limit in water: the strength goes on falling after 2·10^7 cycles, and faster at a low speed. "
            "Do not design for unlimited life with this value.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion fatigue strength of steel in water",
        version="1.0.0",
        summary="Reduction of the fatigue limit of carbon and low-alloy steel in fresh water and salt water by its tensile strength, with "
        "and without a protected surface, and the loss by plating or cold straightening.",
        keywords=(
            "corrosion fatigue factor",
            "corrosion fatigue strength reduction",
            "fatigue limit in seawater",
            "fatigue strength in fresh water",
            "chromium plating fatigue reduction",
            "cold straightening fatigue",
            "腐蚀疲劳",
            "腐蚀疲劳折减系数",
            "海水中的疲劳极限",
            "镀铬对疲劳强度的影响",
            "冷校直 疲劳",
        ),
        inputs=(
            positive("tensile_strength", "Tensile strength of the steel.", "MPa", "R_m"),
            Param(
                "environment",
                "What wets the surface while the load changes.",
                kind="choice",
                choices=("freshwater", "saltwater", "air"),
                default="freshwater",
                default_reason="shaft outdoors in rain or river water",
            ),
            Param(
                "protected",
                "The surface is zinc or cadmium plated, rolled or nitrided against corrosion.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="bare steel",
            ),
            Param(
                "process",
                "Process that leaves tensile stress in the surface.",
                kind="choice",
                choices=tuple(PROCESSES),
                default="none",
                default_reason="no such process",
            ),
            optional("fatigue_limit", "Fatigue limit of the part in dry air.", "MPa", "σ_D"),
        ),
        outputs=(
            Output("lowest_factor", "Fatigue strength over its value in air, safe side.", "1", "k"),
            Output("highest_factor", "The same at the good end of the test results.", "1", "k_h"),
            Output("reduced_strength", "Fatigue strength for the design, at 2·10^7 cycles.", "MPa", "σ_D,k"),
            Output("highest_strength", "Fatigue strength at the good end.", "MPa", "σ_D,h"),
            Output("corrosion_factor", "Factor for the water, safe side.", "1", "k_c", True),
            Output("process_factor", "Factor for the process, safe side.", "1", "k_p", True),
        ),
        formulas=(
            "k_c = 0.80, 0.40, 0.20 in fresh water and 0.50, 0.30, 0.15 in salt water at R_m = 275, 550, 1240 MPa, linear between",
            "k_c = 0.6 to 0.9 with a protected surface, but not below the value of the bare steel",
            "k_p = 0.5 to 0.8 after cold straightening, 0.4 to 1 with nickel or chromium plating",
            "k = k_c·k_p, σ_D,k = k·σ_D",
        ),
        assumptions=(
            "The straight line between the three strengths and the product of the two factors are assumptions of this calculation.",
            "Below 275 MPa the value for 275 MPa is kept.",
        ),
        limitations=(
            "The values are rough averages of small specimens. Water, oxygen, temperature and frequency change them much.",
            "Fretting at a press fit is not included. mechanical/M-1301 has notch factors for hubs and press fits.",
            "Stainless chromium steels keep about 60 to 80 % of their strength in a salt spray at 10^7 cycles. They are not covered here.",
            "Shot peening or rolling before plating, or peening during straightening, brings back much of the loss.",
        ),
        sources=(SHAFTS,),
        related=("mechanical/M-1301", "mechanical/M-1303", "mechanical/M-2007"),
        formula=_formula,
    )
)
