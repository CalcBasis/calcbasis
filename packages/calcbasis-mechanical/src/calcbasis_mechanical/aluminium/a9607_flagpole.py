"""mechanical/A-9607 — aluminium flagpoles and lighting poles in wind (NAAMM FP 1001-07)."""

from __future__ import annotations

from math import ceil, pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, choice, load, need, outside, passes, positive

CALC_ID = "mechanical/A-9607"
GRAVITY = 9.80665
WIND_INCREASE = 1.33  # section 6.7
STEP = 1000.0  # mm, longest slice of the pole; the guide allows 4.6 m
FLAG = {"nylon_or_cotton": 0.0730, "polyester": 0.1022}  # equations 4M and 5M
# 6063-T6, tables 6.8.1 to 6.8.3 and equations 28M, 29M: yield, plain bending, shear, first R/t, intercept, slope, last R/t
METAL = {
    "unwelded": (172.0, 124.0, 59.0, 33.0, 190.6, 11.67, 102.0),
    "welded": (55.0, 55.0, 27.0, 62.0, 88.3, 4.21, 206.0),
}


def _height_factor(height):
    return 0.86 if height <= 5.0 else 2.01 * (height / 274.0) ** (2.0 / 9.5)


def _drag(speed, diameter):
    product = speed * diameter
    if product < 5.33:
        return 1.10
    return 0.45 if product > 10.66 else 9.69 / product**1.3


def _ring(outer, wall):
    inner = outer - 2.0 * wall
    return pi * (outer**2 - inner**2) / 4.0, pi * (outer**4 - inner**4) / 64.0


