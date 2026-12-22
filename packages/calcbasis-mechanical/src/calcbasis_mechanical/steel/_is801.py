"""Shared rules of IS 801:1975, cold-formed light gauge steel, allowable stress design."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

KSC = 0.0980665  # MPa in 1 kgf/cm², the unit of every constant in the code
E, G = 2_074_000.0, 795_000.0  # kgf/cm², 6.3 and 6.6.1.2
POS = {"hard_min": 0.0, "hard_min_exclusive": True}
LIMITS = {
    "stiffened": 500.0,
    "closed_tube": 500.0,
    "sub_element": 500.0,
    "lip_edge": 60.0,
    "other_edge": 90.0,
    "unstiffened": 60.0,
    "angle_strut": 60.0,
}  # 5.2.3
NOTE_LOADS = (
    "Allowable stresses are for dead and live load. 6.1.2 allows one third more for wind or earthquake; that increase "
    "is not applied."
)


def is_801(section: str) -> Source:
    return Source(
        title="IS 801:1975, Code of practice for use of cold-formed light gauge steel structural members in general "
        "building construction (first revision)",
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        section=section,
        note="Read from the page images of the copy on law.resource.org on 2026-12-22. The foreword says it follows the "
        "1968 AISI specification, so it is an allowable stress method and not the current AISI S100. Constants in "
        "kgf/cm² are converted with 0.0980665 MPa. Method cited; text not reproduced. Amendments were not read.",
    )


SP_6_5 = Source(
    title="SP 6(5):1980, Handbook for structural engineers — Cold-formed, light-gauge steel structures (first revision)",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    section="Section 3, design examples",
    note="Worked examples to IS 801:1975, used as verification cases. Read from the page images of the copy on "
    "law.resource.org, with its corrigendum of March 1984, on 2026-12-22. The examples round the basic stress of "
    "0.6·2100 = 1260 to 1250 kgf/cm² and read several values from curves.",
)


def yield_param(**extra) -> Param:
    return Param(
        "yield_strength",
        "Specified minimum yield point of the steel.",
        unit="MPa",
        symbol="F_y",
        **{"hard_min": 150.0, "hard_max": 450.0, **extra},
    )


def refuse(calc_id: str, code: str, text: str, hint: str) -> CalcError:
    return CalcError(code, f"{calc_id}: {text} No result is returned.", hint=hint)


def width_limit(stress: float, tube: bool = False, deflection: bool = False) -> float:
    """Flat-width ratio up to which an element is fully effective, 5.2.1.1; stress in kgf/cm²."""
    constant = (1990.0 if tube else 1850.0) if deflection else (1540.0 if tube else 1435.0)
    return constant / math.sqrt(stress)


def effective_ratio(ratio: float, stress: float, tube: bool = False, deflection: bool = False) -> float:
    """Effective width over thickness by 5.2.1.1; stress in kgf/cm²."""
    if ratio <= width_limit(stress, tube, deflection):
        return ratio
    a, b = (2710.0, 545.0 if tube else 600.0) if deflection else (2120.0, 420.0 if tube else 465.0)
    root = math.sqrt(stress)
    return min(ratio, a / root * (1.0 - b / (ratio * root)))


def unstiffened_stress(ratio: float, fy: float, angle: bool = False) -> float:
    """Allowable compression on a flat unstiffened element, 6.2, kgf/cm²."""
    root = math.sqrt(fy)
    if ratio <= 530.0 / root:
        return 0.6 * fy
    if ratio > 25.0:
        return 562_000.0 / ratio**2 if angle else 1390.0 - 20.0 * ratio
    if fy < 2320.0:
        return 0.6 * fy - (ratio - 530.0 / root) * (0.6 * fy - 900.0) / (25.0 * (1.0 - 21.2 / root))
    if ratio <= 1210.0 / root:
        return fy * (0.767 - 3.15e-4 * ratio * root)
    return 562_000.0 / ratio**2


def column_stress(slenderness: float, fy: float, q: float, thickness: float) -> float:
    """F_a1 of 6.6.1.1 in kgf/cm²; thickness in mm."""
    limit = math.sqrt(2.0 * math.pi**2 * E / fy)
    if slenderness >= limit / math.sqrt(q):
        return 12.0 * math.pi**2 * E / (23.0 * slenderness**2)
    if q == 1.0 and thickness >= 2.29:
        x = slenderness / limit
        return (1.0 - x**2 / 2.0) * fy / (5.0 / 3.0 + 3.0 * x / 8.0 - x**3 / 8.0)
    return 12.0 / 23.0 * q * fy - 3.0 * (q * fy * slenderness) ** 2 / (23.0 * math.pi**2 * E)
