"""mechanical/P-327 — limit deposition velocity of a settling slurry (Durand)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER

CALC_ID = "mechanical/P-327"
G = 9.80665

DURAND = Source(
    title="Durand (1952) limit deposition velocity, V_L = F_L·√(2·g·D·(s − 1))",
    license_status="method_cited",
    note="Below the limit deposition velocity a settling slurry forms a stationary bed on the pipe floor. "
    "Durand's form scales it with the square root of pipe diameter and solids-to-liquid density ratio less "
    "one; the coefficient F_L depends on particle size and solids concentration and was read from Durand's "
    "chart, roughly 0.4 to 1.5. The form is the one in slurry handbooks and reviews; Durand's paper and "
    "chart were not read, so F_L is a required input with no default. The volume and mass concentration "
    "relations are definitions.",
)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    rho_s, rho_l = v["solids_density"], v["liquid_density"]
    if rho_s <= rho_l:
        raise CalcError(
            "invalid_value",
            "The solids must be denser than the carrier liquid for the particles to settle.",
            hint="Check that the solids and liquid densities are not swapped.",
        )
    s = rho_s / rho_l
    v_l = v["durand_coefficient"] * math.sqrt(2.0 * G * d * (s - 1.0))
    out = {"deposition_velocity": v_l, "specific_gravity_ratio": s}
    cv = v["volume_concentration"]
    if cv is not None:
        rho_m = cv * rho_s + (1.0 - cv) * rho_l
        out["slurry_density"] = rho_m
        out["mass_concentration"] = cv * rho_s / rho_m
        out["minimum_flow"] = v_l * math.pi / 4.0 * d**2 * 3600.0
        if cv > 0.3:
            ctx.warn(
                "high_concentration",
                f"A volume concentration of {cv:.0%} is high; Durand's chart was drawn for up to about 15 %, "
                "and the deposition velocity typically falls again at high concentrations. Use test data.",
            )
    if v["velocity"] is not None:
        ratio = v["velocity"] / v_l
        out["velocity_ratio"] = ratio
        if ratio < 1.0:
            ctx.warn(
                "below_deposition_velocity",
                f"The velocity is {ratio:.2f} times the deposition velocity: solids will settle into a bed.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slurry limit deposition velocity (Durand)",
        version="1.0.0",
        summary=(
            "Velocity below which the solids of a settling slurry deposit on the pipe floor, by Durand's "
            "relation V_L = F_L·√(2·g·D·(s − 1)), with the Durand coefficient F_L as an input. Also gives the "
            "slurry density, mass concentration and the flow at the limit velocity."
        ),
        keywords=(
            "slurry deposition velocity",
            "Durand equation",
            "critical settling velocity slurry",
            "minimum transport velocity",
            "settling slurry pipeline",
            "浆体临界沉降流速",
            "杜兰德公式",
            "矿浆管道",
        ),
        inputs=(
            DIAMETER,
            Param(
                "solids_density",
                "Density of the solid particles.",
                unit="kg/m**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_density",
                "Density of the carrier liquid.",
                unit="kg/m**3",
                symbol="ρ_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "durand_coefficient",
                "Durand coefficient F_L from the chart of F_L against particle diameter and concentration "
                "(roughly 0.4 for fine sand to 1.3 to 1.5 for coarse sand and gravel). No default: it depends "
                "on the particles and is the main source of uncertainty.",
                symbol="F_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.3,
                soft_max=1.6,
                range_reason="outside the range of Durand's chart.",
            ),
            Param(
                "volume_concentration",
                "Volume fraction of solids in the slurry. Optional; gives density and minimum flow.",
                symbol="C_v",
                required=False,
                hard_min=0.0,
                hard_max=0.6,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Design mean velocity. Optional; compared with the deposition velocity.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deposition_velocity", "Limit deposition velocity.", "m/s", "V_L"),
            Output("velocity_ratio", "Design velocity over the deposition velocity.", "1", "v/V_L"),
            Output("minimum_flow", "Volumetric slurry flow at the deposition velocity.", "m**3/h", "Q_L"),
            Output("slurry_density", "Mixture density.", "kg/m**3", "ρ_m"),
            Output("mass_concentration", "Mass fraction of solids.", "1", "C_w"),
            Output("specific_gravity_ratio", "Solids over liquid density.", "1", "s", intermediate=True),
        ),
        formulas=(
            "V_L = F_L·√(2·g·D·(s − 1)), s = ρ_s/ρ_l",
            "ρ_m = C_v·ρ_s + (1 − C_v)·ρ_l, C_w = C_v·ρ_s/ρ_m",
            "Q_L = V_L·π·D²/4",
        ),
        assumptions=(
            "Settling (heterogeneous) slurry of roughly uniform, non-colloidal particles in a horizontal pipe.",
            "The Durand coefficient is read for the particle size and concentration in question.",
        ),
        limitations=(
            "Durand's correlation is old and fitted to sand and gravel in pipes up to about 600 mm; it can be "
            "far off for fine or broadly graded solids, and later methods (Wasp, Oroskar-Turian, the "
            "Saskatchewan Research Council model) are often preferred. Design velocities are usually set "
            "some margin above the deposition velocity.",
            "Not for non-settling (homogeneous) slurries, which behave as non-Newtonian fluids "
            "(mechanical/P-325, P-326).",
            "Gives no pressure drop for the slurry flow.",
        ),
        sources=(DURAND,),
        related=("mechanical/P-325", "mechanical/P-326", "mechanical/P-430"),
        formula=_formula,
    )
)
