"""mechanical/S-6005 — cut size and capacity of a hydrocyclone."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HYDROCYCLONE, HYDROCYCLONE_FLOW, positive

CALC_ID = "mechanical/S-6005"


def _formula(v, ctx):
    if (v["body_diameter"] is None) == (v["wanted_cut"] is None):
        raise CalcError(
            "missing_input" if v["body_diameter"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of body_diameter and wanted_cut.",
            hint="With the diameter you get the cut size, with the cut size the diameter.",
        )
    heavy = (v["solid_density"] - v["liquid_density"]) / 1000.0
    if heavy <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the solids must be denser than the liquid. No result is returned.",
            hint="Check whether the two densities were swapped.",
        )
    solids = ((0.53 - v["solids_fraction"]) / 0.53) ** -1.43
    pressure = 3.27 * v["pressure_drop"] ** -0.28
    density = math.sqrt(1.65 / heavy)
    factor = solids * pressure * density
    if v["body_diameter"] is None:
        d = (v["wanted_cut"] / factor / 2.84) ** (1.0 / 0.66)
    else:
        d = v["body_diameter"] / 10.0
    base = 2.84 * d**0.66
    flow = 0.0094 * math.sqrt(v["pressure_drop"]) * d**2
    out = {
        "cut_size": base * factor,
        "diameter": d * 10.0,
        "base_cut": base,
        "solids_factor": solids,
        "pressure_factor": pressure,
        "density_factor": density,
        "capacity": flow,
    }
    if v["feed_flow"] is not None:
        out["cyclones"] = math.ceil(v["feed_flow"] / flow * (1.0 - 1e-12))
    if v["solids_fraction"] > 0.3:
        ctx.warn("dense_feed", "Above 30 % solids by volume the cut size rises steeply and the underflow may clog.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydrocyclone cut size and capacity (Arterburn)",
        version="1.0.0",
        summary=(
            "Particle size that a hydrocyclone splits half to the underflow and half to the overflow, corrected "
            "for solids content, pressure and density, and the flow one cyclone takes. Or the diameter for a "
            "wanted cut size, with the number of cyclones."
        ),
        keywords=(
            "hydrocyclone sizing",
            "hydrocyclone cut size",
            "d50c hydrocyclone",
            "Arterburn",
            "Krebs cyclone",
            "desander",
            "desilter",
            "cyclone cluster",
            "水力旋流器",
            "旋流器分级粒度",
            "除砂器",
            "旋流器直径",
            "旋流器组",
        ),
        inputs=(
            positive("pressure_drop", "Pressure drop from feed to overflow.", "kPa", "Δp"),
            positive(
                "body_diameter", "Inside diameter of the cyclone. Give this or wanted_cut.", "mm", "D_g", required=False
            ),
            positive("wanted_cut", "Cut size wanted. Give this or body_diameter.", "um", "d_g", required=False),
            Param(
                "solids_fraction",
                "Solids in the feed as a share of the volume.",
                unit="1",
                symbol="C",
                required=False,
                default=0.0,
                default_reason="thin suspension",
                hard_min=0.0,
                hard_max=0.45,
            ),
            positive(
                "solid_density",
                "Density of the solids.",
                "kg/m**3",
                "ρ_s",
                required=False,
                default=2650.0,
                default_reason="quartz sand",
            ),
            positive(
                "liquid_density",
                "Density of the liquid.",
                "kg/m**3",
                "ρ_l",
                required=False,
                default=1000.0,
                default_reason="water",
            ),
            positive("feed_flow", "Total feed, for the number of cyclones.", "m**3/h", "Q_f", required=False),
        ),
        outputs=(
            Output("cut_size", "Size that is split evenly between the two outlets.", "um", "d_50"),
            Output("diameter", "Inside diameter of the cyclone.", "mm", "D"),
            Output("capacity", "Feed that one cyclone takes.", "m**3/h", "Q"),
            Output("cyclones", "Cyclones needed for the feed.", "1", "n_z"),
            Output("base_cut", "Cut size under the base conditions.", "um", "d_b"),
            Output("solids_factor", "Correction for the solids content.", "1", "C_1"),
            Output("pressure_factor", "Correction for the pressure drop.", "1", "C_2"),
            Output("density_factor", "Correction for the densities.", "1", "C_3"),
        ),
        formulas=(
            "d_b = 2.84·D^0.66, in µm with cm",
            "C_1 = [(0.53 − C)/0.53]^(−1.43)",
            "C_2 = 3.27·Δp^(−0.28), with kPa",
            "C_3 = √[1650/(ρ_s − ρ_l)], with kg/m³",
            "d_50 = d_b·C_1·C_2·C_3",
            "D from the same equations if d_g is given",
            "Q = 0.0094·√Δp·D², in m³/h with kPa and cm; n_z = Q_f/Q rounded up",
        ),
        assumptions=(
            (
                "Cyclone of standard proportions: inlet area about 5 % of D², vortex finder about 35 % of D, cone "
                "of 10° to 20°."
            ),
            ("The liquid is about as thin as water at 20 °C."),
        ),
        limitations=(
            (
                "The capacity holds for thin feed. In the example of the source a 508 mm cyclone takes about 40 "
                "L/s at 50 kPa from a chart; the equation gives about a fifth more."
            ),
            (
                "The cut size counts the solids that were really separated, not those that follow the water to "
                "the underflow."
            ),
            ("The solids content has a strong effect; dilute the feed for a fine cut."),
            ("Ask the maker for the curves of the cyclone you buy."),
        ),
        sources=(
            HYDROCYCLONE,
            HYDROCYCLONE_FLOW,
        ),
        related=(
            "mechanical/S-6001",
            "mechanical/S-6104",
            "mechanical/S-1007",
        ),
        formula=_formula,
    )
)
