"""mechanical/A-2302 — compression members (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Param, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    available,
    column_stress,
    errata_2015,
    example,
    lecture,
    optional_load,
)
from ._en1999 import EPS, bad, choice, load, need, passes, positive

CALC_ID = "mechanical/A-2302"


def _member(v):
    """Nominal member buckling stress with welds, and that of the parent metal."""
    parent, first, second = column_stress(v["slenderness"], v["temper"], v["compressive_yield"], v["modulus"])
    if v["welds"] == "none":
        return parent, first, second
    welded = need(v, "welded_yield", "A member with welds")
    if welded > v["compressive_yield"] * (1.0 + EPS):
        raise bad("The welded strength is above the strength of the parent metal.", "Check the two strengths.")
    soft = column_stress(v["slenderness"], "other", welded, v["modulus"])[0]
    if v["welds"] == "crosswise":
        return min(parent, soft), first, second
    share = need(v, "welded_area", "A member with lengthwise welds") / v["area"]
    if share > 1.0 + EPS:
        raise bad("The softened area is larger than the whole area.", "Check the two areas.")
    return parent * (1.0 - share) + soft * share, first, second


def _formula(v, ctx):
    member, first, second = _member(v)
    area = v["area"]
    out = {"member_stress": member, "first_limit": first, "second_limit": second}
    strengths = {"member": member * area}
    if v["elements"]:
        counted = sum(row["element_area"] for row in v["elements"])
        if counted > area * (1.0 + EPS):
            raise bad("The plates together are larger than the whole area.", "Check the areas.")
        strengths["local"] = sum(row["element_area"] * row["element_stress"] for row in v["elements"])
        strengths["local"] += v["compressive_yield"] * (area - counted)
        out["local_strength"] = strengths["local"] / 1.0e3
    if v["elastic_stress"] is not None and v["elastic_stress"] < member:
        euler = 0.85 * pi**2 * v["modulus"] / v["slenderness"] ** 2
        reduced = euler ** (1.0 / 3.0) * v["elastic_stress"] ** (2.0 / 3.0)
        strengths["interaction"] = reduced * area
        out["reduced_stress"] = reduced
        ctx.warn("buckled_plates", "The plates buckle before the member does. The member strength is reduced.")
    nominal = min(strengths.values())
    out["nominal_strength"] = nominal / 1.0e3
    out["available_strength"] = available(nominal, "buckling", v["method"]) / 1.0e3
    out["governing"] = 1 + ("member", "local", "interaction").index(min(strengths, key=strengths.get))
    if v["compression"] is not None:
        out["utilization"] = v["compression"] / out["available_strength"]
        passes(ctx, out["utilization"], "The column")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium columns: member buckling, local buckling and both together (US manual 2020)",
        version="1.0.0",
        summary=(
            "Compressive strength of an aluminium column with the 0.85 factor for initial crookedness, the average strength of "
            "its plates, the interaction of both, and welds, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum column strength ADM 2020 chapter E",
            "6061-T6 column allowable compressive stress kL/r",
            "0.85 out of straightness aluminum member buckling",
            "铝合金 柱 美标 2020 受压承载力",
            "铝合金 柱 屈曲强度 ADM",
        ),
        inputs=(
            positive(
                "slenderness",
                "Largest slenderness k·L/r with k = 1, or the equivalent one for twisting from A-2303.",
                "1",
                "λ",
            ),
            positive("area", "Gross area.", "mm**2", "A_g"),
            TEMPER,
            COMPRESSIVE_YIELD,
            MODULUS,
            Param(
                "elements",
                "Plates of the section with their own nominal strength (A-1609). Area that is not listed counts at yield.",
                kind="table",
                symbol="i",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("element_area", "Area of the plate.", "mm**2", "A_i"),
                    positive("element_stress", "Nominal strength of the plate.", "MPa", "F_ci"),
                ),
            ),
            positive(
                "elastic_stress",
                "Smallest elastic buckling stress of the plates (A-1609), for the interaction check.",
                "MPa",
                "F_e",
                required=False,
            ),
            choice(
                "welds",
                "Welds: none; lengthwise; crosswise for a weld across the member farther than 0.05 of the length from its "
                "supported ends, or any weld across a cantilever.",
                "none",
                "lengthwise",
                "crosswise",
                default="none",
                default_reason="Extruded member without welds between its ends.",
            ),
            positive("welded_yield", "Compressive yield strength of the welded metal.", "MPa", "F_cyw", required=False),
            load(
                "welded_area",
                "For lengthwise welds: area within 25 mm of the welds.",
                "mm**2",
                "A_wz",
                required=False,
            ),
            METHOD,
            optional_load("compression", "Compression in the column.", "kN", "P_r"),
        ),
        outputs=(
            Output("available_strength", "Compression that the column may carry.", "kN", "P_a"),
            Output("nominal_strength", "Nominal strength.", "kN", "P_n"),
            Output("member_stress", "Nominal stress for member buckling.", "MPa", "F_c"),
            Output("local_strength", "Nominal strength for local buckling.", "kN", "P_L"),
            Output("reduced_stress", "Stress for member and local buckling together.", "MPa", "F_rc"),
            Output("governing", "What governs: 1 member, 2 local buckling, 3 both together.", "1", "n"),
            Output("utilization", "Compression over strength.", "1", "U"),
            Output("first_limit", "Slenderness up to which the member yields.", "1", "λ_1", intermediate=True),
            Output("second_limit", "Slenderness from which buckling is elastic.", "1", "λ_2", intermediate=True),
        ),
        formulas=(
            "F_c = F_cy for λ ≤ λ_1; (B_c − D_c·λ)·(0.85 + 0.15·(C_c − λ)/(C_c − λ_1)) for λ_1 < λ < C_c; "
            "0.85·π²·E/λ² for λ ≥ C_c",
            "λ_1 = (B_c − F_cy)/D_c, λ_2 = C_c",
            "F_c = F_co·(1 − A_wz/A_g) + F_cw·A_wz/A_g (lengthwise welds)",
            "P_L = Σ F_ci·A_i + F_cy·(A_g − Σ A_i)",
            "F_rc = (0.85·π²·E/λ²)^(1/3)·F_e^(2/3) if F_e < F_c",
            "P_n = min(F_c·A_g, P_L, F_rc·A_g)",
            "P_a = P_n/1.65 (asd), 0.90·P_n (lrfd)",
            "U = P_r/P_a",
        ),
        assumptions=(
            ADM_NOTE,
            CONSTANTS_NOTE,
            "The load acts at the centroid. The effective length factor is 1 for all members, as the manual asks.",
        ),
        limitations=(
            "Without the plates (elements) only member buckling is checked. Thin plates may govern.",
            "Open sections can twist. Compare the slenderness from A-2303 and use the larger one.",
            "With bending as well, go on to A-4203.",
        ),
        sources=(
            errata_2015("E.1, E.2", "Member buckling, welds and the factor for lrfd."),
            lecture("Slides 18 to 56", "Ranges, interaction and a worked column."),
            example("E.2, E.3.1, E.4", "Average strength of the plates and the interaction check."),
        ),
        related=("mechanical/A-1609", "mechanical/A-2303", "mechanical/A-2301", "mechanical/A-4203"),
        formula=_formula,
    )
)
