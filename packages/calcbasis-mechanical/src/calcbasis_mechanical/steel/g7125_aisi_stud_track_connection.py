"""mechanical/G-7125 — connection of curtain wall studs to their track, AISI S240-20 B3.2.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s240

CALC_ID = "mechanical/G-7125"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
INTERIOR = (0.90, 1.70, 0.75)
OTHER = (0.85, 1.90, 0.70)
TRACK = (0.90, 1.70, 0.80)
JAMB = (0.75, 2.10, 0.65)
DEFLECTION = (0.55, 2.80, 0.45)
COEFFICIENT = {
    "single_interior": 3.70,
    "single_opening_lips": 2.78,
    "single_opening_web": 1.85,
    "toe_to_toe_interior": 7.40,
    "toe_to_toe_opening": 5.55,
    "back_to_back": 7.40,
}


def _limit(name, value, low, high, unit="mm"):
    if not low * 0.999 <= value <= high * 1.001:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {name} = {value:g} {unit}, but the tests cover {low:g} to {high:g} {unit}. "
            "No result is returned.",
            hint="Use the web crippling rules of mechanical/G-7116 or tests.",
        )


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this connection. No result is returned.",
                hint=f"Enter {name}.",
            )


def _fixed(v):
    _need(
        v, "configuration", "stud_thickness", "stud_yield", "web_height", "bend_radius", "track_flange", "track_tensile"
    )
    t, tt, fy, setup = v["stud_thickness"], v["track_thickness"], v["stud_yield"], v["configuration"]
    _limit("stud_thickness", t, 0.88, 1.96)
    _limit("track_thickness", tt, 0.88, 1.96)
    _limit("stud_yield", fy, 228.0, 345.0, "MPa")
    _limit("track_flange", v["track_flange"], 31.8, 60.3)
    if setup == "back_to_back":
        _limit("track_flange", v["track_flange"], 31.8, 31.8)
    single = setup == "single_interior"
    n = v["track_flange"] if single else 32.0
    web = COEFFICIENT[setup] * t**2 * fy
    web *= 1.0 - 0.19 * math.sqrt(v["bend_radius"] / t)
    web *= 1.0 + 0.74 * math.sqrt(n / t)
    web *= 1.0 - 0.019 * math.sqrt(v["web_height"] / t)
    modes = {"stud_strength": (web, INTERIOR if single else OTHER)}
    if single and tt < t:
        modes["track_strength"] = (0.6 * tt * (20.0 * tt + 0.56 * 25.4) * v["track_tensile"], TRACK)
    elif setup == "back_to_back":
        if tt < t:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a track thinner than the jamb studs is not covered. No result is returned.",
                hint="Use a track as thick as the studs.",
            )
        modes["track_strength"] = (15.2 * t**2 * v["track_tensile"], JAMB)
    elif tt < t:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a track thinner than the stud is covered only for single interior studs. No result is returned.",
            hint="Use a track as thick as the stud.",
        )
    return modes, {"bearing_length": n}


def _deflection(v):
    _need(v, "gap", "stud_spacing", "track_yield")
    tt, gap, spacing = v["track_thickness"], v["gap"], v["stud_spacing"]
    _limit("track_thickness", tt, 1.14, 1.81)
    _limit("stud_spacing", spacing, 305.0, 610.0)
    _limit("track_yield", v["track_yield"], 228.0, 345.0, "MPa")
    width = min(0.11 * 25.4**2 * math.sqrt(gap) / tt**1.5 + 5.5 * 25.4, spacing)
    strength = width * tt**2 * v["track_yield"] / (4.0 * gap)
    return {"track_strength": (strength, DEFLECTION)}, {"effective_track_length": width}


def _formula(v, ctx):
    modes, out = (_deflection if v["connection"] == "deflection_track" else _fixed)(v)
    strengths = {name: available(value, v["design_basis"], factors) for name, (value, factors) in modes.items()}
    strength = min(strengths.values())
    out |= {name: value / 1e3 for name, (value, _) in modes.items()}
    use = v["reaction"] * 1e3 / strength
    out |= {"available_strength": strength / 1e3, "utilisation": use}
    if v["connection"] == "deflection_track":
        ctx.warn(
            "stud_web",
            "Check the web crippling of the stud as well, with a bearing length of at most 25.4 mm (mechanical/G-7116).",
        )
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The connection is not strong enough.")
    return out


def _opt(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Stud-to-track connection and deflection track (AISI S240)",
        version="1.0.0",
        summary=(
            "Strength of the end connection of curtain wall studs by AISI S240-20: web crippling of the stud, punching "
            "of the track, and bending of a deflection track with a slip gap."
        ),
        keywords=(
            "stud-to-track connection strength",
            "curtain wall stud web crippling track",
            "deflection track slip gap strength",
            "slotted track head of wall",
            "jamb stud track connection AISI S240",
            "龙骨 导轨 连接 承载力",
            "轻钢龙骨 天地龙骨 滑动槽 AISI S240",
            "墙骨柱 沿顶导轨 腹板压屈",
        ),
        inputs=(
            basis_param(),
            Param(
                "connection",
                "Both flanges screwed to the track, or a deflection track with a gap above the stud.",
                kind="choice",
                choices=("screwed", "deflection_track"),
            ),
            Param("track_thickness", "Design thickness of the track.", unit="mm", symbol="t_t", **_POS),
            Param(
                "configuration",
                "Stud setup: single stud inside the wall, single at an opening with lips or web towards it, two studs toe "
                "to toe inside the wall or at an opening, or back to back.",
                kind="choice",
                choices=tuple(COEFFICIENT),
                required=False,
            ),
            _opt("stud_thickness", "Design thickness of one stud.", "mm", "t"),
            _opt("stud_yield", "Yield strength of the stud.", "MPa", "F_y"),
            _opt("web_height", "Flat depth of the stud web.", "mm", "h"),
            _opt("bend_radius", "Inside bend radius of the stud.", "mm", "R"),
            _opt("track_flange", "Flange width of the track.", "mm", "b_t"),
            _opt("track_tensile", "Tensile strength of the track.", "MPa", "F_ut"),
            _opt("track_yield", "Yield strength of a deflection track.", "MPa", "F_yt"),
            _opt("gap", "Gap between the end of the stud and the web of a deflection track.", "mm", "e"),
            _opt("stud_spacing", "Distance between the studs at a deflection track.", "mm", "S"),
            Param(
                "reaction",
                "Required reaction of the stud across the wall.",
                unit="kN",
                symbol="R_e",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available strength of the connection.", "kN", "P_a"),
            Output("utilisation", "Reaction over the available strength.", "1", "U"),
            Output("stud_strength", "Nominal web crippling strength of the stud or studs.", "kN", "P_nst"),
            Output("track_strength", "Nominal strength of the track.", "kN", "P_nt"),
            Output("effective_track_length", "Length of the deflection track that bends.", "mm", "w_dt"),
            Output("bearing_length", "Bearing length used.", "mm", "N", intermediate=True),
        ),
        formulas=(
            "P_nst = C·t²·F_y·(1 − 0.19·√(R/t))·(1 + 0.74·√(N/t))·(1 − 0.019·√(h/t))",
            "C = 3.70 (single, interior), 2.78 or 1.85 (single, at an opening)",
            "C = 7.40 (two studs), 5.55 (toe to toe at an opening)",
            "P_nt = 0.6·t_t·(20·t_t + 14.2 mm)·F_ut (single interior stud, t_t < t)",
            "P_nt = 15.2·t²·F_ut (back to back, t_t ≥ t)",
            "P_nt = w_dt·t_t²·F_yt/(4·e) (deflection track)",
            "w_dt = 71.0·e^0.5/t_t^1.5 + 139.7 ≤ S, in mm",
            "P_a = min(φ·P_n) or min(P_n/Ω)",
        ),
        assumptions=(
            "Factors for the stud: φ = 0.90, 0.75 (LSD), Ω = 1.70 for a single interior stud, else 0.85, 0.70 and 1.90.",
            "Factors for the track: 0.90, 0.80, 1.70 for a thin track, 0.75, 0.65, 2.10 back to back, and 0.55, 0.45, "
            "2.80 for a deflection track.",
            "N is the flange width of the track for a single interior stud, and 32 mm for the others.",
            "Screws: No. 8 up to 1.146 mm stud thickness, No. 10 up to 1.438 mm, No. 12 above. No. 10 back to back and "
            "at a deflection track.",
        ),
        limitations=(
            "Studs and tracks of 88.9 to 152.4 mm nominal depth and track of 228 to 345 MPa yield strength, as in the tests.",
            "Studs with only one flange screwed to the track follow the web crippling rules of AISI S100.",
            "The fasteners from the track to the structure are a separate check. At a deflection track they are not "
            "farther apart than the studs.",
        ),
        sources=(s240("B3.2.5.1, B3.2.5.2, tables B3.2.5.1-1 to -4 and B3.2.5.2-1"),),
        related=("mechanical/G-7116", "mechanical/G-7114", "mechanical/G-7120", "mechanical/G-7111"),
        formula=_formula,
    )
)
