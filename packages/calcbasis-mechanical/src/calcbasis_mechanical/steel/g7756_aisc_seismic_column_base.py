"""mechanical/G-7756 — required shear and moment of a column base, AISC 341-22 section D2.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7756"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    plastic = v["yield_strength"] * v["plastic_modulus"] / 1e3
    per_height = plastic / (level * v["story_height"])
    kind, shear, moment = v["column"], v["overstrength_shear"], v["overstrength_moment"]
    out = {}
    if kind == "single_storey_simple":
        part, least = shear or 0.0, 0.0
    else:
        part = 2.0 * v["ry"] * per_height
        out["hinge_shear"] = part
        if shear is not None:
            part = min(part, shear)
        least = 0.0 if kind == "ordinary_system" else 0.7 * per_height
    total = part + v["brace_shear"]
    out |= {"base_shear": max(total, least), "column_shear": part, "least_shear": least}
    if least > total:
        ctx.warn("least_shear_governs", "The least shear of the standard governs the base.")
    if v["base"] == "fixed":
        full = 1.1 * v["ry"] * plastic / level
        part = full
        if moment is not None and v["ductile_base"] == "yes":
            part = min(full, moment)
        elif moment is not None and moment < full:
            ctx.warn(
                "moment_not_reduced",
                "The smaller moment of the frame analysis only counts when a ductile limit state of the base or the foundation governs.",
            )
        out["base_moment"] = part + v["brace_moment"]
        out["hinge_moment"] = full
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column base in a seismic frame: required shear and moment (AISC 341-22)",
        version="1.0.0",
        summary="Least shear and moment that a column base and its anchorage must carry in an earthquake, from the plastic strength of the column, the overstrength seismic load and the braces at the base.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "column base seismic",
            "required shear strength column base",
            "base plate seismic demand",
            "anchor rod seismic design force",
            "2RyFyZ/H",
            "柱脚 抗震",
            "柱脚 剪力 弯矩 美标",
            "AISC 341 D2.6",
            "锚栓 抗震 设计力",
        ),
        inputs=(
            Param(
                "column",
                "general; ordinary_system: column of an ordinary moment frame, ordinary braced frame or another ordinary system, which has no least shear; single_storey_simple: single-storey column with simple connections at both ends.",
                kind="choice",
                choices=("general", "ordinary_system", "single_storey_simple"),
            ),
            Param(
                "base",
                "fixed: designed as a moment connection. pinned: simple connection.",
                kind="choice",
                choices=("fixed", "pinned"),
            ),
            Param(
                "plastic_modulus",
                "Plastic modulus of the column about the axis of bending.",
                unit="cm^3",
                symbol="Z",
                **_POS,
            ),
            Param("yield_strength", "Specified minimum yield stress of the column.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("story_height", "Height of the storey above the base.", unit="m", symbol="H", **_POS),
            Param(
                "overstrength_shear",
                "Column shear from the analysis with the overstrength seismic load. Leave out to use the shear of two plastic hinges.",
                unit="kN",
                symbol="V_o",
                required=False,
                **_POS,
            ),
            Param(
                "overstrength_moment",
                "Moment at the base from the same analysis.",
                unit="kN*m",
                symbol="M_o",
                required=False,
                **_POS,
            ),
            Param(
                "ductile_base",
                "yes when a ductile limit state of the base or the foundation governs the design. Only then may the smaller moment of the analysis be used.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Safe side.",
            ),
            Param(
                "brace_shear",
                "Horizontal part of the required strengths of the brace connections at the base.",
                unit="kN",
                symbol="H_br",
                default=0.0,
                default_reason="No brace at the base.",
                hard_min=0.0,
            ),
            Param(
                "brace_moment",
                "Moment from the brace connections at the base.",
                unit="kN*m",
                symbol="M_br",
                default=0.0,
                default_reason="No brace at the base.",
                hard_min=0.0,
            ),
            Param(
                "design_method",
                "LRFD or ASD. It sets the force level factor α_s, 1.0 or 1.5.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Strength design.",
            ),
        ),
        outputs=(
            Output("base_shear", "Required shear of the column base.", "kN", "V_b"),
            Output("base_moment", "Required moment of a fixed base.", "kN*m", "M_b"),
            Output("column_shear", "Part of the shear from the column.", "kN", "V_c", intermediate=True),
            Output("least_shear", "Least shear of the standard.", "kN", "V_min", intermediate=True),
            Output(
                "hinge_shear", "Shear with a plastic hinge at both ends of the column.", "kN", "V_h", intermediate=True
            ),
            Output("hinge_moment", "Moment of a plastic hinge at the base.", "kN*m", "M_h", intermediate=True),
        ),
        formulas=(
            "V_h = 2·R_y·F_y·Z/(α_s·H), V_c = min(V_h, V_o)",
            "V_min = 0.7·F_y·Z/(α_s·H), 0 for ordinary systems",
            "V_b = max(V_c + H_br, V_min)",
            "M_h = 1.1·R_y·F_y·Z/α_s",
            "M_b = M_h + M_br; ductile base: M_b = min(M_h, M_o) + M_br",
            "single storey, simple connections: V_b = V_o + H_br",
        ),
        assumptions=(
            "The storey above the base sets the height.",
            "All forces act in the plane of bending of the column.",
        ),
        limitations=(
            "The axial force has its own rule: the sum of the vertical forces at the base, at least the overstrength axial load and the force for the splices.",
            "The strength of the base plate, the anchor rods, the weld and the concrete needs its own check.",
            "The least shear may be lower when a nonlinear analysis shows it. That is not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections D2.6b and D2.6c",
                note="Required shear and flexural strength of column bases and the exceptions. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7755",
            "mechanical/G-6306",
            "mechanical/G-7687",
        ),
        formula=_formula,
    )
)
