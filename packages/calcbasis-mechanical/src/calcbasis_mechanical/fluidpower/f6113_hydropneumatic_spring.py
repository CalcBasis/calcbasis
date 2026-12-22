"""mechanical/F-6113 — cylinder with an accumulator as a spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6113"
G = 9.80665

BAUER = Source(
    title="W. Bauer, Hydropneumatic Suspension Systems, chapter 2 (excerpt offered by the publisher)",
    publisher="Springer",
    license_status="method_cited",
    year=2011,
    section="Equations 2.23, 2.27 and 2.37",
    url="https://beckassets.blob.core.windows.net/product/readingsample/841441/9783642151460_excerpt_001.pdf",
    note="Read for the spring rate n·F²/(p_0·V_0) and the natural frequency, and for the example of a rod side with "
    "500 mm² at 10 MPa on 0.3 L at 5 MPa, which gives about 21 N/mm.",
)


def _formula(v, ctx):
    area = math.pi * v["piston_diameter"] ** 2 / 4.0  # mm²
    patm, n = v["atmospheric_pressure"], v["polytropic_exponent"]
    weight = v["sprung_mass"] * G
    p0 = v["precharge_pressure"] + patm
    ps = 10.0 * weight / area + patm
    if ps <= p0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load gives {ps - patm:.4g} bar, not more than the precharge. The accumulator stays empty "
            "of oil and does not spring. No result is returned.",
            hint="Lower the precharge or take a smaller piston.",
        )
    vs = v["gas_volume"] * p0 / ps  # L, slow filling at constant temperature
    rate = n * (ps / 10.0) * area**2 / (vs * 1e6)  # N/mm
    out = {
        "spring_rate": rate,
        "natural_frequency": math.sqrt(rate * 1000.0 / v["sprung_mass"]) / (2.0 * math.pi),
        "static_pressure": ps - patm,
        "static_gas_volume": vs,
        "rebound_travel": (v["gas_volume"] - vs) * 1e6 / area,
    }
    if v["bump_travel"] is not None:
        left = vs - area * v["bump_travel"] / 1e6
        if left <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: this travel would push more oil into the accumulator than there is room for.",
                hint="Take a larger accumulator or allow less travel.",
            )
        bump = ps * (vs / left) ** n
        out["bump_pressure"] = bump - patm
        out["bump_force"] = (bump - patm) * area / 1e4
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydropneumatic suspension: spring rate and natural frequency",
        version="1.0.0",
        summary=(
            "Spring rate and natural frequency of a mass that rests on a hydraulic cylinder with a gas accumulator, the "
            "pressure under the static load, and pressure and force when the cylinder is pushed in."
        ),
        keywords=(
            "hydropneumatic suspension",
            "gas spring",
            "accumulator spring rate",
            "cylinder suspension",
            "ride frequency",
            "boom suspension",
            "液气悬挂",
            "油气悬架",
            "蓄能器刚度",
            "悬挂固有频率",
            "气体弹簧刚度",
        ),
        inputs=(
            positive("sprung_mass", "Mass that rests on the cylinder.", "kg", "m"),
            positive(
                "piston_diameter",
                "Diameter that carries the load: the plunger, or the rod when both sides of the piston are joined.",
                "mm",
                "D",
            ),
            pressure("precharge_pressure", "Gauge pressure of the gas without oil, at the working temperature.", "p_0"),
            positive("gas_volume", "Gas volume of the accumulator without oil.", "L", "V_0"),
            Param(
                "polytropic_exponent",
                "Exponent for the fast springing.",
                symbol="n",
                required=False,
                default=1.3,
                default_reason="value of the source for suspensions; 1.4 is the limit without heat exchange",
                hard_min=1.0,
                hard_max=2.0,
                soft_max=1.7,
                range_reason="nitrogen at high pressure reaches about 1.6",
            ),
            positive("bump_travel", "Travel inwards from the static position.", "mm", "s", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("spring_rate", "Spring rate around the static position.", "N/mm", "c"),
            Output("natural_frequency", "Natural frequency without damping.", "Hz", "f"),
            Output("static_pressure", "Gauge pressure under the static load.", "bar", "p_s"),
            Output("static_gas_volume", "Gas volume under the static load.", "L", "V_s"),
            Output("rebound_travel", "Travel outwards until the accumulator is empty of oil.", "mm", "s_r"),
            Output("bump_pressure", "Gauge pressure after the travel inwards.", "bar", "p_b"),
            Output("bump_force", "Force of the cylinder after the travel inwards.", "kN", "F_b"),
        ),
        formulas=(
            "A = π·D²/4",
            "p_s = m·g/A",
            "V_s = V_0·(p_0 + p_atm)/(p_s + p_atm)",
            "c = n·(p_s + p_atm)·A²/V_s",
            "f = √(c/m)/(2·π)",
            "p_b = (p_s + p_atm)·[V_s/(V_s − A·s)]^n − p_atm, F_b = p_b·A",
            "s_r = (V_0 − V_s)/A",
        ),
        assumptions=(
            "Ideal gas; the static load is taken up slowly, the springing is fast.",
            "The oil and the hoses do not give way, and friction is left out.",
        ),
        limitations=(
            "The spring rate holds for small movements; it grows when the cylinder is pushed in.",
            "Other than with a steel spring, the frequency rises with the load: work out empty and full.",
        ),
        sources=(BAUER,),
        related=("mechanical/F-6101", "mechanical/F-6005", "mechanical/F-8301", "mechanical/F-6004"),
        formula=_formula,
    )
)
