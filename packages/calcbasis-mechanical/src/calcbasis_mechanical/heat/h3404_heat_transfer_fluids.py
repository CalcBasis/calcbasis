"""mechanical/H-3404 — properties of thermal oil and of glycol in water."""

from __future__ import annotations

import math
from dataclasses import dataclass

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import scope_error, temperature

CALC_ID = "mechanical/H-3404"


COOLPROP = Source(
    title="CoolProp 7.2.0, library of incompressible fluids",
    publisher="I. H. Bell, J. Wronski, S. Quoilin and V. Lemort",
    year=2025,
    license_status="method_cited",
    section="Incompressible fluids T66, TVP1, DowQ, MEG and MPG",
    url="https://coolprop.sourceforge.net/fluid_properties/Incompressibles.html",
    note=(
        "The coefficients are the polynomials in the data files of the library (MIT licence), fitted there to "
        "the data of the makers of the oils and, for the glycols, to A. Melinder, Properties of Secondary "
        "Working Fluids for Indirect Systems, 2010. For the oils the library itself now runs another fit to "
        "the same data, which differs by up to 0.2 %."
    ),
)


@dataclass(frozen=True)
class Fluid:
    base: tuple[float, float]  # temperature in K and mass fraction from which the powers count
    limits: tuple[float, float]  # K
    density: tuple[tuple[float, ...], ...]
    specific_heat: tuple[tuple[float, ...], ...]
    conductivity: tuple[tuple[float, ...], ...]
    viscosity: tuple[tuple[float, ...], ...]  # one row: b_1, b_2, b_3 of an oil
    freezing: tuple[float, ...]
    vapour: tuple[float, ...]


