"""mechanical/P-627 — static equivalent seismic load on piping as a nonstructural component (ASCE 7-16 form)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-627"

ASCE7 = Source(
    title="ASCE/SEI 7-16, Minimum Design Loads, section 13.3.1 (seismic design force on nonstructural components)",
    license_status="method_cited",
    note="F_p = 0.4·a_p·S_DS·W_p·(1 + 2·z/h)/(R_p/I_p), not less than 0.3·S_DS·I_p·W_p and not more than "
    "1.6·S_DS·I_p·W_p, with a concurrent vertical force of ±0.2·S_DS·W_p. The equations were checked against "
    "the published technical manual of a pipe stress program that reproduces equations 13.3-1 to 13.3-3; the "
    "standard itself was not consulted. The same form is in ASCE 7-10. ASCE 7-22 replaced it with a different "
    "equation, which is not implemented, and the method of GB/T 20801.3 is not implemented either.",
    url="https://www.sstusa.com/docs/tech_manual/static_seismic_load___asce_sei_7_16.htm",
)


def _formula(v, ctx):
    sds, ip, weight = v["sds"], v["importance_factor"], v["weight"]
    raw = 0.4 * v["amplification_factor"] * sds * (1.0 + 2.0 * v["height_ratio"]) / (v["response_factor"] / ip)
    low, high = 0.3 * sds * ip, 1.6 * sds * ip
    coefficient = min(max(raw, low), high)
    if raw < low:
        ctx.warn("minimum_force_governs", f"The lower bound 0.3·S_DS·I_p = {low:.4g} governs over {raw:.4g}.")
    elif raw > high:
        ctx.warn("maximum_force_governs", f"The upper bound 1.6·S_DS·I_p = {high:.4g} governs over {raw:.4g}.")
    vertical = 0.2 * sds
    return {
        "horizontal_coefficient": coefficient,
        "horizontal_force": coefficient * weight,
        "vertical_coefficient": vertical,
        "vertical_force": vertical * weight,
        "unbounded_coefficient": raw,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic static equivalent load on piping",
        version="1.0.0",
        summary=(
            "Horizontal and vertical static equivalent seismic forces on piping treated as a nonstructural "
            "component, in the form of ASCE 7-16 section 13.3.1, as a fraction of weight and as forces on a "
            "given weight."
        ),
        keywords=(
            "seismic load piping",
            "ASCE 7 Fp nonstructural",
            "static equivalent seismic g load",
            "seismic coefficient pipe support",
            "component amplification factor",
            "地震静力当量载荷",
            "管道地震载荷",
            "地震系数",
            "抗震支架载荷",
        ),
        inputs=(
            Param(
                "sds",
                "Design spectral response acceleration at short periods for the site, as a fraction of g.",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=3.0,
                range_reason="Site values rarely exceed about 2 g.",
            ),
            Param(
                "amplification_factor",
                "Component amplification factor from the code table for the piping system (the table gives "
                "2.5 for piping). No default.",
                symbol="a_p",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "response_factor",
                "Component response modification factor from the code table. It depends on the piping code, "
                "the material and the joint type (welded ASME B31 steel piping has the highest value, 12; "
                "threaded, bonded or brittle systems are much lower). No default.",
                symbol="R_p",
                hard_min=1.0,
                hard_max=12.0,
            ),
            Param(
                "importance_factor",
                "Component importance factor: 1.5 for piping needed for life safety or holding hazardous "
                "contents, otherwise 1.0. No default.",
                symbol="I_p",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "height_ratio",
                "Height of the point of attachment above the base divided by the average roof height of the "
                "structure; 0 at or below the base, 1 at the roof.",
                symbol="z/h",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "weight",
                "Operating weight carried: pipe, contents, insulation and in-line items on the length that "
                "loads the support or restraint considered.",
                unit="kN",
                symbol="W_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("horizontal_coefficient", "Horizontal force as a fraction of weight, after the bounds.", "1", "C_h"),
            Output("horizontal_force", "Horizontal seismic design force, strength level.", "kN", "F_p"),
            Output("vertical_coefficient", "Concurrent vertical force as a fraction of weight.", "1", "C_v"),
            Output("vertical_force", "Concurrent vertical force, acting up or down.", "kN", "F_v"),
            Output(
                "unbounded_coefficient",
                "Horizontal coefficient before the lower and upper bounds.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "C_h = F_p/W_p = 0.4·a_p·S_DS·(1 + 2·z/h)/(R_p/I_p)",
            "0.3·S_DS·I_p ≤ C_h ≤ 1.6·S_DS·I_p",
            "C_v = 0.2·S_DS",
            "F_p = C_h·W_p, F_v = C_v·W_p",
        ),
        assumptions=(
            "The piping is a nonstructural component attached to a building or structure whose base is the "
            "reference for z.",
            "The horizontal force acts in any direction, together with the vertical force up or down.",
            "Forces are at strength level. Allowable stress design load combinations multiply the earthquake "
            "effect by 0.7.",
        ),
        limitations=(
            "Form of ASCE 7-16 and 7-10 only. ASCE 7-22 and other national codes use different expressions.",
            "The factors a_p, R_p and I_p are inputs from the code tables; the tables are not reproduced.",
            "Relative displacements of the supports, which often govern for piping between structures or "
            "floors, are not covered, nor are exemptions for small or low-hazard lines.",
            "This is a load only. Stresses in the pipe and loads on supports follow from applying it in a "
            "pipe stress analysis or to the spans by hand.",
        ),
        sources=(ASCE7,),
        related=("mechanical/P-626", "mechanical/P-704", "mechanical/P-606", "mechanical/P-628"),
        formula=_formula,
    )
)
