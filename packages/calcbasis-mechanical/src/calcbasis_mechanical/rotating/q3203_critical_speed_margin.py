"""mechanical/Q-3203 — separation of critical speeds from the running range."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import RESONANCE

CALC_ID = "mechanical/Q-3203"


def _formula(v, ctx):
    low = v["least_speed"]
    high = v["largest_speed"] if v["largest_speed"] is not None else low
    if high < low:
        raise CalcError("invalid_value", f"{CALC_ID}: the largest speed lies below the least one.", hint="Swap them.")
    wanted = v["needed_margin"]

    def distance(speed):
        return (low - speed) / low if speed < low else (speed - high) / high if speed > high else 0.0

    found = [(c["speed"] / e["multiple"], c["speed"], e["multiple"]) for c in v["criticals"] for e in v["excitations"]]
    # among several inside the range the one closest to its middle counts
    nearest = min(found, key=lambda r: (distance(r[0]), abs(r[0] - 0.5 * (low + high))))
    inside = sum(low <= r[0] <= high for r in found)
    margin = distance(nearest[0])
    out = {
        "least_margin": margin,
        "nearest_resonance": nearest[0],
        "nearest_critical": nearest[1],
        "nearest_multiple": nearest[2],
        "resonances_inside": inside,
    }
    if inside:
        ctx.warn(
            "resonance",
            "A resonance lies in the running range: change the stiffness, the speed or the number of vanes.",
        )
    else:
        if margin < wanted * (1.0 - 1e-12):
            ctx.warn("small_margin", "The distance from the nearest resonance is smaller than wanted.")
        below = [r[0] for r in found if r[0] < low]
        above = [r[0] for r in found if r[0] > high]
        start = max(below) / (1.0 - wanted) if below and wanted < 1.0 else 0.0
        end = min(above) / (1.0 + wanted) if above else high
        if start <= end:
            out["free_low"], out["free_high"] = start, end
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Separation of critical speeds from the running range",
        version="1.0.0",
        summary="Distance of the critical speeds of a pump, fan or compressor rotor, dry and wet, from its range of speeds, for excitation at once, twice or other multiples of the shaft speed such as the vane passing frequency, with the nearest resonance.",
        keywords=(
            "separation margin",
            "critical speed",
            "resonance",
            "Campbell diagram",
            "wet critical speed",
            "分离裕度",
            "临界转速",
            "共振",
            "湿临界转速",
            "坎贝尔图",
        ),
        inputs=(
            Param(
                "criticals",
                "Critical speeds, which are natural frequencies of the rotor in turns per minute.",
                kind="table",
                fields=(Param("speed", "Critical speed.", unit="rpm", hard_min=0.0, hard_min_exclusive=True),),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "least_speed", "Least running speed.", unit="rpm", symbol="N_a", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "largest_speed",
                "Largest running speed. Without it the machine has one speed.",
                unit="rpm",
                symbol="N_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "excitations",
                "Excitations as multiples of the shaft speed: 1 for unbalance, 2 for misalignment, the number of vanes for the vane passing frequency.",
                kind="table",
                fields=(Param("multiple", "Multiple.", hard_min=0.1, hard_max=200.0),),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "needed_margin",
                "Least distance that is wanted, over the nearest end of the running range.",
                symbol="m_z",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "least_margin",
                "Least distance of a resonance from the running range, over the nearest end of the range; 0 inside it.",
                "1",
                "m",
            ),
            Output("nearest_resonance", "Speed of the nearest resonance.", "rpm", "N_r"),
            Output("nearest_critical", "Critical speed that belongs to it.", "rpm", "N_c"),
            Output("nearest_multiple", "Multiple that belongs to it.", "1", "k"),
            Output("resonances_inside", "Number of resonances inside the running range.", "1", "j"),
            Output(
                "free_low",
                "Lower end of the widest speed range around the running range that keeps the distance, or 0.",
                "rpm",
                "N_1",
            ),
            Output(
                "free_high",
                "Its upper end; without a resonance above, the running range itself ends here.",
                "rpm",
                "N_2",
            ),
        ),
        formulas=(
            "N_r = N_c/k",
            "m = (N_a − N_r)/N_a below, (N_r − N_b)/N_b above",
        ),
        assumptions=(
            "The critical speeds do not depend on the running speed.",
            "Every excitation in the list can meet every critical speed in the list.",
        ),
        limitations=(
            "Wear rings stiffen a pump rotor in water; worn rings do so less. Enter the critical speeds dry, wet and with worn rings.",
            "A resonance with much damping can be harmless; that needs a response calculation.",
            "The distance that is needed comes from the standard or the contract.",
        ),
        sources=(RESONANCE,),
        related=(
            "mechanical/M-2104",
            "mechanical/M-2105",
            "mechanical/M-2108",
            "mechanical/Q-3206",
        ),
        formula=_formula,
    )
)
