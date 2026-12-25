"""mechanical/G-7727 — beam of a V- or inverted V-braced frame, AISC 341-22 chapter F."""

from __future__ import annotations

from math import cos, radians, sin

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7727"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    system, lean = v["system"], radians(v["brace_angle"])
    tension, press = v["brace_tension"], v["brace_compression"]
    if system == "SCBF_beam_yielding":
        tension = min(tension, press)
    if system == "BRBF":
        cases = [(tension, press)]
    elif system == "OCBF":
        cases = [(tension, 0.3 * press)]
    else:
        cases = [(tension, press), (tension, 0.3 * press)]
    span, load, point = v["span"], v["gravity_load"], v["gravity_point_load"]
    side = 1.0 if v["arrangement"] == "inverted_v" else -1.0
    gravity = load * span**2 / 8.0 + point * span / 4.0
    rows = []
    for pull, push in cases:
        force = side * (pull - push) * sin(lean)
        rows.append(
            (
                abs(gravity + force * span / 4.0),
                gravity + force * span / 4.0,
                force,
                abs(force + point) / 2.0 + load * span / 2.0,
                (pull + push) * cos(lean) / 2.0,
            )
        )
    worst = max(rows)
    out = {
        "required_moment": worst[0],
        "midspan_moment": worst[1],
        "brace_force": worst[2],
        "required_shear": max(row[3] for row in rows),
        "axial_force": worst[4],
        "largest_axial_force": max(row[4] for row in rows),
        "gravity_moment": gravity,
    }
    if v["yield_strength"] is not None:
        out["needed_modulus"] = worst[0] * 1e3 / (0.9 * v["yield_strength"])
    if system == "SCBF_beam_yielding":
        ctx.warn(
            "beam_only",
            "The reduced tension is only for the beam. Columns and joints need the full expected tension of the brace.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam of a V- or inverted V-braced frame: unbalanced brace force and required strength (AISC 341-22)",
        version="1.0.0",
        summary="Moment, shear and axial force of the beam where two braces meet at its middle, from gravity without the help of the braces and from the braces in tension and after buckling, for special, ordinary and buckling-restrained braced frames.",
        keywords=(
            "chevron braced frame beam AISC 341",
            "V-braced beam unbalanced force",
            "inverted V bracing beam design",
            "SCBF beam post-buckling",
            "OCBF chevron beam 0.3Pn",
            "BRBF chevron beam",
            "人字形支撑 横梁 美标",
            "V形支撑 梁 不平衡力 AISC 341",
            "支撑屈曲后 梁 弯矩",
        ),
        inputs=(
            Param(
                "system",
                "SCBF: special concentrically braced frame. SCBF_beam_yielding: the same with the exception that lets the beam yield a little. OCBF: ordinary frame. BRBF: buckling-restrained braces.",
                kind="choice",
                choices=("SCBF", "SCBF_beam_yielding", "OCBF", "BRBF"),
            ),
            Param(
                "arrangement",
                "inverted_v: the braces come from below, and the buckled pair pulls the beam down. v: the braces come from above.",
                kind="choice",
                choices=("inverted_v", "v"),
            ),
            Param(
                "brace_tension",
                "Tension of one brace. SCBF: expected strength from G-8503. OCBF: force with the overstrength seismic load. BRBF: adjusted strength from G-7718.",
                unit="kN",
                symbol="T",
                **_POS,
            ),
            Param(
                "brace_compression",
                "Compression of the other brace. SCBF: expected strength from G-8503. OCBF: nominal strength P_n. BRBF: adjusted strength from G-7718.",
                unit="kN",
                symbol="C",
                **_POS,
            ),
            Param(
                "brace_angle",
                "Angle of the braces to the horizontal.",
                unit="deg",
                symbol="θ",
                hard_min=10.0,
                hard_max=80.0,
            ),
            Param("span", "Span of the beam between the columns.", unit="m", symbol="L", **_POS),
            Param(
                "gravity_load",
                "Uniform gravity load of the seismic combination.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                default=0.0,
                default_reason="No gravity load.",
            ),
            Param(
                "gravity_point_load",
                "Gravity load at the middle of the beam.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No point load.",
            ),
            Param(
                "yield_strength",
                "Yield stress of the beam, for a first size.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("required_moment", "Largest moment at the middle of the beam.", "kN*m", "M_r"),
            Output("midspan_moment", "The same with its sign. Positive when it sags.", "kN*m", "M"),
            Output(
                "brace_force", "Vertical force of the braces in this case. Positive when it acts downwards.", "kN", "Q"
            ),
            Output("required_shear", "Largest shear of the beam.", "kN", "V_r"),
            Output("axial_force", "Axial force in each half of the beam in this case.", "kN", "N"),
            Output("largest_axial_force", "Largest axial force of all cases.", "kN", "N_max"),
            Output("needed_modulus", "Plastic modulus for the moment alone.", "cm^3", "Z_req"),
            Output("gravity_moment", "Moment from the gravity load.", "kN*m", "M_g", intermediate=True),
        ),
        formulas=(
            "SCBF: cases (T, C) and (T, 0.3·C)",
            "SCBF_beam_yielding: the same with T ≤ C",
            "OCBF: case (T, 0.3·C), BRBF: case (T, C)",
            "Q = ±(T − C)·sin θ, + for the inverted V",
            "M_g = w·L²/8 + P·L/4",
            "M = M_g + Q·L/4, M_r = max |M|",
            "V_r = |Q + P|/2 + w·L/2",
            "N = (T + C)·cos θ/2",
            "Z_req = M_r/(0.9·F_y)",
        ),
        assumptions=(
            "The beam is simply supported between the columns and carries the gravity load without the braces.",
            "The braces meet at the middle of the beam, and their horizontal force goes to both halves in equal parts.",
            "The forces are at the LRFD level.",
        ),
        limitations=(
            "The beam must be checked for moment and axial force together, and it must run through between the columns.",
            "Beams with moment joints at the columns have smaller midspan moments. Use a frame analysis for them.",
            "At least one set of lateral braces is needed where the braces meet. See G-8508 for moderately ductile beams.",
            "Two-storey X-braced frames and eccentric work points are not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections F1.4a, F2.3, F2.4b and F4.4a",
                note="Brace forces for the beam in each system and the exception for beams that may yield. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Moment, shear and axial force of a simply supported beam with the brace forces at its middle.",
            ),
        ),
        related=(
            "mechanical/G-8503",
            "mechanical/G-7718",
            "mechanical/G-8505",
            "mechanical/G-8508",
        ),
        formula=_formula,
    )
)
