"""mechanical/J-9205 — camber of glulam trusses and roof beams (GB/T 50708)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, missing

CALC_ID = "mechanical/J-9205"


def _formula(v, ctx):
    span = 1000.0 * v["span"]
    out = {}
    if v["member"] == "truss":
        camber = span / 200.0
    else:
        sag = v["dead_deflection"]
        if sag is None:
            names = ("dead_load", "width", "depth", "modulus")
            if any(v[name] is None for name in names):
                raise missing(
                    CALC_ID, "a beam needs dead_deflection, or load, width, depth and modulus.", "Give one of both."
                )
            sag = 5.0 * v["dead_load"] * span**4 / (32.0 * v["modulus"] * v["width"] * v["depth"] ** 3)
        camber = 1.5 * sag
        out["deflection_used"] = sag
    out["camber"] = camber
    if camber > 0.0:
        out["radius"] = (span**2 / (8.0 * camber) + camber / 2.0) / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Camber of glulam trusses and roof beams (GB/T 50708)",
        version="1.0.0",
        summary="Camber to build into a glued laminated truss or a long roof beam, from its span or its deflection under dead load.",
        keywords=(
            "camber",
            "glulam truss",
            "roof beam",
            "dead load deflection",
            "起拱",
            "起拱值",
            "胶合木桁架",
            "屋面梁",
            "GB/T 50708",
            "glulam",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "member",
                "truss: camber from the span. beam: roof beam of long span, camber from the dead load.",
                kind="choice",
                choices=("truss", "beam"),
            ),
            Param("span", "Span.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "dead_deflection",
                "Deflection under dead load. Give it, or the next four values.",
                unit="mm",
                symbol="w_g",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "dead_load",
                "Even characteristic dead load on the beam.",
                unit="kN/m",
                symbol="g_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the beam.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the beam.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("camber", "Camber in the middle of the span.", "mm", "f_0"),
            Output("deflection_used", "Deflection under dead load.", "mm", "w_d"),
            Output("radius", "Radius of a circular camber.", "m", "R"),
        ),
        formulas=(
            "f_0 = l/200 (truss)",
            "f_0 = 1.5·w_d (beam), w_d = 5·g_k·l⁴/(32·E·b·h³)",
            "R = l²/(8·f_0) + f_0/2",
        ),
        assumptions=(
            "A beam without a given deflection rests on two hinged supports, has an even depth and carries an even load.",
        ),
        limitations=(
            GLU_SCOPE,
            "The rule for beams is for long roof beams. Short floor beams are usually made straight.",
            "Camber hides the sag but adds no stiffness: the deflection must still keep its limit.",
            "Bend the laminations no tighter than their thickness allows (mechanical/J-6303).",
        ),
        sources=(
            gb50708(
                "8.1.13", "Camber of l/200 for trusses and 1.5 times the dead load deflection for long roof beams."
            ),
        ),
        related=(
            "mechanical/J-6304",
            "mechanical/J-6303",
            "mechanical/J-6104",
        ),
        formula=_formula,
    )
)
