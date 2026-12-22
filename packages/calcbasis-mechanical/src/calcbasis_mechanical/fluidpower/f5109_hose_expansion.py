"""mechanical/F-5109 — volume a hydraulic hose takes up under pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import pressure
from ._oil import oil_modulus, positive

CALC_ID = "mechanical/F-5109"

HOSE = Source(
    title="CalcBasis derivation: springiness of hose and oil added",
    license_status="own_derivation",
    note="The volume taken up by the hose and the compression of the oil in it add up.",
)
ISO6801 = Source(
    title="ISO 6801:1983, Rubber or plastics hoses: determination of volumetric expansion (public preview)",
    publisher="ISO, preview by ANSI",
    license_status="method_cited",
    url="https://webstore.ansi.org/preview-pages/ISO/preview_ISO+6801-1983.pdf",
    note="Named as the test that gives the expansion per length; the full text was not read.",
)


def _formula(v, ctx):
    volume = math.pi * v["bore"] ** 2 / 4.0 * v["length"]  # mm²·m = mL
    growth = v["expansion_per_length"] * v["length"]  # mL at the test pressure
    share = growth / volume
    hose = 0.1 * v["expansion_pressure"] / share  # MPa
    oil = v["bulk_modulus"]
    both = 1.0 / (1.0 / oil + 1.0 / hose)
    p = v["pressure"]
    if v["pressure"] > v["expansion_pressure"] * (1.0 + 1e-9):
        ctx.warn(
            "beyond_test", "The pressure is above that of the expansion value; the straight line is stretched too far."
        )
    return {
        "extra_oil": volume * p / (10.0 * both),
        "hose_growth": volume * p / (10.0 * hose),
        "effective_modulus": both,
        "hose_modulus": hose,
        "softness_factor": oil / both,
        "steel_pipe_length": v["length"] * oil / both,
        "hose_volume": volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic hose volumetric expansion and effective bulk modulus",
        version="1.0.0",
        summary=(
            "Oil a hose takes up when the pressure rises, from the volumetric expansion on its data sheet, with "
            "the bulk modulus that hose and oil have together and the length of stiff pipe that would be as "
            "springy."
        ),
        keywords=(
            "hose volumetric expansion",
            "hose compliance",
            "hose swelling",
            "effective bulk modulus hose",
            "hose softness",
            "软管体积膨胀",
            "软管膨胀量",
            "软管弹性模量",
            "软管胀大",
            "等效体积弹性模量",
        ),
        inputs=(
            positive("bore", "Inside diameter of the hose.", "mm", "d"),
            positive("length", "Length of the hose.", "m", "l"),
            positive(
                "expansion_per_length",
                "Volumetric expansion from the data sheet of the hose, per length.",
                "mL/m",
                "c_V",
            ),
            positive("expansion_pressure", "Pressure at which that expansion was measured.", "bar", "p_V"),
            pressure("pressure", "Rise of the pressure in your system.", "p"),
            oil_modulus("Bulk modulus of the oil with the air in it, see mechanical/F-1204."),
        ),
        outputs=(
            Output("extra_oil", "Oil that has to flow in for the pressure rise.", "mL", "ΔV"),
            Output("hose_growth", "Part of it that the hose takes up by swelling.", "mL", "ΔV_S"),
            Output("effective_modulus", "Bulk modulus of oil and hose together.", "MPa", "K_e"),
            Output("softness_factor", "How many times softer than the oil alone.", "1", "f_K"),
            Output(
                "steel_pipe_length", "Length of a stiff pipe of the same bore that takes up as much oil.", "m", "l_e"
            ),
            Output("hose_modulus", "Bulk modulus of the hose wall alone.", "MPa", "K_S", intermediate=True),
            Output("hose_volume", "Volume of the hose without pressure.", "mL", "V", intermediate=True),
        ),
        formulas=(
            "V = π·d²·l/4",
            "K_S = p_V·V/(c_V·l)",
            "1/K_e = 1/K + 1/K_S",
            "ΔV = V·p/K_e, ΔV_S = V·p/K_S",
            "f_K = K/K_e, l_e = l·f_K",
        ),
        assumptions=(("The hose swells in proportion to the pressure."),),
        limitations=(
            ("Hoses swell most at the first few bar and more when hot; real hoses scatter widely."),
            ("Fast pressure changes find a stiffer hose than the slow test."),
        ),
        sources=(
            HOSE,
            ISO6801,
        ),
        related=(
            "mechanical/F-1205",
            "mechanical/F-1204",
            "mechanical/F-8102",
            "mechanical/F-5106",
        ),
        formula=_formula,
    )
)
