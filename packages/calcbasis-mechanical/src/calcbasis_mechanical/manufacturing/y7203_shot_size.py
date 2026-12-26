"""mechanical/Y-7203 — shot size, screw stroke and residence time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MASS_BALANCE, round_area

CALC_ID = "mechanical/Y-7203"


def _formula(v, ctx):
    shot = v["cavities"] * v["part_mass"] + v["runner_mass"]
    volume = shot / v["melt_density"]
    stroke = 1000.0 * volume / (round_area(v["screw_diameter"]) * (1.0 - v["backflow"] / 100.0))
    dosing = stroke + v["cushion"]
    use = dosing / v["machine_stroke"] if v["machine_stroke"] else 0.0
    if use > 1.0:
        ctx.warn("stroke_too_long", "The machine cannot dose this shot.")
    ratio = dosing / v["screw_diameter"]
    if not 1.0 <= ratio <= 3.0:
        ctx.warn(
            "unusual_stroke", "The stroke lies outside one to three screw diameters: dosing or melting gets uneven."
        )
    cycle = v["cycle_time"] or 0.0
    return {
        "shot_mass": shot,
        "shot_volume": volume,
        "stroke": stroke,
        "dosing_stroke": dosing,
        "stroke_ratio": ratio,
        "machine_use": use,
        "residence_time": (v["barrel_mass"] or 0.0) / shot * cycle / 60.0,
        "throughput": 3.6 * shot / cycle if cycle else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shot size, screw stroke and residence time",
        version="1.0.0",
        summary="Volume of melt for one shot, the stroke of the screw, the use of the machine and the time the plastic stays in the barrel.",
        keywords=(
            "shot size",
            "screw stroke",
            "residence time",
            "barrel capacity",
            "injection moulding",
            "注射量",
            "螺杆行程",
            "停留时间",
            "料筒",
        ),
        inputs=(
            Param("part_mass", "Mass of one part.", unit="g", symbol="m_p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cavities",
                "Number of cavities.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one cavity",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "runner_mass",
                "Mass of sprue and runners.",
                unit="g",
                symbol="m_r",
                required=False,
                default=0.0,
                default_reason="hot runner",
                hard_min=0.0,
            ),
            Param(
                "melt_density",
                "Density of the melt.",
                unit="g/cm**3",
                symbol="ρ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_diameter", "Diameter of the screw.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "cushion",
                "Stroke that is left as cushion.",
                unit="mm",
                symbol="s_c",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "backflow",
                "Share of the stroke lost by flow back over the ring.",
                unit="percent",
                symbol="l_b",
                required=False,
                default=0.0,
                default_reason="tight ring",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "machine_stroke",
                "Largest stroke of the screw.",
                unit="mm",
                symbol="s_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "barrel_mass",
                "Melt in barrel and screw channel.",
                unit="g",
                symbol="m_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cycle_time",
                "Cycle time.",
                unit="s",
                symbol="t_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shot_mass", "Mass of one shot.", "g", "m_s"),
            Output("shot_volume", "Volume of melt of one shot.", "cm**3", "V_s"),
            Output("stroke", "Injection stroke.", "mm", "s"),
            Output("dosing_stroke", "Stroke with cushion.", "mm", "s_d"),
            Output("stroke_ratio", "Dosing stroke over screw diameter.", "1", "x_s"),
            Output("machine_use", "Dosing stroke over largest stroke; zero if not given.", "1", "u"),
            Output("residence_time", "Time in the barrel; zero without barrel mass and cycle.", "min", "t_r"),
            Output("throughput", "Plastic per hour; zero without a cycle.", "kg/hour", "q"),
        ),
        formulas=(
            "m_s = n·m_p + m_r, V_s = m_s/ρ_m",
            "s = 4·V_s/(π·D²·(1 − l_b)), s_d = s + s_c",
            "t_r = m_b/m_s·t_c",
        ),
        assumptions=(
            "The melt density holds at the pressure and temperature in front of the screw.",
            "The plastic moves through the barrel without mixing, so all of it stays equally long.",
        ),
        limitations=(
            "The remark on one to three diameters is a rule of thumb, not a limit of the machine.",
            "A part of the melt stays much longer than the mean time; sensitive plastics need more reserve.",
            "Catalogue shot sizes are often given for polystyrene.",
        ),
        sources=(MASS_BALANCE,),
        related=(
            "mechanical/Y-7202",
            "mechanical/Y-7103",
        ),
        formula=_formula,
    )
)
