"""Size, roughness and support factors of DIN 743 and of the FKM guideline, as published in teaching and research texts."""

from __future__ import annotations

import math

from calcbasis import Param, Source

LECTURE = Source(
    title="Übung Maschinenelemente — Achsen und Wellen: Tragfähigkeitsnachweis nach DIN 743 (S. Voigt)",
    publisher="Hochschule Anhalt",
    license_status="method_cited",
    section="Slides 5 to 74",
    url="https://www.hs-anhalt.de/fileadmin/Dateien/FB6/personen/voigt_st/Lehrunterlagen/01_ME/06_1_Achsen_und_Wellen_DIN_743.pdf",
    note="Read on 2026-12-23 on the page images for the formulas and factors used here. DIN 743 itself was not read.",
)
FKM = Source(
    title="McKelvey, S. A.; Lee, Y.-L.; Barkey, M. E.: Stress-Based Uniaxial Fatigue Analysis Using Methods Described in "
    "FKM-Guideline",
    publisher="Journal of Failure Analysis and Prevention 12 (2012), 445–484",
    license_status="method_cited",
    section="Equations 1 to 78 and tables 1 to 12",
    url="https://doi.org/10.1007/s11668-012-9599-4",
    note="Read on 2026-12-23 for the formulas and constants. The FKM guideline itself was not read.",
)

RULE = Param(
    "rule",
    "din_743: shaft standard; fkm: guideline for machine parts of steel, cast iron and aluminium.",
    kind="choice",
    choices=("din_743", "fkm"),
    default="din_743",
    default_reason="shafts of steel",
)

# size curves of DIN 743: reference diameter, end of the slope, slope, value above the end
CURVES = {
    1: (100.0, 300.0, 0.23, 0.89),
    2: (32.0, 300.0, 0.26, 0.75),
    3: (16.0, 300.0, 0.26, 0.67),
    4: (16.0, 300.0, 0.34, 0.57),
    5: (16.0, 150.0, 0.41, 0.6),
}
# curve for the tensile strength, curve for the yield strength
STEEL_TYPES = {
    "structural": (1, 2),
    "quenched_tempered": (3, 4),
    "nitriding": (1, 1),
    "case_hardening": (5, 5),
    "case_hardening_crnimo": (3, 3),
}
# FKM: family, least effective diameter (mm), size constant
MATERIALS = {
    "plain_carbon_steel": ("steel", 40.0, 0.15),
    "fine_grained_steel": ("steel", 70.0, 0.2),
    "quenched_tempered_steel": ("steel", 16.0, 0.3),
    "normalized_steel": ("steel", 16.0, 0.1),
    "case_hardened_steel": ("steel", 16.0, 0.5),
    "nitriding_steel": ("steel", 40.0, 0.25),
    "forged_tempered_steel": ("steel", 250.0, 0.2),
    "forged_normalized_steel": ("steel", 250.0, 0.0),
    "cast_steel": ("cast_steel", 100.0, 0.15),
    "cast_tempered_steel": ("cast_steel", 200.0, 0.15),
    "ductile_iron": ("ductile_iron", 60.0, 0.15),
    "malleable_iron": ("malleable_iron", 15.0, 0.15),
    "grey_iron": ("grey_iron", 7.5, 0.0),
    "wrought_aluminium": ("wrought_aluminium", 0.0, 0.0),
    "cast_aluminium": ("cast_aluminium", 12.0, 0.0),
}
# FKM: shear over normal strength; a_R and least strength (MPa) of the roughness; a_G and b_G (MPa) of the support
FAMILIES = {
    "steel": (0.577, 0.22, 400.0, 0.5, 2700.0),
    "cast_steel": (0.577, 0.2, 400.0, 0.25, 2000.0),
    "ductile_iron": (0.65, 0.16, 400.0, 0.05, 3200.0),
    "malleable_iron": (0.75, 0.12, 350.0, -0.05, 3200.0),
    "grey_iron": (0.85, 0.06, 100.0, -0.05, 3200.0),
    "wrought_aluminium": (0.577, 0.22, 133.0, 0.05, 850.0),
    "cast_aluminium": (0.75, 0.2, 133.0, -0.05, 3200.0),
}
FAMILY = Param(
    "material",
    "Kind of material for the FKM guideline; DIN 743 is for steel only.",
    kind="choice",
    choices=tuple(FAMILIES),
    default="steel",
    default_reason="usual shaft material",
)


def choice(name: str, text: str, choices, default: str | None = None, reason: str = "") -> Param:
    more = {"default": default, "default_reason": reason} if default else {}
    return Param(name, text, kind="choice", choices=tuple(choices), **more)


def technological(curve: int, d: float) -> float:
    """K_1 of DIN 743: thick parts harden less deeply."""
    start, end, slope, floor = CURVES[curve]
    return 1.0 if d <= start else 1.0 - slope * math.log10(d / start) if d <= end else floor


def _ramp(d: float) -> float:
    return min(max(math.log10(d / 7.5) / math.log10(20.0), 0.0), 1.0)


def geometric(d: float) -> float:
    """K_2 of DIN 743 for bending and torsion."""
    return 1.0 - 0.2 * _ramp(d)


def notch_size(d: float, factor: float) -> float:
    """K_3 of DIN 743 for a measured fatigue notch factor."""
    return 1.0 - 0.2 * math.log10(factor) * _ramp(d)


def fkm_size(material: str, d: float) -> float:
    """Size factor of the FKM guideline for the effective diameter d."""
    if material == "wrought_aluminium":
        return 1.0
    if material == "grey_iron":
        return 1.207 * max(d / 7.5, 1.0) ** -0.1922
    if material == "cast_aluminium":
        return 1.0 if d <= 12.0 else 1.1 * (d / 7.5) ** -0.2 if d <= 150.0 else 0.6
    _, least, a = MATERIALS[material]
    if d <= least:
        return 1.0
    return (1.0 - 0.7686 * a * math.log10(d / 7.5)) / (1.0 - 0.7686 * a * math.log10(least / 7.5))


def din_roughness(rz: float, tensile: float, shear: bool = False) -> float:
    k = 1.0 - 0.22 * math.log10(max(rz, 1.0)) * max(math.log10(tensile / 20.0) - 1.0, 0.0)
    return 0.575 * k + 0.425 if shear else k


def fkm_roughness(rz: float, tensile: float, material: str, shear: bool = False) -> float:
    ratio, a, least, *_ = FAMILIES[material]
    return 1.0 - (ratio if shear else 1.0) * a * math.log10(max(rz, 1.0)) * max(math.log10(2.0 * tensile / least), 0.0)


def din_support(gradient: float, yield_strength: float, hard: bool) -> float:
    return 1.0 + math.sqrt(gradient) * 10.0 ** (-0.7 if hard else -(0.33 + yield_strength / 712.0))


def fkm_support(gradient: float, strength: float, material: str) -> float:
    *_, a, b = FAMILIES[material]
    if gradient <= 0.1:
        return 1.0 + gradient * 10.0 ** -(a - 0.5 + strength / b)
    return 1.0 + gradient ** (0.5 if gradient <= 1.0 else 0.25) * 10.0 ** -(a + strength / b)
