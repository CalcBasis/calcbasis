"""mechanical/M-2011 — shaft diameter by the withdrawn ASME code for transmission shafting of 1927."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import MODULUS, bisect, optional

CALC_ID = "mechanical/M-2011"
MANUAL = Source(
    title="Stress Analysis Manual (AFFDL-TR-69-42), chapter 10, Transmission Shafting Analysis",
    publisher="Air Force Flight Dynamics Laboratory, 1969 (G. E. Maddux and others)",
    license_status="public_domain",
    section="Sections 10.3 to 10.6, table 10-4 and equation 10-31",
    url="https://engineeringlibrary.org/reference/shaft-analysis-air-force-stress-manual",
    note="Checked against the text of the ASME Code for Design of Transmission Shafting, B17c-1927, as this manual repeats "
    "it: the design stresses, the shock and fatigue factors and the diameter formula. Read on 2026-12-23.",
)
WITHDRAWN = Source(
    title="Loewenthal, S. H.: Proposed Design Procedure for Transmission Shafting Under Fatigue Loading (NASA TM-78927)",
    publisher="NASA, 1978",
    license_status="public_domain",
    section="Introduction",
    url="https://ntrs.nasa.gov/api/citations/19780018501/downloads/19780018501.pdf",
    note="It calls the code obsolete and officially withdrawn in 1954, because it did not take bending fatigue as the main "
    "way in which shafts fail.",
)
ENDS = {"hinged": 1.0, "fixed": 2.25}
LIMIT = 115.0


def _column(slenderness: float, short: bool, strength: float, modulus: float, ends: float) -> float:
    if short:
        return 1.0 / (1.0 - 0.0044 * slenderness)
    return strength * slenderness**2 / (ends * math.pi**2 * modulus)


def _formula(v, ctx):
    torque, moment = v["torsion_factor"] * v["torque"] * 1e3, v["bending_factor"] * v["bending_moment"] * 1e3
    force, bore, span = v["axial_force"], v["bore_ratio"], v["compressed_length"]
    strength = v["yield_strength"]
    basic = min(0.3 * strength, 0.18 * v["tensile_strength"])
    allowable = 0.75 * basic if v["keyway"] == "yes" else basic
    ends = ENDS[v["ends"]]

    def alpha(d, short=None):
        if span is None:
            return 1.0
        slenderness = 4.0 * span / (d * math.sqrt(1.0 + bore**2))
        return _column(
            slenderness, slenderness <= LIMIT if short is None else short, strength, v["elastic_modulus"], ends
        )

    def stress(d, short=None):
        bending = moment + alpha(d, short) * force * d * (1.0 + bore**2) / 8.0
        return 16.0 * math.hypot(torque, bending) / (math.pi * d**3 * (1.0 - bore**4))

    if torque == 0.0 and moment == 0.0 and force == 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no load is given.",
            hint="Give the torque, the bending moment or the axial force.",
        )
    # diameter with L/k = 115, where the column formula changes
    edge = 0.0 if span is None else 4.0 * span / (LIMIT * math.sqrt(1.0 + bore**2))
    if edge == 0.0 or stress(edge, True) >= allowable:
        low = high = max(edge, 1e-6)
        while stress(high, True) > allowable:
            high *= 2.0
        need = bisect(lambda d: stress(d, True) - allowable, low, high) if high > low else low
    elif stress(edge, False) >= allowable:
        need = edge
    else:
        low = edge
        while stress(low, False) < allowable:
            low /= 2.0
        need = bisect(lambda d: stress(d, False) - allowable, low, edge)
    out = {
        "required_diameter": need,
        "allowable_shear": allowable,
        "basic_shear": basic,
        "allowable_normal": 2.0 * allowable,
        "inside_diameter": bore * need,
        "factored_torque": torque / 1e3,
        "factored_moment": moment / 1e3,
        "column_factor": alpha(need),
    }
    given = v["shaft_diameter"]
    if given is not None:
        out["shear_stress"] = stress(given)
        out["utilisation"] = stress(given) / allowable
        if stress(given) > allowable:
            ctx.warn("shaft_too_thin", f"The shaft of {given:.4g} mm is thinner than the old code asks for.")
    if v["bending_factor"] < 1.5 or v["torsion_factor"] < 1.0:
        ctx.warn(
            "low_shock_factor",
            "The code starts at 1.5 for bending and 1.0 for torsion on a rotating shaft, even under a steady load.",
        )
    ctx.warn(
        "withdrawn_code",
        "This code of 1927 was withdrawn in 1954. Use the result only for reference, for example to check an old "
        "machine. For a new shaft use a fatigue calculation such as mechanical/M-2007 or mechanical/M-2009.",
    )
    return out


def _factor(name: str, text: str, symbol: str, default: float) -> Param:
    return Param(
        name,
        text,
        unit="1",
        symbol=symbol,
        default=default,
        default_reason="gradually applied or steady load on a rotating shaft",
        hard_min=0.5,
        hard_max=5.0,
    )


def _load(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="no such load", hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Shaft diameter by the old ASME shafting code of 1927",
        version="1.0.0",
        summary="Diameter of a solid or hollow shaft under torque, bending and axial force by the withdrawn ASME code B17c-1927, "
        "with its shock and fatigue factors, allowable stresses and keyway allowance. For reference only.",
        keywords=(
            "ASME shaft code",
            "old ASME code shafting",
            "B17c 1927",
            "shock and fatigue factors Km Kt",
            "combined shock and fatigue factor",
            "transmission shafting diameter",
            "旧 ASME 轴规范",
            "冲击疲劳系数",
            "1927 轴径公式",
            "传动轴直径 ASME",
        ),
        inputs=(
            _load("torque", "Torque in the section.", "N*m", "T"),
            _load("bending_moment", "Resultant bending moment in the section.", "N*m", "M"),
            positive("yield_strength", "Yield strength of the shaft.", "MPa", "R_e"),
            positive("tensile_strength", "Tensile strength of the shaft.", "MPa", "R_m"),
            _factor(
                "bending_factor",
                "Shock and fatigue factor for bending. Rotating shaft: 1.5 for a steady load, 1.5 to 2 for minor shocks, "
                "2 to 3 for heavy shocks.",
                "K_m",
                1.5,
            ),
            _factor(
                "torsion_factor",
                "Shock and fatigue factor for torsion. Rotating shaft: 1 for a steady load, 1 to 1.5 for minor shocks, "
                "1.5 to 3 for heavy shocks.",
                "K_s",
                1.0,
            ),
            Param(
                "keyway",
                "The section has a keyway, which lowers the allowable stress to 75 %.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="most sections with a hub have a keyway",
            ),
            _load("axial_force", "Axial force, as a positive number.", "N", "F"),
            optional(
                "compressed_length",
                "Length between supports, when the axial force is compressive. Left out: no buckling effect.",
                "mm",
                "L",
            ),
            Param(
                "ends",
                "Ends of the compressed length.",
                kind="choice",
                choices=tuple(ENDS),
                default="hinged",
                default_reason="self-aligning bearings, safe side",
            ),
            Param(
                "bore_ratio",
                "Inside over outside diameter of a hollow shaft.",
                unit="1",
                symbol="B",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
                hard_max=0.95,
            ),
            optional("shaft_diameter", "Diameter of an existing shaft, to check it.", "mm", "D_0"),
            MODULUS,
        ),
        outputs=(
            Output("required_diameter", "Smallest outside diameter by the old code.", "mm", "D"),
            Output("allowable_shear", "Allowable shear stress.", "MPa", "τ_p"),
            Output("shear_stress", "Highest shear stress in the existing shaft.", "MPa", "τ"),
            Output("utilisation", "Stress over allowable stress in the existing shaft.", "1", "u"),
            Output("basic_shear", "Allowable shear stress without a keyway.", "MPa", "τ_p0", True),
            Output("allowable_normal", "Allowable normal stress of the code.", "MPa", "σ_p", True),
            Output("inside_diameter", "Inside diameter that belongs to the outside diameter.", "mm", "D_i", True),
            Output("factored_torque", "Torque with its factor.", "N*m", "T_K", True),
            Output("factored_moment", "Bending moment with its factor.", "N*m", "M_K", True),
            Output("column_factor", "Column factor for the compressed shaft.", "1", "α", True),
        ),
        formulas=(
            "τ_p = min(0.30·R_e, 0.18·R_m), times 0.75 with a keyway; σ_p = 2·τ_p",
            "D³ = 16/[π·τ_p·(1 − B⁴)]·√{(K_s·T)² + [K_m·M + α·F·D·(1 + B²)/8]²}",
            "k = D·√(1 + B²)/4",
            "α = 1/(1 − 0.0044·L/k) for L/k ≤ 115, α = R_e·(L/k)²/(C·π²·E) above, C = 1 (hinged) or 2.25 (fixed)",
        ),
        assumptions=(
            "Highest shear stress theory, as in the code: the shaft fails by its largest shear stress.",
            "The bending moment turns with respect to the shaft; the factors of the rotating shaft apply.",
        ),
        limitations=(
            "The code was withdrawn in 1954. It does not check bending fatigue with notch, size and surface. Use the result for reference only.",
            "The factors for a stationary shaft are not in the source that was read.",
            "At a shoulder or groove that is sharper than a normal keyway, the code gives no allowance.",
        ),
        sources=(MANUAL, WITHDRAWN),
        related=("mechanical/M-2005", "mechanical/M-2007", "mechanical/M-2009"),
        formula=_formula,
    )
)
