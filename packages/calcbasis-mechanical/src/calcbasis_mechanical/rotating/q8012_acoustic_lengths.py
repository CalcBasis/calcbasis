"""mechanical/Q-8012 — acoustic resonance of compressor piping."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ACOUSTIC_PIPE, circle

CALC_ID = "mechanical/Q-8012"


def _formula(v, ctx):
    sound, length = v["speed_of_sound"], v["length"]
    strong = v["speed"] / 60.0 * (2.0 if v["acting"] == "double" else 1.0)
    part, second = (4.0, 3.0) if v["ends"] == "closed_open" else (2.0, 2.0)
    first = sound / (part * length)
    harmonic = max(1.0, math.floor(first / strong + 0.5))
    distance = abs(harmonic * strong - first) / first
    out = {
        "excitation_frequency": strong,
        "first_frequency": first,
        "second_frequency": second * first,
        "nearest_harmonic": harmonic,
        "frequency_distance": distance,
        # f_a = f_1/(1 ± b): the harmonic keeps the share b of the natural frequency
        "shortest_bad_length": sound / (part * strong) * (1.0 - v["band"]),
        "longest_bad_length": sound / (part * strong) * (1.0 + v["band"]),
    }
    if distance < v["band"]:
        ctx.warn(
            "resonance",
            f"Harmonic {harmonic:.0f} of the machine is close to the first natural frequency of the pipe: change the length.",
        )
    names = ("first_volume", "second_volume", "choke_length", "choke_diameter")
    known = [v[n] is not None for n in names]
    if any(known) and not all(known):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the bottles need both volumes, choke_length and choke_diameter.",
            hint="Give all four.",
        )
    if all(known):
        spring = circle(v["choke_diameter"]) / v["choke_length"] * (1.0 / v["first_volume"] + 1.0 / v["second_volume"])
        out["filter_frequency"] = sound / (2.0 * math.pi) * math.sqrt(spring)
        out["filter_ratio"] = strong / out["filter_frequency"]
        if out["filter_ratio"] < math.sqrt(2.0):
            ctx.warn(
                "no_filter", "The bottles filter nothing unless their frequency lies well below that of the machine."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acoustic resonance of compressor piping",
        version="1.0.0",
        summary="Natural frequencies of the gas column in a pipe between a compressor and a vessel, the harmonics of the machine that come close to them, the pipe lengths to avoid, and the cut-off frequency of two bottles with a choke tube.",
        keywords=(
            "acoustic resonance piping",
            "pulsation",
            "quarter wave",
            "half wave",
            "volume choke volume",
            "Helmholtz",
            "气柱共振",
            "共振管长",
            "脉动",
            "缓冲罐",
            "四分之一波长",
        ),
        inputs=(
            Param(
                "speed_of_sound",
                "Speed of sound in the gas.",
                unit="m/s",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the compressor.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "acting",
                "single when one side of the piston works on this line, double when both do.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="double",
                default_reason="double acting cylinder",
            ),
            Param("length", "Length of the pipe.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "ends",
                "closed_open for a pipe from a closed valve or the cylinder to a vessel, open_open between two vessels, closed_closed between two closed ends.",
                kind="choice",
                choices=("closed_open", "open_open", "closed_closed"),
                required=False,
                default="closed_open",
                default_reason="cylinder to vessel",
            ),
            Param(
                "band",
                "Distance that a harmonic shall keep from a natural frequency, as a share of it.",
                symbol="b",
                required=False,
                default=0.2,
                default_reason="usual separation of 20 %",
                hard_min=0.01,
                hard_max=0.5,
            ),
            Param(
                "first_volume",
                "Volume of the first bottle.",
                unit="m**3",
                symbol="V_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_volume",
                "Volume of the second bottle.",
                unit="m**3",
                symbol="V_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "choke_length",
                "Acoustic length of the choke tube.",
                unit="m",
                symbol="L_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "choke_diameter",
                "Inner diameter of the choke tube.",
                unit="mm",
                symbol="d_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("excitation_frequency", "Lowest strong frequency of the machine.", "Hz", "f_1"),
            Output("first_frequency", "First natural frequency of the pipe.", "Hz", "f_a"),
            Output("second_frequency", "Second natural frequency of the pipe.", "Hz", "f_b"),
            Output("nearest_harmonic", "Harmonic of the machine closest to the first natural frequency.", "1", "i"),
            Output(
                "frequency_distance",
                "Distance of this harmonic from the first natural frequency, as a share of it.",
                "1",
                "δ",
            ),
            Output(
                "shortest_bad_length",
                "Shortest length whose first natural frequency meets the lowest strong frequency, less the band.",
                "m",
                "L_a",
            ),
            Output("longest_bad_length", "The same length with the band added.", "m", "L_b"),
            Output("filter_frequency", "Natural frequency of the two bottles with the choke tube.", "Hz", "f_H"),
            Output("filter_ratio", "Lowest strong frequency over that of the bottles.", "1", "r_f"),
        ),
        formulas=(
            "f_1 = N, or 2·N when double acting",
            "one end closed: f = a/(4·L)·(1, 3, 5 …); equal ends: f = a/(2·L)·(1, 2, 3 …)",
            "f_H = a/(2·π)·√[A_c/L_c·(1/V_1 + 1/V_2)]",
        ),
        assumptions=(
            "The gas column has one temperature and no mean flow.",
            "A large vessel acts as an open end, a closed valve or the piston as a closed one.",
        ),
        limitations=(
            "A screening of single pipes: branches, orifices and real machines need an acoustic simulation, which many specifications demand.",
            "Every harmonic up to the tenth or so carries some energy.",
            "Mechanical natural frequencies of the pipe must be kept away as well.",
        ),
        sources=(ACOUSTIC_PIPE,),
        related=(
            "mechanical/S-7005",
            "mechanical/Q-8002",
            "mechanical/P-404",
            "mechanical/F-6108",
        ),
        formula=_formula,
    )
)
