"""mechanical/H-3105 — liquid metal in a tube."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_METAL, FLUID, VELOCITY, need_range, prandtl, reynolds

CALC_ID = "mechanical/H-3105"


def _formula(v, ctx):
    d = v["diameter"] / 1000.0
    re, pr = reynolds(v, d), prandtl(v)
    pe = re * pr
    need_range(CALC_ID, "the Prandtl number", pr, 0.001, 0.06)
    need_range(CALC_ID, "the Reynolds number", re, 5000.0, 1e8)
    need_range(CALC_ID, "the Péclet number", pe, 100.0, 1e4)
    nu = 4.82 + 0.0185 * pe**0.827 if v["heating"] == "flux" else 5.0 + 0.025 * pe**0.8
    h = nu * v["conductivity"] / d / 1000.0
    out = {"reynolds": re, "prandtl": pr, "peclet": pe, "nusselt": nu, "coefficient": h}
    if v["heat_flux"] is not None:
        out["wall_excess"] = v["heat_flux"] / h
        if v["bulk_temperature"] is not None:
            out["wall_temperature"] = v["bulk_temperature"] + out["wall_excess"]
            if out["wall_temperature"] < -273.15:
                raise scope_error(CALC_ID, "the wall falls below absolute zero.", "Check the heat flux.")
    if pe < 200.0:
        ctx.warn("low_peclet", "Below Pe = 200 the flow may not be fully turbulent and the measurements scatter.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid metal in a tube: heat transfer coefficient",
        version="1.0.0",
        summary=(
            "Coefficient of sodium, sodium-potassium, lead-bismuth, mercury and other liquid metals in turbulent "
            "flow in a tube, where equations for water and oil fail, and the wall temperature for a given heat "
            "flux."
        ),
        keywords=(
            "liquid metal heat transfer",
            "sodium coolant coefficient",
            "lead bismuth Nusselt number",
            "low Prandtl number pipe flow",
            "Lyon equation Peclet",
            "液态金属换热",
            "钠冷却剂",
            "铅铋合金换热",
            "低普朗特数",
            "贝克来数",
        ),
        inputs=(
            Param(
                "heating",
                "Wall with an even heat flux or at an even temperature.",
                kind="choice",
                choices=("flux", "temperature"),
            ),
            positive("diameter", "Inside diameter.", "mm", "D"),
            VELOCITY,
            *FLUID,
            temperature(
                "bulk_temperature", "Mean temperature of the metal at the place looked at.", "t_m", required=False
            ),
            Param(
                "heat_flux",
                "Heat flux into the metal, for the wall temperature.",
                unit="kW/m**2",
                symbol="q_w",
                required=False,
            ),
        ),
        outputs=(
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("peclet", "Péclet number.", "1", "Pe"),
            Output("nusselt", "Nusselt number.", "1", "Nu"),
            Output("coefficient", "Coefficient.", "kW/(m**2*K)", "h"),
            Output("wall_excess", "Wall above the metal.", "delta_degC", "Δt"),
            Output("wall_temperature", "Temperature of the wall.", "degC", "t_w"),
        ),
        formulas=(
            "Re = ρ·v·D/μ, Pr = μ·c/k, Pe = Re·Pr",
            "flux: Nu = 4.82 + 0.0185·Pe^0.827",
            "temperature: Nu = 5.0 + 0.025·Pe^0.8",
            "h = Nu·k/D, Δt = q_w/h, t_w = t_m + Δt",
        ),
        assumptions=(
            (
                "Developed turbulent flow, more than about 30 diameters behind the inlet, in a clean tube that the "
                "metal wets."
            ),
            "Properties are those at the mean of inlet and outlet temperature.",
        ),
        limitations=(
            (
                "Two thirds of the measurements lie within 20 % of the equation for an even flux; for an even wall "
                "temperature few measurements exist."
            ),
            "Oxide films and poor wetting lower the coefficient.",
            "Rod bundles and annular gaps are not covered.",
        ),
        sources=(AHTT_METAL,),
        related=(
            "mechanical/P-813",
            "mechanical/V-9102",
            "mechanical/H-3106",
        ),
        formula=_formula,
    )
)
