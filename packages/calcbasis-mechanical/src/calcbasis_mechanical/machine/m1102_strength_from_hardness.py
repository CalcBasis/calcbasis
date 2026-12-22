"""mechanical/M-1102 — tensile and yield strength of steel estimated from its Vickers hardness."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-1102"
PAVLINA = Source(
    title="Pavlina, E. J.; Van Tyne, C. J.: Correlation of Yield Strength and Tensile Strength with Hardness for Steels",
    publisher="Journal of Materials Engineering and Performance 17 (2008) 888–893",
    license_status="cite_only",
    section="equations 4 to 11",
    url="https://wpfiles.mines.edu/wp-content/uploads/aspprc/ResearchMaterials/Publications/386-Pavlina.pdf",
    note="Straight lines fitted to more than 150 hypoeutectoid steels of many microstructures. The groups split the steels by the ratio "
    "of tensile to yield strength.",
)
# group: (yield constant, yield slope, tensile constant, tensile slope, least and largest HV)
LINES = {
    "all_steels": (-90.7, 2.876, -99.8, 3.734, 129.0, 592.0),
    "low_work_hardening": (15.3, 2.860, 10.9, 3.150, 195.0, 436.0),
    "medium_work_hardening": (-70.5, 2.736, -99.8, 3.800, 129.0, 592.0),
    "high_work_hardening": (-94.8, 2.466, -205.7, 4.410, 145.0, 576.0),
}
ERROR_YIELD, ERROR_TENSILE = 102.0, 112.0


def _formula(v, ctx):
    y0, y1, t0, t1, low, high = LINES[v["steel_group"]]
    hardness, wanted = v["vickers_hardness"], v["wanted_tensile_strength"]
    if (hardness is None) == (wanted is None):
        raise CalcError(
            "missing_input" if hardness is None else "conflicting_inputs",
            f"{CALC_ID}: {'neither' if hardness is None else 'both'} of vickers_hardness and wanted_tensile_strength given.",
            hint="Give exactly one of vickers_hardness and wanted_tensile_strength.",
        )
    if hardness is None:
        hardness = (wanted - t0) / t1
    if not low * (1.0 - 1e-12) <= hardness <= high * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hardness is {hardness:.4g} HV; the steels of this group had {low:g} to {high:g} HV.",
            hint=f"Stay within {low:g} to {high:g} HV, that is {t0 + t1 * low:.0f} to {t0 + t1 * high:.0f} MPa tensile strength.",
        )
    tensile, flow = t0 + t1 * hardness, y0 + y1 * hardness
    return {
        "tensile_strength": tensile,
        "yield_strength": flow,
        "hardness": hardness,
        "tensile_low": tensile - 2.0 * ERROR_TENSILE,
        "yield_low": max(0.0, flow - 2.0 * ERROR_YIELD),
        "strength_ratio": tensile / flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steel strength from Vickers hardness",
        version="1.0.0",
        summary="Tensile and yield strength of a steel estimated from its Vickers hardness, with a cautious lower value, or the hardness "
        "that belongs to a wanted tensile strength.",
        keywords=(
            "strength from hardness",
            "hardness to tensile strength",
            "Vickers hardness",
            "HV to MPa",
            "yield strength from hardness",
            "hardness test estimate",
            "硬度换算强度",
            "维氏硬度",
            "由硬度估算抗拉强度",
            "HV 换算 MPa",
            "硬度估算屈服强度",
        ),
        inputs=(
            optional("vickers_hardness", "Vickers hardness.", None, "HV"),
            optional("wanted_tensile_strength", "Tensile strength for which the hardness is wanted.", "MPa", "R_m,w"),
            Param(
                "steel_group",
                "How much the steel hardens when it is stretched: tensile over yield strength up to 1.23 (low), to 1.56 (medium), above (high).",
                kind="choice",
                choices=tuple(LINES),
                default="all_steels",
                default_reason="steel not known more closely",
            ),
        ),
        outputs=(
            Output("tensile_strength", "Expected tensile strength.", "MPa", "R_m"),
            Output("yield_strength", "Expected yield strength.", "MPa", "R_e"),
            Output("tensile_low", "Tensile strength less two standard errors.", "MPa", "R_m,low"),
            Output("yield_low", "Yield strength less two standard errors.", "MPa", "R_e,low"),
            Output("hardness", "Vickers hardness.", "1", "HV"),
            Output("strength_ratio", "Tensile over yield strength.", "1", "R_m/R_e", intermediate=True),
        ),
        formulas=(
            "all steels: R_m = 3.734·HV − 99.8, R_e = 2.876·HV − 90.7 (MPa)",
            "low: R_m = 3.150·HV + 10.9, R_e = 2.860·HV + 15.3",
            "medium: R_m = 3.800·HV − 99.8, R_e = 2.736·HV − 70.5",
            "high: R_m = 4.410·HV − 205.7, R_e = 2.466·HV − 94.8",
            "R_m,low = R_m − 2·112 MPa, R_e,low = R_e − 2·102 MPa",
        ),
        assumptions=("Carbon and low-alloy steels, tested in the part itself and not in a hardened case.",),
        limitations=(
            "The scatter is large: one standard error is 112 MPa for the tensile and 102 MPa for the yield strength (all steels). The "
            "same errors are used for the groups, which is on the safe side.",
            "This is no substitute for a tensile test or a certificate. The tables of ISO 18265 and ASTM E140 were not read.",
            "Other hardness scales must first be converted to Vickers.",
        ),
        sources=(PAVLINA,),
        related=("mechanical/M-3111", "mechanical/M-1301"),
        formula=_formula,
    )
)
