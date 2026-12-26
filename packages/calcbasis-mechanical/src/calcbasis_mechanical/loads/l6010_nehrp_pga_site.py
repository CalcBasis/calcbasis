"""mechanical/L-6010 — peak ground acceleration PGA_M for the site class, NEHRP Provisions 2015."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._nehrp2015 import interpolate, provisions

CALC_ID = "mechanical/L-6010"
# Table 11.8-1: site coefficient by mapped PGA
LEVELS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6)
FPGA = {
    "A": (0.8, 0.8, 0.8, 0.8, 0.8, 0.8),
    "B": (0.9, 0.9, 0.9, 0.9, 0.9, 0.9),
    "C": (1.3, 1.2, 1.2, 1.2, 1.2, 1.2),
    "D": (1.6, 1.4, 1.3, 1.2, 1.1, 1.1),
    "E": (2.4, 1.9, 1.6, 1.4, 1.2, 1.1),
}


def _formula(v, ctx):
    site, pga = v["site_class"], v["mapped_pga"]
    unknown = site == "unknown"
    factor = interpolate(LEVELS, FPGA["D" if unknown else site], pga)
    if unknown:
        factor = max(factor, 1.2)
        ctx.warn(
            "site_not_known", "Site class D with a coefficient of at least 1.2 is taken: test the soil if you can."
        )
    return {"site_pga": factor * pga, "site_coefficient": factor}


register(
    Calculation(
        id=CALC_ID,
        name="Peak ground acceleration PGA_M for liquefaction (NEHRP 2015)",
        version="1.0.0",
        summary="Mapped geometric mean peak ground acceleration of the maximum considered earthquake adjusted for the site class, for liquefaction and loss of soil strength, after the 2015 NEHRP Provisions.",
        keywords=(
            "PGAM",
            "PGA_M peak ground acceleration site class",
            "site coefficient FPGA",
            "MCEG peak ground acceleration",
            "liquefaction peak ground acceleration",
            "液化 峰值地面加速度 PGAM",
            "场地系数 FPGA",
            "美标 峰值地面加速度",
        ),
        inputs=(
            Param(
                "mapped_pga",
                "Mapped MCE_G peak ground acceleration, in g.",
                symbol="PGA",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "site_class",
                "Site class. Take unknown where the soil is not known well enough. Class F needs a site-specific study.",
                kind="choice",
                choices=(*FPGA, "unknown"),
            ),
        ),
        outputs=(
            Output("site_pga", "Peak ground acceleration adjusted for the site class, in g.", "1", "PGA_M"),
            Output("site_coefficient", "Site coefficient from Table 11.8-1.", "1", "F_PGA"),
        ),
        formulas=("PGA_M = F_PGA PGA, F_PGA from Table 11.8-1, linear in between",),
        assumptions=("The mapped value is for the maximum considered earthquake, geometric mean, on rock.",),
        limitations=(
            "This is the acceleration of the maximum considered earthquake. Earth pressures on walls use the design earthquake.",
            "The maps are not included. Read the value from the map or from a hazard tool.",
            "The 2020 edition of the Provisions replaced this one.",
        ),
        sources=(
            provisions(
                "11.8.3, Eq. 11.8-1, Table 11.8-1",
                "Site coefficients of the 2015 edition; those of the 2009 edition (FEMA P-750) are different.",
            ),
        ),
        related=("mechanical/L-6003", "mechanical/L-6004", "mechanical/L-6007"),
        formula=_formula,
    )
)
