"""mechanical/L-1102 — self-weight of a floor, roof or wall built up of layers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1102"


def _formula(v, ctx):
    weights = [r["thickness"] / 1000.0 * r["unit_weight"] for r in v["layers"]]
    along = sum(weights) + v["other_load"]
    plan = along / math.cos(math.radians(v["slope"]))
    out = {
        "plan_load": plan,
        "surface_load": along,
        "layers_load": sum(weights),
        "total_thickness": sum(r["thickness"] for r in v["layers"]),
        "heaviest_layer": max(weights),
    }
    if v["plan_area"] is not None:
        out["total_weight"] = plan * v["plan_area"]
    if v["wall_height"] is not None:
        out["line_load"] = along * v["wall_height"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dead load of a layered floor, roof or wall",
        version="1.0.0",
        summary="Self-weight for each square metre of a floor, roof or wall from the thickness and unit weight of its layers, on the slope and on plan, with the total weight and the line load of a wall.",
        keywords=(
            "dead load",
            "self-weight",
            "layers",
            "floor finish",
            "roof build-up",
            "superimposed dead load",
            "partition line load",
            "恒载计算",
            "构造层自重",
            "楼面做法荷载",
            "屋面做法荷载",
            "墙体自重",
        ),
        inputs=(
            Param(
                "layers",
                "One row for each layer.",
                kind="table",
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="mm",
                        symbol="t",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "unit_weight",
                        "Weight for each cubic metre.",
                        unit="kN/m^3",
                        symbol="γ",
                        hard_max=250.0,
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "other_load",
                "Load of parts given by area, such as ceilings, services or tiles.",
                unit="kN/m^2",
                symbol="g_a",
                hard_min=0.0,
                default=0.0,
                default_reason="None.",
            ),
            Param(
                "slope",
                "Slope of a roof.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=80.0,
                default=0.0,
                default_reason="Flat.",
            ),
            Param(
                "plan_area",
                "Area on plan, for the total weight.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Height of a wall, for the load along its length.",
                unit="m",
                symbol="h_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("plan_load", "Dead load for each square metre on plan.", "kN/m^2", "g_p"),
            Output("surface_load", "Dead load for each square metre of the surface.", "kN/m^2", "g"),
            Output("layers_load", "Part from the layers.", "kN/m^2", "g_l"),
            Output("total_weight", "Total weight.", "kN", "G"),
            Output("line_load", "Load of the wall for each metre of its length.", "kN/m", "G_w"),
            Output("total_thickness", "Total thickness.", "mm", "t_tot"),
            Output("heaviest_layer", "Load of the heaviest layer.", "kN/m^2", "g_max"),
        ),
        formulas=(
            "g = Σ t_i γ_i + g_a",
            "g_p = g/cos α",
            "G = g_p A",
            "G_w = g h_w",
        ),
        assumptions=("The layers cover the whole area; openings and joints are not deducted.",),
        limitations=(
            "Take unit weights from the code in use, for example EN 1991-1-1 Annex A or GB 50009 Appendix A.",
            "Characteristic value without partial factors.",
        ),
        sources=(
            Source(
                title="Weight of a layered surface",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Geometry",
                note="Own derivation: volume times unit weight; a square metre on plan covers 1/cos α square metres of slope.",
            ),
        ),
        related=(
            "mechanical/L-1202",
            "mechanical/L-1108",
        ),
        formula=_formula,
    )
)
