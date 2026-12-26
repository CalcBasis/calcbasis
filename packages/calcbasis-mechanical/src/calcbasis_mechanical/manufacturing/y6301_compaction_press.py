"""mechanical/Y-6301 — powder compaction: press force and fill depth."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import COMPACTION, GRAVITY, VOLUME_KEPT, reject_unused, scope_error

CALC_ID = "mechanical/Y-6301"


def _formula(v, ctx):
    if (v["projected_area"] is None) == (v["outside_diameter"] is None):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give either the area or the diameters.", hint="Leave one of them out."
        )
    if v["projected_area"] is not None:
        reject_unused(CALC_ID, v, ("bore_diameter",), "a given area")
        area = v["projected_area"]
    else:
        bore = v["bore_diameter"] or 0.0
        if bore >= v["outside_diameter"]:
            raise scope_error(CALC_ID, "the bore is as large as the part.", "Check the diameters.")
        area = math.pi / 4.0 * (v["outside_diameter"] ** 2 - bore**2) / 100.0
        if v["height"] > 1.5 * (v["outside_diameter"] - bore):
            ctx.warn("tall_part", "The part is tall for its section: press from both ends and check the density drop.")
    ratio = v["green_density"] / v["apparent_density"]
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the part is not denser than the loose powder.", "Exchange or check the densities.")
    force = v["pressure"] * area / 10.0
    press = force * (1.0 + v["reserve"] / 100.0)
    return {
        "area": area,
        "force": force,
        "press_force": press,
        "press_tons": press / GRAVITY,
        "compression_ratio": ratio,
        "fill_depth": v["height"] * ratio,
        "powder_mass": v["green_density"] * area * v["height"] / 10.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Powder compaction: press force and fill depth",
        version="1.0.0",
        summary="Force to press a powder part from the compacting pressure and its projected area, with reserve, and fill depth and mass of powder from the densities.",
        keywords=(
            "powder compaction",
            "press tonnage",
            "fill depth",
            "green density",
            "粉末压制",
            "压制力",
            "装粉高度",
            "压坯密度",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter; leave out if the area is given.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bore_diameter", "Diameter of the bore.", unit="mm", symbol="d", required=False, hard_min=0.0),
            Param(
                "projected_area",
                "Projected area of the part, instead of the diameters.",
                unit="cm**2",
                symbol="A_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height", "Height of the pressed part.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pressure",
                "Compacting pressure for the density wanted, from the compressibility curve of the powder.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "green_density",
                "Density of the pressed part.",
                unit="g/cm**3",
                symbol="ρ_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "apparent_density",
                "Apparent density of the loose powder.",
                unit="g/cm**3",
                symbol="ρ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reserve",
                "Reserve on the force.",
                unit="percent",
                symbol="s",
                required=False,
                default=20.0,
                default_reason="usual reserve",
                hard_min=0.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("area", "Projected area.", "cm**2", "A"),
            Output("force", "Force for the pressure given.", "kN", "F"),
            Output("press_force", "Force of the press with reserve.", "kN", "F_p"),
            Output("press_tons", "The same in metric tons.", "tonne_force", "T"),
            Output("compression_ratio", "Fill depth over height.", "1", "q"),
            Output("fill_depth", "Depth of the loose powder.", "mm", "h_f"),
            Output("powder_mass", "Mass of powder per part.", "g", "m"),
        ),
        formulas=(
            "F = p·A, A = π·(D² − d²)/4",
            "F_p = F·(1 + s)",
            "h_f = h·ρ_g/ρ_a",
            "m = ρ_g·A·h",
        ),
        assumptions=(
            "The whole projected area carries the same pressure.",
            "No powder is lost; the die keeps its size.",
        ),
        limitations=(
            "Parts with steps need a separate punch and fill depth for each level.",
            "The force to push the part out of the die is not included.",
        ),
        sources=(
            COMPACTION,
            VOLUME_KEPT,
        ),
        related=(
            "mechanical/Y-6303",
            "mechanical/Y-6304",
            "mechanical/Y-6305",
        ),
        formula=_formula,
    )
)