FLUIDS = {
    "therminol_66": Fluid(
        base=(463.15, 0.0),
        limits=(273.15, 653.15),
        density=(
            (892.4651,),
            (-0.7182484,),
            (-0.0003391502,),
            (-7.434511e-07,),
        ),
        specific_heat=(
            (2157.819,),
            (3.630114,),
            (0.0009171095,),
            (1.004461e-06,),
        ),
        conductivity=(
            (0.1065831,),
            (-9.17879e-05,),
            (-1.57373e-07,),
            (1.361587e-11,),
        ),
        viscosity=((653.8723, -206.0943, 9.556995),),
        freezing=(),
        vapour=(-9020.703, 65.50192, -24.45722),
    ),
    "therminol_vp1": Fluid(
        base=(477.65, 0.0),
        limits=(285.15, 670.15),
        density=(
            (909.4493,),
            (-0.8926962,),
            (-0.0006292874,),
            (-1.931069e-06,),
        ),
        specific_heat=(
            (2057.847,),
            (2.640437,),
            (8.488347e-05,),
            (4.844177e-06,),
        ),
        conductivity=(
            (0.1130679,),
            (-0.0001579086,),
            (-1.729844e-07,),
            (3.523508e-12,),
        ),
        viscosity=((1073.926, -83.84143, 10.61685),),
        freezing=(),
        vapour=(-4313.871, -87.4314, -21.26625),
    ),
    "dowtherm_q": Fluid(
        base=(435.65, 0.0),
        limits=(238.15, 633.15),
        density=(
            (857.5028,),
            (-0.7530279,),
            (1.626521e-05,),
            (-1.775612e-07,),
        ),
        specific_heat=(
            (2095.464,),
            (3.029662,),
            (-0.0005398472,),
            (-8.59705e-08,),
        ),
        conductivity=(
            (0.1024267,),
            (-0.0001502677,),
            (-6.168555e-08,),
            (2.017078e-10,),
        ),
        viscosity=((828.609, -123.2876, 10.44139),),
        freezing=(),
        vapour=(-324.2462, -4.472192, -12.54402),
    ),
    "ethylene_glycol": Fluid(
        base=(304.878, 0.308462),
        limits=(173.15, 373.15),
        density=(
            (1034.0, 131.1, 0.749, -106.2, -96.23, 489.1),
            (-0.4781, -0.6876, 0.7855, 1.229, -7.211, 0.0),
            (-0.002692, 0.004805, -0.003995, -0.01153, 0.0, 0.0),
            (4.725e-06, 1.69e-06, 4.982e-05, 0.0, 0.0, 0.0),
        ),
        specific_heat=(
            (3737.0, -1799.0, -993.3, 2610.0, 1537.0, -16180.0),
            (2.93, 10.46, 3.516, -1.189, -42.72, 0.0),
            (-0.004675, -0.04147, 0.05109, -0.1643, 0.0, 0.0),
            (-1.389e-05, 1.847e-05, -0.0007138, 0.0, 0.0, 0.0),
        ),
        conductivity=(
            (0.472, -0.4286, 0.1747, 0.03017, -0.1322, 0.2678),
            (0.0008903, -0.001473, 0.0006814, -0.002412, 0.002555, 0.0),
            (-1.058e-06, 1.059e-05, -3.612e-05, 4.004e-05, 0.0, 0.0),
            (-2.789e-09, -1.142e-08, 2.365e-08, 0.0, 0.0, 0.0),
        ),
        viscosity=(
            (-6.437255, 2.471, 0.03328, 1.659, 3.089, -18.65),
            (-0.0255, -0.01171, 0.01086, 0.003157, 0.01831, 0.0),
            (0.0001782, 0.0001052, 0.0001051, 0.0004063, 0.0, 0.0),
            (-7.669e-07, -1.634e-06, -6.475e-06, 0.0, 0.0, 0.0),
        ),
        freezing=(257.9, -80.8, -133.4, -72.93, 100.6, 11.4),
        vapour=(),
    ),
    "propylene_glycol": Fluid(
        base=(305.8583, 0.307031),
        limits=(173.15, 373.15),
        density=(
            (1018.0, 76.04, -24.98, -155.0, -113.1, 234.2),
            (-0.5406, -0.945, 0.27, 2.829, -2.221, 0.0),
            (-0.002666, 0.005541, -0.004018, -0.007175, 0.0, 0.0),
            (1.347e-05, -1.343e-05, 3.376e-05, 0.0, 0.0, 0.0),
        ),
        specific_heat=(
            (3882.0, -1304.0, -1598.0, 353.9, 5000.0, -4959.0),
            (2.699, 5.07, 0.9534, 31.02, -71.35, 0.0),
            (-0.001659, -0.004752, 0.1167, -0.295, 0.0, 0.0),
            (-1.032e-05, 0.0001522, -0.000487, 0.0, 0.0, 0.0),
        ),
        conductivity=(
            (0.4513, -0.4795, 0.2076, -0.09083, -0.05952, 0.2104),
            (0.0007955, -0.001678, 0.001563, -0.002518, -0.003605, 0.0),
            (3.482e-08, 8.941e-06, -4.615e-05, 6.543e-05, 0.0, 0.0),
            (-5.966e-09, 1.493e-08, 9.897e-08, 0.0, 0.0, 0.0),
        ),
        viscosity=(
            (-6.224055, 3.328, 0.5453, -3.9, -1.587, 35.64),
            (-0.03045, -0.03984, -0.00086, 0.1054, 0.04475, 0.0),
            (0.0002525, 0.0004332, -0.0001593, -0.001589, 0.0, 0.0),
            (-1.399e-06, -1.86e-06, -4.465e-07, 0.0, 0.0, 0.0),
        ),
        freezing=(259.9, -66.31, -109.4, -228.3, -340.9, 146.5),
        vapour=(),
    ),
}


VAPOUR_FROM = {"therminol_66": 343.15, "therminol_vp1": 285.15, "dowtherm_q": 393.15}  # K


def _power_sum(rows, t: float, w: float) -> float:
    return sum(a * t**i * w**j for i, row in enumerate(rows) for j, a in enumerate(row))


