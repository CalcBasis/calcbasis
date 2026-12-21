"""mechanical/G-3305 — effective length of simple beams for lateral-torsional buckling, Hong Kong steel code 2011."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3305"

HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011, Buildings Department, Hong Kong, 8.3.4.1 and 8.3.4.2",
    license_status="method_cited",
    note="Simple beams without intermediate restraint: (a) compression flange laterally restrained at the supports, "
    "free to rotate on plan, nominal torsional restraint: L_E = L_LT (8.14); (b) compression flange fully "
    "restrained against rotation on plan at the supports: L_E = 0.8L_LT (8.15); (c) compression flange not "
    "laterally restrained at the supports and both flanges free to rotate on plan: L_E = 1.2L_LT + 2D (8.16); "
    "(d) destabilizing loads multiply the effective length by 1.2. 8.3.4.2: between adequate intermediate "
    "restraints L_E = 1.0L_LT (normal) or 1.2L_LT (destabilizing); for a segment with one end at a support and the "
    "other at an intermediate restraint, the mean of the 8.3.4.1 and 8.3.4.2 values. Read on the PDF published "
    "free by the Buildings Department.",
)

FACTOR = {"lateral_restraint": 1.0, "rotation_restraint": 0.8, "unrestrained": 1.2}


def _formula(v, ctx):
    l_lt = v["segment_length"]
    destab = v["loading"] == "destabilizing"
    end = v["end_condition"]
    if end == "unrestrained" and v["depth"] is None:
        raise CalcError("missing_input", "Ends without lateral restraint need the beam depth D (8.16).",
                        hint="Give depth.")  # fmt: skip
    simple = FACTOR[end] * l_lt + (2.0 * v["depth"] / 1000.0 if end == "unrestrained" else 0.0)
    if destab:
        simple *= 1.2
    between = (1.2 if destab else 1.0) * l_lt
    segment = v["segment"]
    if segment == "whole_span":
        le = simple
    elif segment == "between_restraints":
        le = between
    else:
        le = (simple + between) / 2.0
    return {
        "effective_length": le,
        "effective_length_factor": le / l_lt,
        "simple_beam_length": simple,
        "restrained_segment_length": between,
        "slenderness": le * 1000.0 / v["radius_minor"] if v["radius_minor"] is not None else None,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam effective length for lateral-torsional buckling (Hong Kong steel code)",
        version="1.0.0",
        summary=(
            "Effective length of a simply supported steel beam or beam segment for lateral-torsional buckling from "
            "the restraint of the compression flange at the supports, intermediate lateral restraints and normal or "
            "destabilizing loading, by 8.3.4.1 and 8.3.4.2 of the Hong Kong Code of Practice for the Structural Use "
            "of Steel 2011."
        ),
        keywords=(
            "beam effective length lateral torsional buckling end restraint",
            "destabilizing load effective length 1.2",
            "1.2L + 2D effective length",
            "简支梁 侧扭屈曲 计算长度",
            "梁 端部约束 有效长度",
            "上翼缘荷载 失稳荷载 计算长度",
        ),
        inputs=(
            Param(
                "segment_length",
                "Length L_LT of the span or segment between lateral restraints.",
                unit="m",
                symbol="L_LT",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_condition",
                "Restraint of the compression flange at the supports.",
                kind="choice",
                choices=tuple(FACTOR),
                symbol="end",
            ),
            Param(
                "segment",
                "Whole span without intermediate restraint, a segment between intermediate restraints, "
                "or an end segment from a support to a restraint.",
                kind="choice",
                choices=("whole_span", "between_restraints", "end_segment"),
                symbol="seg",
                required=False,
                default="whole_span",
                default_reason="No intermediate restraint.",
            ),
            Param(
                "loading",
                "Loading condition (8.3.3).",
                kind="choice",
                choices=("normal", "destabilizing"),
                symbol="load",
                required=False,
                default="normal",
                default_reason="Load not on a free top flange.",
            ),
            Param(
                "depth",
                "Beam depth D, needed for ends without lateral restraint.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radius_minor",
                "Minor-axis radius of gyration, for λ = L_E/r_y.",
                unit="mm",
                symbol="r_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("effective_length", "L_E.", "m", "L_E"),
            Output("effective_length_factor", "L_E/L_LT.", "", "L_E/L_LT"),
            Output("slenderness", "L_E/r_y.", "", "λ"),
            Output(
                "simple_beam_length",
                "L_E of 8.3.4.1 with the 1.2 destabilizing factor.",
                "m",
                "L_E,1",
                intermediate=True,
            ),
            Output("restrained_segment_length", "L_E of 8.3.4.2.", "m", "L_E,2", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "L_E = L_LT,   0.8·L_LT,   1.2·L_LT + 2D  (8.14 to 8.16);  × 1.2 for destabilizing loads",
            "between restraints:  L_E = 1.0·L_LT (normal),  1.2·L_LT (destabilizing)",
            "end segment:  mean of the two values",
        ),
        assumptions=("Intermediate restraints satisfy 8.3.1.",),
        limitations=(
            "Cantilevers are in G-3303. The warping and lateral restraint factors k and k_w of NCCI SN003 and loads "
            "applied far above the top flange are not covered.",
        ),
        sources=(HK,),
        related=("mechanical/G-3303", "mechanical/G-4609"),
        formula=_formula,
    )
)
