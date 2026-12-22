"""mechanical/F-9117 — stiffness of the air in a pneumatic cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import gauge
from ._common import BORE, ROD, ROD_FITS, areas
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9117"

AIR_SPRING = Source(
    title="CalcBasis derivation: two closed air chambers as parallel springs",
    license_status="own_derivation",
    note="Slope of the force p·V^n = constant for a small movement of the piston.",
)


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])  # cm²
    stroke = v["stroke"]
    place = stroke / 2.0 if v["piston_position"] is None else v["piston_position"]
    if place > stroke:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piston cannot stand beyond the stroke. No result is returned.",
            hint="Measure the position from the retracted end.",
        )
    patm, n = v["atmospheric_pressure"], v["polytropic_exponent"]
    cap = piston * place / 10.0 + v["cap_dead_volume"]  # cm³
    rod = ring * (stroke - place) / 10.0 + v["rod_dead_volume"]
    if cap <= 0.0 or rod <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at the end of the stroke a chamber without dead volume has no air. No result is returned.",
            hint="Give the dead volumes, with the tubes up to the valve.",
        )
    # bar·cm⁴/cm³ = 10 N/cm = 1 N/mm
    cap_rate = n * (v["cap_pressure"] + patm) * piston**2 / cap
    rod_rate = n * (v["rod_pressure"] + patm) * ring**2 / rod
    rate = cap_rate + rod_rate
    out = {
        "stiffness": rate,
        "cap_stiffness": cap_rate,
        "rod_stiffness": rod_rate,
        "static_force": 10.0 * (v["cap_pressure"] * piston - v["rod_pressure"] * ring),
    }
    if v["mass"] is not None:
        out["natural_frequency"] = math.sqrt(1000.0 * rate / v["mass"]) / (2.0 * math.pi)
    if v["force_change"] is not None:
        out["movement"] = v["force_change"] / rate
        if out["movement"] > 0.1 * min(cap / piston, rod / ring) * 10.0:
            ctx.warn(
                "movement_large", "The movement is more than a tenth of an air column; the straight line gets rough."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder as an air spring: stiffness and natural frequency",
        version="1.0.0",
        summary=(
            "Stiffness of the air shut in both chambers of a pneumatic cylinder at any position, the natural "
            "frequency with the moving mass, and how far the piston gives when the load changes."
        ),
        keywords=(
            "air spring stiffness",
            "pneumatic stiffness",
            "natural frequency pneumatic cylinder",
            "pneumatic positioning",
            "compressed air compliance",
            "气体弹簧刚度",
            "气缸刚度",
            "气缸固有频率",
            "气动定位",
            "气缸停在中间会晃",
        ),
        inputs=(
            BORE,
            ROD,
            positive("stroke", "Stroke of the cylinder.", "mm", "s"),
            Param(
                "piston_position",
                "Position of the piston from the retracted end; without it mid-stroke is used.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            gauge("cap_pressure", "Pressure on the side without the rod.", "p_1"),
            gauge("rod_pressure", "Pressure on the rod side.", "p_2"),
            Param(
                "cap_dead_volume",
                "Volume of cover and tube on the side without the rod.",
                unit="cm**3",
                symbol="V_01",
                required=False,
                default=0.0,
                default_reason="valve right at the cylinder",
                hard_min=0.0,
            ),
            Param(
                "rod_dead_volume",
                "Volume of cover and tube on the rod side.",
                unit="cm**3",
                symbol="V_02",
                required=False,
                default=0.0,
                default_reason="valve right at the cylinder",
                hard_min=0.0,
            ),
            positive("mass", "Moving mass.", "kg", "m", required=False),
            Param("force_change", "Change of the load.", unit="N", symbol="ΔF", required=False, hard_min=0.0),
            Param(
                "polytropic_exponent",
                "Exponent of the air: 1.4 for quick, 1 for slow changes.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="vibration is fast",
                hard_min=1.0,
                hard_max=1.4,
            ),
            ATMOSPHERE,
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("stiffness", "Stiffness of both air columns.", "N/mm", "c"),
            Output("natural_frequency", "Natural frequency with the mass.", "Hz", "f_0"),
            Output("movement", "Way the piston gives.", "mm", "Δx"),
            Output("static_force", "Force of the cylinder at rest.", "N", "F"),
            Output("cap_stiffness", "Part of the side without the rod.", "N/mm", "c_1", intermediate=True),
            Output("rod_stiffness", "Part of the rod side.", "N/mm", "c_2", intermediate=True),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4",
            "V_1 = A_1·x + V_01, V_2 = A_2·(s − x) + V_02",
            "c_1 = n·(p_1 + p_atm)·A_1²/V_1, c_2 = n·(p_2 + p_atm)·A_2²/V_2, c = c_1 + c_2",
            "f_0 = √(c/m)/(2·π)",
            "Δx = ΔF/c",
            "F = p_1·A_1 − p_2·A_2",
        ),
        assumptions=(
            ("The valve is closed: no air flows in or out."),
            ("Small movements around the position."),
        ),
        limitations=(
            ("Friction of the seals often holds the piston where the air spring alone would let it move."),
            ("With an open valve the regulator feeds air, and the cylinder is stiffer when loaded slowly."),
        ),
        sources=(AIR_SPRING,),
        related=(
            "mechanical/F-8301",
            "mechanical/F-6113",
            "mechanical/F-9101",
            "mechanical/F-9111",
        ),
        formula=_formula,
    )
)
