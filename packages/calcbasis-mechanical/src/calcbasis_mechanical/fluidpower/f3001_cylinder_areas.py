"""mechanical/F-3001 — piston, annulus and rod area of a cylinder, area ratio and swept volumes."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BORE, CFI_FORMULAS, MECHANICS, NPTEL_CYLINDERS, ROD, ROD_FITS, areas

CALC_ID = "mechanical/F-3001"


def _formula(v, ctx):
    piston, annulus, rod = areas(v["bore_diameter"], v["rod_diameter"])
    out = {"piston_area": piston, "annulus_area": annulus, "rod_area": rod, "area_ratio": piston / annulus}
    if v["stroke"] is not None:
        litres = v["stroke"] / 10000.0  # cm² x mm to L
        out["cap_end_volume"] = piston * litres
        out["rod_end_volume"] = annulus * litres
        out["rod_volume"] = rod * litres
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder piston area, annulus area and area ratio",
        version="1.0.0",
        summary=(
            "Piston area A_1 = π·D²/4, annulus area on the rod side A_2 = π·(D² − d²)/4, rod area and area ratio "
            "φ = A_1/A_2 of a single-rod cylinder. With the stroke it also gives the oil volume of each side and "
            "the rod volume, by which the oil level in the tank rises and falls."
        ),
        keywords=(
            "piston area",
            "annulus area",
            "rod side area",
            "area ratio",
            "cylinder volume",
            "bore and rod",
            "活塞面积",
            "环形面积",
            "有杆腔",
            "无杆腔",
            "面积比",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "stroke",
                "Stroke of the cylinder, for the oil volumes.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("piston_area", "Piston area (cap end).", "cm**2", "A_1"),
            Output("annulus_area", "Annulus area (rod end).", "cm**2", "A_2"),
            Output("rod_area", "Cross section of the rod.", "cm**2", "A_r"),
            Output("area_ratio", "Piston area over annulus area.", "1", "φ"),
            Output("cap_end_volume", "Oil volume of the cap end over the stroke.", "L", "V_1"),
            Output("rod_end_volume", "Oil volume of the rod end over the stroke.", "L", "V_2"),
            Output("rod_volume", "Volume of the rod over the stroke.", "L", "V_r"),
        ),
        formulas=(
            "A_1 = π·D²/4",
            "A_2 = π·(D² − d²)/4",
            "A_r = π·d²/4",
            "φ = A_1/A_2",
            "V_1 = A_1·L, V_2 = A_2·L, V_r = A_r·L",
        ),
        assumptions=("Nominal diameters; seals and guides do not change the area the pressure acts on.",),
        limitations=("Single-rod cylinders. With a rod on both sides the annulus area applies in both directions.",),
        checks=(ROD_FITS,),
        sources=(MECHANICS, NPTEL_CYLINDERS, CFI_FORMULAS),
        related=("mechanical/F-3002", "mechanical/F-3003", "mechanical/F-3004"),
        formula=_formula,
    )
)
