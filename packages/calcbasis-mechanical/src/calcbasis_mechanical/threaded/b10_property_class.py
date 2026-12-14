"""mechanical/B-10 — nominal strength of a bolt from its ISO 898-1 property class designation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISO_898_1

CLASSES = ("4.6", "4.8", "5.6", "5.8", "6.8", "8.8", "9.8", "10.9", "12.9")


def _formula(v, ctx):
    first, second = v["property_class"].split(".")
    tensile = 100.0 * int(first)
    ratio = int(second) / 10.0
    out = {
        "nominal_tensile_strength": tensile,
        "nominal_yield_strength": ratio * tensile,
        "yield_ratio": ratio,
    }
    if v["stress_area"] is not None:
        out["nominal_tensile_load"] = tensile * v["stress_area"]
        out["nominal_yield_load"] = ratio * tensile * v["stress_area"]
    ctx.warn(
        "nominal_values",
        "These are the nominal values encoded in the property class designation. The minimum values a bolt "
        "must reach in testing, and its proof stress, are tabulated in ISO 898-1 and differ from the nominal "
        "values by a few percent for some classes and diameters. Use the standard or the supplier's "
        "certificate where the exact minimum matters.",
    )
    return out


register(
    Calculation(
        id="mechanical/B-10",
        name="Nominal bolt strength from the property class",
        version="1.0.0",
        summary=(
            "Decodes the property class marked on a carbon or alloy steel bolt, screw or stud (for example 8.8, "
            "10.9, 12.9): nominal tensile strength, nominal yield strength and their ratio, and with a stress "
            "area the corresponding nominal loads. Gives the designation values only, not the tabulated minimum "
            "or proof values of ISO 898-1, and does not apply to stainless steel grades (A2-70 and similar) or "
            "to nuts."
        ),
        keywords=(
            "property class",
            "bolt grade",
            "8.8",
            "10.9",
            "12.9",
            "tensile strength",
            "yield strength",
            "ISO 898-1",
            "性能等级",
            "螺栓等级",
            "抗拉强度",
            "屈服强度",
        ),
        inputs=(
            Param(
                "property_class",
                'Property class as marked on the fastener, as text, for example "8.8". The number before the dot '
                "is one hundredth of the nominal tensile strength in MPa; the digit after it is ten times the "
                "ratio of nominal yield strength to nominal tensile strength.",
                kind="choice",
                choices=CLASSES,
            ),
            Param(
                "stress_area",
                "Tensile stress area A_s of the thread (from mechanical/B-01). Optional: if given, the nominal "
                "loads are returned.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("nominal_tensile_strength", "Nominal tensile strength.", "MPa", "R_m,nom"),
            Output("nominal_yield_strength", "Nominal yield strength (lower yield or 0.2 % proof).", "MPa", "R_e,nom"),
            Output("yield_ratio", "Nominal yield strength / nominal tensile strength.", "1"),
            Output("nominal_tensile_load", "R_m,nom · A_s (only when stress_area is given).", "N"),
            Output("nominal_yield_load", "R_e,nom · A_s (only when stress_area is given).", "N"),
        ),
        formulas=(
            "For property class X.Y: R_m,nom = 100 · X MPa",
            "R_e,nom = (Y / 10) · R_m,nom",
            "F = R · A_s",
        ),
        assumptions=("The fastener is made and marked to ISO 898-1.",),
        limitations=(
            "Nominal designation values only. Minimum tensile strength, minimum yield or 0.2 % proof strength and "
            "proof stress are tabulated in ISO 898-1 and are not reproduced here.",
            "No reduction for elevated or low temperature, and no statement about ductility or hardness.",
            "Not for stainless steel fasteners (ISO 3506), non-ferrous fasteners or nuts.",
        ),
        sources=(ISO_898_1,),
        related=("mechanical/B-01", "mechanical/B-05", "mechanical/B-12"),
        formula=_formula,
    )
)
