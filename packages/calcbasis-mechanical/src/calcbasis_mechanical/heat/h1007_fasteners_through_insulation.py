"""mechanical/H-1007 — added heat flow through fasteners in insulation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FOURIER, fraction, positive, scope_error

CALC_ID = "mechanical/H-1007"


def _formula(v, ctx):
    by_number = (v["fastener_diameter"], v["fastener_density"])
    if v["area_share"] is not None:
        if any(x is not None for x in by_number):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give either area_share or the diameter and number of the fasteners.",
                hint="The number and the diameter fix the share.",
            )
        share = v["area_share"]
    elif all(x is not None for x in by_number):
        share = v["fastener_density"] * math.pi / 4.0 * (v["fastener_diameter"] / 1000.0) ** 2
        if share > 1.0:
            raise scope_error(CALC_ID, "the fasteners take more than the whole area.", "Check their number.")
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give area_share, or fastener_diameter and fastener_density.",
            hint="The density is the number of fasteners per square metre.",
        )
    d, k = v["thickness"] / 1000.0, v["conductivity"]
    mixed = k * (1.0 - share) + v["fastener_conductivity"] * share
    films = v["film_1"] + v["film_2"]
    clear, bridged = 1.0 / (films + d / k), 1.0 / (films + d / mixed)
    out = {
        "share": share,
        "equivalent_conductivity": mixed,
        "clear_transmittance": clear,
        "transmittance": bridged,
        "added_share": bridged / clear - 1.0,
        "equal_thickness": v["thickness"] * mixed / k,
    }
    if v["fastener_density"] is not None:
        out["point_transmittance"] = (bridged - clear) / v["fastener_density"]
    if v["temperature_difference"] is not None:
        out["heat_flux"] = bridged * v["temperature_difference"]
    if out["added_share"] > 0.5:
        ctx.warn("strong_bridge", "The fasteners add more than half: use thermal breaks or a poorer conductor.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolts and spacers through insulation: added heat flow",
        version="1.0.0",
        summary=(
            "How much heat the bolts, pins or spacers that cross an insulation layer add, from their share of the "
            "area or their number and diameter, and the insulation thickness that makes up for it."
        ),
        keywords=(
            "bolts through insulation",
            "fastener thermal bridge",
            "insulation pins heat loss",
            "contact area ratio",
            "spacer heat leak",
            "螺栓穿透保温层",
            "保温钉热桥",
            "接触面积比",
            "隔热垫块漏热",
        ),
        inputs=(
            positive("thickness", "Thickness of the insulation.", "mm", "d"),
            positive("conductivity", "Conductivity of the insulation.", "W/(m*K)", "k_i"),
            positive("fastener_conductivity", "Conductivity of the fasteners.", "W/(m*K)", "k_f"),
            fraction(
                "area_share",
                "Share of the area taken by the fasteners. Or give their diameter and number.",
                "f_f",
                required=False,
            ),
            positive("fastener_diameter", "Diameter of a fastener.", "mm", "d_f", required=False),
            positive("fastener_density", "Number of fasteners per area.", "1/m**2", "n_f", required=False),
            Param(
                "film_1",
                "Surface resistance on side 1.",
                unit="m**2*K/W",
                symbol="R_1",
                required=False,
                default=0.0,
                default_reason="surface to surface",
                hard_min=0.0,
            ),
            Param(
                "film_2",
                "Surface resistance on side 2.",
                unit="m**2*K/W",
                symbol="R_2",
                required=False,
                default=0.0,
                default_reason="surface to surface",
                hard_min=0.0,
            ),
            positive(
                "temperature_difference",
                "Temperature difference between the two sides.",
                "delta_degC",
                "Δt",
                required=False,
            ),
        ),
        outputs=(
            Output("share", "Share of the area taken by the fasteners.", "1", "f"),
            Output("equivalent_conductivity", "Conductivity of the layer with the fasteners.", "W/(m*K)", "k_e"),
            Output("clear_transmittance", "Overall coefficient without fasteners.", "W/(m**2*K)", "U_0"),
            Output("transmittance", "Overall coefficient with fasteners.", "W/(m**2*K)", "U"),
            Output("added_share", "Added heat flow over that without fasteners.", "1", "x_f"),
            Output("point_transmittance", "Added heat flow of one fastener per kelvin.", "W/K", "χ"),
            Output(
                "equal_thickness", "Thickness that brings the heat flow back to that without fasteners.", "mm", "d_e"
            ),
            Output("heat_flux", "Mean heat flux with fasteners.", "W/m**2", "q_A"),
        ),
        formulas=(
            "f = f_f or n_f·π·d_f²/4",
            "k_e = k_i·(1 − f) + k_f·f",
            "U_0 = 1/(R_1 + d/k_i + R_2), U = 1/(R_1 + d/k_e + R_2)",
            "x_f = U/U_0 − 1, χ = (U − U_0)/n_f",
            "d_e = d·k_e/k_i, q_A = U·Δt",
        ),
        assumptions=(
            "The plates on both sides are metal sheets that spread the heat, so that each has one temperature.",
        ),
        limitations=(
            "Behind a poorly conducting skin less heat reaches the fasteners: the result is then an upper limit.",
            "Washers, thermal breaks and air gaps around the fasteners are not included.",
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1005",
            "mechanical/H-1001",
            "mechanical/P-814",
        ),
        formula=_formula,
    )
)
