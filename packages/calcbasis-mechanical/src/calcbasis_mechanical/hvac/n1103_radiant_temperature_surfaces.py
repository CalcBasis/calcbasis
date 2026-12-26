"""mechanical/N-1103 — mean radiant temperature from the surfaces of a room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, own, scope_error

CALC_ID = "mechanical/N-1103"


def _formula(v, ctx):
    rows, areas = v["surfaces"], v["method"] == "areas"
    total = sum(r["weight"] for r in rows)
    if total <= 0.0:
        raise scope_error(CALC_ID, "all weights are zero.", "Give the view factors or the areas of the surfaces.")
    if not areas and abs(total - 1.0) > 0.02:
        raise scope_error(
            CALC_ID,
            f"the view factors add up to {total:.4g}, not to 1.",
            "Add the missing surfaces, or use method areas.",
        )
    mean = (sum(r["weight"] * (r["temperature"] + ZERO) ** 4 for r in rows) / total) ** 0.25 - ZERO
    if areas:
        ctx.warn("areas_only", "Areas ignore the position of the person. Use view factors near windows and panels.")
    seen = [r["temperature"] for r in rows if r["weight"] > 0.0]
    out = {
        "radiant_temperature": mean,
        "linear_temperature": sum(r["weight"] * r["temperature"] for r in rows) / total,
        "weight_sum": total,
        "coldest": min(seen),
        "warmest": max(seen),
    }
    if v["air_temperature"] is not None:
        out["difference"] = mean - v["air_temperature"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mean radiant temperature from surface temperatures and view factors",
        version="1.0.0",
        summary=(
            "Mean radiant temperature at a point or for a person from the temperatures of the surfaces around and "
            "their view factors, or from their areas as an estimate, with the share of each surface and the "
            "linear approximation."
        ),
        keywords=(
            "mean radiant temperature",
            "view factor person",
            "surface temperatures",
            "cold window radiation",
            "radiant temperature of a room",
            "angle factor",
            "平均辐射温度",
            "角系数",
            "围护结构内表面温度",
            "冷辐射",
            "面积加权平均辐射温度",
        ),
        inputs=(
            Param(
                "method",
                "view_factors: the weights are the view factors from the person to the surfaces and add up to 1. areas: the weights are the areas of the surfaces.",
                kind="choice",
                choices=("view_factors", "areas"),
                default="view_factors",
                default_reason="the exact way",
            ),
            Param(
                "surfaces",
                "Surfaces seen from the person: walls, windows, floor, ceiling, panels.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "temperature",
                        "Temperature of the surface.",
                        unit="degC",
                        symbol="t_j",
                        hard_min=-60.0,
                        hard_max=300.0,
                    ),
                    Param(
                        "weight",
                        "View factor of the surface, or its area in m² with the method areas. Give the number without a unit.",
                        symbol="F_j",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "air_temperature",
                "Temperature of the air, to compare.",
                unit="degC",
                symbol="t_a",
                hard_min=-40.0,
                hard_max=60.0,
                required=False,
            ),
        ),
        outputs=(
            Output("radiant_temperature", "Mean radiant temperature.", "degC", "t_r"),
            Output("linear_temperature", "Mean of the temperatures themselves.", "degC", "t_l"),
            Output("weight_sum", "Sum of the weights as given.", "1", "S_F"),
            Output("coldest", "Temperature of the coldest surface.", "degC", "t_min"),
            Output("warmest", "Temperature of the warmest surface.", "degC", "t_max"),
            Output("difference", "Mean radiant temperature less air temperature.", "delta_degC", "Δt_ra"),
        ),
        formulas=(
            "S_F = Σ F_j",
            "t_r = [Σ F_j·(t_j + 273.15)⁴/S_F]^0.25 − 273.15",
            "t_l = Σ F_j·t_j/S_F",
            "t_min = min(t_j), t_max = max(t_j)",
            "Δt_ra = t_r − t_a",
        ),
        assumptions=(
            (
                "All surfaces are black for heat radiation, which is good for the usual building materials. Bright "
                "metal is not."
            ),
            "Each surface has one temperature.",
        ),
        limitations=(
            "View factors add up to 1. A sum between 0.98 and 1.02 is scaled to 1; anything else is refused.",
            ("Areas instead of view factors ignore where the person is. Near a window or a panel the error is large."),
            "The radiation of the sun on the person is not in the result.",
            "For the view factor of a rectangle use the view factor calculations, such as mechanical/H-4101.",
        ),
        sources=(
            own(
                "Exchange of radiation in an enclosure of black surfaces",
                "The person receives Σ F_j·σ·T_j⁴; one temperature t_r all around gives the same.",
            ),
        ),
        related=(
            "mechanical/N-1102",
            "mechanical/N-1104",
            "mechanical/H-4101",
        ),
        formula=_formula,
    )
)
