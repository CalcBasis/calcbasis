"""mechanical/P-714 — live load pressure on a buried pipe from a surface point load (Boussinesq)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p713_buried_pipe_soil_load import COVER_DEPTH

CALC_ID = "mechanical/P-714"

BOUSSINESQ = Source(
    title="Boussinesq, J., 'Application des potentiels à l'étude de l'équilibre et du mouvement des solides "
    "élastiques' (1885): vertical stress under a point load on an elastic half-space",
    license_status="method_cited",
    note="σ_z = 3·P·H³/(2π·(r² + H²)^(5/2)), which is 3·P/(2π·H²) directly below the load. A textbook result, "
    "quoted from memory; the original was not read. Impact factors and wheel loads come from the governing "
    "highway or railway code (AASHTO, Cooper E loadings and so on), which are not reproduced here.",
)


def _formula(v, ctx):
    cover = v["cover_depth"]
    offset = v["horizontal_offset"]
    stress = 3.0 * v["surface_load"] * cover**3 / (2.0 * math.pi * (offset**2 + cover**2) ** 2.5)
    pressure = v["impact_factor"] * stress
    out = {"live_load_pressure": pressure, "static_pressure": stress}
    od = v["outside_diameter"]
    if od is not None:
        out["live_load_per_length"] = pressure * od * 1e-3
    if cover < 0.6:
        ctx.warn(
            "shallow_cover",
            f"At {cover:g} m of cover the tyre contact area is not small compared with the depth, so the point-load "
            "formula overstates the peak pressure, and the pipe needs a specific shallow-cover check.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Live load on a buried pipe (Boussinesq point load)",
        version="1.0.0",
        summary=(
            "Vertical pressure at the top of a buried pipe from a concentrated surface load such as a wheel, by "
            "Boussinesq's point-load solution σ = 3·P·H³/(2π·(r² + H²)^2.5), multiplied by an impact factor, "
            "and the corresponding load per unit length of pipe."
        ),
        keywords=(
            "buried pipe live load",
            "Boussinesq wheel load",
            "traffic load on pipe",
            "vehicle load buried pipeline",
            "impact factor",
            "埋地管车辆荷载",
            "布辛奈斯克",
            "轮压活荷载",
        ),
        inputs=(
            Param(
                "surface_load",
                "Concentrated load on the surface: one wheel or one dual-wheel set. Take it from the design "
                "vehicle of the governing code. No default.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            COVER_DEPTH,
            Param(
                "impact_factor",
                "Dynamic factor on the static load. It depends on the code, the surface and the depth, commonly "
                "from 1.0 (deep, or stationary load) to 1.5 (shallow, unpaved). No default.",
                symbol="F_i",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "horizontal_offset",
                "Horizontal distance from the load to the point on the pipe.",
                unit="m",
                symbol="r",
                default=0.0,
                default_reason="the load stands directly above the pipe, which gives the highest pressure",
                hard_min=0.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the pipe. Optional: when given, the load per unit length of pipe is returned.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("live_load_pressure", "Vertical pressure at the top of the pipe, with impact.", "kPa", "p_L"),
            Output("live_load_per_length", "Live load per unit length of pipe, p_L·D.", "kN/m", "W_L"),
            Output("static_pressure", "Pressure without the impact factor.", "kPa", "σ_z", intermediate=True),
        ),
        formulas=(
            "σ_z = 3·P·H³/(2π·(r² + H²)^(5/2))",
            "p_L = F_i·σ_z",
            "W_L = p_L·D",
        ),
        assumptions=(
            "The ground is a uniform elastic half-space and the pavement spreads no load.",
            "The load acts at a point; the peak pressure is taken as acting over the whole pipe width.",
            "One load only. For several wheels, run each with its offset and add the pressures.",
        ),
        limitations=(
            "Conservative under rigid pavement, which spreads the load; highway codes use a tyre patch spread "
            "with depth instead, and give lower pressures at shallow cover.",
            "The peak pressure applied over the full diameter overstates the load on large pipes, where the "
            "pressure falls off across the width.",
            "Not for railway, aircraft or construction equipment loadings without the code's own load model.",
        ),
        sources=(BOUSSINESQ,),
        related=("mechanical/P-713", "mechanical/P-715"),
        formula=_formula,
    )
)
