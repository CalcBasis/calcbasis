"""mechanical/L-5304 — atmospheric icing of a member by ice class, ISO 12494."""

from __future__ import annotations

from math import exp, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-5304"
G = 9.80665
GLAZE_DENSITY = 900.0
# glaze classes: ice thickness in m; rime classes: ice mass in kg/m
GLAZE = {"G1": 0.010, "G2": 0.020, "G3": 0.030, "G4": 0.040, "G5": 0.050}
RIME = {"R1": 0.5, "R2": 0.9, "R3": 1.6, "R4": 2.8, "R5": 5.0, "R6": 8.9, "R7": 16.0, "R8": 28.0, "R9": 50.0}


def _formula(v, ctx):
    d, name = v["diameter"] / 1000.0, v["ice_class"]
    if d > 0.3:
        ctx.warn(
            "large_member", "The class tables end at an object of 300 mm; the ice on a wider one needs its own study."
        )
    if name in GLAZE:
        if v["rime_density"] is not None:
            raise CalcError(
                "conflicting_inputs",
                "Glaze has a density of 900 kg/m³ in the classes G1 to G5.",
                hint="Leave the rime density out, or choose a class from R1 to R9.",
            )
        density = GLAZE_DENSITY
        mass = density * pi / 4.0 * ((d + 2.0 * GLAZE[name]) ** 2 - d**2)
    else:
        density = v["rime_density"]
        if density is None:
            raise CalcError(
                "missing_input",
                "Rime needs its density.",
                hint="Give rime_density: the tables of the standard use 300, 500, 700 and 900 kg/m³.",
            )
        mass = RIME[name]
    factor = exp(0.01 * v["height"]) if v["height"] is not None else 1.0
    mass *= factor
    outer = sqrt(d**2 + 4.0 * mass / (pi * density))
    out = {
        "ice_mass": mass,
        "ice_load": mass * G,
        "iced_diameter": outer * 1000.0,
        "ice_thickness": (outer - d) * 500.0,
        "reduced_ice_load": v["ice_factor"] * mass * G,
        "height_factor": factor,
    }
    if v["length"] is not None:
        out["total_ice_load"] = mass * G * v["length"]
    if v["wind_pressure"] is not None:
        if v["drag_coefficient"] is None:
            raise CalcError(
                "missing_input",
                "The wind on the iced member needs its drag coefficient.",
                hint="Take drag_coefficient from the tables of ISO 12494 for the ice class and the diameter.",
            )
        out["wind_load"] = v["wind_reduction"] * v["wind_pressure"] * v["drag_coefficient"] * outer
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Atmospheric icing of a member by ice class (ISO 12494)",
        version="1.0.0",
        summary="Mass, weight and size of glaze or rime on a bar, cable or tower member for the ice classes G1 to G5 and R1 to R9 of ISO 12494, with the wind load on the iced member.",
        keywords=(
            "ISO 12494 atmospheric icing",
            "ice class glaze rime",
            "ice load on mast and tower member",
            "iced diameter of a cable",
            "ice class G3 R5",
            "wind on iced member",
            "大气覆冰 ISO 12494",
            "覆冰等级 雨凇 雾凇",
            "塔架 覆冰荷载",
            "拉索 覆冰 直径",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the member, or its width across the wind.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ice_class",
                "Ice class of the site: G1 to G5 for glaze, R1 to R9 for rime.",
                kind="choice",
                choices=(*GLAZE, *RIME),
            ),
            Param(
                "rime_density",
                "Density of the rime; the tables use 300, 500, 700 and 900 kg/m³. For classes R only.",
                unit="kg/m^3",
                symbol="γ",
                required=False,
                hard_min=100.0,
                hard_max=917.0,
            ),
            Param(
                "height",
                "Height of the member above the terrain, to raise the ice mass with height.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param("length", "Length of the member.", unit="m", symbol="L", required=False, hard_min=0.0),
            Param(
                "ice_factor",
                "Factor on the ice when wind leads. ISO 12494 recommends 0.3, which turns 50 years into about 3 years.",
                symbol="φ_ice",
                default=0.3,
                default_reason="Recommended value of ISO 12494.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "wind_pressure",
                "Wind pressure with gusts at the member.",
                unit="Pa",
                symbol="q",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "drag_coefficient",
                "Drag coefficient of the iced member from the tables of ISO 12494.",
                symbol="C",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "wind_reduction",
                "Factor on the wind pressure with ice, by ice class, from ISO 12494.",
                symbol="k",
                default=1.0,
                default_reason="No reduction, on the safe side.",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("ice_mass", "Mass of the ice per length.", "kg/m", "m"),
            Output("ice_load", "Weight of the ice per length.", "N/m", "g_i"),
            Output("iced_diameter", "Diameter of the member with its ice.", "mm", "D"),
            Output("ice_thickness", "Thickness of an even ice cover.", "mm", "t"),
            Output("reduced_ice_load", "Weight of the ice to combine with the full wind.", "N/m", "φ g_i"),
            Output("total_ice_load", "Weight of the ice on the whole length.", "N", "G_i"),
            Output("wind_load", "Wind load on the iced member per length.", "N/m", "w"),
            Output("height_factor", "Factor on the ice mass for height.", "1", "K_h", True),
        ),
        formulas=(
            "m = ρ π/4 [(d + 2t)² − d²] for glaze, ρ = 900 kg/m³; m by class for rime",
            "K_h = e^(0.01 H), multiplies m",
            "D = √(d² + 4 m/(π γ))",
            "w = k q C D",
        ),
        assumptions=(
            "The ice is spread evenly around the member. Real rime grows as a vane against the wind.",
            "The member does not turn or shake off the ice.",
        ),
        limitations=(
            "The ice class of a place comes from measurements or an icing map, not from this calculation.",
            "The drag coefficients and the factor k of the standard are not included.",
            "Wet snow, ice bridging between lattice members and falling ice are not covered.",
        ),
        sources=(
            Source(
                title="Modelling of Atmospheric Icing, Tables 3 and 4 after ISO 12494 (2001)",
                publisher="Uppsala University (P. Thorsson)",
                license_status="method_cited",
                section="Tables 3 and 4",
                note="Glaze classes G1 to G5 by thickness and rime classes R1 to R9 by mass. ISO 12494 itself was not read.",
            ),
            Source(
                title="Icing Effect on Steel Bar Structures",
                publisher="Rocznik Ochrona Środowiska 20",
                license_status="method_cited",
                year=2018,
                note="Ice density of 900 kg/m³ and the height factor of ISO 12494.",
            ),
            Source(
                title="Evaluation of icing design criteria for lattice towers",
                publisher="University of Manitoba (O. Korotkov)",
                license_status="method_cited",
                note="Factor of 0.3 on the ice in the combination with wind, and the meaning of the factor k.",
            ),
        ),
        related=("mechanical/L-5301", "mechanical/L-5303", "mechanical/L-5305", "mechanical/L-4308"),
        formula=_formula,
    )
)
