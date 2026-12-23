"""mechanical/M-1109 — size factors: how the strength of steel and cast iron falls with the thickness of the part."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._notch_factors import (
    FKM,
    LECTURE,
    MATERIALS,
    RULE,
    STEEL_TYPES,
    choice,
    fkm_size,
    geometric,
    notch_size,
    technological,
)
from ._strength import optional

CALC_ID = "mechanical/M-1109"


def _formula(v, ctx):
    d, size = v["diameter"], v["heat_treatment_diameter"] or v["diameter"]
    if size < d * (1.0 - 1e-12):
        ctx.warn(
            "treated_thinner",
            "The diameter at heat treatment is below the finished diameter. It is normally the same or larger.",
        )
    out = {}
    if v["rule"] == "din_743":
        if max(size, d) > 500.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the size factors of DIN 743 end at 500 mm; the part has {max(size, d):g} mm.",
                hint="Use strengths measured on a part of this size.",
            )
        first, second = (technological(curve, size) for curve in STEEL_TYPES[v["steel_type"]])
        out["geometric_factor"] = geometric(d)
        if v["notch_factor"] is not None:
            out["notch_size_factor"] = notch_size(d, v["notch_factor"])
            if v["test_diameter"] is not None:
                out["notch_factor_at_size"] = max(
                    v["notch_factor"] * notch_size(v["test_diameter"], v["notch_factor"]) / out["notch_size_factor"],
                    1.0,
                )
    else:
        first = second = fkm_size(v["fkm_material"], size)
    out |= {"tensile_factor": first, "yield_factor": second}
    if v["tensile_strength"] is not None:
        out["tensile_at_size"] = first * v["tensile_strength"]
    if v["yield_strength"] is not None:
        out["yield_at_size"] = second * v["yield_strength"]
    if first < 0.8:
        ctx.warn(
            "large_loss",
            f"The part keeps only {first * 100:.3g} % of the tensile strength of the test bar. A steel that hardens more deeply "
            "may be better.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Size factors of strength",
        version="1.0.0",
        summary="Loss of tensile strength, yield strength and fatigue strength with the diameter of the part: factors K_1, K_2 and "
        "K_3 of DIN 743 for steel shafts, or the size factor of the FKM guideline for 15 kinds of steel, cast iron and aluminium.",
        keywords=(
            "size factor",
            "K1 deff",
            "K2 d",
            "technological size factor",
            "geometric size factor",
            "DIN 743 size factor",
            "FKM size factor",
            "strength of thick parts",
            "尺寸系数",
            "强度尺寸效应",
            "技术尺寸系数",
            "几何尺寸系数",
            "大截面强度",
        ),
        inputs=(
            positive("diameter", "Diameter of the part where the stress is checked.", "mm", "d"),
            optional(
                "heat_treatment_diameter",
                "Effective diameter at heat treatment, d_eff. Left out: the diameter. For a flat bar of thickness s, tables give up "
                "to 2·s.",
                "mm",
                "d_eff",
            ),
            RULE,
            choice(
                "steel_type",
                "Kind of steel for DIN 743; case_hardening_crnimo is a case-hardening steel with Cr, Ni and Mo.",
                STEEL_TYPES,
                "quenched_tempered",
                "usual steel for shafts",
            ),
            choice(
                "fkm_material",
                "Kind of material for the FKM guideline.",
                MATERIALS,
                "quenched_tempered_steel",
                "usual steel for machine parts",
            ),
            optional("tensile_strength", "Tensile strength of the thin test bar.", "MPa", "R_mN"),
            optional("yield_strength", "Yield strength of the thin test bar.", "MPa", "R_eN"),
            Param(
                "notch_factor",
                "Fatigue notch factor from tests, for K_3 of DIN 743.",
                symbol="β",
                required=False,
                hard_min=1.0,
                hard_max=20.0,
            ),
            optional("test_diameter", "Diameter of the bar in those tests.", "mm", "d_BK"),
        ),
        outputs=(
            Output("tensile_factor", "Tensile and fatigue strength at size over that of the test bar.", "1", "K_1B"),
            Output("yield_factor", "Yield strength at size over that of the test bar.", "1", "K_1S"),
            Output("geometric_factor", "Factor K_2 for bending and torsion; 1 in tension.", "1", "K_2"),
            Output("notch_size_factor", "Factor K_3 at the diameter of the part.", "1", "K_3"),
            Output("notch_factor_at_size", "Fatigue notch factor at the diameter of the part.", "1", "β_d"),
            Output("tensile_at_size", "Tensile strength of the part.", "MPa", "R_m"),
            Output("yield_at_size", "Yield strength of the part.", "MPa", "R_e"),
        ),
        formulas=(
            "DIN 743: K_1 = 1 − q·lg(d_eff/d_N) from d_N to d_E, constant above",
            "K_2 = 1 − 0.2·lg(d/7.5)/lg 20 from 7.5 to 150 mm, 0.8 above",
            "K_3 = 1 − 0.2·lg β·lg(d/7.5)/lg 20, β_d = β·K_3(d_BK)/K_3(d)",
            "FKM: K_1 = [1 − 0.7686·a·lg(d_eff/7.5)]/[1 − 0.7686·a·lg(d_N/7.5)] above d_N",
            "grey iron: K_1 = 1.207·(d_eff/7.5)^−0.1922",
            "cast aluminium: K_1 = 1.1·(d_eff/7.5)^−0.2, at least 0.6",
            "R_m = K_1B·R_mN, R_e = K_1S·R_eN",
        ),
        assumptions=(
            "The strengths given belong to a bar of the reference diameter: 16 mm for steel to be hardened, 100 mm (tensile) and 32 mm "
            "(yield) for structural steel.",
            "The fatigue strength without a notch falls like the tensile strength.",
        ),
        limitations=(
            "DIN 743: solid steel shafts up to 500 mm.",
            "Strengths measured on the part itself, for example from its hardness, must not be reduced again.",
            "Grey iron counts from a separately cast bar of 20 mm, so its factor is above 1 in thin walls.",
            "Wrought aluminium has no formula; take the strength for the real thickness from the material standard.",
        ),
        sources=(LECTURE, FKM),
        related=("mechanical/M-1209", "mechanical/M-1210", "mechanical/M-1301"),
        formula=_formula,
    )
)
