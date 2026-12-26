"""mechanical/J-6601 — timber beam in bending with deflection (IS 883)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is883, missing, scope_error

CALC_ID = "mechanical/J-6601"


# Moment over W L and deflection over W L³/(E I)
_LOADS = {
    "uniform": (1.0 / 8.0, 5.0 / 384.0),
    "point": (1.0 / 4.0, 1.0 / 48.0),
    "cantilever_uniform": (1.0 / 2.0, 1.0 / 8.0),
    "cantilever_point": (1.0, 1.0 / 3.0),
}


def _section(v) -> tuple[float, float, float]:
    """Moment of inertia, section modulus and form factor."""
    shape, depth, width = v["shape"], v["depth"], v["width"]
    if shape == "circle":
        return math.pi * depth**4 / 64.0, math.pi * depth**3 / 32.0, 1.18
    if shape == "diagonal":
        return depth**4 / 12.0, depth**3 / (6.0 * math.sqrt(2.0)), 1.414
    if width is None:
        raise missing(CALC_ID, "this shape needs width.", "Give the width of the beam.")
    ratio = (depth**2 + 89400.0) / (depth**2 + 55000.0)
    if shape == "rectangle":
        return width * depth**3 / 12.0, width * depth**2 / 6.0, 0.81 * ratio if depth > 300.0 else 1.0
    flange, web = v["flange_thickness"], v["web_thickness"]
    if flange is None or web is None:
        raise missing(CALC_ID, "a box or I beam needs flange_thickness and web_thickness.", "Give both.")
    if 2.0 * flange >= depth or web >= width:
        raise scope_error(CALC_ID, "the flanges or webs fill the whole beam.", "Use the shape rectangle.")
    inertia = (width * depth**3 - (width - web) * (depth - 2.0 * flange) ** 3) / 12.0
    p, q = flange / depth, web / width
    y = p**2 * (6.0 - 8.0 * p + 3.0 * p**2) * (1.0 - q) + q
    return inertia, 2.0 * inertia / depth, min(0.8 + 0.8 * y * (ratio - 1.0), 1.0)


def _formula(v, ctx):
    inertia, modulus, form = _section(v)
    load = 1000.0 * (v["dead_load"] + v["live_load"])
    if load == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give the dead or the live load.")
    by_moment, by_sag = _LOADS[v["support"]]
    span = 1000.0 * v["span"]
    moment = by_moment * load * span
    stress, allowed = moment / modulus, form * v["bending_strength"]
    lasting = load + (1000.0 * v["dead_load"] if v["creep"] == "yes" else 0.0)
    sag = by_sag * lasting * span**3 / (v["modulus"] * inertia)
    limit = (
        span / 150.0
        if v["support"].startswith("cantilever")
        else span / (360.0 if v["ceiling"] == "brittle" else 240.0)
    )
    if v["shape"] in ("rectangle", "box"):
        if v["width"] < max(50.0, span / 50.0) * (1.0 - 1e-9):
            ctx.warn("narrow", "The beam should be at least 50 mm and 1/50 of the span wide.")
        if v["depth"] > 3.0 * v["width"] * (1.0 + 1e-9):
            ctx.warn("side_support", "The beam is over 3 times as deep as wide: hold it sideways every 50 widths.")
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The bending stress is above the permissible one.")
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above its limit.")
    return {
        "utilization": max(stress / allowed, sag / limit),
        "bending_utilization": stress / allowed,
        "deflection_utilization": sag / limit,
        "bending_stress": stress,
        "permissible_stress": allowed,
        "form_factor": form,
        "moment": moment / 1e6,
        "deflection": sag,
        "inertia": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam in bending with deflection (IS 883)",
        version="1.0.0",
        summary="Bending stress of a rectangular, round, box or I beam against the permissible stress with its form factor, and the deflection with twice the dead load.",
        keywords=(
            "beam",
            "bending",
            "form factor",
            "deflection",
            "joist",
            "木梁",
            "受弯",
            "形状系数",
            "挠度",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "shape",
                "rectangle, circle, diagonal: square with the load along its diagonal, or box: box or I beam.",
                kind="choice",
                choices=("rectangle", "circle", "diagonal", "box"),
                required=False,
                default="rectangle",
                default_reason="sawn timber",
            ),
            Param(
                "depth",
                "Depth of the beam, diameter of a circle, or side of a square on its diagonal.",
                unit="mm",
                symbol="D",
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
                "flange_thickness",
                "Thickness of each flange of a box or I beam.",
                unit="mm",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_thickness",
                "Thickness of the web, or of both webs together.",
                unit="mm",
                symbol="t_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support",
                "uniform or point: beam on two supports with an even load or a load in the middle. cantilever_uniform, cantilever_point: load spread out, or at the free end.",
                kind="choice",
                choices=("uniform", "point", "cantilever_uniform", "cantilever_point"),
                required=False,
                default="uniform",
                default_reason="floor joist",
            ),
            Param(
                "span",
                "Effective span, or length of the cantilever.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_load", "Total dead load on the beam with its own weight.", unit="kN", symbol="W_d", hard_min=0.0
            ),
            Param("live_load", "Total live load on the beam.", unit="kN", symbol="W_l", hard_min=0.0),
            Param(
                "bending_strength",
                "Permissible bending stress, from mechanical/J-5201.",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "ceiling",
                "brittle: carries gypsum, slates, tiles or asbestos sheets, limit 1/360. other: 1/240.",
                kind="choice",
                choices=("brittle", "other"),
                required=False,
                default="other",
                default_reason="no brittle finish",
            ),
            Param(
                "creep",
                "yes: the dead load counts twice in the deflection.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="timber that is dry at first",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("bending_utilization", "Bending stress over the permissible one.", "1", "U_b"),
            Output("deflection_utilization", "Deflection over its limit.", "1", "U_d"),
            Output("bending_stress", "Bending stress.", "MPa", "f_ab"),
            Output("permissible_stress", "Permissible stress with the form factor.", "MPa", "f_K"),
            Output("form_factor", "Form factor.", "1", "K_F"),
            Output("moment", "Largest moment.", "kN*m", "M"),
            Output("deflection", "Deflection.", "mm", "δ"),
            Output("inertia", "Moment of inertia.", "mm**4", "I"),
        ),
        formulas=(
            "f_ab = M/Z ≤ K_F·f_b",
            "rectangle: K_F = 0.81·(D² + 89400)/(D² + 55000) for D > 300 mm, else 1",
            "box, I: K_F = 0.8 + 0.8·y·((D² + 89400)/(D² + 55000) - 1) ≤ 1",
            "y = p_1²·(6 - 8·p_1 + 3·p_1²)·(1 - q_1) + q_1, p_1 = t_f/D, q_1 = t_w/b",
            "circle: K_F = 1.18, diagonal: K_F = 1.414",
            "δ = K·(2·W_d + W_l)·L³/(E·I), K = 5/384, 1/48, 1/8, 1/3",
            "M = W·L/8, W·L/4, W·L/2, W·L",
        ),
        assumptions=("The shear strain does not count in the deflection, as in the code.",),
        limitations=(
            IS_SCOPE,
            "The form factor of a box or I beam is held at 1; the printed equation passes 1 for shallow solid sections.",
            "Check shear with mechanical/J-6602 and the supports with mechanical/J-6603.",
        ),
        sources=(
            is883(
                "7.5.3 to 7.5.6, 7.5.9.6",
                "Bending, form factors, proportions and deflection. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-5201",
            "mechanical/J-6602",
            "mechanical/J-6603",
            "mechanical/J-6101",
        ),
        formula=_formula,
    )
)
