"""mechanical/V-9604 — film coefficient on the jacket side of a vessel with a plain annular jacket (Lehrer)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, VISCOSITY, WALL_VISCOSITY

CALC_ID = "mechanical/V-9604"
INLETS = ("tangential", "radial")
BUOYANCY = ("assisting", "opposing")
GRAVITY = 9.80665

LEHRER = Source(
    title="Lehrer, I. H., Jacket-side Nusselt number, Industrial and Engineering Chemistry Process Design and "
    "Development 9(4) (1970), 553-558; as presented in the VDI Heat Atlas, 2nd edition (2010), chapter on "
    "heat transfer to vessel jackets",
    license_status="method_cited",
    note="Nu = 0.03·Re^0.75·Pr/[1 + 1.74·(Pr − 1)/Re^0.125]·(μ/μ_w)^0.14 with Nu and Re on d_g = √(8/3)·δ and "
    "the velocity v_h = √(v_S·v_in) + v_A. Neither the paper nor the VDI Heat Atlas was read: the equations are "
    "as coded in the open-source ht library (C. Bell, ht.conv_jacket.Lehrer), whose documentation states that "
    "its example reproduces the worked example of the VDI Heat Atlas completely (2922.1 W/(m²·K)); that "
    "example and ht's second example with a radial inlet are verification cases here. ht's documentation "
    "writes the annulus velocity on the ring cross section, while its code, which gives the VDI result, uses "
    "the flow through the cross section H·δ; the code is followed. The range of validity is not stated in "
    "the material used.",
    url="https://ht.readthedocs.io/en/latest/ht.conv_jacket.html",
)


def _formula(v, ctx):
    d_tank, d_jacket = v["vessel_outside_diameter"] / 1e3, v["jacket_inside_diameter"] / 1e3
    height, d_inlet = v["jacket_height"] / 1e3, v["inlet_diameter"] / 1e3
    if d_jacket <= d_tank:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the jacket inside diameter ({d_jacket * 1e3:g} mm) must be larger than the vessel "
            f"outside diameter ({d_tank * 1e3:g} mm).",
            hint="The jacket gap is half the difference of the two diameters.",
        )
    radial = v["inlet_type"] == "radial"
    buoyancy = (v["thermal_expansion"], v["temperature_change"], v["buoyancy_direction"])
    given = [x is not None for x in buoyancy]
    if any(given) and not all(given):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: thermal_expansion, temperature_change and buoyancy_direction have to be given together.",
            hint="Give all three to add the free-convection velocity, or none.",
        )
    if all(given) and not radial:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the free-convection term belongs to a radial inlet; "
            "with a tangential inlet it is zero.",
            hint="Leave thermal_expansion, temperature_change and buoyancy_direction out for a tangential inlet.",
        )
    gap = (d_jacket - d_tank) / 2.0
    flow = v["mass_flow"] / v["density"]
    v_annulus = flow / (height * gap)
    v_inlet = flow / (math.pi / 4.0 * d_inlet**2)
    v_free = 0.0
    if all(given):
        v_free = 0.5 * math.sqrt(2.0 * GRAVITY * height * v["thermal_expansion"] * v["temperature_change"])
        if v["buoyancy_direction"] == "opposing":
            v_free = -v_free
    v_char = math.sqrt(v_annulus * v_inlet) + v_free
    if v_char <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the opposing free-convection velocity "
            f"({-v_free:.3g} m/s) is not below the forced velocity ({v_char - v_free:.3g} m/s).",
            hint="The correlation is for forced flow; feed the jacket so that buoyancy assists, or raise the flow.",
        )
    d_g = math.sqrt(8.0 / 3.0) * gap
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    reynolds = v_char * d_g * v["density"] / mu
    prandtl = v["specific_heat"] * mu / k
    nusselt = 0.03 * reynolds**0.75 * prandtl / (1.0 + 1.74 * (prandtl - 1.0) / reynolds**0.125)
    if v["wall_viscosity"] is not None:
        nusselt *= (v["dynamic_viscosity"] / v["wall_viscosity"]) ** 0.14
    if radial and not all(given):
        ctx.warn(
            "free_convection_not_included",
            "Radial inlet without thermal_expansion, temperature_change and buoyancy_direction: the "
            "free-convection velocity is taken as zero.",
        )
    return {
        "heat_transfer_coefficient": nusselt * k / d_g,
        "nusselt_number": nusselt,
        "reynolds_number": reynolds,
        "characteristic_velocity": v_char,
        "equivalent_diameter": d_g * 1e3,
        "annulus_velocity": v_annulus,
        "inlet_velocity": v_inlet,
        "free_convection_velocity": v_free,
        "prandtl_number": prandtl,
    }


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Jacket-side film coefficient of a plain vessel jacket (Lehrer)",
        version="1.0.0",
        summary=(
            "Mean heat transfer coefficient of a liquid flowing through the plain annular jacket of a vessel, "
            "by Lehrer's correlation as given in the VDI Heat Atlas: the velocity combines the flow in the "
            "jacket gap with the inlet jet, and for a radial inlet the free-convection velocity can be added "
            "or subtracted."
        ),
        keywords=(
            "jacketed vessel",
            "jacket side coefficient",
            "jacket heat transfer",
            "Lehrer",
            "annular jacket",
            "reactor jacket",
            "夹套",
            "夹套侧膜系数",
            "夹套传热",
            "反应釜夹套",
            "夹套给热系数",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Mass flow of the heating or cooling liquid through the jacket.",
                unit="kg/s",
                symbol="ṁ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _length("vessel_outside_diameter", "Outside diameter of the vessel wall inside the jacket.", "D_t"),
            _length("jacket_inside_diameter", "Inside diameter of the jacket.", "D_j"),
            _length("jacket_height", "Height of the jacketed part of the vessel.", "H"),
            _length("inlet_diameter", "Inside diameter of the inlet nozzle of the jacket.", "d_in"),
            Param(
                "inlet_type",
                "tangential: the inlet enters along the circumference. radial: it points at the vessel wall. "
                "No default.",
                kind="choice",
                choices=INLETS,
            ),
            Param(
                "density",
                "Density of the jacket liquid at its mean temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            WALL_VISCOSITY,
            Param(
                "thermal_expansion",
                "Radial inlet only: volumetric thermal expansion coefficient of the liquid (water at 30 °C "
                "about 0.0003 1/K). Give it with temperature_change and buoyancy_direction.",
                unit="1/K",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_change",
                "Radial inlet only: size of the temperature change of the liquid through the jacket.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "buoyancy_direction",
                "Radial inlet only. assisting: the liquid is heated and enters at the bottom, or is cooled and "
                "enters at the top. opposing: the other two cases.",
                kind="choice",
                choices=BUOYANCY,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Mean film coefficient on the jacket side.", "W/(m**2*K)", "h"),
            Output("nusselt_number", "Nusselt number h·d_g/k.", "1", "Nu"),
            Output("reynolds_number", "Reynolds number ρ·v_h·d_g/μ.", "1", "Re"),
            Output("characteristic_velocity", "Velocity used in the Reynolds number.", "m/s", "v_h"),
            Output("equivalent_diameter", "Equivalent diameter of the jacket gap.", "mm", "d_g", True),
            Output("annulus_velocity", "Velocity in the jacket gap.", "m/s", "v_S", True),
            Output("inlet_velocity", "Velocity in the inlet nozzle.", "m/s", "v_in", True),
            Output("free_convection_velocity", "Free-convection velocity, negative when opposing.", "m/s", "v_A", True),
            Output("prandtl_number", "Prandtl number of the liquid.", "1", "Pr", True),
        ),  # fmt: skip
        formulas=(
            "Nu = 0.03·Re^0.75·Pr/[1 + 1.74·(Pr − 1)/Re^0.125]·(μ/μ_w)^0.14,   h = Nu·k/d_g",
            "δ = (D_j − D_t)/2,   d_g = √(8/3)·δ,   Re = ρ·v_h·d_g/μ",
            "v_h = √(v_S·v_in) + v_A,   v_S = Q/(H·δ),   v_in = Q/(π/4·d_in²),   Q = ṁ/ρ",
            "v_A = ±0.5·√(2·g·H·β·ΔT) (radial inlet),   v_A = 0 (tangential inlet)",
        ),
        assumptions=(
            "Plain annular jacket around a cylindrical vessel, one inlet, liquid without phase change.",
            "Properties at the mean temperature of the jacket liquid; the wall viscosity correction is applied "
            "only when wall_viscosity is given.",
        ),
        limitations=(
            "Not for jackets with spiral baffles or agitation nozzles, half-pipe coils or dimple jackets; those "
            "need their own channel velocity and equivalent diameter.",
            "Not for condensing steam in the jacket.",
            "The range of Reynolds and Prandtl numbers of the correlation is not stated in the material used; "
            "the published example is for water at Re about 26 000.",
        ),
        sources=(LEHRER,),
        related=("mechanical/V-9603", "mechanical/V-9605", "mechanical/V-9602", "mechanical/V-9008"),
        formula=_formula,
    )
)
