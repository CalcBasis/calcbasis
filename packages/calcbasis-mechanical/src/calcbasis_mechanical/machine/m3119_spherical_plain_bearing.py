"""mechanical/M-3119 — life, static safety and pV value of a steel spherical plain bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3119"
THK = Source(
    title="Selecting a Spherical Plain Bearing",
    publisher="THK",
    license_status="method_cited",
    section="Service life, equivalent radial load, static safety factor, pV value",
    url="https://www.thk.com/eu/en/products/joints/spherical_plain_bearing/selection/0001/",
    note="Read on 2026-12-23. The dimension factor and the material factor are read from the marks of two scales, within about 1 %.",
)
# marks of the two scales of the source
SIZE = {
    40.0: 1.0, 50.0: 1.21, 60.0: 1.41, 70.0: 1.60, 80.0: 1.79, 90.0: 1.99, 100.0: 2.19, 110.0: 2.38, 120.0: 2.57,
    130.0: 2.75, 140.0: 2.90, 150.0: 3.05, 200.0: 3.88, 250.0: 4.68, 300.0: 5.48,
}  # fmt: skip
MATERIAL = {
    0.4: 0.46, 0.6: 0.72, 0.8: 0.89, 1.0: 1.0, 2.0: 1.27, 4.0: 1.56, 6.0: 1.78, 8.0: 1.95, 10.0: 2.10, 15.0: 2.37,
    20.0: 2.57, 30.0: 2.83,
}  # fmt: skip
THRUST = ((0.1, 0.8), (0.2, 1.0), (0.3, 1.5), (0.4, 2.5), (0.5, 3.0))
LIMIT_PV = 400.0


def between(table: dict, x: float, scale=float) -> float:
    keys = list(table)
    for low, high in zip(keys, keys[1:], strict=False):
        if x <= high:
            part = (scale(x) - scale(low)) / (scale(high) - scale(low))
            return table[low] + part * (table[high] - table[low])
    return table[keys[-1]]


def _formula(v, ctx):
    radial, axial, ball = v["radial_load"], v["axial_load"], v["ball_diameter"]
    rotating = v["motion"] == "rotating"
    if rotating:
        if v["half_angle"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: half_angle belongs to an oscillating bearing.",
                hint="Leave it out; a full turn counts as a half angle of 90°.",
            )
        angle = 90.0
    else:
        need(CALC_ID, v, "an oscillating bearing", "half_angle")
        angle = v["half_angle"]
    ratio = axial / radial
    if ratio > THRUST[-1][0] * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial load is {ratio:.3g} of the radial load. The method ends at 0.5.",
            hint="Use a spherical plain thrust bearing or an angular contact type.",
        )
    factor = 0.0 if axial == 0.0 else next(y for limit, y in THRUST if ratio <= limit * (1.0 + 1e-12))
    load = radial + factor * axial
    share = v["dynamic_load_rating"] / load
    if share < 0.4 * (1.0 - 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is {1.0 / share:.3g} times the dynamic load rating. The method ends at 2.5 times.",
            hint="Take a larger bearing.",
        )
    if ball > 300.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the scale of the dimension factor ends at a spherical diameter of 300 mm.",
            hint="Ask the maker for larger bearings.",
        )
    warm = v["temperature"]
    if v["sealed"] == "yes" and warm > 80.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a sealed bearing goes up to 80 °C, not {warm:g} °C.",
            hint="Take a bearing without a seal, up to 180 °C.",
        )
    direction = 5.0 if v["load_direction"] == "alternating" else 1.0
    lubrication = 1.0 if v["regular_lubrication"] == "yes" else 0.08
    heat = 0.7 if warm > 150.0 else 1.0
    size = 1.0 if ball <= 40.0 else between(SIZE, ball)
    material = between(MATERIAL, max(share, 0.4), math.log)
    if share > 30.0:
        ctx.warn(
            "light_load", "The load is below 1/30 of the rating, the end of the scale. The factor for 1/30 is used."
        )
    life = direction * lubrication * heat * size * material * 3.0 / (ball * angle) * share * 1e8
    out = {
        "life": life / 1e6,
        "equivalent_load": load,
        "load_ratio": share,
        "thrust_factor": factor,
        "direction_factor": direction,
        "lubrication_factor": lubrication,
        "temperature_factor": heat,
        "dimension_factor": size,
        "material_factor": material,
    }
    if v["static_load_rating"] is not None:
        out["static_safety"] = v["static_load_rating"] / load
        if out["static_safety"] < 3.0 * (1.0 - 1e-12):
            ctx.warn("static_safety", "The static safety is below 3, the usual lowest value.")
    rate = v["frequency"]
    if rate is not None:
        speed = math.pi * ball * angle * rate / 5400.0
        out["life_hours"] = life / (60.0 * rate)
        out["sliding_speed"] = speed
        top = 300.0 if rotating else 100.0
        if speed > top * (1.0 + 1e-12):
            ctx.warn("sliding_speed", f"The sliding speed of {speed:.4g} mm/s is above {top:g} mm/s.")
    if v["outer_ring_width"] is not None:
        out["contact_pressure"] = 1000.0 * load / (ball * v["outer_ring_width"])
        if rate is not None:
            out["pv_value"] = out["contact_pressure"] * speed / 1000.0
            if out["pv_value"] * 1000.0 > LIMIT_PV * (1.0 + 1e-12):
                ctx.warn(
                    "pv_value",
                    "pV is above 0.4 MPa·m/s, the limit for steady motion under a load of one direction. The bearing gets hot.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spherical plain bearing: life, static safety and pV",
        version="1.0.0",
        summary="Number of swings until a steel spherical plain bearing is worn out, from load, size, swing angle, lubrication and "
        "temperature, with the static safety and the pV value.",
        keywords=(
            "spherical plain bearing life",
            "spherical bearing",
            "rod end bearing life",
            "joint bearing",
            "oscillating plain bearing",
            "pV value spherical bearing",
            "关节轴承",
            "关节轴承寿命",
            "向心关节轴承",
            "杆端关节轴承",
            "摆动轴承寿命",
        ),
        inputs=(
            positive("dynamic_load_rating", "Basic dynamic load rating from the catalogue.", "kN", "C"),
            positive("radial_load", "Radial load.", "kN", "F_r"),
            Param(
                "axial_load",
                "Axial load.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="pure radial load",
                hard_min=0.0,
            ),
            positive("ball_diameter", "Diameter of the spherical surface.", "mm", "D_a"),
            Param(
                "motion",
                "Kind of the motion.",
                kind="choice",
                choices=("oscillating", "rotating"),
                default="oscillating",
                default_reason="the usual use",
            ),
            positive(
                "half_angle",
                "Swing to one side of the middle position.",
                "deg",
                "β",
                required=False,
                hard_max=90.0,
            ),
            optional("frequency", "Swings back and forth, or turns, per minute.", "1/min", "f"),
            Param(
                "load_direction",
                "Does the load keep its direction, or does it change to the other side?",
                kind="choice",
                choices=("fixed", "alternating"),
                default="fixed",
                default_reason="the lower life",
            ),
            Param(
                "regular_lubrication",
                "Is the bearing greased again at regular times?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="the lower life",
            ),
            Param(
                "sealed",
                "Does the bearing have seals?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="open bearing",
            ),
            Param(
                "temperature",
                "Temperature of the bearing.",
                unit="degC",
                symbol="t",
                default=20.0,
                default_reason="room temperature",
                hard_min=-30.0,
                hard_max=180.0,
            ),
            optional("static_load_rating", "Basic static load rating from the catalogue.", "kN", "C_0"),
            optional("outer_ring_width", "Width of the outer ring, for the pressure.", "mm", "B"),
        ),
        outputs=(
            Output("life", "Life in million swings or turns (1 = 10⁶).", "1", "G"),
            Output("life_hours", "Life in hours.", "h", "G_h"),
            Output("equivalent_load", "Equivalent radial load.", "kN", "P"),
            Output("static_safety", "Static load rating over the load; 3 or more is usual.", "1", "f_s"),
            Output("contact_pressure", "Pressure on the spherical surface.", "MPa", "p"),
            Output("sliding_speed", "Mean sliding speed.", "mm/s", "V"),
            Output("pv_value", "Pressure times sliding speed; up to 0.4 is recommended.", "MPa*m/s", "p·V"),
            Output("load_ratio", "Dynamic load rating over the load.", "1", "C/P", True),
            Output("thrust_factor", "Factor for the axial load.", "1", "Y", True),
            Output("direction_factor", "Factor for the load direction.", "1", "b_1", True),
            Output("lubrication_factor", "Factor for the lubrication.", "1", "b_2", True),
            Output("temperature_factor", "Factor for the temperature.", "1", "b_3", True),
            Output("dimension_factor", "Factor for the size.", "1", "b_4", True),
            Output("material_factor", "Factor for the material.", "1", "b_5", True),
        ),
        formulas=(
            "G = b_1·b_2·b_3·b_4·b_5·3/(D_a·β)·(C/P)·10⁸, D_a in mm, β in degrees, β = 90° for a full turn",
            "b_1 = 1 or 5 (alternating), b_2 = 1 or 0.08 (no regular lubrication), b_3 = 1 up to 150 °C, then 0.7",
            "b_4 = 1 up to D_a = 40 mm, 2.19 at 100 mm, 5.48 at 300 mm",
            "b_5 = 0.46 at C/P = 0.4, 1 at 1, 2.10 at 10, 2.83 at 30",
            "P = F_r + Y·F_a, Y = 0.8, 1, 1.5, 2.5, 3 for F_a/F_r up to 0.1, 0.2, 0.3, 0.4, 0.5",
            "f_s = C_0/P, p = P/(D_a·B), V = π·D_a·β·f/(90·60), p·V ≤ 0.4 MPa·m/s",
        ),
        assumptions=(
            "Steel sliding on steel. The bearing is worn out when its clearance or its temperature gets too high.",
            "Load and speed stay the same.",
        ),
        limitations=(
            "The life is an empirical value. Dirt, water and shocks can shorten it a lot.",
            "It is the method of one maker. Other makers rate their bearings in another way, so use the load rating and the method "
            "of the same maker.",
            "It is not for maintenance-free bearings with a PTFE lining.",
        ),
        sources=(THK,),
        related=("mechanical/M-3110", "mechanical/M-3101"),
        formula=_formula,
    )
)
