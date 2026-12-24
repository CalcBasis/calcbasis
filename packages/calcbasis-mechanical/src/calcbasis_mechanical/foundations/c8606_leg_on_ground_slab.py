"""mechanical/C-8606 — Equipment leg on a ground slab."""

from __future__ import annotations

import cmath
import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._concrete import CONCRETE, cube, gb50010
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-8606"
_THEORY = Source(
    title="Thin plate on springs (Winkler), solution with Kelvin functions",
    license_status="public_domain_theory",
    note="Bending of a large plate under an even load on a circle and under a point load, derived here from the plate equation.",
)
POISSON = 0.2


def _kelvin(x):
    """First derivatives of ker and kei, and the second derivative of kei, from the series of K0 and K1 at x·e^(iπ/4)."""
    turn = complex(math.sqrt(0.5), math.sqrt(0.5))
    z = x * turn
    square, term = z * z / 4.0, complex(1.0)
    euler, harmonic = 0.5772156649015329, 0.0
    i0 = k0 = i1 = s1 = 0j
    for k in range(60):
        i0 += term
        k0 += term * harmonic
        i1 += term / (k + 1)
        s1 += term / (k + 1) * (2.0 * harmonic + 1.0 / (k + 1) - 2.0 * euler)
        term *= square / (k + 1) ** 2
        harmonic += 1.0 / (k + 1)
    log = cmath.log(z / 2.0)
    bessel_0 = k0 - (log + euler) * i0
    bessel_1 = 1.0 / z + log * i1 * z / 2.0 - z / 4.0 * s1
    first = -turn * bessel_1
    second = 1j * (bessel_0 + bessel_1 / z)
    return first.real, first.imag, second.imag


