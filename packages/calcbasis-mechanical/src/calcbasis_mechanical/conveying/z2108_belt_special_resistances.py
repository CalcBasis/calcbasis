"""mechanical/Z-2108 — special resistances of a belt conveyor: tilted idlers, skirts, cleaners and ploughs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BELT_WIDTH, SLOPE, G, belt_code, density

CALC_ID = "mechanical/Z-2108"


def _together(v, names):
    """True if all of these inputs are given, False if none is."""
    given = [n for n in names if v[n] is not None]
    if given and len(given) < len(names):
        missing = [n for n in names if v[n] is None]
        raise CalcError(
            "missing_input", f"{CALC_ID}: {given[0]} also needs {', '.join(missing)}.", hint="Give all or none of them."
        )
    return bool(given)


def _formula(v, ctx):
    volume = v["flow"] / 3.6 / v["bulk_density"]
    load = v["flow"] / 3.6 / v["speed"]
    level = math.cos(math.radians(v["slope"]))
    carry = _together(v, ("tilt_angle", "tilted_length", "trough_angle"))
    back = _together(v, ("return_tilt_angle", "return_tilted_length"))
    skirts = _together(v, ("skirt_length", "skirt_width"))
    if (carry or back) and v["belt_mass"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: tilted idlers need belt_mass.", hint="Mass per metre of belt.")
    parts = {
        "tilt_resistance": 0.0,
        "return_tilt_resistance": 0.0,
        "skirt_resistance": 0.0,
        "cleaner_resistance": 1000.0 * v["cleaner_pressure"] * v["cleaner_friction"] * (v["cleaner_area"] or 0.0),
        "plough_resistance": v["ploughs"] * v["belt_width"] / 1000.0 * v["plough_factor"],
    }
    rub = v["roller_friction"] * G * level
    if carry:
        trough = 0.4 if v["trough_angle"] <= 30.0 else 0.5
        lean = math.sin(math.radians(v["tilt_angle"]))
        parts["tilt_resistance"] = trough * rub * v["tilted_length"] * (v["belt_mass"] + load) * lean
    if back:
        lean = math.sin(math.radians(v["return_tilt_angle"])) * math.cos(math.radians(v["return_trough_angle"]))
        parts["return_tilt_resistance"] = rub * v["return_tilted_length"] * v["belt_mass"] * lean
    if skirts:
        side = v["skirt_friction"] * volume**2 * v["bulk_density"] * G * v["skirt_length"]
        parts["skirt_resistance"] = side / (v["speed"] * v["skirt_width"] / 1000.0) ** 2
    total = sum(parts.values())
    return {**parts, "total_resistance": total, "power": total * v["speed"] / 1000.0}


register(
    Calculation(
        id=CALC_ID,
        name="Special resistances of a belt conveyor: tilted idlers, skirts, cleaners and ploughs",
        version="1.0.0",
        summary="Drag of tilted carrying and return idlers, friction on skirts beyond the loading zone, belt cleaners and discharge ploughs, each and in sum.",
        keywords=(
            "special resistances",
            "tilted idler drag",
            "skirt friction",
            "belt cleaner resistance",
            "discharge plough resistance",
            "特种阻力",
            "托辊前倾阻力",
            "导料槽阻力",
            "清扫器阻力",
            "犁式卸料器阻力",
        ),
        inputs=(
            BELT_WIDTH,
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("flow", "Mass flow.", unit="t/h", symbol="Q", hard_min=0.0),
            density(),
            Param(
                "belt_mass",
                "Mass of the belt per metre, for tilted idlers.",
                unit="kg/m",
                symbol="m_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SLOPE,
            Param(
                "roller_friction",
                "Friction between belt and rollers, 0.3 to 0.4.",
                symbol="μ_0",
                required=False,
                default=0.4,
                default_reason="highest value of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "tilt_angle",
                "Forward tilt of the side carrying rollers.",
                unit="deg",
                symbol="i",
                required=False,
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "tilted_length",
                "Length of conveyor with tilted carrying idlers.",
                unit="m",
                symbol="L_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "trough_angle",
                "Trough angle of the carrying idlers.",
                unit="deg",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "return_tilt_angle",
                "Forward tilt of two-roll return idlers.",
                unit="deg",
                symbol="i_r",
                required=False,
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "return_tilted_length",
                "Length of conveyor with tilted return idlers.",
                unit="m",
                symbol="L_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "return_trough_angle",
                "Trough angle of the return idlers.",
                unit="deg",
                symbol="τ",
                required=False,
                default=0.0,
                default_reason="flat return",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "skirt_length",
                "Length of skirts beyond the zone where the material speeds up.",
                unit="m",
                symbol="l_sk",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "skirt_width",
                "Clear width between the skirt plates.",
                unit="mm",
                symbol="b_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "skirt_friction",
                "Friction between material and skirts, 0.5 to 0.7.",
                symbol="μ_2",
                required=False,
                default=0.7,
                default_reason="highest value of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "cleaner_area",
                "Contact area of all belt cleaners together: width of the belt times thickness of the blades.",
                unit="m**2",
                symbol="A_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "cleaner_pressure",
                "Pressure of the blades on the belt, 30 to 100 kPa.",
                unit="kPa",
                symbol="p",
                required=False,
                default=100.0,
                default_reason="highest value of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cleaner_friction",
                "Friction of the blades, 0.6 to 0.7.",
                symbol="μ_3",
                required=False,
                default=0.7,
                default_reason="highest value of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "ploughs",
                "Ploughs that touch the belt at the same time.",
                symbol="n_p",
                required=False,
                default=0,
                default_reason="none",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "plough_factor",
                "Resistance of a plough per metre of belt width.",
                unit="N/m",
                symbol="K_a",
                required=False,
                default=1500.0,
                default_reason="usual value of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_resistance", "Sum of all special resistances.", "N", "R_sp"),
            Output("tilt_resistance", "Tilted carrying idlers.", "N", "R_t"),
            Output("return_tilt_resistance", "Tilted return idlers.", "N", "R_tr"),
            Output("skirt_resistance", "Skirts.", "N", "R_sk"),
            Output("cleaner_resistance", "Belt cleaners.", "N", "R_bc"),
            Output("plough_resistance", "Ploughs.", "N", "R_p"),
            Output("power", "Power for the sum.", "kW", "P"),
        ),
        formulas=(
            "R_t = C_1·μ_0·L_1·g·(m_B + m_G)·cos δ·sin i, C_1 = 0.4 for λ ≤ 30°, else 0.5",
            "R_tr = μ_0·L_r·g·m_B·cos τ·cos δ·sin i_r",
            "R_sk = μ_2·Q_v²·ρ·g·l_sk/(V²·b_1²), Q_v = Q/(3.6·ρ)",
            "R_bc = A_1·p·μ_3, R_p = n_p·B·K_a",
            "R_sp = R_t + R_tr + R_sk + R_bc + R_p",
        ),
        assumptions=(
            "The skirts carry the side pressure of a liquid of the bulk density, as in the code.",
            "Each part that is left out counts as zero.",
        ),
        limitations=(
            "The code gives no formula for trippers or for turning over the return belt here.",
            "For cleaners the code also names 360 to 530 N per metre of blade; the pressure formula with its highest values can give more.",
        ),
        sources=(belt_code("Clause 8.5.1.4, equations 18 to 24", "Read for all resistances and friction values."),),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2104",
            "mechanical/Z-2106",
        ),
        formula=_formula,
    )
)
