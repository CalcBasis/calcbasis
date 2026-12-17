"""mechanical/V-2010 — required shell thickness for the same duty by six pressure vessel codes."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2002_cylinder_thickness import CORROSION, INSIDE_DIAMETER, OUTSIDE_DIAMETER, PRESSURE
from .v2005_div2_cylinder_sphere import SHAPE, design_diameter, exponential_thickness, linear_thickness

CALC_ID = "mechanical/V-2010"

SOURCE = Source(
    title="Shell formulas of ASME VIII-1 (UG-27), ASME VIII-2 (4.3.3, 4.3.5), EN 13445-3 (7.4), GB/T 150.3 "
    "(chapter 3), AD 2000 B 1 and PD 5500 (3.5.1)",
    license_status="method_cited",
    note="Each thickness is computed with the formula of the code-specific calculation (V-2002, V-2003 and V-2005 "
    "to V-2009), whose source notes say what each formula was checked against; none of the code texts were read. "
    "All linear formulas have the form e = P·D_i/(m·f − a·P), with m = 2 for a cylinder and 4 for a sphere, and "
    "a = 1.2 (cylinder) or 0.4 (sphere) in ASME VIII-1, 1 in EN 13445-3, GB/T 150.3 and AD 2000, and 1 (cylinder) "
    "or 1.2 (sphere) in PD 5500; ASME VIII-2 uses e = (D_i/2)·(exp(P/f) − 1) with half the exponent for a sphere. "
    "The comparison is this project's own arrangement, not part of any code.",
)

# key: (label, symbol, linear a for (cylinder, sphere) or None for the exponential form)
CODES = {
    "asme_div1": ("ASME VIII-1", "t_D1", (1.2, 0.4)),
    "asme_div2": ("ASME VIII-2", "t_D2", None),
    "en13445": ("EN 13445-3", "t_EN", (1.0, 1.0)),
    "gb150": ("GB/T 150.3", "t_GB", (1.0, 1.0)),
    "ad2000": ("AD 2000 B 1", "t_AD", (1.0, 1.0)),
    "pd5500": ("PD 5500", "t_PD", (1.0, 1.2)),
}


def _stress(key: str) -> Param:
    label = CODES[key][0]
    return Param(
        f"stress_{key}",
        f"Allowable (design) stress of the material at design temperature by {label}; leave out to skip this code.",
        unit="MPa",
        symbol=f"f_{CODES[key][1][2:]}",
        required=False,
        hard_min=0.0,
        hard_min_exclusive=True,
    )


JOINT = Param(
    "joint_efficiency",
    "Weld joint efficiency or joint factor, applied in every code except PD 5500 (which has none).",
    unit="1",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)

THINNEST = Output("thinnest", "Smallest required thickness among the codes compared.", "mm", "t_min")
THICKEST = Output("thickest", "Largest required thickness among the codes compared.", "mm", "t_max")
SPREAD = Output("spread", "Largest over smallest required thickness, less one.", "percent", "Δ")


def code_thickness(key: str, p: float, f: float, d: float, inside: bool, sphere: bool) -> tuple[float | None, str]:
    """Required thickness by one code, or (None, reason) when the duty is outside that code's formula."""
    a = CODES[key][2]
    if a is None:
        return exponential_thickness(p, f, d, inside, sphere), ""
    m = 4.0 if sphere else 2.0
    denominator = m * f - a[sphere] * p if inside else m * f + (2.0 - a[sphere]) * p
    if denominator <= 0.0:
        return None, "the pressure is too high for the formula"
    e = linear_thickness(p, f, d, inside, m, a[sphere], CALC_ID)
    outer = d + 2.0 * e if inside else d
    if key == "asme_div1" and p > (0.665 if sphere else 0.385) * f + 1.0e-9:
        return None, f"P is above {'0.665' if sphere else '0.385'}·S·E"
    if key == "gb150" and p > (0.6 if sphere else 0.4) * f + 1.0e-9:
        return None, f"p is above {'0.6' if sphere else '0.4'}·[σ]·φ"
    if key == "en13445" and e / outer > 0.16 + 1.0e-9:
        return None, "e/D_e is above 0.16"
    if key == "ad2000" and outer / (outer - 2.0 * e) > 1.2 + 1.0e-9:
        return None, "D_a/D_i is above 1.2"
    return e, ""


def _formula(v, ctx):
    p = v["design_pressure"]
    sphere = v["shape"] == "sphere"
    inside, d = design_diameter(v, CALC_ID)
    out: dict = {}
    for key, (label, _symbol, _a) in CODES.items():
        stress = v.get(f"stress_{key}")
        if stress is None:
            continue
        f = stress * (1.0 if key == "pd5500" else v["joint_efficiency"])
        e, reason = code_thickness(key, p, f, d, inside, sphere)
        if e is None:
            ctx.warn("code_formula_not_applicable", f"{label} is left out: {reason}.")
            continue
        out[f"thickness_{key}"] = e
    if len(out) < 2:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: fewer than two codes can be compared.",
            hint="Give the allowable stress for at least two codes whose formulas cover this duty.",
        )
    low, high = min(out.values()), max(out.values())
    out["thinnest"] = low
    out["thickest"] = high
    out["spread"] = (high / low - 1.0) * 100.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shell thickness by six pressure vessel codes compared",
        version="1.0.0",
        summary=(
            "Required thickness of a cylindrical or spherical shell under the same internal pressure by ASME "
            "VIII-1, ASME VIII-2, EN 13445-3, GB/T 150.3, AD 2000 and PD 5500, each with its own allowable stress."
        ),
        keywords=(
            "code comparison",
            "ASME vs EN 13445",
            "wall thickness comparison",
            "ASME EN GB AD PD 5500",
            "pressure vessel codes",
            "规范壁厚对比",
            "各国规范比较",
            "压力容器规范对比",
        ),
        inputs=(
            SHAPE,
            PRESSURE,
            INSIDE_DIAMETER,
            OUTSIDE_DIAMETER,
            JOINT,
            CORROSION,
            *(_stress(key) for key in CODES),
        ),
        outputs=(
            *(
                Output(
                    f"thickness_{key}",
                    f"Required thickness by {label}, without corrosion allowance.",
                    "mm",
                    symbol,
                )
                for key, (label, symbol, _a) in CODES.items()
            ),
            THINNEST,
            THICKEST,
            SPREAD,
        ),
        formulas=(
            "e = P·D_i/(m·f·E − a·P), m = 2 (cylinder) or 4 (sphere), a by code",
            "t = (D_i/2)·(exp(P/(S·E)) − 1) for ASME VIII-2, half the exponent for a sphere",
            "Δ = t_max/t_min − 1",
        ),
        assumptions=(
            "Internal pressure only; with the inside diameter given, the corrosion allowance is added to the bore.",
            "The same joint factor applies in every code except PD 5500, which has none.",
        ),
        limitations=(
            "The allowable stress of each code must be entered; the codes derive it differently, and that is "
            "where most of the difference in thickness comes from.",
            "A code whose formula does not cover the duty is left out with a note; minimum thicknesses, "
            "under-tolerances and test conditions are not compared.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-2002", "mechanical/V-2005", "mechanical/V-2006", "mechanical/V-2007"),
        formula=_formula,
    )
)
