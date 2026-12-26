"""mechanical/Y-2101 — milling: arc of contact, teeth in cut and chip thickness."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, edge_angle, milling_arc

CALC_ID = "mechanical/Y-2101"


def _formula(v, ctx):
    arc, top = milling_arc(CALC_ID, v)
    kappa = math.sin(math.radians(v["edge_angle"]))
    largest, mean = kappa * top, kappa * 2.0 * v["width_of_cut"] / (v["diameter"] * arc)
    teeth = v["teeth"] * arc / (2.0 * math.pi)
    if teeth < 1.0:
        ctx.warn(
            "cut_interrupted", "On average less than one tooth is in the cut, so the force drops to zero each time."
        )
    out = {
        "engagement_angle": math.degrees(arc),
        "teeth_in_cut": teeth,
        "largest_ratio": largest,
        "mean_ratio": mean,
    }
    if v["feed_per_tooth"] is not None:
        out["largest_thickness"] = v["feed_per_tooth"] * largest
        out["mean_thickness"] = v["feed_per_tooth"] * mean
    if v["wanted_largest_thickness"] is not None:
        out["feed_for_largest"] = v["wanted_largest_thickness"] / largest
    if v["wanted_mean_thickness"] is not None:
        out["feed_for_mean"] = v["wanted_mean_thickness"] / mean
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Milling: arc of contact, teeth in cut and chip thickness",
        version="1.0.0",
        summary="Angle of contact, teeth in the cut, mean and largest chip thickness of a milling cutter from its radial width of cut, and the feed per tooth that makes up for radial and axial chip thinning.",
        keywords=(
            "radial chip thinning",
            "mean chip thickness",
            "engagement angle milling",
            "teeth in cut",
            "high feed milling",
            "径向切屑减薄",
            "平均切屑厚度",
            "铣削接触角",
            "同时工作齿数",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the cutter at the depth of cut.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_of_cut",
                "Radial width of cut, at most the diameter.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "side: the cut starts or ends at the side of the cutter (up or down milling). centred: the cutter stands over the middle of the cut.",
                kind="choice",
                choices=("side", "centred"),
            ),
            edge_angle(required=False, default=90.0, default_reason="square shoulder cutter"),
            Param("teeth", "Number of teeth.", symbol="z", hard_min=1.0, whole=True, hard_max=1000.0),
            Param(
                "feed_per_tooth",
                "Feed per tooth.",
                unit="mm",
                symbol="f_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_largest_thickness",
                "Largest chip thickness to reach.",
                unit="mm",
                symbol="h_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_mean_thickness",
                "Mean chip thickness to reach.",
                unit="mm",
                symbol="h_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("engagement_angle", "Angle over which a tooth is in the cut.", "deg", "φ_s"),
            Output("teeth_in_cut", "Teeth in the cut on average.", "1", "z_e"),
            Output("largest_thickness", "Largest chip thickness.", "mm", "h_max"),
            Output("mean_thickness", "Mean chip thickness.", "mm", "h_m"),
            Output("largest_ratio", "Largest chip thickness over the feed per tooth.", "1", "r_x"),
            Output("mean_ratio", "Mean chip thickness over the feed per tooth.", "1", "r_m"),
            Output("feed_for_largest", "Feed per tooth for the largest thickness to reach.", "mm", "f_x"),
            Output("feed_for_mean", "Feed per tooth for the mean thickness to reach.", "mm", "f_w"),
        ),
        formulas=(
            "φ_s = arccos(1 − 2·a_e/D) (side)",
            "φ_s = 2·arcsin(a_e/D) (centred)",
            "z_e = z·φ_s/360°",
            "h_max = f_z·sin κ·sin φ_s, or f_z·sin κ if centred or φ_s ≥ 90°",
            "h_m = f_z·sin κ·2·a_e/(D·φ_s), φ_s in radians",
        ),
        assumptions=(
            "The path of a tooth is taken as a circle, which holds while the feed per tooth is small against the diameter.",
            "The width of cut and the diameter are constant.",
        ),
        limitations=(
            "In an inside corner the angle of contact is larger than on a straight side.",
            "For round inserts and ball nose cutters the entering angle changes along the edge.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/Y-1002",
            "mechanical/Y-1107",
            "mechanical/Y-2103",
        ),
        formula=_formula,
    )
)
