"""mechanical/H-9005 — cryogenic insulation in soft vacuum."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature

CALC_ID = "mechanical/H-9005"


TORR = 133.322368
TESTS = Source(
    title="Cryogenic insulation system for soft vacuum",
    publisher="S. D. Augustynowicz and J. E. Fesmire, NASA Kennedy Space Center",
    year=1999,
    license_status="method_cited",
    section="Table 1, tests C105, C107, C108, C109 and C110",
    url="https://ntrs.nasa.gov/api/citations/19990062736/downloads/19990062736.pdf",
    note="Read for the apparent conductivity of five systems at four pressures between 80 K to 95 K on the cold side "
    "and 181 K to 281 K on the warm side.",
)
# pressure in torr and apparent conductivity in mW/(m·K)
MEASURED = {
    "multilayer": ((0.0005, 0.08), (0.1, 2.68), (1.0, 9.01), (10.0, 13.6)),
    "paper_composite": ((0.0001, 0.09), (0.1, 1.23), (1.0, 2.40), (10.0, 6.07)),
    "fabric_composite": ((0.0001, 0.24), (0.1, 1.91), (1.0, 4.81), (10.0, 9.66)),
    "aerogel_multilayer": ((0.0002, 0.23), (0.1, 3.06), (1.0, 4.54), (10.0, 6.63)),
    "aerogel_blanket": ((0.0001, 0.55), (0.1, 1.16), (1.0, 3.31), (10.0, 5.80)),
}


def _formula(v, ctx):
    points, p = MEASURED[v["system"]], v["pressure"] / TORR
    if p > points[-1][0] * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the pressure is above the 1333 Pa (10 torr) tested.", "Treat it as lost vacuum.")
    warm, cold = v["warm_temperature"] + 273.15, v["cold_temperature"] + 273.15
    if not 70.0 <= cold < warm <= 320.0:
        raise scope_error(CALC_ID, "the sides lie outside 70 K to 320 K.", "The tests ran from 80 K to 285 K.")
    if p < points[0][0]:
        ctx.warn("better_vacuum", "The vacuum is better than tested: the lowest measured value is used.")
        value = points[0][1]
    else:
        value = points[-1][1]
        for (p1, k1), (p2, k2) in zip(points, points[1:], strict=False):
            if p <= p2:
                value = k1 * (k2 / k1) ** (math.log(p / p1) / math.log(p2 / p1))
                break
    if not 15.0 <= v["thickness"] <= 40.0:
        ctx.warn("other_thickness", "The tests had 22 mm to 32 mm: the apparent conductivity changes with thickness.")
    flux = value / 1000.0 * (warm - cold) / (v["thickness"] / 1000.0)
    out = {"conductivity": value, "heat_flux": flux, "vacuum_ratio": value / points[0][1]}
    if v["latent_heat"] is not None and v["area"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: the boil-off needs area.", hint="Give the area.")
    if v["area"] is not None:
        out["heat_flow"] = flux * v["area"]
        if v["latent_heat"] is not None:
            out["boil_off"] = flux * v["area"] / (v["latent_heat"] * 1000.0) * 86400.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cryogenic insulation in a degraded or soft vacuum: conductivity and heat flux",
        version="1.0.0",
        summary=(
            "Apparent conductivity of multilayer, layered composite and aerogel blankets between about 80 K and "
            "room temperature against the pressure left in the vacuum space, and the heat that gets in."
        ),
        keywords=(
            "soft vacuum insulation",
            "degraded vacuum heat leak",
            "apparent thermal conductivity cryogenic",
            "aerogel blanket liquid nitrogen",
            "loss of vacuum insulation",
            "multilayer insulation at poor vacuum",
            "软真空绝热",
            "真空度下降 漏热",
            "低温绝热 表观导热系数",
            "气凝胶毡 液氮",
            "真空失效 多层绝热",
            "残余压力 导热系数",
        ),
        inputs=(
            Param(
                "system",
                "Foil with glass paper, 40 layers; foil, glass paper and fumed silica; foil, polyester fabric and fumed silica; aerogel blanket with 10 layers of foil and paper; or aerogel blanket alone.",
                kind="choice",
                choices=("multilayer", "paper_composite", "fabric_composite", "aerogel_multilayer", "aerogel_blanket"),
            ),
            positive("pressure", "Pressure of the gas left in the insulation.", "Pa", "p"),
            positive("thickness", "Thickness of the insulation.", "mm", "s"),
            temperature("warm_temperature", "Temperature of the warm side.", "t_h"),
            temperature("cold_temperature", "Temperature of the cold side.", "t_c"),
            positive("area", "Mean area of the insulation.", "m**2", "A", required=False),
            positive("latent_heat", "Latent heat of the liquid, for what boils off.", "kJ/kg", "r", required=False),
        ),
        outputs=(
            Output("conductivity", "Apparent conductivity at this pressure.", "mW/(m*K)", "k_a"),
            Output("heat_flux", "Heat flux into the cold side.", "W/m**2", "q"),
            Output("heat_flow", "Heat flow into the cold side.", "W", "Q"),
            Output("boil_off", "Liquid that boils off.", "kg/d", "m_b"),
            Output("vacuum_ratio", "Conductivity over that of the best vacuum tested.", "1", "φ"),
        ),
        formulas=(
            "ln k_a on straight lines in ln p between the tests",
            "q = k_a·(t_h − t_c)/s, Q = q·A, m_b = Q/r",
            "φ = k_a(p)/k_a(p_min)",
        ),
        assumptions=(
            (
                "The insulation works as in the tests: on a cylinder cooled by liquid nitrogen, with nitrogen as the "
                "gas left over."
            ),
            (
                "The apparent conductivity contains radiation, gas and contact and holds for the thickness and "
                "temperatures tested, about 20 mm to 32 mm."
            ),
        ),
        limitations=(
            (
                "Four pressures per system were tested: values between them are read off a line and may be off by "
                "some 20 %."
            ),
            (
                "The warm side was colder in poor vacuum (181 K to 246 K at 10 torr): at room temperature the "
                "conductivity is then higher than given here."
            ),
            "Seams, supports and pipes add heat; built insulation is often several times worse than in a test.",
            "Helium or hydrogen in the gap conducts far better than nitrogen.",
        ),
        sources=(TESTS,),
        related=(
            "mechanical/H-9001",
            "mechanical/H-9003",
            "mechanical/H-9007",
            "mechanical/H-9008",
        ),
        formula=_formula,
    )
)
