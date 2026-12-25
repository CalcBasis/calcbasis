"""Concrete rules of EN 1992-1-1, ACI 318-95, IS 456 and the Hong Kong code that the foundation calculations share.

EN 1992 and ACI use the cylinder strength of the concrete, IS 456 and Hong Kong the cube strength.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from calcbasis import CalcError, Param

from ._gb import _read

PSI = 0.006894757293168361  # MPa
INCH = 25.4
SCOPE_CODES = "ACI 318-95 is an old edition, used here because its text is public; newer editions differ."
SCOPE_EN = "Uses the values that EN 1992-1-1 recommends. A National Annex may change them."
CODES = ("en1992", "aci318_95", "is456", "hk2013")

en1992 = _read(
    "EN 1992-1-1:2004 with AC:2010, Eurocode 2, Design of concrete structures, General rules and rules for buildings",
    "CEN",
    2004,
    "https://www.phd.eng.br/",
)
aci318 = _read(
    "ACI 318-95, Building code requirements for structural concrete, with commentary",
    "American Concrete Institute",
    1995,
    "https://law.resource.org/pub/us/cfr/ibr/001/aci.318.1995.pdf",
)
is456 = _read(
    "IS 456:2000, Plain and reinforced concrete, Code of practice",
    "Bureau of Indian Standards",
    2000,
    "https://law.resource.org/pub/in/bis/S03/is.456.2000.pdf",
)
sp16 = _read(
    "SP 16:1980, Design aids for reinforced concrete to IS 456",
    "Bureau of Indian Standards",
    1980,
    "https://law.resource.org/pub/in/bis/S03/is.sp.16.1980.pdf",
)
hk_concrete = _read(
    "Code of Practice for Structural Use of Concrete 2013 (2020 Edition)",
    "Buildings Department, Hong Kong",
    2020,
    "https://www.bd.gov.hk/",
)
# lowest and highest strength of the concrete and yield strength of the bars that the rules cover, MPa
_RANGE = {
    "en1992": (12.0, 90.0, 400.0, 600.0),
    "aci318_95": (10.0, 100.0, 200.0, 80000.0 * PSI),
    "is456": (15.0, 55.0, 250.0, 500.0),
    "hk2013": (20.0, 100.0, 250.0, 500.0),
}


def code_param(codes: tuple[str, ...] = CODES) -> Param:
    return Param(
        "code",
        "Design code: EN 1992-1-1 with its recommended values, ACI 318-95, IS 456:2000 or the Hong Kong code of 2013.",
        kind="choice",
        choices=codes,
    )


def strength_param(text: str = "") -> Param:
    return Param(
        "concrete_strength",
        "Characteristic strength of the concrete: "
        + (text or "of cylinders for EN 1992 and ACI, of cubes for IS 456 and Hong Kong."),
        unit="MPa",
        symbol="f_ck",
        hard_min=0.0,
        hard_min_exclusive=True,
    )


YIELD_STRENGTH = Param(
    "yield_strength",
    "Characteristic or specified yield strength of the bars.",
    unit="MPa",
    symbol="f_yk",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ALPHA_CC = Param(
    "long_term_factor",
    "Factor α_cc of EN 1992 for long-term effects. The National Annex gives it, between 0.8 and 1.0. Other codes do not use it.",
    unit="1",
    symbol="α_cc",
    default=1.0,
    default_reason="the value that EN 1992-1-1 recommends (3.1.6)",
    hard_min=0.8,
    hard_max=1.0,
)


def check_range(code: str, concrete: float, steel: float | None, calc_id: str) -> None:
    low, high, soft, hard = _RANGE[code]
    if not low * (1 - 1e-9) <= concrete <= high * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: with {code} the concrete strength must be {low:.4g} to {high:.4g} MPa.",
            hint="EN 1992 and ACI use the cylinder strength, IS 456 and Hong Kong the cube strength.",
        )
    if steel is None:
        return
    if not soft * (1 - 1e-9) <= steel <= hard * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: with {code} the yield strength must be {soft:.4g} to {hard:.4g} MPa.",
            hint="Choose bars that the code covers.",
        )
    if code == "hk2013" and min(abs(steel - 250.0), abs(steel - 500.0)) > 1e-6:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the Hong Kong code has bars of 250 and 500 MPa only (Table 3.3).",
            hint="Use 250 or 500 MPa.",
        )


def root_psi(concrete: float) -> float:
    """√f'c in psi, at most 100 psi (11.1.2 and 12.1.2)."""
    return min(math.sqrt(concrete / PSI), 100.0)


def en_mean_tension(fck: float) -> float:
    """f_ctm of Table 3.1."""
    return 0.30 * fck ** (2.0 / 3.0) if fck <= 50.0 else 2.12 * math.log(1.0 + (fck + 8.0) / 10.0)


def aci_beta(concrete: float) -> float:
    """β1 of 10.2.7.3."""
    return max(0.85 - 0.05 * max(concrete / PSI - 4000.0, 0.0) / 1000.0, 0.65)


@dataclass(frozen=True)
class Block:
    """Pressure of the concrete in bending. The force per width is stress·depth·x, at centre·x from the edge."""

    stress: float
    depth: float
    centre: float
    strain: float
    steel: float
    modulus: float
    limit: float

    def solve(self, moment: float, width: float, d: float) -> float:
        """Depth x of the neutral axis for a moment in N·mm."""
        force = self.stress * self.depth * width
        root = max(d * d - 4.0 * self.centre * moment / force, 0.0)
        return (d - math.sqrt(root)) / (2.0 * self.centre)

    def moment(self, x: float, width: float, d: float) -> float:
        return self.stress * self.depth * width * x * (d - self.centre * x)


