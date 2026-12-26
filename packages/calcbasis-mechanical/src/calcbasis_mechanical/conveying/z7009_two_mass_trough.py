"""mechanical/Z-7009 — two-mass vibrating conveyor near resonance."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TWO_MASS, G, one_of, scope_error

CALC_ID = "mechanical/Z-7009"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("stiffness", "wanted_ratio"))
    trough, body, omega = v["trough_mass"], v["exciter_mass"], v["speed"] * math.pi / 30.0
    reduced = trough * body / (trough + body)
    if v["stiffness"] is not None:
        spring = 1000.0 * v["stiffness"]  # N/m
    else:
        spring = reduced * (omega / v["wanted_ratio"]) ** 2
    damper = 2.0 * v["damping"] * math.sqrt(spring * reduced)

    def swing(mass):  # amplitudes of trough, body and spring in m
        less = mass * body / (mass + body)
        coupling = complex(spring, damper * omega)
        below = coupling / less - omega**2
        if abs(below) < 1e-9 * omega**2:
            raise scope_error(CALC_ID, "without damping the amplitude has no limit at resonance.", "Give a damping.")
        apart = v["unbalance"] * omega**2 / body / below
        first = -coupling * apart / (mass * omega**2)
        return abs(first), abs(first + apart), abs(apart)

    one, two, apart = swing(trough)
    loaded = swing(trough + v["added_mass"])[0]
    own = math.sqrt(spring / reduced)
    ratio = omega / own
    if 0.98 < ratio < 1.02:
        ctx.warn(
            "at_resonance",
            "The machine runs at its natural frequency: small changes of load or speed change the stroke much.",
        )
    return {
        "trough_amplitude": 1000.0 * one,
        "exciter_amplitude": 1000.0 * two,
        "spring_amplitude": 1000.0 * apart,
        "used_stiffness": spring / 1000.0,
        "natural_frequency": own * 30.0 / math.pi,
        "frequency_ratio": ratio,
        "loaded_amplitude": 1000.0 * loaded,
        "amplitude_change": loaded / one - 1.0,
        "losses": damper * (omega * apart) ** 2 / 2000.0,
        "machine_number": one * omega**2 / G,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Two-mass vibrating conveyor near resonance",
        version="1.0.0",
        summary="Amplitudes of trough and exciter mass of a two-mass vibrating machine with an unbalance on the exciter mass, its natural frequency, the spring stiffness for a wanted tuning, the losses, and how much the trough amplitude changes with load.",
        keywords=(
            "two-mass system",
            "near resonance",
            "sub-resonant",
            "exciter mass",
            "vibrating feeder",
            "双质体",
            "近共振",
            "亚共振",
            "激振质体",
            "振动给料机",
            "振幅稳定性",
        ),
        inputs=(
            Param("trough_mass", "Mass of the trough.", unit="kg", symbol="m_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "exciter_mass",
                "Mass of the exciter body with its motors.",
                unit="kg",
                symbol="m_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness",
                "Stiffness of the springs between both. Give this or the wanted ratio.",
                unit="N/mm",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_ratio",
                "Working over natural frequency wanted.",
                symbol="r_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "damping", "Damping ratio of the springs with the reduced mass.", symbol="ζ", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "unbalance",
                "Unbalance of the weights on the exciter body: mass times eccentricity.",
                unit="kg*m",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Working speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "added_mass",
                "Mass of material that moves with the trough, to show its effect.",
                unit="kg",
                symbol="m_z",
                required=False,
                default=0.0,
                default_reason="no material",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("trough_amplitude", "Amplitude of the trough without the added mass.", "mm", "a_1"),
            Output("exciter_amplitude", "Amplitude of the exciter body.", "mm", "a_2"),
            Output("spring_amplitude", "Amplitude between both, which the springs see.", "mm", "a_r"),
            Output("used_stiffness", "Stiffness of the springs.", "N/mm", "k_u"),
            Output("natural_frequency", "Natural frequency.", "rpm", "n_0"),
            Output("frequency_ratio", "Working over natural frequency.", "1", "r"),
            Output("loaded_amplitude", "Amplitude of the trough with the added mass.", "mm", "a_z"),
            Output("amplitude_change", "Change of the trough amplitude by the added mass.", "1", "ε_a"),
            Output("losses", "Mean power lost in the springs.", "kW", "P_v"),
            Output("machine_number", "Peak acceleration of the trough over gravity.", "1", "K"),
        ),
        formulas=(
            "m_r = m_1·m_2/(m_1 + m_2), n_0 = 30/π·√(k/m_r), r = n/n_0",
            "a_r = U/m_2·r²/√((1 − r²)² + (2·ζ·r)²)",
            "a_1 = a_r·k·√(1 + (2·ζ·r)²)/(m_1·ω²)",
            "P_v = c·ω²·a_r²/2, c = 2·ζ·√(k·m_r)",
        ),
        assumptions=(
            "Both masses move along one line, and their soft supports to the floor carry no dynamic force.",
            "The unbalance acts along this line only, as with two weights that turn against each other.",
        ),
        limitations=(
            "The added mass is taken to move fully with the trough. Loose material that is thrown takes part only partly.",
            "Springs of rubber change stiffness with temperature and stroke, which moves the natural frequency.",
        ),
        sources=(TWO_MASS,),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7005",
            "mechanical/Z-7007",
            "mechanical/Z-7008",
            "mechanical/M-7009",
        ),
        formula=_formula,
    )
)
