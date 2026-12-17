"""mechanical/L-4003 — wind pressure height variation factor μ_z, GB 50009-2012 clause 8.2.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4003"

# roughness category -> (coefficient at 10 m, exponent 2α, cut-off height m, gradient height m)
ROUGHNESS = {
    "A": (1.284, 0.24, 5.0, 300.0),
    "B": (1.000, 0.30, 10.0, 350.0),
    "C": (0.544, 0.44, 15.0, 450.0),
    "D": (0.262, 0.60, 30.0, 550.0),
}

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.1, Table 8.2.1 and its commentary",
    note="Power-law profiles behind Table 8.2.1: μ_z = 1.284 (z/10)^0.24, 1.000 (z/10)^0.30, "
    "0.544 (z/10)^0.44 and 0.262 (z/10)^0.60 for roughness A to D, constant below the cut-off heights 5, 10, "
    "15 and 30 m and above the gradient heights 300, 350, 450 and 550 m. The four expressions are written "
    "from memory of the commentary; they were checked against the tabulated values of a public copy of the "
    "2012 edition at 5, 10, 15, 20, 30, 50, 100, 300 and 550 m, which they reproduce to the two decimals "
    "of the table. The table is not reproduced.",
)

HEIGHT = Param(
    "height",
    "Height above the ground or sea surface.",
    unit="m",
    symbol="z",
    hard_min=0.0,
    soft_max=550.0,
    range_reason="the table of the code ends at 550 m",
)
TERRAIN = Param(
    "terrain_roughness",
    "Ground roughness category: A open sea, islands, coast, lake shore and desert; B open country, villages "
    "and sparsely built towns; C urban areas with dense buildings; D urban areas with dense and tall "
    "buildings.",
    kind="choice",
    choices=tuple(ROUGHNESS),
)


def height_factor(roughness: str, height: float) -> tuple[float, float]:
    """μ_z and the height it was evaluated at."""
    coefficient, exponent, cutoff, gradient = ROUGHNESS[roughness]
    z = min(max(height, cutoff), gradient)
    return coefficient * (z / 10.0) ** exponent, z


def _formula(v, ctx):
    mu, z = height_factor(v["terrain_roughness"], v["height"])
    if v["height"] < z:
        ctx.warn(
            "below_cutoff_height",
            f"The height ({v['height']:g} m) is below the cut-off height of roughness "
            f"{v['terrain_roughness']} ({z:g} m); μ_z is constant below it.",
        )
    return {"height_factor": mu, "height_used": z}


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure height factor μ_z (GB 50009)",
        version="1.0.0",
        summary=(
            "Height variation factor μ_z of the wind pressure in GB 50009-2012 clause 8.2.1 for ground "
            "roughness A, B, C or D at a height above ground, from the power-law profiles behind "
            "Table 8.2.1. The factor is constant below the cut-off height of the category and above its "
            "gradient height. It multiplies the basic wind pressure in the wind load of mechanical/L-4005."
        ),
        keywords=(
            "GB 50009",
            "height variation factor",
            "wind pressure height coefficient",
            "ground roughness",
            "terrain roughness category",
            "wind profile",
            "Chinese wind load",
            "风压高度变化系数",
            "地面粗糙度",
            "粗糙度类别",
            "风荷载",
            "国标风荷载",
            "μz",
        ),
        inputs=(TERRAIN, HEIGHT),
        outputs=(
            Output("height_factor", "Wind pressure height variation factor.", "1", "μ_z"),
            Output("height_used", "Height the profile was evaluated at.", "m", intermediate=True),
        ),
        formulas=(
            "μ_z = 1.284·(z/10)^0.24 (A), 1.000·(z/10)^0.30 (B)",
            "μ_z = 0.544·(z/10)^0.44 (C), 0.262·(z/10)^0.60 (D)",
            "z not below 5, 10, 15, 30 m and not above 300, 350, 450, 550 m for A, B, C, D",
        ),
        assumptions=("Level ground of one roughness category; the height is measured from the ground or sea surface.",),
        limitations=(
            "The expression is not rounded as the table is, so a result can differ from the tabulated value "
            "in the second decimal.",
            "No terrain correction for hills, slopes, valleys or offshore islands (clause 8.2.2).",
        ),
        sources=(GB_50009,),
        related=("mechanical/L-4005",),
        formula=_formula,
    )
)