def _formula(v, ctx):
    fc_t = 0.55 * CONCRETE[v["concrete"]][1]
    modulus = 500.0 * round(1e5 / (2.2 + 34.7 / cube(v["concrete"])) / 500.0)
    h, load, springs = v["thickness"], v["leg_load"], v["subgrade_modulus"]
    if (v["plate_side"] is None) == (v["plate_diameter"] is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give plate_side or plate_diameter.",
            hint="plate_side is for a square plate, plate_diameter for a round one.",
        )
    radius = v["plate_diameter"] / 2.0 if v["plate_side"] is None else v["plate_side"] / math.sqrt(math.pi)
    stiffness = modulus * h**3 / (12.0 * (1.0 - POISSON**2)) / 1e6  # kN·m
    size = (stiffness / springs) ** 0.25  # m
    a = radius / 1000.0 / size
    if a > 3.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the plate is larger than three times the stiffness radius of the slab.",
            hint="Treat the load as an even load on the soil.",
        )
    ker_1, kei_1, _ = _kelvin(a)
    moment = (1.0 + POISSON) * load * kei_1 / (2.0 * math.pi * a)
    pressure = load / (math.pi * (radius / 1000.0) ** 2) * (1.0 + a * ker_1)
    others = 0.0
    if (v["neighbour_count"] is None) != (v["neighbour_distance"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neighbour_count and neighbour_distance belong together.",
            hint="Leave out both for one leg.",
        )
    if v["neighbour_count"] is not None:
        far = v["neighbour_distance"] / size
        if v["neighbour_distance"] * 1000.0 < 2.0 * radius:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the plates of the legs overlap.",
                hint="neighbour_distance is in metres, from centre to centre.",
            )
        if far < 8.0:
            _, kei_1, kei_2 = _kelvin(far)
            slope = kei_1 / far
            others = (
                v["neighbour_count"]
                * load
                / (2.0 * math.pi)
                * max(kei_2 + POISSON * slope, slope + POISSON * kei_2, 0.0)
            )
    gain = (0.7 + 120.0 / min(max(h, 400.0), 1600.0)) * 1.55
    strength = gain * fc_t * h**2 / 6.0 / 1000.0  # kN·m per metre
    punching = 0.7 * fc_t * math.pi * (2.0 * radius + h) * h / 1000.0
    use = max((moment + others) / strength, load / punching)
    if use > 1.0 + 1e-9:
        ctx.warn(
            "slab_overloaded",
            f"The slab is used to {100.0 * use:.4g} %. Use a larger plate, a thicker slab or a footing.",
        )
    if v["edge_distance"] is not None and v["edge_distance"] < 3.0 * size:
        ctx.warn(
            "near_an_edge",
            f"The leg stands closer than {3.0 * size:.3g} m to an edge or an open joint. The slab bends more there than this calculation shows.",
        )
    return {
        "utilization": 100.0 * use,
        "moment": moment + others,
        "moment_strength": strength,
        "neighbour_moment": others,
        "bending_stress": 6000.0 * (moment + others) / h**2,
        "punching_strength": punching,
        "stiffness_radius": size,
        "soil_pressure": pressure,
        "deflection": 1000.0 * pressure / springs,
        "plate_pressure": 1000.0 * load / (math.pi * radius**2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equipment leg on a ground slab",
        version="1.0.0",
        summary="Bending, deflection and punching of a plain concrete ground slab below the leg of a tank, vessel or machine, as a thin plate on springs, with the strength of GB/T 50010, Appendix D.",
        keywords=(
            "slab on grade",
            "ground slab",
            "concentrated load",
            "equipment leg",
            "rack leg",
            "Westergaard",
            "plate on elastic foundation",
            "floor slab load",
            "地坪承载",
            "设备支腿",
            "地面板",
            "集中荷载",
            "弹性地基板",
            "素混凝土地面",
            "支腿垫板",
        ),
        inputs=(
            positive("leg_load", "Design load of the leg.", "kN", "P"),
            positive("plate_side", "Side of a square foot plate.", "mm", "c_p", False),
            positive("plate_diameter", "Diameter of a round foot plate, instead.", "mm", "d_p", False),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            Param("concrete", "Concrete grade.", kind="choice", choices=tuple(CONCRETE), symbol="C"),
            positive(
                "subgrade_modulus", "Modulus of subgrade reaction below the slab (C-5001 to C-5003).", "kN/m**3", "k_s"
            ),
            positive("neighbour_distance", "Distance to the other legs, from centre to centre.", "m", "s", False),
            Param(
                "neighbour_count",
                "Number of other legs at this distance.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            not_negative(
                "edge_distance", "Distance from the leg to the nearest edge or open joint.", "m", "c_e", False
            ),
        ),
        outputs=(
            Output("utilization", "Worse of bending and punching.", "percent", "η"),
            Output("moment", "Largest moment in the slab per metre, with the neighbours.", "kN*m/m", "m_d"),
            Output("moment_strength", "Moment that plain concrete can carry per metre.", "kN*m/m", "m_R"),
            Output("neighbour_moment", "Part of the moment from the other legs.", "kN*m/m", "m_n"),
            Output("bending_stress", "Bending stress at the underside.", "MPa", "σ_b"),
            Output("punching_strength", "Load at which the plate would punch through plain concrete.", "kN", "F_R"),
            Output("stiffness_radius", "Radius of relative stiffness of the slab.", "m", "L_s"),
            Output("soil_pressure", "Pressure on the soil below the leg.", "kPa", "p_s"),
            Output("deflection", "Settlement of the slab below the leg.", "mm", "w_0"),
            Output("plate_pressure", "Pressure below the foot plate.", "MPa", "q"),
        ),
        formulas=(
            "L_s = (E_c·h³/(12·(1 − ν²)·k_s))^(1/4), α = a/L_s, a the radius of the plate",
            "m_0 = (1 + ν)·P·kei′(α)/(2·π·α)",
            "p_s = q·(1 + α·ker′(α)), w_0 = p_s/k_s",
            "m_n = n·P/(2·π)·max(kei″ + ν·kei′/x, kei′/x + ν·kei″), x = s/L_s",
            "m_d = m_0 + m_n ≤ m_R = γ·f_ct·h²/6, f_ct = 0.55·f_t",
            "γ = 1.55·(0.7 + 120 mm/h), h from 400 to 1600 mm",
            "F_R = 0.7·f_ct·π·(2·a + h)·h",
        ),
        assumptions=(
            "The slab is large, plain or with steel against cracks only, and lies on the soil everywhere.",
            "A square plate counts as a circle of the same area. Poisson's ratio is 0.2.",
            "The moments of the neighbours are added as if all pointed the same way, on the safe side.",
            "GB/T 50010 has no punching rule for plain concrete. The formula for reinforced slabs is used here with the strength of plain concrete and the full thickness, which is our reading.",
        ),
        limitations=(
            SCOPE,
            "At an edge or a corner the slab bends more. Keep three stiffness radii away or use thickened edges.",
            "Shrinkage, temperature and curling add stress that is not included.",
            "For a leg with uplift or shear check the anchors (C-8704, C-8705).",
            "Vehicles and loads that repeat need a check for fatigue.",
        ),
        sources=(
            _THEORY,
            gb50010(
                "4.1.5, 6.5.1, 7.2.4, D.2.2, D.3.1",
                "Modulus, punching, plastic factor and bending strength of plain concrete.",
            ),
        ),
        related=(
            "mechanical/G-9405",
            "mechanical/C-5001",
            "mechanical/C-1408",
            "mechanical/C-8704",
        ),
        formula=_formula,
    )
)
