"""mechanical/C-1202 — Corrected blow count of the standard penetration test (N60 and N1,60)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import gec5, gec12, positive

CALC_ID = "mechanical/C-1202"
ATMOSPHERE = 101.325
BOREHOLE = {"65_to_115_mm": 1.0, "150_mm": 1.05, "200_mm": 1.15}
KSF = 47.88025898


def _formula(v, ctx):
    rod = v["rod_length"]
    if rod is None or rod >= 10.0:
        cr = 1.0
    elif rod >= 6.0:
        cr = 0.95
    elif rod >= 4.0:
        cr = 0.85
    else:
        cr = 0.75
        if rod < 3.0:
            ctx.warn("short_rods", "The table starts at rods of 3 m; the factor of 3 to 4 m is used.")
    ce, cb = v["hammer_energy"] / 60.0, BOREHOLE[v["borehole"]]
    n60 = v["blow_count"] * ce * cb * v["sampler_factor"] * cr
    stress = v["overburden"]
    if v["method"] == "power":
        cn = (ATMOSPHERE / stress) ** v["exponent"]
    else:
        cn = max(0.77 * math.log10(40.0 * KSF / stress), 0.0)
        if stress > 20.0 * KSF:
            ctx.warn("deep_test", "The logarithmic rule is not reliable this deep. Compare it with the power rule.")
    limited = min(cn, v["highest_factor"])
    return {
        "corrected_count": limited * n60,
        "energy_count": n60,
        "overburden_factor": limited,
        "unlimited_factor": cn,
        "energy_factor": ce,
        "borehole_factor": cb,
        "rod_factor": cr,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Corrected blow count of the standard penetration test (N60 and N1,60)",
        version="1.0.0",
        summary="Corrects a measured blow count for the energy of the hammer, the borehole, the sampler and the rods, and then for the weight of the soil above, as in the FHWA manuals.",
        keywords=(
            "SPT",
            "standard penetration test",
            "N60",
            "N1,60",
            "hammer energy",
            "overburden correction",
            "标准贯入",
            "标贯修正",
            "能量修正",
            "上覆压力修正",
            "FHWA",
        ),
        inputs=(
            Param("blow_count", "Measured blow count for 300 mm.", symbol="N", hard_min=0.0),
            positive(
                "hammer_energy",
                "Measured energy of the hammer, as a part of the theoretical one.",
                "percent",
                "E_R",
                hard_max=100.0,
                soft_min=30.0,
                range_reason="about 45 % for donut, 60 % for safety and 80 % for automatic hammers",
            ),
            positive(
                "overburden", "Effective stress from the weight of the soil at the depth of the test.", "kPa", "σ'_v"
            ),
            positive("rod_length", "Length of the rods. Without it, 10 m or more.", "m", "L_r", False),
            Param(
                "borehole",
                "Diameter of the borehole.",
                kind="choice",
                choices=("65_to_115_mm", "150_mm", "200_mm"),
                default="65_to_115_mm",
                default_reason="usual size, no correction",
            ),
            positive(
                "sampler_factor",
                "Factor for the sampler.",
                "1",
                "C_S",
                False,
                default=1.0,
                default_reason="standard sampler",
                soft_min=1.0,
                soft_max=1.3,
                range_reason="1.1 to 1.3 for other samplers",
            ),
            Param(
                "method",
                "Rule for the weight of the soil above: power (Liao and Whitman) or logarithm (Peck).",
                kind="choice",
                choices=("power", "logarithm"),
                default="power",
                default_reason="rule of FHWA GEC 5",
            ),
            positive(
                "exponent",
                "Exponent of the power rule: about 0.5 in sand, 1 in clay.",
                "1",
                "n",
                False,
                default=0.5,
                default_reason="sand, FHWA GEC 5, equation 5",
                hard_max=1.0,
            ),
            positive(
                "highest_factor",
                "Highest factor for the weight of the soil.",
                "1",
                "C_m",
                False,
                default=2.0,
                default_reason="limit of FHWA GEC 12, equation 5-3",
            ),
        ),
        outputs=(
            Output("corrected_count", "Blow count for 60 % energy and one atmosphere.", "1", "N_160"),
            Output("energy_count", "Blow count for 60 % energy.", "1", "N_60"),
            Output("overburden_factor", "Factor for the weight of the soil that is used.", "1", "C_N"),
            Output("unlimited_factor", "The same factor before the limit.", "1", "C_N0"),
            Output("energy_factor", "Factor for the hammer.", "1", "C_E"),
            Output("borehole_factor", "Factor for the borehole.", "1", "C_B"),
            Output("rod_factor", "Factor for the rods.", "1", "C_R"),
        ),
        formulas=(
            "N_60 = N·C_E·C_B·C_S·C_R, C_E = E_R/60",
            "power: C_N0 = (p_a/σ'_v)^n, p_a = 101.325 kPa",
            "logarithm: C_N0 = 0.77·lg(40/σ'_v), with σ'_v in ksf (1 ksf = 47.88 kPa)",
            "C_N = C_N0 ≤ C_m, N_160 = C_N·N_60",
        ),
        assumptions=("C_R is 0.75 up to 4 m of rods, 0.85 up to 6 m, 0.95 up to 10 m and 1 beyond.",),
        limitations=(
            SCOPE,
            "Use the count that a method asks for. Chinese codes use the measured count for density and liquefaction.",
            "In saturated fine or silty sand water pressure can raise the count.",
            "Gravel can block the sampler; then the count is too high.",
        ),
        sources=(
            gec5(
                "4.4, equations 3 to 5, Table 9",
                "Factors for energy, borehole, sampler, rods and overburden (Skempton 1986).",
            ),
            gec12("5.1.1, equations 5-1 to 5-4", "Logarithmic rule of Peck et al. (1974) with its limit of 2.0."),
        ),
        related=(
            "mechanical/C-1203",
            "mechanical/C-1103",
            "mechanical/C-1301",
            "mechanical/C-3102",
        ),
        formula=_formula,
    )
)
