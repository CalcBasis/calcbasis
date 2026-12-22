"""mechanical/F-9104 — energy at the end of the stroke of a pneumatic cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import SMC_SELECTION
from ._oil import positive
from ._vacuum import G

CALC_ID = "mechanical/F-9104"

FESTO_ENERGY = Source(
    title="Calculation aid for cushioning components (series DYSD, DYSR, YSR)",
    publisher="Festo",
    license_status="method_cited",
    url="https://www.motionworld.com/assets/festo-dysd-series-cushioning-calculation-aid.pdf",
    note="Read for W = m·v²/2 + A·s with A = F + m·g·sin α, and for the worked example of 50 kg at 1.5 m/s with "
    "190 N at 45° over 40 mm.",
)


def _formula(v, ctx):
    kinetic = v["moving_mass"] * v["speed"] ** 2 / 2.0
    push = v["driving_force"] + v["moving_mass"] * G * math.sin(math.radians(v["inclination"]))
    extra = push * v["cushion_length"] / 1000.0
    total = kinetic + extra
    out = {"energy": max(total, 0.0), "kinetic_energy": kinetic, "work_of_forces": extra}
    if v["allowable_energy"] is not None:
        out["used_share"] = out["energy"] / v["allowable_energy"]
        rest = v["allowable_energy"] - extra
        out["allowable_speed"] = math.sqrt(2.0 * rest / v["moving_mass"]) if rest > 0.0 else 0.0
        if out["used_share"] > 1.0:
            ctx.warn(
                "cushion_overloaded",
                f"The end position has to take {out['energy']:.3g} J, more than the {v['allowable_energy']:.3g} J "
                "allowed. Go slower, take a larger bore, or add a shock absorber.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder end-of-stroke energy and allowable speed",
        version="1.0.0",
        summary=(
            "Energy that the cushion or the bumper of a pneumatic cylinder, or an external shock absorber, has to take "
            "at the end of the stroke, compared with the value of the catalogue, and the highest speed that value "
            "allows."
        ),
        keywords=(
            "pneumatic cushioning",
            "air cushion",
            "rubber bumper",
            "allowable kinetic energy",
            "end of stroke",
            "piston speed limit",
            "impact energy",
            "气缓冲",
            "气缸缓冲",
            "允许动能",
            "气缸末端速度",
            "缓冲能量",
            "橡胶缓冲",
        ),
        inputs=(
            positive("moving_mass", "Everything that moves: load, tooling, piston and rod.", "kg", "m"),
            Param(
                "speed",
                "Speed of the piston when it reaches the cushion. It is higher than stroke over time.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=3.0,
                range_reason="standard cylinders usually stay below about 1 to 1.5 m/s; check the unit",
            ),
            positive(
                "allowable_energy",
                "Energy the cushion or the shock absorber may take, from its data sheet.",
                "J",
                "E_all",
                required=False,
            ),
            Param(
                "cushion_length",
                "Length of the cushion or stroke of the shock absorber. Leave it out when the catalogue compares the "
                "kinetic energy only.",
                unit="mm",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="kinetic energy only, as in cylinder catalogues",
                hard_min=0.0,
            ),
            Param(
                "driving_force",
                "Force that keeps pushing while the load is braked.",
                unit="N",
                symbol="F_d",
                required=False,
                default=0.0,
                default_reason="only counted together with a cushion length",
                hard_min=0.0,
            ),
            Param(
                "inclination",
                "Angle of the movement to the horizontal, positive downwards.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="horizontal movement",
                hard_min=-90.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("energy", "Energy to be taken at the end of the stroke.", "J", "E"),
            Output("used_share", "That energy over the allowed one.", "1", "x_E"),
            Output("allowable_speed", "Highest speed at the cushion for the allowed energy.", "m/s", "v_all"),
            Output("kinetic_energy", "Energy of the motion.", "J", "E_k"),
            Output("work_of_forces", "Work of the driving force and the weight.", "J", "E_f"),
        ),
        formulas=(
            "E_k = m·v²/2",
            "E_f = (F_d + m·g·sin α)·s",
            "E = E_k + E_f",
            "x_E = E/E_all",
            "v_all = √(2·(E_all − E_f)/m)",
        ),
        assumptions=("g = 9.81 m/s².",),
        limitations=(
            "An air cushion only reaches its catalogue value when its screw is set for this load and speed.",
            "Shock absorbers also have a limit for the energy per hour.",
        ),
        sources=(FESTO_ENERGY, SMC_SELECTION),
        related=("mechanical/F-3301", "mechanical/F-9101", "mechanical/F-9102", "mechanical/F-9205"),
        formula=_formula,
    )
)
