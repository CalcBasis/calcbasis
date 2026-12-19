"""mechanical/G-3212 — GB 50017 beam end supports and lateral bracing of the compression flange."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g4407_gb_column_bracing_force import bracing_force

CALC_ID = "mechanical/G-3212"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="6.2.5, 6.2.6; bracing forces of 7.5.1, expressions (7.5.1-1) to (7.5.1-3)",
    note="Beam supports must prevent twist of the end section. For a simply supported beam connected to the "
    "adjacent members by its web only, the distance between lateral supports used in the stability check is "
    "1.2 times the actual distance. A lateral brace that shortens the free length of the compression flange is "
    "designed for the bracing force of a column brace, with the compression flange treated as the "
    "axially loaded member (the commentary refers to clause 7.5.1). Taking the flange force as the flange "
    "area times its stress is this calculation's reading of that rule. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

ARRANGEMENTS = ("single_brace", "multiple_braces")


def _formula(v, ctx):
    factor = 1.2 if v["end_connection"] == "web_only" else 1.0
    force = v["flange_area"] * v["flange_stress"] * 1e-3  # kN
    kind = v["arrangement"]
    if kind == "multiple_braces" and v["brace_count"] is None:
        raise CalcError(
            "invalid_value",
            "The number of braces along the beam is needed for this arrangement.",
            hint="Enter brace_count, the number of braced points between the supports.",
        )
    if kind == "single_brace" and v["brace_position"] >= 1.0:
        raise CalcError(
            "out_of_scope",
            "The brace position has to be between the two supports.",
            hint="Enter brace_position as a fraction between 0 and 1, for example 0.5 for midspan.",
        )
    brace = bracing_force(kind, force, v["brace_position"], v["brace_count"] or 1, 1)
    if factor > 1.0:
        ctx.warn("web_only_connection", "Web-only end connection: the lateral support distance is taken 1.2 times.")
    return {
        "design_spacing": factor * v["support_spacing"],
        "spacing_factor": factor,
        "flange_force": force,
        "bracing_force": brace,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam end restraint and lateral bracing force (GB 50017)",
        version="1.0.0",
        summary=(
            "Two detailing rules for beam stability in GB 50017: the 1.2 factor on the lateral support distance "
            "of a simply supported beam connected by its web only (clause 6.2.5), and the force for which a "
            "lateral brace of the compression flange is designed, with the flange treated as a column "
            "(clause 6.2.6 with 7.5.1)."
        ),
        keywords=(
            "GB 50017 beam lateral bracing force",
            "compression flange lateral support force",
            "beam end torsional restraint web connection",
            "lateral support spacing 1.2 factor",
            "梁侧向支撑力",
            "梁受压翼缘侧向支承",
            "梁端扭转约束 腹板连接",
            "侧向支承点距离 1.2 倍",
        ),
        inputs=(
            Param(
                "end_connection",
                "torsionally_restrained (end section held against twist) or web_only (simply supported beam "
                "connected through its web only).",
                kind="choice",
                choices=("torsionally_restrained", "web_only"),
            ),
            Param(
                "support_spacing",
                "Actual distance between lateral supports of the compression flange.",
                unit="mm",
                symbol="l_1",
                **_POS,
            ),
            Param("flange_area", "Area of the compression flange.", unit="mm**2", symbol="A_f", **_POS),
            Param(
                "flange_stress",
                "Largest design compressive stress in that flange.",
                unit="MPa",
                symbol="σ_f",
                **_POS,
            ),
            Param(
                "arrangement",
                "single_brace: one brace in the span; multiple_braces: m braces at about equal spacing.",
                kind="choice",
                choices=ARRANGEMENTS,
            ),
            Param(
                "brace_position",
                "Position of a single brace as a fraction α of the span from one support.",
                symbol="α",
                default=0.5,
                default_reason="a brace at midspan",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "brace_count",
                "Number m of braces along the span.",
                symbol="m",
                required=False,
                whole=True,
                hard_min=1,
                hard_max=50,
            ),
        ),
        outputs=(
            Output("bracing_force", "Force for which each lateral brace is designed.", "kN", "F_b"),
            Output("design_spacing", "Lateral support distance to use in the beam stability check.", "mm", "l_1d"),
            Output("flange_force", "Compression flange force N = A_f·σ_f.", "kN", "N", intermediate=True),
            Output("spacing_factor", "1.2 for a web-only end connection, otherwise 1.0.", "1", "k", intermediate=True),
        ),
        formulas=(
            "l_1d = 1.2·l_1 for a web-only end connection",
            "N = A_f·σ_f",
            "single brace: F_b = N/(240·α·(1 − α))",
            "m braces: F_b = N/(42·√(m + 1))",
        ),
        assumptions=("The compression flange force is the flange area times its largest design stress.",),
        limitations=(
            "Braces must be attached to the compression flange.",
            "A brace that also carries other forces is designed for both, as clause 7.5.1 describes (G-4407).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4407", "mechanical/G-3204", "mechanical/G-3205"),
        formula=_formula,
    )
)
