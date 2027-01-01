"""mechanical/J-7206 — bolts in timber: embedment, yield moment, rows and washers (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BOLT_WOOD, EC5_SCOPE, GRAIN_ANGLE, RHO_K, TENSILE_K, bolts_in_row, ec5_embedment, en1995, missing

CALC_ID = "mechanical/J-7206"


def _formula(v, ctx):
    diameter = v["diameter"]
    along, k_90, strength = ec5_embedment(v["density"], diameter, v["angle"], v["wood"])
    if v["bolts_in_row"] > 1 and v["spacing"] is None:
        raise missing(CALC_ID, "a row needs spacing.", "Give the distance between the bolts.")
    sizes = []
    if v["washer_diameter"] is not None:
        sizes.append(v["washer_diameter"])
    if v["plate_thickness"] is not None:
        sizes.append(min(12.0 * v["plate_thickness"], 4.0 * diameter))
    axial = 0.0
    if sizes:
        if v["bearing_strength"] is None:
            raise missing(CALC_ID, "the axial capacity needs bearing_strength.", "Give f_c,90,k of the timber.")
        area = math.pi * (min(sizes) ** 2 - (diameter + 1.0) ** 2) / 4.0
        axial = 3.0 * v["bearing_strength"] * max(area, 0.0) / 1000.0
        if v["tension_capacity"] is not None:
            axial = min(axial, v["tension_capacity"])
        if v["washer_diameter"] is not None and v["washer_diameter"] < 3.0 * diameter:
            ctx.warn("small_washer", "Washers must be at least 3 bolt diameters wide.")
    return {
        "embedment_strength": strength,
        "embedment_along": along,
        "angle_factor": k_90,
        "yield_moment": 0.3 * v["tensile_strength"] * diameter**2.6,
        "effective_number": bolts_in_row(v["bolts_in_row"], v["spacing"], diameter, v["angle"]),
        "axial_capacity": axial,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bolts in timber: embedment, yield moment, rows and washers (Eurocode 5)",
        version="1.0.0",
        summary="Embedment strength at any angle to the grain, yield moment, effective number in a row and axial capacity of bolts in timber.",
        keywords=(
            "bolt",
            "embedment strength",
            "effective number",
            "washer",
            "axial capacity",
            "螺栓",
            "销槽承压强度",
            "有效数量",
            "垫圈",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the bolt.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                metric_thread=True,
            ),
            TENSILE_K,
            RHO_K,
            GRAIN_ANGLE,
            BOLT_WOOD,
            Param(
                "bolts_in_row",
                "Bolts in one row along the grain.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one bolt",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spacing",
                "Distance of the bolts along the grain. Needed for more than one bolt.",
                unit="mm",
                symbol="a_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "washer_diameter",
                "Outer diameter of the washer. Brings the axial capacity.",
                unit="mm",
                symbol="d_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_thickness",
                "Thickness of a steel plate in place of the washer.",
                unit="mm",
                symbol="t_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_strength",
                "Characteristic compressive strength of the timber across the grain, for example 2.5 MPa. Needed for the axial capacity.",
                unit="MPa",
                symbol="f_c,90",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_capacity",
                "Tensile capacity of the bolt itself to EN 1993-1-8.",
                unit="kN",
                symbol="f_tens",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("embedment_strength", "Characteristic embedment strength at the angle.", "MPa", "f_h"),
            Output("embedment_along", "The same along the grain.", "MPa", "f_h,0"),
            Output("angle_factor", "Factor k_90 for the direction across the grain.", "1", "k_90"),
            Output("yield_moment", "Characteristic yield moment.", "N*mm", "M_y"),
            Output("effective_number", "Effective number of bolts in the row.", "1", "n_ef"),
            Output("axial_capacity", "Characteristic axial capacity, 0 without a washer or plate.", "kN", "F_ax,k"),
        ),
        formulas=(
            "f_h,0 = 0.082·(1 - 0.01·d)·ρ_k",
            "f_h = f_h,0/(k_90·sin²α + cos²α)",
            "k_90 = 1.35, 1.30, 0.90 + 0.015·d (softwood, LVL, hardwood)",
            "M_y = 0.3·f_u·d^2.6",
            "n_ef = min(n, n^0.9·(a_1/(13·d))^0.25) along the grain, n across it",
            "F_ax,k = min(3·f_c,90·A_w, tension capacity)",
        ),
        assumptions=(
            "The hole below the washer is 1 mm wider than the bolt.",
            "Between a force along and across the grain the effective number lies on a straight line.",
            "With a washer on one side and a plate on the other the smaller one counts.",
        ),
        limitations=(
            EC5_SCOPE,
            "For plywood the embedment strength is 0.11·(1 - 0.01·d)·ρ_k, for particleboard and OSB 50·d^-0.6·t^0.2.",
            "The axial capacity feeds the rope effect, of which bolts may use 25 % of the yield part.",
        ),
        sources=(en1995("8.5.1, 8.5.2, 10.4.3", "Equations 8.30 to 8.35 and the rules for washers."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7202",
            "mechanical/J-7207",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