def _formula(v, ctx):
    fluid, kelvin, w = FLUIDS[v["fluid"]], v["temperature"] + 273.15, v["glycol_fraction"]
    mixture = bool(fluid.freezing)
    if mixture and w is None:
        raise CalcError("missing_input", f"{CALC_ID}: glycol_fraction is missing.", hint="Give the share by mass.")
    if not mixture and w is not None:
        raise CalcError("invalid_value", f"{CALC_ID}: glycol_fraction does not go with an oil.", hint="Leave it out.")
    low, high = fluid.limits
    share = (w or 0.0) - fluid.base[1]
    if mixture:
        low = max(low, sum(f * share**j for j, f in enumerate(fluid.freezing)))
    if not low - 1e-9 <= kelvin <= high + 1e-9:
        text = f"{v['temperature']:.4g} °C lies outside {low - 273.15:.1f} to {high - 273.15:.1f} °C for this fluid."
        raise scope_error(CALC_ID, text, "Check the temperature and the share of glycol.")
    t = kelvin - fluid.base[0]
    density = _power_sum(fluid.density, t, share)
    heat = _power_sum(fluid.specific_heat, t, share)
    k = _power_sum(fluid.conductivity, t, share)
    out = {}
    if mixture:
        viscosity = math.exp(_power_sum(fluid.viscosity, t, share))
        out["freezing_point"] = low - 273.15
        if kelvin < low + 3.0:
            ctx.warn("near_freezing", "Less than 3 K above the freezing point.")
    else:
        b = fluid.viscosity[0]
        viscosity = math.exp(b[0] / (kelvin + b[1]) - b[2])
    if fluid.vapour and kelvin >= VAPOUR_FROM[v["fluid"]]:
        d = fluid.vapour
        if v["fluid"] == "dowtherm_q":
            x = 1.0 / (kelvin + d[0])
            out["vapour_pressure"] = math.exp(math.log(x + x**2) * d[1] + d[2]) / 1000.0
        else:
            out["vapour_pressure"] = math.exp(d[0] / (kelvin + d[1]) - d[2]) / 1000.0
        if out["vapour_pressure"] > 101.325:
            ctx.warn("above_boiling", "The oil boils at sea level pressure: the system has to be under pressure.")
    return {
        "density": density,
        "specific_heat": heat,
        "conductivity": k,
        "dynamic_viscosity": viscosity * 1000.0,
        "kinematic_viscosity": viscosity / density * 1e6,
        "prandtl": viscosity * heat / k,
        "specific_volume": 1000.0 / density,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Properties of thermal oil and of glycol and water mixtures",
        version="1.0.0",
        summary=(
            "Density, specific heat, thermal conductivity, viscosity and Prandtl number of three thermal oils and "
            "of mixtures of ethylene or propylene glycol with water at a temperature, with the freezing point of "
            "the mixture and the vapour pressure of the oil."
        ),
        keywords=(
            "thermal oil properties",
            "Therminol 66 properties",
            "heat transfer fluid density viscosity",
            "ethylene glycol water properties",
            "propylene glycol freezing point",
            "glycol mixture viscosity",
            "Dowtherm Q",
            "导热油物性",
            "乙二醇水溶液 物性",
            "丙二醇 冰点",
            "防冻液 粘度 比热",
            "载冷剂 物性",
        ),
        inputs=(
            Param(
                "fluid",
                "Three thermal oils by their trade names, or a mixture of glycol and water.",
                kind="choice",
                choices=tuple(FLUIDS),
            ),
            temperature("temperature", "Temperature of the fluid.", "t"),
            Param(
                "glycol_fraction",
                "Mass of glycol per mass of mixture; for the mixtures only.",
                unit="1",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_max=0.6,
            ),
        ),
        outputs=(
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("specific_heat", "Specific heat.", "J/(kg*K)", "c"),
            Output("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            Output("dynamic_viscosity", "Dynamic viscosity.", "mPa*s", "μ"),
            Output("kinematic_viscosity", "Kinematic viscosity.", "mm**2/s", "ν"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("freezing_point", "Temperature at which the first ice forms; mixtures only.", "degC", "t_F"),
            Output(
                "vapour_pressure",
                "Vapour pressure of the oil; from the temperature on where the source gives it.",
                "kPa",
                "p_v",
            ),
            Output("specific_volume", "Volume that 1 kg takes.", "L/kg", "V"),
        ),
        formulas=(
            "y = Σ_i Σ_j a_ij·(T − T_0)^i·(w − w_0)^j for ρ, c, k and, for the mixtures, ln μ; T = t + 273.15 K",
            (
                "oil: μ = exp[b_1/(T + b_2) − b_3], p_v = exp[d_1/(T + d_2) − d_3]; Dowtherm Q: p_v = exp[d_3 + "
                "d_2·ln(x + x²)], x = 1/(T + d_1)"
            ),
            "t_F = Σ_j f_j·(w − w_0)^j − 273.15 K",
            "ν = μ/ρ, Pr = μ·c/k, V = 1/ρ",
        ),
        assumptions=(
            "The liquid is new and clean, at a pressure that keeps it from boiling.",
            "The glycol is pure; the inhibitors of a commercial product are left out.",
        ),
        limitations=(
            "Oils age: viscosity and vapour pressure of used oil differ. Ask for an analysis.",
            "The highest film temperature allowed by the maker of the oil is not checked here.",
            (
                "The mixtures reach from the freezing point to 100 °C and up to 60 % glycol by mass; by volume the "
                "figure is a little lower."
            ),
            "The values are fits to data of the makers and of the literature, not guaranteed properties.",
        ),
        sources=(COOLPROP,),
        related=(
            "mechanical/H-3101",
            "mechanical/H-9105",
            "mechanical/H-3303",
        ),
        formula=_formula,
    )
)
