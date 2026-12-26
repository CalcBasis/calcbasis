"""mechanical/Y-2107 — scallop height and step over in ball and bull nose milling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-2107"


def _too_wide():
    return scope_error(CALC_ID, "the paths do not overlap at this step over.", "Lower the step over.")


def _formula(v, ctx):
    r, flat, surface, rho = v["corner_radius"], v["flat_diameter"], v["surface"], v["surface_radius"]
    given = one_of(CALC_ID, v, ("scallop_height", "step_over"))
    h, s = v["scallop_height"], v["step_over"]
    sign = 0.0
    if surface == "flat":
        reject_unused(CALC_ID, v, ("surface_radius",), "a flat surface")
    else:
        need(CALC_ID, v, ("surface_radius",), f"a {surface} surface")
        sign = 1.0 if surface == "convex" else -1.0
        if flat > 0.0:
            raise scope_error(
                CALC_ID, "a bull nose cutter is covered on flat surfaces only.", "Use a ball nose cutter."
            )
        if surface == "concave" and r >= rho:
            raise scope_error(CALC_ID, "the ball does not fit into the concave surface.", "Take a smaller ball.")
    if given == "scallop_height":
        if h >= r:
            raise scope_error(CALC_ID, "the ridge must be lower than the radius.", "Lower the scallop height.")
        square = h * (2.0 * r - h)
        if surface == "flat":
            s = flat + 2.0 * math.sqrt(square)
        else:
            part = square / (4.0 * (rho + sign * r) * (rho + sign * h))
            if part >= 1.0:
                raise scope_error(CALC_ID, "one path already covers this surface.", "Lower the scallop height.")
            s = 4.0 * rho * math.asin(math.sqrt(part))
    elif surface == "flat":
        half = max(0.0, s - flat) / 2.0
        if half >= r:
            raise _too_wide()
        h = half**2 / (r + math.sqrt((r - half) * (r + half)))
        if half == 0.0:
            ctx.warn("no_ridge", "The step over is not wider than the flat bottom, so no ridge is left in theory.")
    else:
        angle = s / (4.0 * rho)
        k = 4.0 * math.sin(min(angle, math.pi / 2.0)) ** 2 * (rho + sign * r)
        middle = 2.0 * r - sign * k
        root = middle**2 - 4.0 * k * rho
        if angle >= math.pi / 2.0 or middle <= 0.0 or root < 0.0:
            raise _too_wide()
        h = 2.0 * k * rho / (middle + math.sqrt(root))
        if h >= r:
            raise _too_wide()
    out = {"step_over": s, "scallop_height": h}
    if v["width"] is not None:
        if v["width"] / s > 1.0e9:
            raise scope_error(CALC_ID, "this needs more than a thousand million paths.", "Check width and step over.")
        out["paths"] = max(1, math.ceil(v["width"] / s * (1.0 - 1e-9)))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scallop height and step over in ball and bull nose milling",
        version="1.0.0",
        summary="Step over for an allowed scallop height, or the scallop height of a given step over, on flat, convex and concave surfaces with a ball nose cutter and on flat surfaces with a bull nose cutter, with the number of paths.",
        keywords=(
            "scallop height",
            "cusp height",
            "step over",
            "ball nose finishing",
            "bull nose cutter",
            "残留高度",
            "行距",
            "步距",
            "球头刀精加工",
            "圆鼻刀",
        ),
        inputs=(
            Param(
                "corner_radius",
                "Radius of the ball, or corner radius of a bull nose cutter.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flat_diameter",
                "Diameter of the flat bottom of a bull nose cutter: tool diameter less twice the corner radius.",
                unit="mm",
                symbol="D_f",
                required=False,
                default=0.0,
                default_reason="ball nose cutter",
                hard_min=0.0,
            ),
            Param(
                "surface",
                "Shape of the surface across the paths.",
                kind="choice",
                choices=("flat", "convex", "concave"),
                required=False,
                default="flat",
                default_reason="flat surface",
            ),
            Param(
                "surface_radius",
                "Radius of the surface across the paths, if it is curved.",
                unit="mm",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "scallop_height",
                "Allowed height of the ridges. Give this or step_over.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "step_over",
                "Distance between two paths, measured along the surface. Give this or scallop_height.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the surface across the paths.",
                unit="mm",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("step_over", "Distance between two paths.", "mm", "s"),
            Output("scallop_height", "Height of the ridges.", "mm", "h"),
            Output("paths", "Number of paths for the width.", "1", "N"),
        ),
        formulas=(
            "s = D_f + 2·√(h·(2·r − h)) (flat)",
            "s = 4·ρ·arcsin(√(h·(2·r − h)/(4·(ρ + r)·(ρ + h)))) (convex)",
            "s = 4·ρ·arcsin(√(h·(2·r − h)/(4·(ρ − r)·(ρ − h)))) (concave)",
            "N = ⌈B/s⌉",
        ),
        assumptions=(
            "The paths are parallel and the ridges lie between two of them.",
            "The step over is measured along the finished surface; on a slope it is larger than in the top view.",
        ),
        limitations=(
            "Marks along the path from the feed per tooth, run-out and deflection are not included.",
            "A bull nose cutter stands square to the flat surface.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/Y-2106",
            "mechanical/Y-1002",
        ),
        formula=_formula,
    )
)
