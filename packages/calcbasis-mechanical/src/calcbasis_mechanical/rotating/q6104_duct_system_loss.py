"""mechanical/Q-6104 — total pressure loss of a duct run."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p303_friction_factor import colebrook
from ._common import DUCT, scope_error

CALC_ID = "mechanical/Q-6104"


def _formula(v, ctx):
    rho, mu, rough = v["density"], v["viscosity"] / 1000.0, v["roughness"] / 1000.0
    sections = []
    for r in v["round_sections"] or ():
        size = r["diameter"] / 1000.0
        sections.append((r, math.pi / 4.0 * size * size, size))
    for r in v["rectangular_sections"] or ():
        a, b = r["width"] / 1000.0, r["height"] / 1000.0
        sections.append((r, a * b, 2.0 * a * b / (a + b)))
    if not sections:
        raise CalcError(
            "missing_input", f"{CALC_ID}: no section is given.", hint="Fill round_sections or rectangular_sections."
        )
    friction = fittings = equipment = fastest = 0.0
    laminar = False
    for r, area, hydraulic in sections:
        speed = r["flow"] / 3600.0 / area
        dynamic = 0.5 * rho * speed * speed
        re = rho * speed * hydraulic / mu
        if rough / hydraulic > 0.05:
            raise scope_error(CALC_ID, "the wall is rougher than 5 % of the duct.", "Check roughness and sizes.")
        factor = 64.0 / re if re < 2300.0 else colebrook(re, rough / hydraulic)
        laminar = laminar or re < 4000.0
        friction += factor * r["length"] / hydraulic * dynamic
        fittings += r["loss_factor"] * dynamic
        equipment += r["equipment_loss"]
        fastest = max(fastest, speed)
    total = friction + fittings + equipment
    if laminar:
        ctx.warn("not_turbulent", "In a section the flow is laminar or in between, where the friction is uncertain.")
    if fastest > 100.0:
        ctx.warn("very_fast", "Above 100 m/s the density changes along the duct; check the sizes.")
    out = {
        "total_loss": total,
        "fan_pressure": (1.0 + v["reserve"]) * total,
        "friction_part": friction,
        "fitting_part": fittings,
        "equipment_part": equipment,
        "largest_velocity": fastest,
    }
    if v["branch_loss"] is not None:
        out["damper_loss"] = total - v["branch_loss"]
        if v["branch_loss"] > total:
            ctx.warn("other_run_decides", "The other run loses more, so it decides the fan pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Total pressure loss of a duct run",
        version="1.0.0",
        summary="Total pressure loss of a run of round and rectangular duct sections in series, from friction, fittings and equipment, the fan pressure for it, and what a damper must take in a shorter branch.",
        keywords=(
            "duct system pressure loss",
            "index run",
            "critical path duct",
            "fan total pressure for ducts",
            "duct balancing damper",
            "风道压损",
            "最不利环路",
            "风管阻力计算",
            "风系统阻力",
            "平衡风阀",
        ),
        inputs=(
            Param(
                "round_sections",
                "Round sections of the longest run, one row each.",
                kind="table",
                fields=(
                    Param("flow", "Air flow.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("diameter", "Inner diameter.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("length", "Length.", unit="m", hard_min=0.0),
                    Param("loss_factor", "Sum of the loss factors of bends, branches and fittings.", hard_min=0.0),
                    Param(
                        "equipment_loss",
                        "Pressure loss of filters, coils, dampers and outlets.",
                        unit="Pa",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param(
                "rectangular_sections",
                "Rectangular sections of the same run, one row each.",
                kind="table",
                fields=(
                    Param("flow", "Air flow.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("width", "Inner width.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("height", "Inner height.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("length", "Length.", unit="m", hard_min=0.0),
                    Param("loss_factor", "Sum of the loss factors of bends, branches and fittings.", hard_min=0.0),
                    Param(
                        "equipment_loss",
                        "Pressure loss of filters, coils, dampers and outlets.",
                        unit="Pa",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param("roughness", "Roughness of the duct wall.", unit="mm", symbol="ε", hard_min=0.0),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air at 20 °C near sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the air.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                default=0.0181,
                default_reason="air at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reserve",
                "Reserve on the pressure, as 0.1 for 10 %.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "branch_loss",
                "Loss of another run from the same fan, to find its damper.",
                unit="Pa",
                symbol="Δp_b",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("total_loss", "Total pressure loss of the run.", "Pa", "Δp_t"),
            Output("fan_pressure", "Total pressure that the fan must give.", "Pa", "p_tF"),
            Output("friction_part", "Loss by wall friction.", "Pa", "Δp_f"),
            Output("fitting_part", "Loss by fittings.", "Pa", "Δp_z"),
            Output("equipment_part", "Loss by equipment.", "Pa", "Δp_e"),
            Output("largest_velocity", "Largest velocity in the run.", "m/s", "v_max"),
            Output("damper_loss", "Pressure that the damper of the other run must take.", "Pa", "Δp_d"),
        ),
        formulas=(
            "Δp_t = Σ [(f·L/D_h + Σζ)·ρ·v²/2 + Δp_e]",
            "D_h = D or 2·a·b/(a + b), v = Q/A",
            "p_tF = (1 + s)·Δp_t, Δp_d = Δp_t − Δp_b",
        ),
        assumptions=(
            "Density and viscosity stay the same along the run.",
            "Each loss factor refers to the velocity in its own section.",
        ),
        limitations=(
            "Loss factors of branches depend on the split of the flow; take them from data for that fitting.",
            "The outlet loss into the room must be in the last row.",
        ),
        sources=(DUCT,),
        related=(
            "mechanical/Q-6105",
            "mechanical/Q-6106",
            "mechanical/Q-6006",
            "mechanical/P-303",
        ),
        formula=_formula,
    )
)
