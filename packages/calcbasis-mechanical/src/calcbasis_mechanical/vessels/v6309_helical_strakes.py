"""mechanical/V-6309 — helical strakes against vortex shedding: size, length and added wind force."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6309"

STRAKES = Source(
    title="Scruton, C. and Walshe, D. E., A means for avoiding wind-excited oscillations of structures with "
    "circular or nearly circular cross-section (NPL, 1957); ASME STS-1 Steel Stacks, aerodynamic methods",
    license_status="public_domain_theory",
    note="Three rectangular strakes wound as helices at 120° with a radial height of about 0.1·D (0.09 to 0.12) and "
    "a pitch of about 5·D, fitted over the top third of the height, break up the coherence of vortex "
    "shedding. The straked length catches more wind: a drag coefficient of about 1.2 to 1.4 on the bare "
    "diameter is commonly used, against 0.6 to 0.7 for a smooth cylinder. Neither document was read; on "
    "2026-12-22 the proportions (three strakes at 120°, 0.1·D, 5·D, top third) and the drag coefficients 1.4 "
    "and 0.7 were found in an article of a stack designer (MECA Enterprises). The drag coefficient is an "
    "input. The lengths are geometry.",
)


def _formula(v, ctx):
    diameter, height = v["outside_diameter"], v["height"]
    strake_height = v["height_ratio"] * diameter
    pitch = v["pitch_ratio"] * diameter
    covered = v["covered_fraction"] * height
    starts = v["starts"]
    turns = covered / pitch
    per_turn = math.hypot(math.pi * diameter, pitch)
    each = turns * per_turn
    out = {
        "strake_height": strake_height,
        "strake_pitch": pitch,
        "covered_length": covered,
        "strake_length_each": each,
        "strake_length_total": starts * each,
        "turns": turns,
        "helix_angle": math.degrees(math.atan2(pitch, math.pi * diameter)),
    }
    if turns < 1.0 - 1.0e-9:
        ctx.warn("less_than_one_turn", f"Each strake makes only {turns:.2f} of a turn over the covered length.")
    thickness, density = v["strake_thickness"], v["strake_density"]
    if thickness is not None:
        out["strake_mass"] = starts * each * strake_height * (thickness / 1000.0) * density
    drag, bare = v["straked_drag_coefficient"], v["bare_drag_coefficient"]
    if (drag is None) != (bare is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the wind force ratio needs the drag coefficients of the straked and the bare cylinder.",
            hint="Give both, or leave both out.",
        )
    if drag is not None:
        out["section_force_ratio"] = drag / bare
        out["equivalent_diameter"] = diameter * drag / bare
    return out


def _positive(name: str, text: str, unit: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Helical strakes for vortex shedding: size and length",
        version="1.0.0",
        summary=(
            "Size of helical strakes on a tall vessel or stack: radial height, pitch, covered length, length and "
            "mass of strake plate, and the increase of wind force on the straked length."
        ),
        keywords=(
            "helical strakes",
            "vortex shedding",
            "Scruton strakes",
            "spoilers",
            "stack",
            "破风圈",
            "螺旋扰流板",
            "防涡激振动",
        ),
        inputs=(
            _positive("outside_diameter", "Outside diameter over insulation at the top section.", "m", "D"),
            _positive("height", "Total height of the vessel or stack.", "m", "H"),
            Param(
                "height_ratio",
                "Radial strake height over diameter.",
                unit="1",
                symbol="h/D",
                default=0.1,
                default_reason="Scruton proportion, 0.1·D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.3,
                soft_min=0.09,
                soft_max=0.12,
                range_reason="strakes between 0.09·D and 0.12·D are the tested proportions",
            ),
            Param(
                "pitch_ratio",
                "Helix pitch over diameter.",
                unit="1",
                symbol="p/D",
                default=5.0,
                default_reason="Scruton proportion, 5·D",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=4.5,
                soft_max=15.0,
                range_reason="pitches from about 5·D to 15·D have been used; 5·D is the tested value",
            ),
            Param(
                "covered_fraction",
                "Fraction of the height fitted with strakes, measured from the top.",
                unit="1",
                symbol="f",
                default=1.0 / 3.0,
                default_reason="top third of the height",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "starts",
                "Number of strakes.",
                unit="1",
                symbol="n",
                whole=True,
                default=3,
                default_reason="three-start helix at 120°",
                hard_min=1.0,
                hard_max=6.0,
            ),
            _positive(
                "strake_thickness", "Strake plate thickness (optional, for the mass).", "mm", "t", required=False
            ),
            _positive(
                "strake_density",
                "Density of the strake plate.",
                "kg/m**3",
                "ρ",
                default=7850.0,
                default_reason="carbon steel",
            ),
            _positive(
                "straked_drag_coefficient",
                "Drag coefficient of the straked length on the bare diameter (optional).",
                "1",
                "C_Ds",
                required=False,
            ),
            _positive(
                "bare_drag_coefficient",
                "Drag coefficient of the bare cylinder (optional).",
                "1",
                "C_D",
                required=False,
            ),
        ),
        outputs=(
            Output("strake_height", "Radial height of the strakes.", "m", "h"),
            Output("strake_pitch", "Helix pitch.", "m", "p"),
            Output("strake_length_total", "Total length of strake plate.", "m", "L_tot"),
            Output("covered_length", "Length fitted with strakes.", "m", "L_c"),
            Output("strake_length_each", "Developed length of one strake.", "m", "L_1"),
            Output("turns", "Turns of each helix.", "1", "N_t"),
            Output("helix_angle", "Helix angle from the circumferential direction.", "deg", "β"),
            Output("strake_mass", "Mass of the strake plate.", "kg", "m_s"),
            Output("section_force_ratio", "Wind force on the straked length over that of the bare length.", "1", "k_w"),
            Output("equivalent_diameter", "Bare diameter giving the same wind force.", "m", "D_e"),
        ),
        formulas=(
            "h = (h/D)·D, p = (p/D)·D, L_c = f·H",
            "L_1 = (L_c/p)·√((π·D)² + p²), L_tot = n·L_1",
            "m_s = L_tot·h·t·ρ",
            "k_w = C_Ds/C_D, D_e = k_w·D",
        ),
        assumptions=(
            "The strakes are thin plates set radially on the outside surface; the developed length is measured "
            "at their root.",
        ),
        limitations=(
            "Strakes lose effect when ladders, platforms or piping disturb them, and at very low damping "
            "(small Scruton number); a damper may then be needed.",
            "Whether strakes are needed follows from the critical wind speed (V-6306) and the response check.",
        ),
        sources=(STRAKES,),
        related=("mechanical/V-6306", "mechanical/V-6304", "mechanical/V-6305"),
        formula=_formula,
    )
)
