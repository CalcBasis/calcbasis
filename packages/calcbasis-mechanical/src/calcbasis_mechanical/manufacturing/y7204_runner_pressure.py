"""mechanical/Y-7204 — pressure drop of a plastic melt in runners and thin walls."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import POWER_LAW, need, reject_unused, round_area, scope_error

CALC_ID = "mechanical/Y-7204"


def _formula(v, ctx):
    n, size, flow = v["flow_exponent"], v["size"], 1000.0 * v["flow"]
    if v["channel"] == "round":
        reject_unused(CALC_ID, v, ("width",), "a round channel")
        area = round_area(size)
        rate = (3.0 * n + 1.0) / (4.0 * n) * 32.0 * flow / (math.pi * size**3)
        shape = 4.0
    else:
        need(CALC_ID, v, ("width",), "a slot")
        if v["width"] < size:
            raise scope_error(CALC_ID, "the slot is thicker than wide.", "Exchange width and size.")
        if v["width"] < 10.0 * size:
            ctx.warn("narrow_slot", "The slot is less than ten times as wide as thick; its side walls add resistance.")
        area = v["width"] * size
        rate = (2.0 * n + 1.0) / (3.0 * n) * 6.0 * flow / (area * size)
        shape = 2.0
    viscosity = v["viscosity"] * (rate / v["reference_rate"]) ** (n - 1.0)
    stress = viscosity * rate  # Pa
    speed = flow / area
    return {
        "pressure_drop": shape * v["length"] / size * stress / 1e6,
        "wall_rate": rate,
        "wall_viscosity": viscosity,
        "wall_stress": stress / 1000.0,
        "mean_speed": speed,
        "length_ratio": v["length"] / size,
        "passage_time": v["length"] / speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure drop of a plastic melt in runners and thin walls",
        version="1.0.0",
        summary="Pressure drop, wall shear rate and viscosity of a power-law melt in a round runner or a wide thin wall, with the flow length over wall thickness.",
        keywords=(
            "pressure drop",
            "runner",
            "power law",
            "shear rate",
            "melt viscosity",
            "flow length ratio",
            "压力降",
            "流道",
            "幂律",
            "剪切速率",
            "流长比",
        ),
        inputs=(
            Param("channel", "Round channel or flat slot.", kind="choice", choices=("round", "slot")),
            Param(
                "size",
                "Diameter of the channel or thickness of the slot.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the slot.",
                unit="mm",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the flow path.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("flow", "Flow of melt.", unit="cm**3/s", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "viscosity",
                "Viscosity at the reference shear rate.",
                unit="Pa*s",
                symbol="η_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_rate",
                "Shear rate that belongs to this viscosity.",
                unit="1/s",
                symbol="γ_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_exponent",
                "Exponent n of the power law, 1 for a Newtonian melt.",
                symbol="n",
                hard_max=1.5,
                hard_min=0.05,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop.", "MPa", "Δp"),
            Output("wall_rate", "Shear rate at the wall.", "1/s", "γ_w"),
            Output("wall_viscosity", "Viscosity at the wall.", "Pa*s", "η_w"),
            Output("wall_stress", "Shear stress at the wall.", "kPa", "τ_w"),
            Output("mean_speed", "Mean speed.", "mm/s", "v"),
            Output("length_ratio", "Flow length over size.", "1", "L/s"),
            Output("passage_time", "Time to flow through.", "s", "t"),
        ),
        formulas=(
            "round: γ_w = (3·n + 1)/(4·n)·32·Q/(π·s³), Δp = 4·L·τ_w/s",
            "slot: γ_w = (2·n + 1)/(3·n)·6·Q/(W·s²), Δp = 2·L·τ_w/s",
            "τ_w = η_w·γ_w, η_w = η_r·(γ_w/γ_r)^(n − 1)",
        ),
        assumptions=(
            "The melt has one temperature and no layer freezes at the wall.",
            "The flow is steady and the inlet adds no loss.",
        ),
        limitations=(
            "In thin walls a frozen layer narrows the slot; reduce the thickness by it.",
            "At low shear rates real melts become Newtonian and the power law gives too much.",
            "Gates and sharp turns add pressure that is not counted.",
        ),
        sources=(POWER_LAW,),
        related=(
            "mechanical/Y-7205",
            "mechanical/Y-7103",
            "mechanical/Y-7303",
        ),
        formula=_formula,
    )
)