def block(code: str, concrete: float, steel: float, alpha_cc: float = 1.0) -> Block:
    f = concrete
    if code == "en1992":
        over = max(f - 50.0, 0.0)
        depth = 0.8 - over / 400.0
        eta = 1.0 - over / 200.0
        strain = 0.0035 if f <= 50.0 else (2.6 + 35.0 * ((90.0 - f) / 100.0) ** 4) / 1000.0
        slope = 1.25 * (0.6 + 0.0014 / strain)
        limit = (1.0 - (0.44 if f <= 50.0 else 0.54)) / slope
        return Block(eta * alpha_cc * f / 1.5, depth, depth / 2.0, strain, steel / 1.15, 2.0e5, limit)
    if code == "aci318_95":
        beta = aci_beta(f)
        balanced = 87000.0 / (87000.0 + steel / PSI)
        return Block(0.85 * f, beta, beta / 2.0, 0.003, steel, 29e6 * PSI, 0.75 * balanced)
    if code == "is456":
        limit = 0.0035 / (0.0055 + 0.87 * steel / 2.0e5)
        return Block(0.36 * f, 1.0, 0.42, 0.0035, 0.87 * steel, 2.0e5, limit)
    depth, limit = (0.9, 0.5) if f <= 45.0 else (0.8, 0.4) if f <= 70.0 else (0.72, 0.33)
    strain = 0.0035 - 0.00006 * math.sqrt(max(f - 60.0, 0.0))
    return Block(0.45 * f, depth, depth / 2.0, strain, 0.87 * steel, 2.0e5, limit)


def steel_stress(code: str, yield_strength: float, rules: Block, strain: float) -> float:
    """Stress of the bars at a strain. IS 456, Figure 23A, has a curved line for cold-worked bars."""
    top = rules.steel
    if code != "is456" or yield_strength <= 250.0 * (1 + 1e-9):
        return min(rules.modulus * strain, top)
    before = (0.8 * top / rules.modulus, 0.8 * top)
    if strain <= before[0]:
        return rules.modulus * strain
    for share, extra in ((0.85, 1e-4), (0.90, 3e-4), (0.95, 7e-4), (0.975, 1e-3), (1.0, 2e-3)):
        point = (share * top / rules.modulus + extra, share * top)
        if strain <= point[0]:
            return before[1] + (point[1] - before[1]) * (strain - before[0]) / (point[0] - before[0])
        before = point
    return top


def slab_shear_strength(
    code: str, f: float, ratio: float, d: float, height: float | None = None
) -> tuple[float, float]:
    """Design shear strength of a slab without stirrups in MPa and the depth factor. ratio is the bending steel in percent."""
    if code == "aci318_95":
        return 0.85 * 2.0 * root_psi(f) * PSI, 1.0
    if code == "en1992":
        depth = min(1.0 + math.sqrt(200.0 / d), 2.0)
        least = 0.035 * depth**1.5 * math.sqrt(f)
        return max(0.18 / 1.5 * depth * (min(ratio, 2.0) * f) ** (1.0 / 3.0), least), depth
    if code == "hk2013":
        depth = max((400.0 / d) ** 0.25, 0.67)
        grade = max(min(f, 80.0) / 25.0, 1.0) ** (1.0 / 3.0)
        return 0.79 * min(max(ratio, 0.15), 3.0) ** (1.0 / 3.0) * depth / 1.25 * grade, depth
    depth = 1.0 if height is None else min(max(1.6 - 0.002 * height, 1.0), 1.3)
    cube = min(f, 40.0)
    beta = max(0.8 * cube / (6.89 * min(max(ratio, 0.15), 3.0)), 1.0)
    return depth * 0.85 * math.sqrt(0.8 * cube) * (math.sqrt(1.0 + 5.0 * beta) - 1.0) / (6.0 * beta), depth


def slab_minimum_steel(code: str, f: float, fy: float, b: float, d: float, h: float) -> float:
    """Smallest bending steel of a slab, mm2 on the width b."""
    if code == "en1992":
        return max(0.26 * en_mean_tension(f) / fy, 0.0013) * b * d
    if code == "hk2013":
        return (0.0024 if fy < 300.0 else 0.0013) * max(40.0 * f ** (2.0 / 3.0) / fy, 1.0) * b * h
    if code == "is456":
        return (0.0015 if fy <= 250.0 * (1 + 1e-9) else 0.0012) * b * h
    grade = fy / PSI
    return (0.0020 if grade < 59990.0 else max(0.0018 * 60000.0 / grade, 0.0014)) * b * h


def bending_steel(code: str, f: float, fy: float, moment: float, b: float, d: float, calc_id: str) -> float:
    """Tension steel in mm2 for a design moment in N.mm, without compression steel."""
    rules = block(code, f, fy)
    if code == "aci318_95":
        moment = moment / 0.9
    if code == "hk2013":
        most = (0.156 if f <= 45.0 else 0.120 if f <= 70.0 else 0.094) * f * b * d**2
    else:
        most = rules.moment(rules.limit * d, b, d)
    if moment > most:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the footing is too thin for its bending moment.",
            hint="Make the footing thicker, or use stronger concrete.",
        )
    arm = d - rules.centre * rules.solve(moment, b, d)
    if code == "hk2013":
        arm = min(arm, 0.95 * d)
    return moment / (rules.steel * arm)
