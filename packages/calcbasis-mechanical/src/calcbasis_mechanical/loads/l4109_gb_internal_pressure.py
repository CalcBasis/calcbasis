"""mechanical/L-4109 — internal pressure local coefficient, GB 50009-2012 clause 8.3.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4109"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.3.5 and its notes",
    note="Enclosed buildings −0.2 or +0.2; a dominant opening in one wall with opening ratio over 0.02 up to "
    "0.10: 0.4 μ_s1, over 0.10 up to 0.30: 0.6 μ_s1, over 0.30: 0.8 μ_s1, with μ_s1 at the opening; other "
    "cases as open buildings. Read from a public full-text copy of the 2012 edition (yuanlin8.com building "
    "code library).",
)


def _formula(v, ctx):
    hi, lo, factor = 0.2, -0.2, 0.0
    if v["building_type"] == "dominant_opening":
        ratio, mu_open = v["opening_ratio"], v["opening_coefficient"]
        if ratio is None or mu_open is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a dominant opening needs opening_ratio and opening_coefficient.",
                hint="The ratio is the area of the largest opening over the area of its wall; μ_s1 is at the opening.",
            )
        if ratio <= 0.02:
            ctx.warn(
                "opening_not_dominant",
                f"An opening ratio of {ratio:g} is not above 0.02, so 8.3.5 item 2 does not apply; the building "
                "was treated as enclosed.",
            )
        else:
            factor = 0.4 if ratio <= 0.10 else 0.6 if ratio <= 0.30 else 0.8
            hi = lo = factor * mu_open
    out = {"internal_coefficient_max": hi, "internal_coefficient_min": lo, "opening_factor": factor}
    ext = v["external_coefficient"]
    if ext is not None:
        out["net_coefficient_max"] = ext - lo
        out["net_coefficient_min"] = ext - hi
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Internal pressure coefficient for cladding (GB 50009)",
        version="1.0.0",
        summary=(
            "Local coefficient of the internal pressure for cladding by GB 50009-2012 8.3.5: ±0.2 in an "
            "enclosed building, and 0.4, 0.6 or 0.8 times the external μ_s1 at the opening when one wall has "
            "a dominant opening, by its opening ratio. Given the external coefficient of a surface it also "
            "returns the net coefficients, external minus internal, for both signs of the internal pressure."
        ),
        keywords=(
            "GB 50009",
            "internal pressure",
            "dominant opening",
            "opening ratio",
            "cladding wind load",
            "Chinese wind load",
            "内压系数",
            "内部压力",
            "主导洞口",
            "开洞率",
            "局部体型系数",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "building_type",
                "enclosed, or dominant_opening (one wall with a large opening that stays open in a storm).",
                kind="choice",
                choices=("enclosed", "dominant_opening"),
            ),
            Param(
                "opening_ratio",
                "Area of the dominant opening over the area of its wall.",
                symbol="ψ",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "opening_coefficient",
                "External μ_s1 at the position of the dominant opening.",
                symbol="μ_s1,o",
                required=False,
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "external_coefficient",
                "External μ_s1 of the surface considered, for the net coefficient. Optional.",
                symbol="μ_s1,e",
                required=False,
                hard_min=-5.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("internal_coefficient_max", "Internal coefficient, larger value.", "1", "μ_si,max"),
            Output("internal_coefficient_min", "Internal coefficient, smaller value.", "1", "μ_si,min"),
            Output("opening_factor", "Multiplier on μ_s1 at the opening (0 for enclosed).", "1", intermediate=True),
            Output("net_coefficient_max", "External minus the smaller internal coefficient.", "1", "μ_s1,net,max"),
            Output("net_coefficient_min", "External minus the larger internal coefficient.", "1", "μ_s1,net,min"),
        ),
        formulas=(
            "μ_si = ±0.2 (enclosed)",
            "μ_si = 0.4, 0.6, 0.8·μ_s1 for opening ratio 0.02–0.10, 0.10–0.30, over 0.30",
            "μ_s1,net = μ_s1,e − μ_si",
        ),
        assumptions=("Positive coefficients act towards the surface from outside, as in GB 50009.",),
        limitations=("Buildings with dominant openings in more than one wall are to be treated as open; not covered.",),
        sources=(GB_50009,),
        related=("mechanical/L-4108", "mechanical/L-4006"),
        formula=_formula,
    )
)