def _formula(v, ctx):
    height, base, top = v["height"], v["base_diameter"], v["top_diameter"]
    taper = v["taper_length"]
    wall, upper = v["base_wall"], v["taper_wall"] if v["taper_wall"] is not None else v["base_wall"]
    if top > base * (1.0 + EPS):
        raise bad("The top is wider than the base.", "Check the two diameters.")
    if taper > height * (1.0 + EPS):
        raise bad("The tapered part is longer than the pole.", "Check taper_length.")
    if taper == 0.0 and top < base * (1.0 - EPS):
        raise bad("The pole gets thinner but has no tapered length.", "Enter taper_length.")
    if 2.0 * wall >= base or 2.0 * upper >= top:
        raise bad("The walls fill the whole tube.", "Check the wall thicknesses.")
    if height > 91400.0:
        raise outside(CALC_ID, "the pole must be at most 91.4 m high.", "Use a full wind study.")
    speed, gust = v["wind_speed"], v["gust_factor"]
    straight = height - taper
    ground = v["base_height"] / 1.0e3
    pressure = 0.613 * speed**2 * gust  # N/m², without height and drag factors
    force = moment = weight = gyration = 0.0
    for start, length, thick in ((0.0, straight, wall), (straight, taper, upper)):
        if length <= 0.0:
            continue
        count = ceil(length / STEP - EPS)
        part = length / count
        for k in range(count):
            level = start + (k + 0.5) * part
            across = base - (base - top) * max(0.0, level - straight) / taper if taper > 0.0 else base
            push = (
                pressure * _height_factor(ground + level / 1.0e3) * _drag(speed, across / 1.0e3) * across * part / 1.0e6
            )
            area, inertia = _ring(across, thick)
            force += push
            moment += push * level / 1.0e3
            weight += area * part * v["density"] * GRAVITY / 1.0e9
            gyration += sqrt(inertia / area) * part / height
    dead = weight * (1.0 + v["fittings_share"])
    flag = flag_moment = 0.0
    out = {}
    if v["flag_width"] is not None or v["flag_length"] is not None:
        hoist, fly = need(v, "flag_width", "A flag"), need(v, "flag_length", "A flag")
        if hoist > height:
            raise bad("The flag is taller than the pole.", "Check the sizes.")
        flag = FLAG[v["flag_cloth"]] * speed**2 * sqrt(hoist * fly / 1.0e6)
        flag *= _height_factor(ground + height / 1.0e3) * gust
        flag_moment = flag * (height - hoist / 2.0) / 1.0e3
        out["flag_force"] = flag / 1.0e3
    head = v["head_area"] * 1.0e-6 * pressure * _height_factor(ground + height / 1.0e3)
    bending = moment + flag_moment + head * height / 1.0e3  # N·m
    shear = force + flag + head
    area, inertia = _ring(base, wall)
    _, light = _ring(top, upper)
    axial = dead + v["head_weight"] * 1.0e3
    yields, plain, cut, first, intercept, slope, last = METAL["welded" if v["base_metal"] == "welded" else "unwelded"]
    slender = (base - wall) / 2.0 / wall
    if slender > last * (1.0 + EPS):
        raise outside(
            CALC_ID, f"the radius of the base is more than {last:.0f} wall thicknesses.", "Use a thicker wall."
        )
    if slender > first:
        plain = min(plain, intercept - slope * sqrt(slender))
    factor = 0.85 if v["base_metal"] == "aged_after_welding" else 1.0
    allowed, allowed_shear = WIND_INCREASE * factor * plain, WIND_INCREASE * factor * cut
    modulus = v["modulus"]
    carried = 0.38 * dead + v["head_weight"] * 1.0e3 * (inertia / light) ** (1.0 / 3.0)
    amplifier = 1.0 - carried * height**2 / (2.46 * modulus * inertia) / 0.52
    if amplifier <= 0.0:
        raise outside(CALC_ID, "the pole would buckle under the weight.", "Use a stiffer pole.")
    press = axial / area
    bend = bending * 1.0e3 / (2.0 * inertia / base)
    slide = 2.0 * shear / area
    ratio = (
        press / (0.6 * factor * yields * WIND_INCREASE) + bend / (amplifier * allowed) + (slide / allowed_shear) ** 2
    )
    if press > 0.26 * yields and v["head_weight"] > 0.0:
        ctx.warn(
            "heavy_head",
            "The rule for a load at the top holds only up to an axial stress of 0.26 times the yield stress.",
        )
    passes(ctx, ratio, "The base of the pole")
    return {
        "utilization": ratio,
        "base_moment": bending / 1.0e3,
        "base_shear": shear / 1.0e3,
        "axial_load": axial / 1.0e3,
        "pole_force": force / 1.0e3,
        "pole_moment": moment / 1.0e3,
        **out,
        "bending_stress": bend,
        "axial_stress": press,
        "shear_stress": slide,
        "allowed_bending": allowed,
        "allowed_shear": allowed_shear,
        "allowed_axial": pi**2 * modulus / (1.95 * (2.0 * height / gyration) ** 2),
        "amplification": amplifier,
        "wall_slenderness": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium flagpole or lighting pole in wind (NAAMM FP 1001-07)",
        version="1.0.0",
        summary=(
            "Wind on a round straight or cone-tapered pole of 6063-T6, the drag of its flag or lamp head, and the combined "
            "stress at the base, by the US guide for metal flagpoles."
        ),
        keywords=(
            "aluminum flagpole wind load flag drag",
            "NAAMM FP 1001 flagpole design",
            "tapered aluminum light pole base bending stress",
            "旗杆 风荷载 铝合金",
            "铝合金 灯杆 锥形 根部弯矩",
            "旗帜 风阻力 旗杆计算",
        ),
        inputs=(
            positive("height", "Height of the pole above its fixing.", "mm", "L"),
            positive("base_diameter", "Outer diameter at the base.", "mm", "D_b"),
            positive("top_diameter", "Outer diameter at the top.", "mm", "D_t"),
            load("taper_length", "Length of the tapered part at the top; 0 for a straight pole.", "mm", "L_t"),
            positive("base_wall", "Wall thickness of the straight part, or of the whole pole.", "mm", "t_b"),
            positive("taper_wall", "Wall thickness of the tapered part, if it differs.", "mm", "t_t", required=False),
            positive(
                "wind_speed",
                "3-second gust speed at 10 m in open country with a return period of 50 years.",
                "m/s",
                "V",
                hard_max=90.0,
            ),
            positive("flag_width", "Flag: size along the pole.", "mm", "b", required=False),
            positive("flag_length", "Flag: size away from the pole.", "mm", "l", required=False),
            choice(
                "flag_cloth",
                "Cloth of the flag.",
                "nylon_or_cotton",
                "polyester",
                default="nylon_or_cotton",
                default_reason="The usual cloth.",
            ),
            load(
                "head_area",
                "Lamp head: drag coefficient times the area that faces the wind.",
                "mm**2",
                "A_h",
                default=0.0,
                default_reason="No head.",
            ),
            load("head_weight", "Lamp head: weight.", "kN", "P_T", default=0.0, default_reason="No head."),
            choice(
                "base_metal",
                "State of the metal at the base: unwelded; welded; aged_after_welding for walls to 10 mm welded in T4 with "
                "filler 4043 and then aged to T6.",
                "unwelded",
                "welded",
                "aged_after_welding",
            ),
            load(
                "base_height",
                "Height of the fixing above the ground, for a pole on a roof.",
                "mm",
                "z_0",
                default=0.0,
                default_reason="Pole on the ground.",
            ),
            positive(
                "gust_factor",
                "Gust factor.",
                "1",
                "G",
                hard_min=1.0,
                hard_min_exclusive=False,
                default=1.14,
                default_reason="Least value of the guide.",
            ),
            load(
                "fittings_share",
                "Weight of flag and fittings over the weight of the pole.",
                "1",
                "k_a",
                default=0.1,
                default_reason="Estimate in the example of the guide.",
            ),
            positive(
                "density",
                "Density of the metal.",
                "kg/m**3",
                "ρ",
                default=2768.0,
                default_reason="0.1 lb per cubic inch, as in the guide.",
            ),
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                default=68900.0,
                default_reason="Value of the guide.",
            ),
        ),
        outputs=(
            Output("utilization", "Combined stress ratio at the base; below 1.", "1", "U"),
            Output("base_moment", "Bending moment at the base.", "kN*m", "M_T"),
            Output("base_shear", "Shear force at the base.", "kN", "W_T"),
            Output("axial_load", "Weight at the base.", "kN", "D_P"),
            Output("pole_force", "Wind force on the pole itself.", "kN", "W_P"),
            Output("flag_force", "Wind force from the flag.", "kN", "W_F"),
            Output("bending_stress", "Bending stress at the base.", "MPa", "f_b"),
            Output("allowed_bending", "Allowable bending stress with wind.", "MPa", "F_b"),
            Output("shear_stress", "Shear stress at the base.", "MPa", "f_v"),
            Output("allowed_shear", "Allowable shear stress with wind.", "MPa", "F_v"),
            Output("axial_stress", "Axial stress at the base.", "MPa", "f_a"),
            Output("allowed_axial", "Allowable axial stress of the pole as a cantilever column.", "MPa", "F_a"),
            Output("pole_moment", "Moment at the base from wind on the pole.", "kN*m", "M_P", intermediate=True),
            Output("amplification", "Factor for the weight on the bent pole.", "1", "C_A", intermediate=True),
            Output("wall_slenderness", "Mean radius over wall at the base.", "1", "r_w", intermediate=True),
        ),
        formulas=(
            "C_h = 0.86 to 5 m, then 2.01·(z/274)^(2/9.5) with z in m",
            "C_d = 1.10 for V·d < 5.33 m²/s, 9.69/(V·d)^1.3 between, 0.45 above 10.66 m²/s",
            "W_P = Σ(0.613·V²·C_d·C_h·G·A_i), M_P = Σ(W_i·z_i), slices of at most 1 m",
            "W_F = 0.0730·V²·√(b·l)·C_h·G for nylon and cotton, 0.1022 for polyester",
            "W_T = W_P + W_F + W_h, W_h = 0.613·V²·C_h·G·A_h",
            "M_T = M_P + W_F·(L − b/2) + W_h·L",
            "f_a = D_P/A, f_b = M_T/S, f_v = 2·W_T/A",
            "F_b = 1.33·124 MPa for r_w ≤ 33, 1.33·(190.6 − 11.67·√r_w) to 102; F_v = 1.33·59 MPa",
            "F_b = 1.33·55 MPa for r_w ≤ 62, 1.33·(88.3 − 4.21·√r_w) to 206; F_v = 1.33·27 MPa (welded)",
            "C_A = 1 − (0.38·D_P0 + P_T·(I_B/I_T)^(1/3))·L²/(2.46·E·I_B)/0.52",
            "U = f_a/(0.6·F_y·1.33) + f_b/(C_A·F_b) + (f_v/F_v)²",
            "F_a = π²·E/(1.95·(2·L/r)²)",
        ),
        assumptions=(
            "The guide uses slices up to 4.6 m. Slices of 1 m change its own example by about 1 to 2 %.",
            "Values for welded metal and aged metal use 0.85 of the unwelded ones where the guide says so.",
            "D_P0 is the weight without the lamp head. Only the pole itself is checked, at its base.",
            "Wind on a lamp head acts at the top of the pole.",
        ),
        limitations=(
            "The speed is that of ASCE 7-05. The newer speed maps of ASCE 7 give higher, ultimate values that do not fit here.",
            "Check the anchor, the ground sleeve, the hand hole and any change of wall on their own.",
            "Swaying across the wind and fatigue of a lighting pole are not covered. The current highway code also asks for them.",
            "Only alloy 6063-T6.",
        ),
        sources=(
            Source(
                title="Guide Specifications for Design of Metal Flagpoles, ANSI/NAAMM FP 1001-07",
                publisher="National Association of Architectural Metal Manufacturers",
                url="https://acmelingo.net/wp-content/uploads/2021/01/FP1001-07.pdf",
                license_status="method_cited",
                section="Sections 3 to 6, appendix A",
                note="Loads, allowable stresses and an example. Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-2409", "mechanical/A-8301", "mechanical/A-9603"),
        formula=_formula,
    )
)
