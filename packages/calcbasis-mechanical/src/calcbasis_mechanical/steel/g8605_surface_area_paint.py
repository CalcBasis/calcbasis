"""mechanical/G-8605 — painted surface area of steel members and paint quantity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8605"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STEEL_DENSITY = 7850.0  # kg/m3

GEOMETRY = Source(
    title="Surface area per metre and per tonne from the painted perimeter and the mass per metre (geometry); "
    "theoretical spreading rate of a coating from its volume solids and dry film thickness (paint "
    "manufacturers' data sheets and coating handbooks)",
    license_status="public_domain",
    note="One litre of paint with volume solids VS leaves 1000·VS/DFT square metres of dry film DFT micrometres "
    "thick. The practical quantity divides by (1 − loss), where the loss covers overspray, waste and surface "
    "roughness; the loss is an input because it depends on the method and the shape of the work.",
)


def _formula(v, ctx):
    perimeter = v["painted_perimeter"] / 1.0e3  # m
    mass = v["mass_per_length"]
    length = v["total_length"]
    dft = v["dry_film_thickness"]  # um
    solids = v["volume_solids"]
    loss = v["loss_fraction"]
    coats = v["coats"]
    # a solid round bar has the smallest perimeter for its area: P = 2·sqrt(pi·A)
    if perimeter < 2.0 * math.sqrt(math.pi * mass / STEEL_DENSITY) * (1.0 - 1.0e-9):
        raise CalcError(
            "invalid_value",
            "The painted perimeter is smaller than the circumference of a solid round bar of the same mass per metre.",
            hint="Check the perimeter (mm) and the mass per metre (kg/m); a steel section of density 7850 kg/m³ "
            "cannot have less surface than a round bar. If only part of the surface is painted, this "
            "calculation does not apply.",
        )
    area = perimeter * length
    tonnage = mass * length / 1.0e3
    spreading = 1.0e3 * solids / dft  # m2 per litre
    practical = spreading * (1.0 - loss)
    per_coat = area / practical
    if loss == 0.0:
        ctx.warn(
            "theoretical_quantity",
            "The loss is zero, so the volume is the theoretical quantity. Site work normally needs "
            "noticeably more because of overspray, waste and surface roughness.",
        )
    return {
        "surface_per_length": perimeter,
        "surface_per_tonne": perimeter / mass * 1.0e3,
        "total_area": area,
        "paint_volume": per_coat * coats,
        "practical_spreading_rate": practical,
        "theoretical_spreading_rate": spreading,
        "wet_film_thickness": dft / solids,
        "section_factor": perimeter / (mass / STEEL_DENSITY),
        "total_mass": tonnage * 1.0e3,
        "paint_per_tonne": per_coat * coats / tonnage,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Surface area of steel members and paint quantity",
        version="1.0.0",
        summary=(
            "Painted surface per metre and per tonne of a steel member from its perimeter and mass per metre, "
            "the total area for a given length, and the paint volume from the dry film thickness, the volume "
            "solids of the paint and a loss allowance. The wet film thickness to apply and the section factor "
            "(heated perimeter over area) are also returned."
        ),
        keywords=(
            "surface area per tonne",
            "paint quantity",
            "coating consumption",
            "spreading rate",
            "dry film thickness",
            "wet film thickness",
            "section factor",
            "涂料用量",
            "构件表面积",
            "每吨表面积",
            "油漆用量",
            "干膜厚度",
            "湿膜厚度",
            "防腐涂装",
        ),
        inputs=(
            Param(
                "painted_perimeter",
                "Perimeter of the cross-section that is painted, usually the whole outline.",
                unit="mm",
                symbol="P",
                **_POS,
            ),
            Param("mass_per_length", "Mass of the member per metre.", unit="kg/m", symbol="m", **_POS),
            Param("total_length", "Total length of members with this section.", unit="m", symbol="L", **_POS),
            Param(
                "dry_film_thickness",
                "Dry film thickness of one coat.",
                unit="um",
                symbol="DFT",
                **_POS,
            ),
            Param(
                "volume_solids",
                "Volume solids of the paint as a fraction, from the product data sheet (0.6 means 60 %).",
                unit="1",
                symbol="VS",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "loss_fraction",
                "Fraction of the paint lost to overspray, waste and surface roughness.",
                unit="1",
                symbol="k",
                hard_min=0.0,
                hard_max=0.9,
                default=0.0,
                default_reason="No loss: the result is the theoretical quantity.",
            ),
            Param(
                "coats",
                "Number of coats of this thickness.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=20,
                default=1,
                default_reason="A single coat.",
            ),
        ),
        outputs=(
            Output("surface_per_length", "Painted surface per metre of member.", "m**2/m", "A_m"),
            Output("surface_per_tonne", "Painted surface per tonne of steel.", "m**2/t", "A_t"),
            Output("total_area", "Painted area of the whole length.", "m**2", "A"),
            Output("paint_volume", "Paint volume for all coats, including the loss.", "l", "V"),
            Output(
                "practical_spreading_rate",
                "Area covered by one litre in one coat after the loss.",
                "m**2/l",
                "q",
            ),
            Output(
                "theoretical_spreading_rate",
                "Area covered by one litre in one coat with no loss.",
                "m**2/l",
                "q_0",
                intermediate=True,
            ),
            Output("wet_film_thickness", "Wet film thickness to apply for one coat.", "um", "WFT"),
            Output("section_factor", "Perimeter over cross-sectional area, with steel at 7850 kg/m³.", "1/m", "P/A_s"),
            Output("total_mass", "Mass of the whole length.", "kg", "M", intermediate=True),
            Output("paint_per_tonne", "Paint volume per tonne of steel.", "l/t", intermediate=True),
        ),
        formulas=(
            "A_m = P",
            "A_t = 1000·P/m",
            "A = P·L",
            "q_0 = 1000·VS/DFT",
            "q = q_0·(1 − k)",
            "V = n·A/q",
            "WFT = DFT/VS",
        ),
        assumptions=(
            "The steel density is 7850 kg/m³ for the section factor.",
            "Volume solids is the figure on the data sheet for the unthinned paint; thinning lowers it.",
            "Every coat has the same thickness and paint. Run the calculation once per layer of a system "
            "with different products.",
        ),
        limitations=(
            "Ends, connections, bolts and stiffeners are not included in the area; allow for them separately.",
            "The loss fraction is a judgement. Brush work on simple shapes loses little; spraying open "
            "lattice work can lose close to half.",
            "The section factor is the plain perimeter over area for a member heated on all painted sides; "
            "fire design standards define it per exposure case.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/G-1201", "mechanical/G-1202"),
        formula=_formula,
    )
)
