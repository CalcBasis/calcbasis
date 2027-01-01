"""mechanical/W-606 — GB 50017-2017 fatigue parameters of the detail categories and the allowable stress range."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-606"

GB50017 = Source(
    title="GB 50017-2017 Standard for design of steel structures, 16.2 fatigue calculation: tables 16.2.1-1 "
    "and 16.2.1-2, formulas 16.2.1-7, 16.2.1-8 and 16.2.2-2 to 16.2.2-7",
    publisher="Ministry of Housing and Urban-Rural Development of China",
    year=2017,
    license_status="method_cited",
    note="Parameters entered as data in our own layout. Every value (C, β, the stress ranges at 2·10^6 and "
    "5·10^6 cycles and the cut-off limit) was compared, category by category, with a public scan of the "
    "standard published by a municipal government site (pages 198 to 199 of the printed standard).",
)

# category: (C in N/mm2 units, beta, [Δ]_2e6, [Δσ]_5e6 or None for shear, cut-off limit at 1e8 cycles)
CATEGORIES: dict[str, tuple[float, float, float, float | None, float]] = {
    "Z1": (1920e12, 4.0, 176.0, 140.0, 85.0),
    "Z2": (861e12, 4.0, 144.0, 115.0, 70.0),
    "Z3": (3.91e12, 3.0, 125.0, 92.0, 51.0),
    "Z4": (2.81e12, 3.0, 112.0, 83.0, 46.0),
    "Z5": (2.00e12, 3.0, 100.0, 74.0, 41.0),
    "Z6": (1.46e12, 3.0, 90.0, 66.0, 36.0),
    "Z7": (1.02e12, 3.0, 80.0, 59.0, 32.0),
    "Z8": (0.72e12, 3.0, 71.0, 52.0, 29.0),
    "Z9": (0.50e12, 3.0, 63.0, 46.0, 25.0),
    "Z10": (0.35e12, 3.0, 56.0, 41.0, 23.0),
    "Z11": (0.25e12, 3.0, 50.0, 37.0, 20.0),
    "Z12": (0.18e12, 3.0, 45.0, 33.0, 18.0),
    "Z13": (0.13e12, 3.0, 40.0, 29.0, 16.0),
    "Z14": (0.09e12, 3.0, 36.0, 26.0, 14.0),
    "J1": (4.10e11, 3.0, 59.0, None, 16.0),
    "J2": (2.00e16, 5.0, 100.0, None, 46.0),
    "J3": (8.61e21, 8.0, 90.0, None, 55.0),
}


def allowable(category: str, n: float) -> float:
    """Allowable stress range for n cycles, formulas 16.2.2-2 to 16.2.2-4 (normal) and 16.2.2-6, -7 (shear)."""
    c, beta, _, s5, s_cut = CATEGORIES[category]
    if n > 1.0e8:
        return s_cut
    if s5 is None or n <= 5.0e6:
        return (c / n) ** (1.0 / beta)
    return (s5**2 * c / n) ** (1.0 / (beta + 2.0))


def _formula(v, ctx):
    cat = v["category"]
    c, beta, s2, s5, s_cut = CATEGORIES[cat]
    t, d = v["plate_thickness"], v["bolt_diameter"]
    if t is not None and d is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either plate_thickness (transverse welds) or bolt_diameter (bolts in tension), not both.",
            hint="The thickness correction factor applies to one of the two cases.",
        )
    if s5 is None and (t is not None or d is not None):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the thickness factor γt belongs to transverse welds and "
            f"bolts in tension under normal stress, not to the shear category {cat}. No result is returned.",
            hint="Leave plate_thickness and bolt_diameter out for categories J1 to J3.",
        )
    gamma = 1.0
    if t is not None and t > 25.0:
        gamma = (25.0 / t) ** 0.25
    if d is not None and d > 30.0:
        gamma = (30.0 / d) ** 0.25
    out = {
        "coefficient_c": c,
        "exponent_beta": beta,
        "allowable_2e6": s2,
        "cutoff_limit": s_cut,
        "thickness_factor": gamma,
    }
    if s5 is not None:
        out["allowable_5e6"] = s5
    else:
        ctx.warn("shear_category", "Shear categories J1 to J3 have one slope up to 10^8 cycles; the limits are for Δτ.")
    n = v["cycles"]
    if n is not None:
        out["allowable_at_n"] = allowable(cat, n)
        out["allowable_at_n_corrected"] = gamma * out["allowable_at_n"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="GB 50017 fatigue parameters of the detail categories",
        version="1.1.0",
        summary=(
            "Gives the fatigue parameters of a GB 50017-2017 detail category (Z1 to Z14 for normal stress, J1 "
            "to J3 for shear): C, β, the allowable stress range at 2·10^6 and 5·10^6 cycles and the cut-off "
            "limit at 10^8 cycles. With a number of cycles it gives the allowable stress range of formulas "
            "16.2.2-2 to 16.2.2-7 (slope β + 2 between 5·10^6 and 10^8 cycles for normal stress), and with a "
            "plate thickness or bolt diameter the thickness factor γt. The fatigue check itself is "
            "mechanical/W-602."
        ),
        keywords=(
            "GB 50017",
            "fatigue",
            "detail category",
            "Z1",
            "allowable stress range",
            "cut-off limit",
            "疲劳计算",
            "构件与连接类别",
            "容许应力幅",
            "疲劳截止限",
            "钢结构设计标准",
        ),
        inputs=(
            Param(
                "category",
                "Detail category of GB 50017 appendix K: Z1 to Z14 for normal stress ranges, J1 to J3 for shear "
                "stress ranges.",
                kind="choice",
                choices=tuple(CATEGORIES),
            ),
            Param(
                "cycles",
                "Number of stress cycles n. Optional.",
                symbol="n",
                required=False,
                hard_min=1.0e3,
                hard_max=1.0e10,
            ),
            Param(
                "plate_thickness",
                "Plate thickness of a transverse fillet or butt weld connection, for γt. Optional.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_diameter",
                "Nominal diameter of a bolt in axial tension, for γt. Optional.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
        ),
        outputs=(
            Output("coefficient_c", "Parameter C of the category (stress in N/mm²).", "1", "C"),
            Output("exponent_beta", "Parameter β of the category.", "1", "β"),
            Output("allowable_2e6", "Allowable stress range at 2·10^6 cycles.", "MPa", "[Δσ]_{2e6}"),
            Output("allowable_5e6", "Allowable normal stress range at 5·10^6 cycles.", "MPa", "[Δσ]_{5e6}"),
            Output("cutoff_limit", "Fatigue cut-off limit at 10^8 cycles.", "MPa", "[Δσ_L]_{1e8}"),
            Output("allowable_at_n", "Allowable stress range at n cycles.", "MPa", "[Δσ]"),
            Output(
                "allowable_at_n_corrected",
                "Allowable stress range at n cycles times the thickness factor.",
                "MPa",
                "γ_t[Δσ]",
            ),
            Output("thickness_factor", "Thickness correction factor γt.", "1", "γ_t"),
        ),
        formulas=(
            "n <= 5e6 (normal) or n <= 1e8 (shear): [Δσ] = (C / n)^(1/β)",
            "5e6 < n <= 1e8 (normal): [Δσ] = ([Δσ]_5e6² C / n)^(1/(β+2))",
            "n > 1e8: [Δσ] = [Δσ_L]_1e8",
            "γt = (25/t)^0.25 for transverse welds with t > 25 mm; (30/d)^0.25 for bolts in tension with d > 30 mm",
        ),
        assumptions=(
            "Nominal stress method of GB 50017-2017 chapter 16, structures under direct repeated loading.",
            "The category is chosen from appendix K of the standard.",
        ),
        limitations=(
            "Not for members above 150 °C, in a seawater corrosion environment, stress relieved by heat "
            "treatment after welding, or in low-cycle high-strain fatigue (16.1.2).",
            "Gives the parameters and the allowable range only; the stress range Δσ (16.2.1-2, -3) and the "
            "variable amplitude equivalent stress are worked out in the fatigue check.",
        ),
        sources=(GB50017,),
        related=("mechanical/W-602", "mechanical/W-16", "mechanical/W-24", "mechanical/W-604", "mechanical/W-605"),
        formula=_formula,
    )
)
