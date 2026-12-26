"""mechanical/L-9207 — ice forces on piers and structures, EM 1110-2-1612 chapter 6."""

from __future__ import annotations

from math import atan, cos, exp, pi, radians, sin, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-9207"
G = 9.80665
PRESSURES = {"melting_disintegrated": 0.7e6, "melting_sound_floes": 1.1e6, "cold": 1.5e6}
# pressure at 1 m², least pressure and the area where it starts, in MPa and m²
AREA_CURVES = {"mean_plus_2_sd": (8.1, 1.5, 29.0), "mean_plus_3_sd": (13.0, 2.0, 42.0)}
ICE_WEIGHT, WATER_WEIGHT = 917.0 * G, 1000.0 * G
POISSON = 1.0 / 3.0


def _sloping(v, h, alpha):
    if v["ride_up_height"] is None:
        raise CalcError(
            "missing_input",
            "The force on a sloping structure needs the height to which the ice rides up.",
            hint="Give ride_up_height, the height above the water that the broken ice climbs.",
        )
    lean = alpha + atan(v["friction"])
    if lean >= pi / 2.0:
        raise CalcError(
            "out_of_scope",
            "The slope is too steep for the ice to ride up at this friction.",
            hint="Use the crushing force for steep faces, or lower slope_angle or friction.",
        )
    weight = ICE_WEIGHT * h * v["ride_up_height"] / sin(alpha)
    push = weight * (sin(alpha) + v["friction"] * cos(alpha))
    length = (v["elastic_modulus"] * 1e9 * h**3 / (12.0 * (1.0 - POISSON**2) * WATER_WEIGHT)) ** 0.25
    arm = 6.0 * length * exp(-pi / 4.0)
    below = arm - h * tan(lean)
    if below <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The ice crushes at the face before it bends.",
            hint="Use the crushing force, or lower slope_angle or friction.",
        )
    vertical = (v["flexural_strength"] * 1e6 * h**2 + arm * push * sin(alpha) + push * h * cos(alpha)) / below
    return vertical * tan(lean) + push * cos(alpha), vertical, length


