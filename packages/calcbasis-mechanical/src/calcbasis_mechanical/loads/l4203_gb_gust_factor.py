"""mechanical/L-4203 — gust factor β_gz for cladding, GB 50009-2012 clause 8.6.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from .l4003_gb_height_factor import HEIGHT, ROUGHNESS, TERRAIN, height_factor

CALC_ID = "mechanical/L-4203"

PEAK_FACTOR = 2.5
# roughness category -> (nominal turbulence intensity at 10 m I_10, ground roughness exponent α)
TURBULENCE = {"A": (0.12, 0.12), "B": (0.14, 0.15), "C": (0.23, 0.22), "D": (0.39, 0.30)}

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.6.1, Table 8.6.1 and its commentary; 8.4.3 and its commentary",
    note="β_gz = 1 + 2 g I_10 (z/10)^(−α) with g = 2.5, I_10 = 0.12, 0.14, 0.23, 0.39 and α = 0.12, 0.15, "
    "0.22, 0.30 for roughness A to D, constant below the cut-off heights 5, 10, 15 and 30 m. Read from a "
    "public full-text copy of the 2012 edition (yuanlin8.com building code library). The commentary states "
    "the cut-off heights; that β_gz is also constant above the gradient heights 300, 350, 450 and 550 m is "
    "taken from Table 8.6.1, whose values the expression reproduces to two decimals with that rule.",
)
GB_55001 = Source(
    title="GB 55001-2021, General code for engineering structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.6.5, item 2",
    note="The amplification factor of the wind load on cladding shall not be less than 1 + 0.7/√μ_z. Read "
    "from a public full-text copy (yuanlin8.com building code library).",
)


def gust_factor(roughness: str, height: float) -> tuple[float, float]:
    """β_gz by the GB 50009 expression and the height it was evaluated at."""
    i10, alpha = TURBULENCE[roughness]
    _, _, cutoff, gradient = ROUGHNESS[roughness]
    z = min(max(height, cutoff), gradient)
    return 1.0 + 2.0 * PEAK_FACTOR * i10 * (z / 10.0) ** (-alpha), z


def minimum_factor(mu_z: float) -> float:
    """Least amplification factor for cladding by GB 55001-2021 4.6.5."""
    return 1.0 + 0.7 / mu_z**0.5


def _formula(v, ctx):
    beta, z = gust_factor(v["terrain_roughness"], v["height"])
    mu_z, _ = height_factor(v["terrain_roughness"], v["height"])
    least = minimum_factor(mu_z)
    if v["height"] < z:
        ctx.warn(
            "below_cutoff_height",
            f"The height ({v['height']:g} m) is below the cut-off height of roughness "
            f"{v['terrain_roughness']} ({z:g} m); β_gz is constant below it.",
        )
    if beta < least:
        ctx.warn(
            "below_gb55001_minimum",
            f"β_gz = {beta:.3f} by GB 50009 is below the least value 1 + 0.7/√μ_z = {least:.3f} of GB 55001-2021 "
            "4.6.5; the design value takes the larger one.",
        )
    return {
        "design_gust_factor": max(beta, least),
        "gust_factor": beta,
        "minimum_gust_factor": least,
        "height_factor": mu_z,
        "height_used": z,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gust factor β_gz for cladding (GB 50009)",
        version="1.0.0",
        summary=(
            "Gust factor β_gz for the wind load on cladding, windows and their fixings by GB 50009-2012 "
            "8.6.1: β_gz = 1 + 2g I_10 (z/10)^(−α) for ground roughness A to D, the expression behind "
            "Table 8.6.1. It is also compared with the least value 1 + 0.7/√μ_z that GB 55001-2021 4.6.5 "
            "sets for cladding, and the design value is the larger. The result goes into "
            "w_k = β_gz μ_s1 μ_z w_0 (mechanical/L-4006)."
        ),
        keywords=(
            "GB 50009",
            "GB 55001",
            "gust factor",
            "cladding wind load",
            "turbulence intensity",
            "peak factor",
            "Chinese wind load",
            "阵风系数",
            "βgz",
            "围护结构风荷载",
            "幕墙风荷载",
            "国标风荷载",
        ),
        inputs=(TERRAIN, HEIGHT),
        outputs=(
            Output("design_gust_factor", "Gust factor for design, the larger of the two below.", "1", "β_gz"),
            Output("gust_factor", "Gust factor by the GB 50009 expression.", "1", "β_gz,50009"),
            Output("minimum_gust_factor", "Least amplification factor of GB 55001 for cladding.", "1", "β_gz,min"),
            Output("height_factor", "Height variation factor used for the minimum.", "1", "μ_z", intermediate=True),
            Output("height_used", "Height the expression was evaluated at.", "m", intermediate=True),
        ),
        formulas=(
            "β_gz = 1 + 2·g·I_10·(z/10)^(−α), g = 2.5",
            "I_10 = 0.12, 0.14, 0.23, 0.39 and α = 0.12, 0.15, 0.22, 0.30 for A, B, C, D",
            "β_gz,min = 1 + 0.7/√μ_z",
        ),
        assumptions=("Level ground of one roughness category; z is the height of the cladding element.",),
        limitations=(
            "The expression is not rounded as Table 8.6.1 is, so a result can differ from the tabulated value "
            "in the second decimal.",
            "No terrain correction for hills or valleys.",
        ),
        sources=(GB_50009, GB_55001),
        related=("mechanical/L-4003", "mechanical/L-4006"),
        formula=_formula,
    )
)
