"""mechanical/G-8504 — slenderness and width-to-thickness limits of braces and of the beams of eccentrically braced
frames, GB/T 50011-2010 clauses 8.4.1, 8.5.1 and 8.5.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8504"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
GRADES = ("1", "2", "3", "4")
# Table 8.4.1, seismic grades 1 to 4, for f_ay = 235 MPa.
LIMITS = {
    "flange_ratio": (8.0, 9.0, 10.0, 13.0),
    "web_ratio": (25.0, 26.0, 27.0, 33.0),
    "wall_ratio": (18.0, 20.0, 25.0, 30.0),
    "tube_ratio": (38.0, 40.0, 40.0, 42.0),
}
PARTS = {"i_section": ("flange_ratio", "web_ratio"), "box": ("wall_ratio",), "circular": ("tube_ratio",)}

GB_50011 = Source(
    title="GB/T 50011-2010 (2024 edition), Standard for seismic design of buildings (建筑抗震设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.4.1 and table 8.4.1; 8.5.1 and table 8.5.1; 8.5.2",
    note="Central braces: slenderness up to 120·√(235/f_ay) as compression members and 180 as tension members, which "
    "only grade 4 allows; width-to-thickness limits by seismic grade. Eccentrically braced frames: limits for the "
    "beam and the slenderness of the brace. The copy marks 8.4.1 and 8.5.1 as no longer mandatory since 2022-01-01, "
    "when the general code GB 55002-2021 took over; the values stay part of this standard. Method cited; text not "
    "reproduced. Read from a public online copy with the table images on 2026-12-22.",
)


def _need(v, name, why):
    if v[name] is None:
        raise CalcError("missing_input", f"{why} needs {name}.", hint=f"Enter {name}.")
    return v[name]


def _formula(v, ctx):
    ratio = 235.0 / v["yield_strength"]
    root = math.sqrt(ratio)
    out = {}
    checks = []

    def check(name, value, limit):
        out[f"{name}_limit"] = limit
        checks.append(value / limit)

    member = v["member"]
    tension = v["design_as"] == "tension"
    if tension and (member != "central_brace" or v["seismic_grade"] != "4"):
        raise CalcError(
            "out_of_scope",
            "Only central braces of seismic grade 4 may be designed as tension members.",
            hint="Design the brace for compression, with a slenderness of at most 120·√(235/f_ay).",
        )
    if member != "eccentric_frame_beam":
        slenderness = _need(v, "slenderness", "A brace")
        check("slenderness", slenderness, 180.0 if tension else 120.0 * root)
    if member == "central_brace":
        grade = GRADES.index(v["seismic_grade"])
        if v["section"] is None:
            raise CalcError("missing_input", "A central brace needs section.", hint="Choose its section shape.")
        for name in PARTS[v["section"]]:
            value = _need(v, name, "This section")
            check(name, value, LIMITS[name][grade] * (ratio if name == "tube_ratio" else root))
    elif member == "eccentric_frame_beam":
        n = v["axial_ratio"]
        check("flange_ratio", _need(v, "flange_ratio", "The beam"), 8.0 * root)
        web = 90.0 * (1.0 - 1.65 * n) if n <= 0.14 else 33.0 * (2.3 - n)
        check("web_ratio", _need(v, "web_ratio", "The beam"), web * root)
        if v["yield_strength"] > 345.0:
            ctx.warn("link_steel", "8.5.1 limits the yield strength of the link to 345 MPa.")
    else:
        ctx.warn(
            "plates_not_checked",
            "The plates of a brace in an eccentrically braced frame follow the elastic limits of GB 50017, "
            "which are not checked here.",
        )
    out["utilization"] = max(checks)
    if out["utilization"] > 1.0:
        ctx.warn("limit_exceeded", f"A limit is exceeded: ratio {out['utilization']:.3f}.")
    return out


def _ratio(name, description, symbol):
    return Param(name, description, unit="1", symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Brace slenderness and width-to-thickness limits, seismic (GB 50011)",
        version="1.0.0",
        summary="Seismic detailing limits of the Chinese standard GB/T 50011 for steel braces: slenderness and "
        "width-to-thickness ratios of central braces by seismic grade, and the limits for the beam and the brace of "
        "eccentrically braced frames.",
        keywords=(
            "brace slenderness limit",
            "width-to-thickness ratio brace",
            "seismic grade brace GB 50011",
            "concentrically braced frame detailing",
            "eccentrically braced frame beam web limit",
            "支撑长细比",
            "支撑板件宽厚比",
            "中心支撑抗震构造",
        ),
        inputs=(
            Param(
                "member",
                "Brace of a concentrically braced frame, or the beam or brace of an eccentrically braced frame.",
                kind="choice",
                choices=("central_brace", "eccentric_frame_beam", "eccentric_brace"),
            ),
            Param("seismic_grade", "Seismic grade of the frame, 1 is the strictest.", kind="choice", choices=GRADES),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="f_ay", **_POS),
            Param(
                "design_as",
                "Brace designed for compression, or as a tension-only brace.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="Grades 1 to 3 do not allow tension-only braces.",
            ),
            Param(
                "section",
                "Section of a central brace.",
                kind="choice",
                choices=tuple(PARTS),
                required=False,
            ),
            _ratio("slenderness", "Largest slenderness of the brace.", "λ"),
            _ratio("flange_ratio", "Outstanding flange width over flange thickness.", "b/t_f"),
            _ratio("web_ratio", "Clear web depth over web thickness.", "h_0/t_w"),
            _ratio("wall_ratio", "Clear width over thickness of a box wall.", "b_0/t"),
            _ratio("tube_ratio", "Outside diameter over wall thickness.", "D/t"),
            Param(
                "axial_ratio",
                "Beam only: axial force over A·f, with the design strength f.",
                unit="1",
                symbol="N/Af",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="Beam without axial force.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of value to limit; up to 1 passes.", "1", "U"),
            Output("slenderness_limit", "Slenderness limit.", "1", "λ_lim"),
            Output("flange_ratio_limit", "Limit of the flange ratio.", "1", "(b/t_f)_lim"),
            Output("web_ratio_limit", "Limit of the web ratio.", "1", "(h_0/t_w)_lim"),
            Output("wall_ratio_limit", "Limit of the box wall ratio.", "1", "(b_0/t)_lim"),
            Output("tube_ratio_limit", "Limit of the diameter ratio.", "1", "(D/t)_lim"),
        ),
        formulas=(
            "λ ≤ 120·√(235/f_ay); tension-only, grade 4: λ ≤ 180",
            "b/t ≤ k·√(235/f_ay), k from the table by seismic grade",
            "D/t ≤ k·235/f_ay",
            "Beam web: h_0/t_w ≤ 90·(1 − 1.65·N/(A·f))·√(235/f_ay)",
            "Beam web, N/(A·f) > 0.14: 33·(2.3 − N/(A·f))·√(235/f_ay)",
        ),
        assumptions=(
            "The seismic grade is known from the building height and the seismic intensity.",
            "The limits for the beam apply to the link and to the rest of the beam in the same span.",
        ),
        limitations=(
            "Strength and stability of the brace are not checked; see G-8505 and G-8506.",
            "Relaxations for frames in mixed systems and connection detailing are not covered.",
        ),
        sources=(GB_50011,),
        related=("mechanical/G-8505", "mechanical/G-8506"),
        formula=_formula,
    )
)