def _formula(v, ctx):
    h, d = v["ice_thickness"], v["width"]
    given = v["crushing_pressure"]
    pressure = PRESSURES[v["ice_condition"]] if given is None else given * 1e6
    aspect = sqrt(5.0 * h / d + 1.0)
    crushing = aspect * pressure * d * h
    pier = crushing
    out = {"aspect_factor": aspect, "crushing_force": crushing / 1e3}
    slope = v["slope_angle"]
    if slope is not None:
        alpha = radians(slope)
        if slope < 75.0:
            bending = 0.5 * tan(alpha + radians(15.0)) * pressure * h**2
            out["pier_bending_force"] = bending / 1e3
            if d / h <= 6.0:
                pier = min(crushing, bending)
        else:
            ctx.warn("steep_face", "The bending force of the bridge codes is for slopes below 75°: crushing is used.")
    if v["small_stream"] == "yes":
        pier *= 0.5
    at_one, least, limit = AREA_CURVES[v["pressure_level"]]
    area = d * h
    if area < 0.1:
        ctx.warn("small_area", "The pressure-area curve starts at 0.1 m²; the pressure at 0.1 m² is used.")
    local = 1e6 * (least if area > limit else at_one / sqrt(max(area, 0.1)))
    out |= {"pier_force": pier / 1e3, "area_pressure": local / 1e6, "area_force": local * area / 1e3}
    if v["flexural_strength"] is not None:
        if slope is None:
            raise CalcError(
                "missing_input",
                "The force on a sloping structure needs its slope.",
                hint="Give slope_angle, measured from the horizontal.",
            )
        per_width, vertical, length = _sloping(v, h, radians(slope))
        out |= {
            "sloping_force": per_width * d / 1e3,
            "sloping_vertical_force": vertical * d / 1e3,
            "characteristic_length": length,
        }
    if v["floe_length"] is not None:
        out["splitting_force"] = 3.3 * h * v["fracture_toughness"] * sqrt(v["floe_length"])
        if v["ice_speed"] is not None:
            mass = ICE_WEIGHT / G * h * v["floe_length"] ** 2 * (1.0 + v["added_mass"])
            energy = mass * v["ice_speed"] ** 2 / 2.0
            depth = energy / crushing
            out |= {"kinetic_energy": energy / 1e3, "crushing_depth": depth}
            if depth < 0.05 * d:
                ctx.warn("floe_stops", "The floe stops after a short crushing depth: the full force may not develop.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ice forces on piers and structures",
        version="1.0.0",
        summary="Force of moving ice on a bridge pier, a wall or a sloping face: crushing, bending and splitting of the ice, the pressure for the contact area, and the depth in which a floe comes to rest.",
        keywords=(
            "ice force on bridge pier",
            "ice load on structure",
            "dynamic ice force",
            "ice crushing pressure",
            "ice sheet against sloping structure",
            "ice floe impact",
            "EM 1110-2-1612 ice engineering",
            "冰荷载 桥墩",
            "冰压力",
            "流冰 撞击力",
            "冰排 挤压力",
            "斜面 冰力",
        ),
        inputs=(
            Param(
                "ice_thickness",
                "Thickness of the ice.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "width",
                "Width of the pier or structure against the ice.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ice_condition",
                "Ice when it moves: melting and partly disintegrated (0.7 MPa), melting in large sound floes (1.1 MPa) or well below its melting point (1.5 MPa).",
                kind="choice",
                choices=tuple(PRESSURES),
                default="cold",
                default_reason="The highest pressure of the three.",
            ),
            Param(
                "crushing_pressure",
                "Effective crushing pressure, in place of the value for the ice condition.",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "slope_angle",
                "Slope of the face from the horizontal. Leave out for a vertical face.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "small_stream",
                "yes for a pier in a small stream where large floes are unlikely: half the pier force.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Large floes can reach the pier.",
            ),
            Param(
                "pressure_level",
                "Trend line of the measured pressures against contact area: mean plus two or three standard deviations.",
                kind="choice",
                choices=tuple(AREA_CURVES),
                default="mean_plus_2_sd",
                default_reason="Used for the structure of the Molikpaq platform without visible damage.",
            ),
            Param(
                "flexural_strength",
                "Bending strength of the ice. Give it to calculate the force on a wide sloping face.",
                unit="MPa",
                symbol="σ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "ride_up_height",
                "Height the broken ice climbs up the slope.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "friction",
                "Friction between ice and face: 0.1 for a new coating to 0.5 for rusty, rough steel.",
                symbol="μ",
                default=0.5,
                default_reason="Rough surface, the highest value of the manual.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "elastic_modulus",
                "Effective modulus of the ice in bending: 1 to 3 GPa.",
                unit="GPa",
                symbol="E",
                default=3.0,
                default_reason="Upper end of the range for fresh water ice.",
                hard_min=0.1,
                hard_max=10.0,
            ),
            Param(
                "floe_length",
                "Side of a square floe, for splitting and impact.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fracture_toughness",
                "Fracture toughness of the ice in kPa·√m: 50 to 250.",
                symbol="K_1c",
                default=250.0,
                default_reason="Upper end of the measured range.",
                hard_min=10.0,
                hard_max=1000.0,
            ),
            Param("ice_speed", "Speed of the floe.", unit="m/s", symbol="v", required=False, hard_min=0.0),
            Param(
                "added_mass",
                "Mass of water that moves with the floe, as a share of its own mass.",
                symbol="c",
                default=0.0,
                default_reason="No added mass; the manual asks to include it but gives no value.",
                hard_min=0.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("pier_force", "Force on a pier by the bridge codes.", "kN", "F"),
            Output("crushing_force", "Force when the ice crushes over the full width.", "kN", "F_c"),
            Output("pier_bending_force", "Force when the ice bends on a sloping pier.", "kN", "F_b"),
            Output("area_pressure", "Pressure for the contact area.", "MPa", "p_A"),
            Output("area_force", "Force from that pressure on the contact area.", "kN", "F_A"),
            Output("sloping_force", "Horizontal force on a wide sloping face, over its width.", "kN", "H"),
            Output(
                "sloping_vertical_force",
                "Vertical force that breaks the ice on the slope, over its width.",
                "kN",
                "C_V",
            ),
            Output("splitting_force", "Force that splits the floe.", "kN", "F_sp"),
            Output("kinetic_energy", "Energy of the floe with its added mass.", "kJ", "E_k"),
            Output("crushing_depth", "Depth of ice crushed before the floe stops.", "m", "δ"),
            Output("aspect_factor", "Factor for the ratio of thickness to width.", "1", "C_a", True),
            Output("characteristic_length", "Characteristic length of the floating ice.", "m", "A", True),
        ),
        formulas=(
            "F_c = C_a p D h, C_a = √(5h/D + 1)",
            "F_b = 0.5 tan(α + 15°) p h², α < 75°",
            "F = min(F_c, F_b) for D/h ≤ 6, F_c above; half in small streams",
            "p_A = 8.1/√A ≥ 1.5 MPa, or 13/√A ≥ 2 MPa, A = D h in m²",
            "W = ρ_i g h z/sin α, T = W (sin α + μ cos α), A = [E h³/(12(1 − ν²) ρ_w g)]^(1/4)",
            "C_V = [σh² + 6A e^(−π/4) T sin α + T h cos α] / [6A e^(−π/4) − h tan(α + arctan μ)]",
            "H = D [C_V tan(α + arctan μ) + T cos α]",
            "F_sp = 3.3 h K_1c √l",
            "E_k = ½ ρ_i h l² (1 + c) v², δ = E_k/F_c",
        ),
        assumptions=(
            "Ice weighs 917 kg/m³ and water 1000 kg/m³; Poisson's ratio of ice is 1/3.",
            "The impact is head on against a flat face, and the pressure stays the same while the ice crushes.",
        ),
        limitations=(
            "Thermal thrust is not calculated: the manual reports calculated values of 200 to 400 kN/m and measured ones of 52 to 374 kN/m on dams.",
            "Buckling of thin ice against wide walls, uplift of frozen-in piles, ice jams and vibration are not covered.",
            "The bridge code values are those of the 1994 AASHTO and 2000 Canadian codes as the manual quotes them.",
        ),
        sources=(
            Source(
                title="EM 1110-2-1612, Ice Engineering, chapter 6 (30 October 2002)",
                publisher="U.S. Army Corps of Engineers",
                license_status="public_domain",
                year=2002,
                section="6-4 to 6-6, equations (6-10), (6-12) to (6-15), (6-20), (6-22)",
                note="All formulas and pressures. The bending formula was checked by deriving it for a beam on an elastic foundation.",
            ),
        ),
        related=("mechanical/L-9205", "mechanical/L-9206", "mechanical/L-9203"),
        formula=_formula,
    )
)
