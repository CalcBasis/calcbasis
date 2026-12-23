"""mechanical/M-4408 — power lost by gears that churn oil and by the shaft seals."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-4408"
RODRIGUES = Source(
    title="Rodrigues, C. D. P.: Design of a high-speed transmission for an electric vehicle",
    publisher="Faculty of Engineering, University of Porto, 2018 (master's thesis)",
    license_status="cite_only",
    section="8.1, equations 8.1 to 8.6 and 8.8 to 8.11, tables 8.1 to 8.4",
    url="https://repositorio-aberto.up.pt/server/api/core/bitstreams/ba877f0e-ff6c-4553-a7f8-df15680faf0e/content",
    note="Changenet's model with wetted surface, regimes and flanges and the example with two gears.",
)
FILIPE = Source(
    title="Filipe, J.: No-Load Torque Loss in a Planetary Gearbox",
    publisher="Faculty of Engineering, University of Porto, 2016 (master's thesis)",
    license_status="cite_only",
    section="2.1.3, 2.1.4, 3.4.1 and 3.4.2, equations 2.1.12 to 2.1.24, 3.4.1 and 3.4.2",
    url="https://repositorio-aberto.up.pt/bitstream/10216/85577/2/146621.pdf",
    note="All four regimes of Changenet's model, the gear pair model of ISO/TR 14179-2 and the seal losses of Simrit and Linke.",
)
FERNANDES = Source(
    title="Fernandes, C. M. C. G. et al.: Testing and modelling of a 2.5 MW wind turbine gearbox: Influence of lubricant formulation",
    publisher="Forschung im Ingenieurwesen 87 (2023), pages 1137 to 1149",
    license_status="cite_only",
    section="equations 6 to 15",
    url="https://repositorio-aberto.up.pt/bitstream/10216/163495/2/649216.pdf",
    note="Second print of the models of ISO/TR 14179-1 and ISO/TR 14179-2. The authors needed a factor of 3.77 on the "
    "calculated churning loss of the planetary stages to meet their measurements.",
)
HEINGARTNER = Source(
    title="Heingartner, P.; Mba, D.: Determining Power Losses in the Helical Gear Mesh",
    publisher="Gear Technology, September/October 2005",
    license_status="cite_only",
    section="equations 2 to 4",
    url="https://www.geartechnology.com/determining-power-losses-in-the-helical-gear-mesh",
    note="Churning of teeth and side faces after ISO/TR 14179-1 with the arrangement constant 0.2.",
)
SMALLEST_HELIX = 10.0
GRAVITY = 9.81


def _changenet(v, ctx) -> tuple[float, float]:
    need(CALC_ID, v, "Changenet's method", "teeth", "normal_module", "oil_volume")
    diameter, width, depth = v["pitch_diameter"] / 1e3, v["face_width"] / 1e3, v["immersion_depth"] / 1e3
    module, volume = v["normal_module"] / 1e3, v["oil_volume"] / 1e3
    radius, omega = diameter / 2.0, v["speed"] * math.pi / 30.0
    height = v["tooth_height"] / 1e3 if v["tooth_height"] is not None else 2.25 * module
    helix = math.radians(v["helix_angle"])
    if depth > diameter:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the immersion depth {depth * 1e3:g} mm is larger than the pitch diameter {diameter * 1e3:g} mm.",
            hint="Give at most the pitch diameter. The method is for gears that dip into the oil.",
        )
    angle = math.acos(max(-1.0, 1.0 - depth / radius))
    surface = radius**2 * (2.0 * angle - math.sin(2.0 * angle)) + diameter * width * angle
    surface += (
        2.0
        * width
        * v["teeth"]
        * angle
        * height
        / (math.pi * math.cos(math.radians(v["pressure_angle"])) * math.cos(helix))
    )
    acceleration = omega**2 * (radius * width * module) ** (1.0 / 3.0)
    reynolds = omega * radius * width / (v["viscosity"] * 1e-6)
    froude = omega**2 * radius / GRAVITY
    filling = volume / diameter**3
    drag = 1.0 if reynolds > 4000.0 else reynolds**-0.21
    slow = (0.239 if reynolds > 4000.0 else 1.366) * drag
    slow *= (depth / diameter) ** 0.45 * filling**0.1 * froude**-0.6 * (width / radius) ** 0.21
    fast = (3.644 if reynolds > 4000.0 else 20.797) * drag
    fast *= (depth / diameter) ** 0.1 * filling**-0.35 * froude**-0.88 * (width / diameter) ** 0.85
    if acceleration <= 750.0:
        coefficient = slow
    elif acceleration >= 1250.0:
        coefficient = fast
    else:
        part = (acceleration - 750.0) / 500.0
        coefficient = slow + part * (fast - slow)
        ctx.warn(
            "between_regimes",
            f"The acceleration parameter is {acceleration:.0f} m/s², between the two published regimes. The drag was interpolated.",
        )
    ratio = 1.0
    flange, gap = v["flange_diameter"], v["flange_gap"]
    if (flange is None) != (gap is None):
        need(CALC_ID, v, "a gear between flanges", "flange_diameter", "flange_gap")
    if flange is not None:
        if acceleration >= 750.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the acceleration parameter is {acceleration:.0f} m/s². The formulas for flanges hold below 750 m/s².",
                hint="Leave out flange_diameter and flange_gap. The loss without flanges is on the safe side.",
            )
        if flange < v["pitch_diameter"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the flange ({flange:g} mm) is smaller than the gear ({v['pitch_diameter']:g} mm).",
                hint="A flange works only when it covers the whole side of the gear.",
            )
        size, gap = v["pitch_diameter"] / flange, gap / 1e3
        low = 2.17 * size**0.75 * (gap / radius) ** (0.383 * size)
        high = 0.76 * size**0.48 * (gap / math.sqrt(module * width)) ** (0.548 * size)
        part = min(1.0, max(0.0, (reynolds - 6000.0) / 3000.0))
        ratio = min(1.0, low + part * (high - low))
    return 0.5 * v["density"] * omega**2 * surface * radius**3 * coefficient * ratio, ratio


def _tip_diameter(v) -> float:
    if v["tip_diameter"] is not None:
        if v["tip_diameter"] < v["pitch_diameter"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the tip diameter is smaller than the pitch diameter.",
                hint="Give the outside diameter of the gear as tip_diameter.",
            )
        return v["tip_diameter"]
    need(CALC_ID, v, "the tip diameter (or give tip_diameter)", "normal_module")
    return v["pitch_diameter"] + 2.0 * v["normal_module"]


def _dip_factor(v, ctx) -> float:
    """ISO/TR 14179-1: side faces and teeth of one gear."""
    need(CALC_ID, v, "the method of ISO/TR 14179-1", "normal_module")
    tip, helix = _tip_diameter(v), v["helix_angle"]
    if helix < SMALLEST_HELIX:
        helix = SMALLEST_HELIX
        ctx.warn(
            "helix_raised",
            "The formula for the teeth divides by the helix angle and has no value for spur gears. 10° was used instead.",
        )
    transverse = v["normal_module"] / math.cos(math.radians(v["helix_angle"]))
    rough = 7.93 - 4.648 / transverse
    if rough <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the transverse module {transverse:.3g} mm is too small for the formula of ISO/TR 14179-1.",
            hint="Use the method changenet for modules below 0.6 mm.",
        )
    dip = min(1.0, v["immersion_depth"] / tip)
    common = dip * v["viscosity"] * v["speed"] ** 3 / (v["arrangement_constant"] * 1e26)
    faces = 1.474 * common * tip**5.7
    teeth = 7.37 * common * tip**4.7 * v["face_width"] * rough / math.sqrt(math.tan(math.radians(helix)))
    return (faces + teeth) * 1e3


def _pair(v) -> float:
    """ISO/TR 14179-2: hydraulic loss torque of a gear pair in N·m."""
    need(CALC_ID, v, "the method of ISO/TR 14179-2", "housing_length", "housing_height")
    first, second = v["immersion_depth"], v["mate_immersion_depth"]
    contact = v["contact_height"] if v["contact_height"] is not None else _tip_diameter(v) / 2.0
    length = 2.0 * v["housing_length"] * v["housing_height"] / (v["housing_length"] + v["housing_height"])
    speed = math.pi * v["pitch_diameter"] * v["speed"] / 60000.0
    splash = (4.0 * max(first, second) / (3.0 * contact)) ** 1.5 * 2.0 * contact / length
    base = 0.063 * (first + second) / 10.0 + 0.0128 * (v["face_width"] / 10.0) ** 3
    power = ((first + second) / 800.0 + 0.2) * speed / 10.0
    if power > 20.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a pitch line speed of {speed:.0f} m/s is far outside of the formula of ISO/TR 14179-2.",
            hint="Use the method changenet, or feed the oil with nozzles.",
        )
    return splash * base * math.exp(power)


def _seals(v) -> float:
    if not v["seal_count"]:
        return 0.0
    need(CALC_ID, v, "the loss of the seals", "shaft_diameter")
    size = v["shaft_diameter"] ** 2 * v["speed"] * v["seal_count"]
    if v["seal_model"] == "simrit":
        return 7.69e-6 * size
    need(CALC_ID, v, "the seal model of Linke", "oil_temperature", "viscosity_40")
    inner = math.log10(v["viscosity_40"] + 0.8)
    factor = 145.0 - 1.6 * v["oil_temperature"] + 350.0 * math.log10(inner) if inner > 0.0 else 0.0
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Linke's formula gives no loss for this oil and temperature.",
            hint="Use seal_model simrit.",
        )
    return factor * 1e-7 * size


def _formula(v, ctx):
    omega, ratio = v["speed"] * math.pi / 30.0, 1.0
    if v["method"] == "changenet":
        torque, ratio = _changenet(v, ctx)
        churning = torque * omega
    else:
        if v["flange_diameter"] is not None or v["flange_gap"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: flanges are part of the method changenet only.",
                hint="Leave out flange_diameter and flange_gap or use the method changenet.",
            )
        if v["method"] == "iso_tr_14179_1":
            churning = _dip_factor(v, ctx)
            torque = churning / omega
        else:
            torque = _pair(v)
            churning = torque * omega
    seals = _seals(v)
    speed = omega * v["pitch_diameter"] / 2000.0
    if v["immersion_depth"] > v["pitch_diameter"] / 2.0:
        ctx.warn(
            "deep_oil", "The oil stands above the axis of the gear. Lower the oil level if the lubrication allows it."
        )
    return {
        "churning_loss": churning,
        "churning_torque": torque,
        "seal_loss": seals,
        "total_loss": churning + seals,
        "flange_ratio": ratio,
        "pitch_line_speed": speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Churning loss of gears and loss of shaft seals",
        version="1.0.0",
        summary="Power that a gear loses when it dips into oil, by Changenet's model or by the published formulas of ISO/TR 14179-1 "
        "and ISO/TR 14179-2, and the friction loss of the radial shaft seals on the same shaft.",
        keywords=(
            "churning loss",
            "gear churning",
            "oil splash loss",
            "no-load loss gearbox",
            "windage and churning",
            "ISO/TR 14179",
            "Changenet",
            "shaft seal friction loss",
            "seal power loss",
            "搅油损失",
            "搅油",
            "油封摩擦损失",
            "空载损失",
            "飞溅润滑",
        ),
        inputs=(
            Param(
                "method",
                "Model for the gear. changenet: one gear, all sizes. iso_tr_14179_1: one gear, industrial drives. "
                "iso_tr_14179_2: a gear pair in a housing.",
                kind="choice",
                choices=("changenet", "iso_tr_14179_1", "iso_tr_14179_2"),
                default="changenet",
                default_reason="covers oil volume, viscosity and speed",
            ),
            positive("speed", "Speed of the gear that dips into the oil.", "rpm", "n"),
            positive("pitch_diameter", "Pitch diameter of this gear.", "mm", "D_p"),
            positive("face_width", "Face width.", "mm", "b"),
            positive(
                "immersion_depth",
                "Depth of the gear in the oil at rest: from the pitch circle for changenet, from the tip circle for the other two.",
                "mm",
                "h",
            ),
            positive("viscosity", "Kinematic viscosity of the oil at working temperature.", "mm**2/s", "ν"),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="gear oil, value of the published example",
            ),
            optional("teeth", "Number of teeth, for changenet.", None, "z"),
            optional("normal_module", "Normal module, for changenet and iso_tr_14179_1.", "mm", "m_n"),
            Param(
                "helix_angle",
                "Helix angle.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="spur gear",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="α",
                default=20.0,
                default_reason="standard gears",
                hard_min=10.0,
                hard_max=35.0,
            ),
            optional("tooth_height", "Height of a tooth. Left out, 2.25 times the module.", "mm", "H_t"),
            optional("oil_volume", "Volume of the oil in the housing, for changenet.", "L", "V_0"),
            optional(
                "flange_diameter", "Diameter of plates that cover both sides of the gear, for changenet.", "mm", "H_f"
            ),
            optional("flange_gap", "Gap between the plate and the side of the gear.", "mm", "J_a"),
            optional("tip_diameter", "Tip diameter. Left out, pitch diameter plus two modules.", "mm", "D_a"),
            positive(
                "arrangement_constant",
                "Arrangement constant of ISO/TR 14179-1.",
                None,
                "A_g",
                required=False,
                default=0.2,
                default_reason="value in the paper of 2005",
            ),
            Param(
                "mate_immersion_depth",
                "Depth of the tip circle of the other gear in the oil, for iso_tr_14179_2.",
                unit="mm",
                symbol="h_2",
                default=0.0,
                default_reason="only one gear dips into the oil",
                hard_min=0.0,
            ),
            optional("housing_length", "Inner length of the housing, for iso_tr_14179_2.", "mm", "L_G"),
            optional("housing_height", "Inner height of the housing, for iso_tr_14179_2.", "mm", "H_G"),
            optional(
                "contact_height",
                "Height of the tooth contact above the lowest point of the dipping gear. Left out, the tip radius: both shafts "
                "lie at the same height.",
                "mm",
                "h_c",
            ),
            Param(
                "seal_count",
                "Number of radial shaft seals on this shaft.",
                symbol="i_S",
                default=0,
                default_reason="no seals",
                hard_min=0.0,
                hard_max=20.0,
            ),
            optional("shaft_diameter", "Diameter of the shaft at the seals.", "mm", "d_sh"),
            Param(
                "seal_model",
                "Formula for the seals. simrit: size and speed. linke: with oil and temperature.",
                kind="choice",
                choices=("simrit", "linke"),
                default="simrit",
                default_reason="needs no data of the oil",
            ),
            Param(
                "oil_temperature",
                "Temperature of the oil, for linke.",
                unit="degC",
                symbol="θ",
                required=False,
                hard_min=-40.0,
                hard_max=200.0,
            ),
            optional("viscosity_40", "Kinematic viscosity of the oil at 40 °C, for linke.", "mm**2/s", "ν_40"),
        ),
        outputs=(
            Output("churning_loss", "Power lost by churning the oil.", "W", "P_ch"),
            Output("churning_torque", "Drag torque on the gear.", "N*m", "C_ch"),
            Output("seal_loss", "Power lost at the shaft seals.", "W", "P_S"),
            Output("total_loss", "Sum of both losses.", "W", "P"),
            Output("flange_ratio", "Loss with flanges over loss without.", "1", "k_f"),
            Output("pitch_line_speed", "Pitch line speed.", "m/s", "v_t"),
        ),
        formulas=(
            "C_ch = ½·ρ·ω²·S_m·R_p³·C_m·k_f, P_ch = C_ch·ω (changenet)",
            "S_m = R_p²·(2θ − sin 2θ) + D_p·b·θ + 2·b·z·θ·H_t/(π·cos α·cos β), cos θ = 1 − h/R_p",
            "γ < 750: C_m = 0.239·(h/D_p)^0.45·(V_0/D_p³)^0.1·Fr^−0.6·(b/R_p)^0.21",
            "γ > 1250: C_m = 3.644·(h/D_p)^0.1·(V_0/D_p³)^−0.35·Fr^−0.88·(b/D_p)^0.85",
            "γ = ω²·(R_p·b·m_n)^⅓ in m/s², Fr = ω²·R_p/g, Re = ω·R_p·b/ν",
            "Re < 4000: 1.366·Re^−0.21 in place of 0.239, 20.797·Re^−0.21 in place of 3.644",
            "Re < 6000: k_f = 2.17·(D_p/H_f)^0.75·(J_a/R_p)^(0.383·D_p/H_f)",
            "Re > 9000: k_f = 0.76·(D_p/H_f)^0.48·(J_a/√(m_n·b))^(0.548·D_p/H_f)",
            "P_ch = f_g·ν·n³·D_a^4.7/(A_g·10²⁶)·[1.474·D_a + 7.37·b·R_f/√tan β] kW (part 1)",
            "C_ch = (4·h_e/(3·h_c))^1.5·(2·h_c/l_h)·C_1·e^(C_2·v_t/10), C_2 = Σh_e/800 + 0.2 (part 2)",
            "C_1 = 0.063·Σh_e/10 + 0.0128·(b/10)³, l_h = 2·L_G·H_G/(L_G + H_G)",
            "P_S = 7.69·10⁻⁶·d_sh²·n·i_S (simrit)",
            "P_S = [145 − 1.6·θ + 350·lg lg(ν_40 + 0.8)]·10⁻⁷·d_sh²·n·i_S (linke)",
        ),
        assumptions=(
            "Only the dipping gear churns. The oil level is the level at rest.",
            "Between 750 and 1250 m/s² the drag coefficient is interpolated on a straight line; this step is our own.",
            "Dip factor f_g = immersion depth over tip diameter, at most 1. Lengths in mm in the formulas of ISO/TR 14179.",
            "The torque of the pair (ISO/TR 14179-2) is multiplied with the speed of the dipping gear given here.",
        ),
        limitations=(
            "Churning models scatter a lot. The planetary stages of a wind turbine gearbox lost 3.77 times the calculated value.",
            "One shaft per run. Add the losses of all gears that dip into the oil. Bearings: mechanical/M-3203.",
            "Oil squeezed out of the mesh, windage in air and planet carriers are not covered.",
            "The flange ratio needs plates on both sides that cover the gear, at less than 750 m/s².",
            "ISO/TR 14179 itself was read only in its free preview; the formulas come from papers that cite it.",
        ),
        sources=(RODRIGUES, FILIPE, FERNANDES, HEINGARTNER),
        related=("mechanical/M-4407", "mechanical/M-3203", "mechanical/M-7306", "mechanical/M-4712"),
        formula=_formula,
    )
)
