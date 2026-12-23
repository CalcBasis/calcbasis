"""mechanical/M-4304 — geometry factor J for bending of external spur gears."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._agma import SHIGLEY
from ._drive import whole
from .m4202_tooth_bending import LEWIS, _least, _Outline

CALC_ID = "mechanical/M-4304"
VANDERPLAATS = Source(
    title="Vanderplaats, G. N.; Chen, X.; Zhang, N.: Gear Optimization (NASA Contractor Report 4201)",
    publisher="NASA, 1988",
    license_status="public_domain",
    section="spur gear program, equations 43 to 49",
    url="https://ntrs.nasa.gov/api/citations/19890004422/downloads/19890004422.pdf",
    note="J of external spur gears after Mitchiner and Mabie. Its form factor is printed with a plus sign between the bending and "
    "the pressing part; the minus sign follows from the forces and reproduces the chart of the textbook.",
)


def _tooth(v, teeth: int, shift: float) -> _Outline:
    """Tooth outline with the module 1, thinned evenly on both flanks for the backlash."""
    rack = {
        "pressure_angle": v["pressure_angle"],
        "profile_shift": shift,
        "dedendum_coefficient": v["dedendum_coefficient"],
        "root_radius_coefficient": v["root_radius_coefficient"],
    }
    tooth = _Outline(rack, teeth, CALC_ID)
    tooth.half_base -= v["tooth_thinning"] / 2.0 / tooth.r
    tooth.side += v["tooth_thinning"] / 2.0
    return tooth


def _root_section(tooth: _Outline, slope: float) -> tuple[float, float, float]:
    """(chord, bending lever, load angle) of the weakest section of the root curve; slope as in mechanical/M-4202."""
    load_angle = slope - tooth.half_base
    height = tooth.base / math.cos(load_angle)

    def strength(psi: float) -> float:
        half, level = tooth.root(psi)
        return half**2 / (height - level) if height - level > 1e-9 else math.inf

    half, level = tooth.root(_least(strength, tooth.alpha, math.pi / 2.0)[0])
    return 2.0 * half, height - level, load_angle


def _factor(v, tooth: _Outline, slope: float, shift: float) -> dict[str, float]:
    if slope <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest point of single tooth contact lies below the base circle.",
            hint="Use load_position tip, or more teeth.",
        )
    chord, lever, load_angle = _root_section(tooth, slope)
    phi = tooth.alpha
    turn = math.cos(load_angle) / math.cos(phi)
    form = 1.0 / (turn * (6.0 * lever / chord**2 - math.tan(load_angle) / chord))
    depth = v["dedendum_coefficient"] - shift - tooth.rho
    radius = tooth.rho + depth**2 / (tooth.r + depth)
    a, b, c = 0.34 - 0.4583662 * phi, 0.316 - 0.4583662 * phi, 0.290 + 0.4583662 * phi
    peak = a + (chord / radius) ** b * (chord / lever) ** c
    if peak < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tool cuts so deep into the foot of the teeth that the stress correction falls below 1.",
            hint="Take more teeth, a larger pressure angle or a pinion_shift that is less negative.",
        )
    return {"geometry_factor": form / peak, "form_factor": form, "stress_correction": peak, "fillet_radius": radius}


def _formula(v, ctx):
    teeth = [whole(CALC_ID, v[f"{name}_teeth"], f"{name}_teeth", 8) for name in ("pinion", "gear")]
    if teeth[1] < teeth[0]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gear has {teeth[1]} teeth and the pinion {teeth[0]}.",
            hint="Name the smaller wheel the pinion.",
        )
    shifts = (v["pinion_shift"], -v["pinion_shift"])
    wheels = [_tooth(v, z, x) for z, x in zip(teeth, shifts, strict=True)]
    tips = [w.r + v["addendum_coefficient"] + x for w, x in zip(wheels, shifts, strict=True)]
    slopes = []
    for name, wheel, tip in zip(("pinion", "gear"), wheels, tips, strict=True):
        if tip <= wheel.base or wheel.flank(tip)[0] <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the {name} tooth comes to a point below its tip circle.",
                hint="Give a smaller pinion_shift or addendum_coefficient.",
            )
        slopes.append(math.sqrt((tip / wheel.base) ** 2 - 1.0))
    phi = wheels[0].alpha
    line = sum(w.base * s for w, s in zip(wheels, slopes, strict=True)) - (wheels[0].r + wheels[1].r) * math.sin(phi)
    ratio = line / (math.pi * math.cos(phi))
    if not 1.0 <= ratio < 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the contact ratio is {ratio:.4g}.",
            hint="The method needs a contact ratio from 1 to below 2. Check the numbers of teeth and the addendum.",
        )
    out = {"contact_ratio": ratio}
    for name, wheel, slope, shift in zip(("pinion", "gear"), wheels, slopes, shifts, strict=True):
        if v["load_position"] == "single_contact":
            slope -= (ratio - 1.0) * 2.0 * math.pi / wheel.teeth
        out |= {f"{name}_{key}": value for key, value in _factor(v, wheel, slope, shift).items()}
        straight = wheel.depth + wheel.rho * math.sin(phi)
        if straight > wheel.r * math.sin(phi) ** 2 * (1.0 + 1e-9):
            ctx.warn(
                f"undercut_{name}", f"The tool cuts into the foot of the {name} teeth; the weaker tooth is counted."
            )
    return out


def _wheel(key: str, unit: str, symbol: str, text: str) -> tuple[Output, ...]:
    return tuple(Output(f"{w}_{key}", text.format(w), unit, f"{symbol}{w[0].upper()}") for w in ("pinion", "gear"))


register(
    Calculation(
        id=CALC_ID,
        name="Bending geometry factor J of spur gears",
        version="1.0.0",
        summary="Geometry factor J of an external spur gear pair for the AGMA bending stress, calculated from the real tooth outline "
        "with the Dolan and Broghamer stress correction, for the load at the tip or at the highest point of single tooth contact.",
        keywords=(
            "geometry factor J",
            "AGMA J factor",
            "bending strength geometry factor",
            "spur gear J factor",
            "AGMA 908",
            "Dolan Broghamer",
            "highest point of single tooth contact",
            "弯曲几何系数 J",
            "J 系数",
            "AGMA 齿形系数",
            "直齿轮几何系数",
            "单对齿啮合最高点",
        ),
        inputs=(
            Param("pinion_teeth", "Teeth of the pinion.", symbol="z_P", hard_min=8.0, hard_max=1000.0),
            Param("gear_teeth", "Teeth of the gear.", symbol="z_G", hard_min=8.0, hard_max=1000.0),
            Param(
                "load_position",
                "single_contact: at the highest point where one pair of teeth carries alone, for accurate gears; tip: the whole load "
                "at the tip, for gears of ordinary accuracy.",
                kind="choice",
                choices=("single_contact", "tip"),
                default="single_contact",
                default_reason="accurate gears share the load near the tip",
            ),
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="φ",
                default=20.0,
                default_reason="standard tooth form",
                hard_min=14.0,
                hard_max=30.0,
            ),
            Param(
                "addendum_coefficient",
                "Addendum over the module.",
                symbol="a*",
                default=1.0,
                default_reason="full depth teeth",
                hard_min=0.6,
                hard_max=1.3,
            ),
            Param(
                "dedendum_coefficient",
                "Dedendum of the rack tool over the module.",
                symbol="b*",
                default=1.4,
                default_reason="tool of the chart in the textbook, whole depth 2.4",
                hard_min=1.0,
                hard_max=1.6,
            ),
            Param(
                "root_radius_coefficient",
                "Rounding at the tip of the rack tool over the module.",
                symbol="r_T*",
                default=0.35,
                default_reason="tool of the chart in the textbook",
                hard_min=0.05,
                hard_max=0.5,
            ),
            Param(
                "pinion_shift",
                "Profile shift of the pinion over the module; the gear gets the same with the other sign.",
                symbol="x_P",
                default=0.0,
                default_reason="equal addendum",
                hard_min=-0.6,
                hard_max=0.6,
            ),
            Param(
                "tooth_thinning",
                "Thinning of each tooth for the backlash, on the pitch circle, over the module.",
                symbol="Δs*",
                default=0.024,
                default_reason="reproduces the chart in the textbook",
                hard_min=0.0,
                hard_max=0.1,
            ),
        ),
        outputs=(
            *_wheel("geometry_factor", "1", "J_", "Geometry factor of the {}."),
            *_wheel("form_factor", "1", "Y_", "Form factor of the {} from the tooth outline."),
            *_wheel("stress_correction", "1", "K_f", "Stress correction of the {} root."),
            *_wheel("fillet_radius", "1", "r_f", "Smallest root radius of the {} over the module."),
            Output("contact_ratio", "Contact ratio.", "1", "m_p"),
        ),
        formulas=(
            "J = Y/(K_f·m_N), m_N = 1 for spur gears",
            "Y = 1/{cos φ_L/cos φ·[6·h/t² − tan φ_L/t]}",
            "K_f = H + (t/r_f)^L·(t/h)^M",
            "H = 0.34 − 0.4583662·φ, L = 0.316 − 0.4583662·φ, M = 0.290 + 0.4583662·φ (φ in rad)",
            "r_f = r_T + (b − r_T)²/(z/2 + b − r_T), b = b* ∓ x_P (all over the module)",
            "tan φ_W = √(r_a² − r_b²)/r_b, single contact: less (m_p − 1)·2·π/z",
            "m_p = [√(r_aP² − r_bP²) + √(r_aG² − r_bG²) − (r_P + r_G)·sin φ]/(π·cos φ)",
            "t, h: thickness and lever at the section of the root curve with the smallest t²/h",
        ),
        assumptions=(
            "External spur gears at the standard centre distance, both cut by the same rack-shaped tool.",
            "The thinning for the backlash is the same on both wheels.",
        ),
        limitations=(
            "Helical gears need the charts of the textbook or AGMA 908; that standard was not read.",
            "The result agrees with the textbook chart (figure 14-6) within about 1 % of the values read there.",
            "Shaper-cut and internal gears have another root curve and are not covered.",
        ),
        sources=(SHIGLEY, VANDERPLAATS, LEWIS),
        related=("mechanical/M-4302", "mechanical/M-4202", "mechanical/M-4303", "mechanical/M-4309"),
        formula=_formula,
    )
)
