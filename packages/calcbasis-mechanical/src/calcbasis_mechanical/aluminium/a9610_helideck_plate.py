"""mechanical/A-9610 — aluminium helicopter deck under wheel loads, DNV-OS-E401."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, choice, outside, passes, positive

CALC_ID = "mechanical/A-9610"
GRAVITY = 9.81
LANDING = {"operational": 2.0, "accidental": 3.0}
PLACE = {
    "separate_platform": 1.0,
    "weather_deck": 1.08,
    "longitudinal_strength_deck": 1.17,
    "transverse_strength_deck": 1.5,
}
SUPPORT = {"flexible_girders": 29.0, "rigid_girders": 38.0}


def _formula(v, ctx):
    spacing, span = v["stiffener_spacing"], v["stiffener_span"]
    along, across = v["patch_along"], v["patch_across"]
    if spacing > span * (1.0 + EPS):
        raise outside(CALC_ID, "the stiffeners are further apart than they are long.", "Swap the two directions.")
    if across > spacing * (1.0 + EPS) or along > span * (1.0 + EPS):
        raise outside(
            CALC_ID,
            "the load area is larger than one plate field.",
            "Check the part of the load on one field on its own.",
        )
    vertical = LANDING[v["landing"]] * GRAVITY * v["mass"] / 1.0e3
    pressure = v["wheel_share"] * vertical / (along * across / 1.0e6)
    s, ell, a, b = spacing / 1.0e3, span / 1.0e3, along / 1.0e3, across / 1.0e3
    width = b / s
    aspect = min(1.0, max(0.85, 1.1 - 0.25 * s / ell))
    patch = 1.0 if a >= 1.94 * s else min(1.0, 1.3 - 4.2 / (a / s + 1.8) ** 2)
    moment = 38.0 / (width**2 - 4.7 * width + 6.5)
    strength = v["yield_strength"]
    plate = 62.4 * aspect * PLACE[v["location"]] * sqrt(patch * b * s * pressure) / sqrt(moment * strength)
    length = a / ell
    beam = SUPPORT[v["girder_support"]] / (length**2 - 4.7 * length + 6.5)
    shape = 1.0 if width <= 0.6 else 1.15 - 0.025 * width
    modulus = 1.34e6 * shape * ell * a * b * pressure / (beam * strength)
    out = {
        "plate_thickness": plate,
        "stiffener_modulus": modulus,
        "landing_force": vertical,
        "horizontal_force": 0.2 * vertical,
        "design_pressure": pressure,
        "plate_moment_factor": moment,
        "stiffener_moment_factor": beam,
    }
    uses = []
    if v["thickness"] is not None:
        out["plate_utilization"] = plate / v["thickness"]
        uses.append(out["plate_utilization"])
    if v["section_modulus"] is not None:
        out["stiffener_utilization"] = modulus / v["section_modulus"]
        uses.append(out["stiffener_utilization"])
    if uses:
        passes(ctx, max(uses), "The deck")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium helicopter deck: plate and stiffeners under wheels (DNV-OS-E401)",
        version="1.0.0",
        summary=(
            "Least plate thickness and stiffener section modulus of an aluminium helideck on a ship or offshore unit under "
            "the wheels of a landing helicopter, by DNV-OS-E401 of 2008."
        ),
        keywords=(
            "helideck aluminium plate thickness DNV-OS-E401",
            "helicopter deck stiffener section modulus",
            "helicopter landing force wheel load deck",
            "offshore aluminium helideck design",
            "直升机甲板 铝合金 板厚",
            "直升机平台 起落架 轮压 加劲肋",
            "船舶 海上平台 直升机甲板 铝构件",
        ),
        inputs=(
            positive("mass", "Largest take-off mass of the helicopter.", "kg", "M"),
            choice("landing", "operational (factor 2.0) or accidental (3.0).", *LANDING),
            positive(
                "wheel_share",
                "Share of the landing force on this wheel or wheel group, as when the helicopter stands level.",
                "1",
                "f",
                hard_max=1.0,
            ),
            positive("patch_along", "Load area: length along the stiffeners.", "mm", "a"),
            positive("patch_across", "Load area: width across the stiffeners.", "mm", "b"),
            positive("stiffener_spacing", "Spacing of the stiffeners.", "mm", "s"),
            positive("stiffener_span", "Span of the stiffeners.", "mm", "l"),
            positive(
                "yield_strength",
                "Yield stress of the metal. Near welds take the softened value.",
                "MPa",
                "σ_f",
            ),
            choice(
                "location",
                "Where the deck is.",
                *PLACE,
                default="separate_platform",
                default_reason="A platform on its own supports.",
            ),
            choice(
                "girder_support",
                "flexible_girders, or rigid_girders where the stiffener runs through over stiff girders.",
                *SUPPORT,
                default="flexible_girders",
                default_reason="The safe value of the standard.",
            ),
            positive("thickness", "Thickness of your plate.", "mm", "t", required=False),
            positive(
                "section_modulus", "Section modulus of your stiffener with its plate.", "mm**3", "Z", required=False
            ),
        ),
        outputs=(
            Output("plate_thickness", "Least thickness of the plate.", "mm", "t_min"),
            Output("stiffener_modulus", "Least section modulus of a stiffener.", "mm**3", "Z_min"),
            Output("landing_force", "Vertical landing force of the helicopter.", "kN", "P_v"),
            Output("horizontal_force", "Horizontal part for the supporting structure.", "kN", "P_h"),
            Output("design_pressure", "Pressure on the load area.", "kPa", "p", intermediate=True),
            Output("plate_moment_factor", "Moment factor of the plate.", "1", "m_p", intermediate=True),
            Output("stiffener_moment_factor", "Moment factor of the stiffener.", "1", "m_s", intermediate=True),
            Output("plate_utilization", "Needed over given thickness.", "1", "U_t"),
            Output("stiffener_utilization", "Needed over given section modulus.", "1", "U_Z"),
        ),
        formulas=(
            "P_v = C·g·M, C = 2.0 or 3.0; P_h = 0.2·P_v",
            "p = f·P_v/(a·b)",
            "m_p = 38/((b/s)² − 4.7·b/s + 6.5)",
            "t_min = 62.4·k_a·k_pl·sqrt(k_w·b·s·p)/sqrt(m_p·σ_f), lengths in m, p in kN/m²",
            "k_a = 1.1 − 0.25·s/l, from 0.85 to 1; k_w = 1.3 − 4.2/(a/s + 1.8)², at most 1",
            "m_s = r/((a/l)² − 4.7·a/l + 6.5), r = 29 or 38",
            "Z_min = 1.34·10⁶·k_z·l·a·b·p/(m_s·σ_f), k_z = 1 for b/s ≤ 0.6, else 1.15 − 0.025·b/s",
            "U_t = t_min/t, U_Z = Z_min/Z",
        ),
        assumptions=(
            "Follows the edition of October 2008, which is free to read. DNV has published a newer one.",
            "k_pl = 1.0, 1.08, 1.17 or 1.5 by the location of the deck.",
            "k_z jumps up at b/s = 0.6, as printed. The printed values are the safe ones.",
        ),
        limitations=(
            "Wheels with tyres only. Skids have other formulas.",
            "Girders, supports, wind, sea pressure, motion of the unit and tie-down loads are not covered.",
            "The size of the deck and the safety equipment are not part of this check.",
        ),
        sources=(
            Source(
                title="DNV-OS-E401, Helicopter decks, October 2008",
                publisher="Det Norske Veritas",
                license_status="method_cited",
                section="Chapter 2, section 2 A200 and section 3 A200, A300",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-9602", "mechanical/A-9605", "mechanical/A-5005"),
        formula=_formula,
    )
)
