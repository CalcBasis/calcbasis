"""mechanical/V-8111 — minimum and nominal tubesheet thickness, GB/T 151-2026 clauses 8.4.2 and 8.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8111"
JOINTS = ("expanded", "welded")
SERVICES = ("explosive_or_highly_toxic", "other")
WELDED_MINIMUM = 12.0

GB_842 = Source(
    title="GB/T 151-2026 Heat exchangers, clauses 8.4.2 (minimum tubesheet thickness) and 8.4.3 (nominal and "
    "effective tubesheet thickness)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2026 edition and restated here in our own words. 8.4.2.1, tubes expanded "
    "into the tubesheet, minimum thickness without corrosion allowance: not less than the tube outside "
    "diameter d for explosive media and media of extreme or high toxicity; otherwise 0.75·d for d up to "
    "25 mm, 0.70·d for d between 25 and 50 mm and 0.65·d for d of 50 mm and above. 8.4.2.2, tubes welded "
    "to the tubesheet: as design and fabrication need, and not less than 12 mm. 8.4.2.3, clad tubesheets: "
    "cladding at least 3 mm when the tubes are welded to it and preferably at least 10 mm when the tubes "
    "are only strength-expanded. 8.4.3.1: the nominal thickness is not less than the sum of the larger of "
    "the calculated and the minimum thickness, the larger of the shell-side corrosion allowance and the "
    "depth of grooves on that side, and the larger of the tube-side corrosion allowance and the depth of "
    "the pass partition groove. Annexes P and Q, which set other minimums for tubesheets meeting special "
    "requirements, were not read. TEMA RCB-7 was not read.",
)


def expanded_factor(tube_diameter: float, service: str) -> float:
    """Minimum thickness over tube diameter for expanded joints, clause 8.4.2.1."""
    if service == "explosive_or_highly_toxic":
        return 1.0
    if tube_diameter <= 25.0:
        return 0.75
    if tube_diameter < 50.0:
        return 0.70
    return 0.65


def _formula(v, ctx):
    d = v["tube_outside_diameter"]
    if v["tube_joint"] == "expanded":
        if v.get("service") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs service for expanded tube joints.",
                hint="Say whether the medium is explosive or of extreme or high toxicity, or other.",
            )
        factor = expanded_factor(d, v["service"])
        minimum = factor * d
    else:
        factor = WELDED_MINIMUM / d
        minimum = WELDED_MINIMUM
    out = {"minimum_thickness": minimum, "thickness_ratio": factor}
    shell_side = v.get("shell_side_allowance") or 0.0
    tube_side = v.get("tube_side_allowance") or 0.0
    governing = max(minimum, v.get("calculated_thickness") or 0.0)
    out["nominal_thickness"] = governing + shell_side + tube_side
    if v.get("calculated_thickness") is not None and v["calculated_thickness"] < minimum:
        ctx.warn("minimum_thickness_governs", "The minimum thickness is above the calculated thickness and governs.")
    return out


def _mm(name, text, symbol, required=True, zero=False):
    if zero:
        return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0)
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Minimum and nominal tubesheet thickness (GB/T 151)",
        version="1.0.0",
        summary=(
            "Gives the minimum tubesheet thickness of GB/T 151-2026 clause 8.4.2 from the tube diameter, the "
            "kind of tube joint and the service, and the smallest nominal thickness of clause 8.4.3.1 once the "
            "calculated thickness, corrosion allowances and groove depths are added."
        ),
        keywords=(
            "tubesheet minimum thickness",
            "tube sheet thickness",
            "expanded tube joint",
            "tubesheet nominal thickness",
            "pass partition groove",
            "GB/T 151 8.4.2",
            "管板最小厚度",
            "管板名义厚度",
            "胀接",
            "管板厚度",
        ),
        inputs=(
            _mm("tube_outside_diameter", "Tube outside diameter d.", "d"),
            Param("tube_joint", "Tube-to-tubesheet joint: expanded, or welded.", kind="choice", choices=JOINTS),
            Param(
                "service",
                "Medium (expanded joints): explosive or of extreme or high toxicity, or other.",
                kind="choice",
                choices=SERVICES,
                required=False,
            ),
            _mm(
                "calculated_thickness",
                "Calculated tubesheet thickness from the tubesheet design, if known.",
                "δ",
                required=False,
            ),
            _mm(
                "shell_side_allowance",
                "Larger of the shell-side corrosion allowance and the groove depth on the shell side.",
                "C_s",
                required=False,
                zero=True,
            ),
            _mm(
                "tube_side_allowance",
                "Larger of the tube-side corrosion allowance and the depth of the pass partition groove.",
                "C_t",
                required=False,
                zero=True,
            ),
        ),
        outputs=(
            Output("minimum_thickness", "Minimum tubesheet thickness without corrosion allowance.", "mm", "δ_min"),
            Output("nominal_thickness", "Smallest nominal thickness before rounding up.", "mm", "δ_n"),
            Output("thickness_ratio", "Minimum thickness over tube diameter.", "1", "δ_min/d", intermediate=True),
        ),
        formulas=(
            "δ_min = d (expanded, explosive or highly toxic media); 0.75·d (d ≤ 25 mm), 0.70·d (25 < d < 50 mm), "
            "0.65·d (d ≥ 50 mm) (expanded, other media)",
            "δ_min = 12 mm (welded)",
            "δ_n ≥ max(δ, δ_min) + C_s + C_t",
        ),
        assumptions=(
            "Allowances left out are taken as zero.",
            "Without a calculated thickness the nominal thickness is built on the minimum alone.",
        ),
        limitations=(
            "The strength calculation of the tubesheet is not done here.",
            "The minimum cladding thickness of clause 8.4.2.3 and the special cases of annexes P and Q are "
            "not checked.",
        ),
        sources=(GB_842,),
        related=("mechanical/V-8315", "mechanical/V-8112", "mechanical/V-8314"),
        formula=_formula,
    )
)
