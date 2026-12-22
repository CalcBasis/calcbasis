"""mechanical/F-3011 — force, pressure and speed of a telescopic cylinder by stage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3011"

FIRGELLI_TELESCOPIC = Source(
    title="Telescopic hydraulic elevator: ideal static pressure by stage",
    publisher="Firgelli Automations",
    license_status="method_cited",
    url="https://www.firgelliauto.com/blogs/mechanisms/telescopic-hydraulic-elevator",
    note="Read for its example: 5000 kg on stages of 134 mm and 60 mm need about 34.8 bar and 173.5 bar.",
)


def _formula(v, ctx):
    stages = v["stages"]
    diameters = [s["diameter"] for s in stages]
    if any(b >= a for a, b in zip(diameters, diameters[1:], strict=False)):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: each stage must be thinner than the one before it. No result is returned.",
            hint="List the stages in the order in which they come out, the thickest first.",
        )
    area = [math.pi * d**2 / 400.0 for d in diameters]  # cm²
    volume = [a * s["stroke"] / 1e4 for a, s in zip(area, stages, strict=True)]  # L
    out = {
        "total_stroke": sum(s["stroke"] for s in stages),
        "oil_volume": sum(volume),
        "area_ratio": area[0] / area[-1],
    }
    if v["load_force"] is not None:
        out["first_stage_pressure"] = 100.0 * v["load_force"] / area[0]
        out["last_stage_pressure"] = 100.0 * v["load_force"] / area[-1]
    if v["pressure"] is not None:
        out["first_stage_force"] = v["pressure"] * area[0] / 100.0
        out["last_stage_force"] = v["pressure"] * area[-1] / 100.0
        if v["load_force"] is not None and out["last_stage_force"] < v["load_force"]:
            carried = sum(1 for a in area if v["pressure"] * a / 100.0 >= v["load_force"])
            ctx.warn(
                "load_not_lifted",
                f"At {v['pressure']:.4g} bar only {carried} of {len(area)} stages lift this load all the way.",
            )
    if v["flow"] is not None:
        out["first_stage_speed"] = v["flow"] / (6.0 * area[0])
        out["last_stage_speed"] = v["flow"] / (6.0 * area[-1])
        out["extension_time"] = 60.0 * out["oil_volume"] / v["flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Telescopic hydraulic cylinder: force, pressure and speed by stage",
        version="1.0.0",
        summary=(
            "Pressure or force, speed, oil volume and extension time of a single-acting telescopic cylinder. The first "
            "stage is strong and slow, the last one weak and fast, so the last stage decides the pressure."
        ),
        keywords=(
            "telescopic cylinder",
            "multi-stage cylinder",
            "tipper cylinder",
            "dump truck hoist",
            "stage diameter",
            "extension time",
            "伸缩缸",
            "多级缸",
            "套筒缸",
            "自卸车举升缸",
            "各级推力",
            "多级油缸",
        ),
        inputs=(
            Param(
                "stages",
                "The moving stages in the order in which they come out, the thickest first.",
                kind="table",
                fields=(
                    Param(
                        "diameter",
                        "Outside diameter on which the pressure acts.",
                        unit="mm",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "stroke",
                        "Stroke of this stage.",
                        unit="mm",
                        symbol="s_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=8,
            ),
            positive("load_force", "Load along the cylinder, the same for all stages.", "kN", "F", required=False),
            pressure("pressure", "Pressure in the cylinder.", "p", required=False),
            positive("flow", "Flow into the cylinder.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("first_stage_pressure", "Pressure to lift the load with the first stage.", "bar", "p_1"),
            Output("last_stage_pressure", "Pressure to lift the load with the last stage.", "bar", "p_n"),
            Output("first_stage_force", "Force of the first stage at the given pressure.", "kN", "F_1"),
            Output("last_stage_force", "Force of the last stage at the given pressure.", "kN", "F_n"),
            Output("first_stage_speed", "Speed while the first stage moves.", "m/s", "v_1"),
            Output("last_stage_speed", "Speed while the last stage moves.", "m/s", "v_n"),
            Output("extension_time", "Time for the whole stroke.", "s", "t"),
            Output("oil_volume", "Oil for the whole stroke.", "L", "V"),
            Output("total_stroke", "Stroke of all stages together.", "mm", "s"),
            Output("area_ratio", "Area of the first stage over that of the last.", "1", "r_A"),
        ),
        formulas=(
            "A_i = π·d_i²/4",
            "p_i = F/A_i",
            "F_i = p·A_i",
            "v_i = Q/A_i",
            "V = ΣA_i·s_i, s = Σs_i, t = V/Q",
            "r_A = A_1/A_n",
        ),
        assumptions=(
            "Single-acting: the oil acts on the full outside diameter of the stage that moves.",
            "Friction and the weight of the stages are left out.",
        ),
        limitations=(
            "The load of a tipping body changes with the angle; check each stage with its own load.",
            "Telescopic cylinders must not take side loads. Their buckling is not covered here.",
        ),
        sources=(FIRGELLI_TELESCOPIC, MECHANICS),
        related=("mechanical/F-3002", "mechanical/F-3003", "mechanical/F-3401", "mechanical/F-7002"),
        formula=_formula,
    )
)
