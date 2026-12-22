"""mechanical/G-7109 — web crippling of cold-formed beams, IS 801:1975."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._is801 import KSC, NOTE_LOADS, POS, is_801, refuse, yield_param

CALC_ID = "mechanical/G-7109"


def _formula(v, ctx):
    t, h, fy = v["thickness"], v["web_height"], v["yield_strength"] / KSC
    slender, radius = h / t, v["bend_radius"] / t
    if slender > 150.0:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            f"h/t = {slender:.0f} is above 150; the web needs a stiffener or cleat that takes the load.",
            "Provide a means of carrying the load straight into the web.",
        )
    single = v["web_type"] == "single"
    if single and radius > 4.0:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            f"R/t = {radius:.1f} is above 4, for which the code asks for tests.",
            "Use a smaller bend radius or test the section.",
        )
    end = v["position"] == "end"
    if not end and v["edge_distance"] is not None and v["edge_distance"] <= 1.5 * h:
        end = True
        ctx.warn(
            "treated_as_end", "The load is within 1.5 h of the end or of the end bearing, so the end rule is used."
        )
    bearing = min(v["bearing_length"], h) / t
    if bearing * t < v["bearing_length"]:
        ctx.warn("bearing_length_capped", "The bearing length is counted only up to the web height h.")
    area = (t / 10.0) ** 2  # cm²
    k = fy / 2320.0
    if single:
        if end:
            base = 98.0 + 4.20 * bearing - 0.022 * bearing * slender - 0.011 * slender
            steel, bend = (1.33 - 0.33 * k) * k, 1.15 - 0.15 * radius
        else:
            base = 305.0 + 2.30 * bearing - 0.009 * bearing * slender - 0.5 * slender
            steel, bend = (1.22 - 0.22 * k) * k, 1.06 - 0.06 * radius
        bend = min(1.0, bend)
        load = 70.0 * area * base * steel * bend
    else:
        base = 4.44 + 0.558 * math.sqrt(bearing) if end else 6.66 + 1.146 * math.sqrt(bearing)
        steel = bend = 1.0
        load = area * fy * base
    per_web = load * 9.80665 / 1e3
    total = per_web * v["web_count"]
    out = {
        "allowable_load": total,
        "allowable_load_per_web": per_web,
        "web_slenderness": slender,
        "bearing_ratio": bearing,
        "bend_factor": bend,
        "end_rule": 1.0 if end else 0.0,
    }
    if v["load"] is not None:
        out["utilization"] = v["load"] / total
        if out["utilization"] > 1.0:
            ctx.warn("load_exceeded", "The load is above the allowable load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web crippling of cold-formed beams (IS 801)",
        version="1.0.0",
        summary=(
            "Allowable concentrated load or support reaction on the unstiffened web of a cold-formed beam, for single "
            "webs and for I-sections of two channels, by the Indian standard IS 801:1975, which follows the 1968 AISI "
            "specification."
        ),
        keywords=(
            "IS 801 web crippling",
            "cold-formed beam web crippling allowable load",
            "purlin support reaction",
            "bearing length light gauge beam",
            "concentrated load on thin web",
            "back-to-back channels web crippling",
            "冷弯型钢 腹板压屈 支座反力",
            "IS 801 腹板局部承压",
        ),
        inputs=(
            Param(
                "web_type",
                "single: one web, such as a channel, Z or hat. restrained: I-section of two channels back to back, or a "
                "similar section that holds the web against rotation.",
                kind="choice",
                choices=("single", "restrained"),
            ),
            Param(
                "position",
                "end: end reaction, or load at the free end of a cantilever. interior: interior support or load on the "
                "span.",
                kind="choice",
                choices=("end", "interior"),
            ),
            Param("web_height", "Clear distance between flanges along the web.", unit="mm", symbol="h", **POS),
            Param("thickness", "Base steel thickness of one web sheet.", unit="mm", symbol="t", **POS),
            Param("bend_radius", "Inside bend radius.", unit="mm", symbol="R", hard_min=0.0),
            Param("bearing_length", "Actual length of bearing.", unit="mm", symbol="N", **POS),
            yield_param(),
            Param(
                "edge_distance",
                "For an interior load near an end: clear distance from the edge of bearing to the free end or to the end "
                "bearing. At 1.5 h or less the end rule is used.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "web_count",
                "Number of web sheets that share the load.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One web sheet.",
                hard_min=1,
                hard_max=100,
            ),
            Param("load", "Concentrated load or reaction.", unit="kN", symbol="P", required=False, **POS),
        ),
        outputs=(
            Output("allowable_load", "Allowable load or reaction of all webs.", "kN", "P_a"),
            Output("allowable_load_per_web", "Allowable load of one web sheet.", "kN", "P_max"),
            Output("utilization", "Load over allowable load.", "1", "U"),
            Output("web_slenderness", "Web height over thickness.", "1", "h/t", intermediate=True),
            Output("bearing_ratio", "Bearing length counted over thickness.", "1", "N/t", intermediate=True),
            Output("bend_factor", "Factor for the bend radius.", "1", "k_R", intermediate=True),
            Output("end_rule", "1 if the end rule was used, 0 for the interior rule.", "1", "i", intermediate=True),
        ),
        formulas=(
            "B_e = 98 + 4.20·N/t − 0.022·(N/t)·(h/t) − 0.011·h/t",
            "P_max = 70·t²·B_e·(1.33 − 0.33k)·k·(1.15 − 0.15·R/t)",
            "B_i = 305 + 2.30·N/t − 0.009·(N/t)·(h/t) − 0.5·h/t",
            "P_max = 70·t²·B_i·(1.22 − 0.22k)·k·(1.06 − 0.06·R/t)",
            "P_max = t²·F_y·(4.44 + 0.558·√(N/t))",
            "P_max = t²·F_y·(6.66 + 1.146·√(N/t))",
            "k = F_y/2320",
        ),
        assumptions=(
            "In the formulas t is in cm, F_y in kgf/cm² and P in kgf; the calculation converts them.",
            "The first two lines are for a single web at an end, the next two for a single web on the span, the last two "
            "for a restrained web at an end and on the span.",
            "The factor for the bend radius is 1 for R up to t.",
            "For a restrained web near an end the end formula is used. The code prints the interior clause there, which "
            "looks like a misprint; the end formula is the smaller one.",
            NOTE_LOADS,
        ),
        limitations=(
            "h/t up to 150 and, for single webs, R up to 4t.",
            "Bending together with a concentrated load is not covered; this code has no interaction formula for it.",
            "The formula for a restrained web on the span is used as printed in the 1975 code. No worked example was "
            "found to check it against.",
            "This is the allowable stress method of 1975, not the current AISI S100.",
        ),
        sources=(is_801("6.5"),),
        related=("mechanical/G-7110", "mechanical/G-7104", "mechanical/G-7008"),
        formula=_formula,
    )
)
