"""mechanical/A-7109 — fatigue notch factor of aluminium sheet with the Neuber constant."""

from __future__ import annotations

from math import pi, radians, sqrt

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import bad, choice, load, need, passes, positive

CALC_ID = "mechanical/A-7109"


def _formula(v, ctx):
    radius = v["notch_radius"]
    if v["stress_concentration"] is not None:
        theoretical = v["stress_concentration"]
    else:
        share = 2.0 * need(v, "notch_depth", "The factor K_T") / need(v, "width", "The factor K_T")
        if share >= 1.0:
            raise bad("The notches are as wide as the sheet.", "Check the notch depth and the width.")
        finite = sqrt((1.0 - share) / (1.0 + share)) if v["notch"] == "internal" else 1.0 - share
        theoretical = 1.0 + 2.0 * finite * sqrt(v["notch_depth"] / radius)
    opening = radians(v["flank_angle"]) / 2.0
    factor = 1.0 + (theoretical - 1.0) / (1.0 + pi / (pi - opening) * sqrt(v["neuber_constant"] / radius))
    out = {"theoretical_factor": theoretical, "fatigue_factor": factor}
    if theoretical > 1.0:
        out["sensitivity"] = (factor - 1.0) / (theoretical - 1.0)
    if v["fatigue_strength"] is not None:
        out["notched_strength"] = v["fatigue_strength"] / factor
        if v["net_stress"] is not None:
            out["utilization"] = v["net_stress"] / out["notched_strength"]
            passes(ctx, out["utilization"], "The notch")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue notch factor and notch sensitivity of aluminium by the Neuber constant",
        version="1.0.0",
        summary=(
            "Fatigue notch factor of a hole, slot or edge notch in aluminium sheet from its shape and the Neuber constant of "
            "the metal, and the fatigue strength that is left at the notch."
        ),
        keywords=(
            "aluminium notch sensitivity fatigue notch factor",
            "Neuber constant aluminium alloy Kuhn",
            "fatigue strength of notched aluminium sheet",
            "size effect stress concentration aluminium KN KT",
            "铝合金 缺口敏感系数 疲劳缺口系数",
            "Neuber 常数 铝合金 应力集中",
            "带孔铝板 疲劳强度 缺口",
        ),
        inputs=(
            choice(
                "notch",
                "internal (hole or slot in the middle of the sheet) or edge (a notch at both edges).",
                "internal",
                "edge",
                default="internal",
                default_reason="A hole.",
            ),
            positive("notch_radius", "Radius at the root of the notch.", "mm", "ρ"),
            positive(
                "notch_depth",
                "Half the width of an internal notch (the radius of a hole), or the depth of one edge notch.",
                "mm",
                "a",
                required=False,
            ),
            positive("width", "Width of the sheet.", "mm", "w", required=False),
            positive(
                "stress_concentration",
                "Elastic stress concentration factor on the net section, if you know it. It then replaces the two sizes above.",
                "1",
                "K_T",
                hard_min=1.0,
                hard_min_exclusive=False,
                required=False,
            ),
            Param(
                "flank_angle",
                "Angle between the two sides of the notch.",
                unit="degree",
                symbol="ω",
                hard_min=0.0,
                hard_max=120.0,
                default=0.0,
                default_reason="Holes and slots with parallel sides.",
            ),
            positive(
                "neuber_constant",
                "Neuber constant of the metal, from tests or a curve over the tensile strength. The source reads about 1 mm "
                "for heat-treated alloys of 275 MPa.",
                "mm",
                "ρ_N",
            ),
            positive(
                "fatigue_strength",
                "Fatigue strength of the smooth metal for the same number of cycles and stress ratio.",
                "MPa",
                "S_0",
                required=False,
            ),
            load(
                "net_stress",
                "Nominal stress on the net section, measured like the fatigue strength.",
                "MPa",
                "S",
                required=False,
            ),
        ),
        outputs=(
            Output("fatigue_factor", "Fatigue notch factor.", "1", "K_N"),
            Output("theoretical_factor", "Elastic stress concentration factor.", "1", "K_t", intermediate=True),
            Output("sensitivity", "Notch sensitivity: 0 no effect, 1 the full elastic effect.", "1", "q"),
            Output("notched_strength", "Fatigue strength on the net section.", "MPa", "S_N"),
            Output("utilization", "Stress over that strength.", "1", "U"),
        ),
        formulas=(
            "K_w = sqrt((1 − 2·a/w)/(1 + 2·a/w)) (internal), 1 − 2·a/w (edge)",
            "K_t = 1 + 2·K_w·sqrt(a/ρ), or K_T as entered",
            "K_N = 1 + (K_t − 1)/(1 + π/(π − ω/2)·sqrt(ρ_N/ρ))",
            "q = (K_N − 1)/(K_t − 1)",
            "S_N = S_0/K_N, U = S/S_N",
        ),
        assumptions=(
            "Stress near the fatigue limit, so that the metal at the notch stays elastic.",
            "The stress refers to the net section through the notch.",
        ),
        limitations=(
            "The method was fitted to sheet of wrought alloys in tension. Do not use it for welds.",
            "At short lives the notch does less harm than this factor says.",
            "The Neuber constant is given in the source only as a curve. Read it there or measure it.",
        ),
        sources=(
            Source(
                title="Prediction of notch and crack strength under static or fatigue loading (P. Kuhn)",
                publisher="NASA Langley Research Center",
                year=1964,
                license_status="public_domain",
                section="Formulas (1), (1a), (1b) and (2); figure 2(b)",
                note="Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-7001", "mechanical/A-7007", "mechanical/A-7105"),
        formula=_formula,
    )
)
