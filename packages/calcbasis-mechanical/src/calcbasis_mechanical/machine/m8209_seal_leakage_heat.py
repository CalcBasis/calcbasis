"""mechanical/M-8209 — leakage and face temperature of a mechanical seal."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-8209"
GAP = Source(
    title="Slow flow through the thin gap between two rings",
    license_status="own_derivation",
    note="The flow through each circle is the same: dp/dr = −6·η·Q/(π·r·h³). Added up from edge to edge this gives the leakage, and the pressure along the way gives the share of the sealed pressure "
    "that the film carries. The drag of the film is η·v/h per area.",
)
FIN = Source(
    title="Seal ring as a fin that is heated at its face",
    license_status="own_derivation",
    note="A ring with the section A_r, the wetted outline U and the length L gives off √(α·U·λ·A_r)·tanh(L·√(α·U/(λ·A_r))) for each degree of its face over the fluid.",
)
STEPS = 400


def _formula(v, ctx):
    outer, inner = v["face_outer_diameter"] / 2.0, v["face_inner_diameter"] / 2.0
    if outer <= inner:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the face has no width.",
            hint="face_outer_diameter has to be larger than face_inner_diameter.",
        )
    gap, cone = v["film_thickness"], v["coning"]
    if gap + min(cone, 0.0) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the faces touch at the outer edge with this coning.",
            hint="coning is the gap at the outer edge less that at the inner edge; film_thickness is the gap at the inner edge.",
        )
    wide = outer - inner
    step = wide / STEPS

    def height(r: float) -> float:
        return gap + cone * (r - inner) / wide

    def simpson(function) -> float:
        middle = sum((4.0 if k % 2 else 2.0) * function(inner + k * step) for k in range(1, STEPS))
        return step / 3.0 * (function(inner) + middle + function(outer))

    drop = simpson(lambda r: 1.0 / (r * height(r) ** 3))  # 1/um³
    viscosity = v["viscosity"] * 1e-3
    pressure = v["pressure"] * 1e6
    flow = math.pi * pressure / (6.0 * viscosity * drop) * 1e-18  # m³/s
    area = math.pi * (outer**2 - inner**2)
    # share of the sealed pressure in the film: ∫p·2πr dr by parts, p falling from the pressurised edge
    if v["pressure_side"] == "outside":
        lift = simpson(lambda r: (outer**2 - r**2) / (r * height(r) ** 3)) / drop / (outer**2 - inner**2)
    else:
        lift = simpson(lambda r: (r**2 - inner**2) / (r * height(r) ** 3)) / drop / (outer**2 - inner**2)
    turn = v["speed"] * math.pi / 30.0
    drag = 2.0 * math.pi * viscosity * turn**2 * simpson(lambda r: r**3 / height(r)) * 1e-6  # W, mm⁴/um
    rub = 0.0
    mean = outer + inner
    speed = turn * mean / 2e3
    if v["contact_pressure"] > 0.0:
        rub = v["friction_coefficient"] * v["contact_pressure"] * area * speed
    heat = drag + rub
    out = {
        "leakage": flow * 3.6e9,
        "leakage_mass": flow * 3600.0 * v["density"] * 1e3,
        "film_factor": lift,
        "film_drag_power": drag,
        "contact_power": rub,
        "heat": heat,
        "sliding_speed": speed,
        "largest_gap": max(gap, gap + cone),
    }
    if v["heat_transfer"] is not None:
        coefficient = v["heat_transfer"]
        section, outline = area / 1e6, 2.0 * math.pi * (outer if v["pressure_side"] == "outside" else inner) / 1e3

        def ring(conductivity: float, length: float) -> float:
            run = math.sqrt(coefficient * outline / (conductivity * section))
            return math.sqrt(coefficient * outline * conductivity * section) * math.tanh(length / 1e3 * run)

        first, second = ring(v["conductivity_1"], v["ring_length"]), ring(v["conductivity_2"], v["ring_length"])
        rise = heat / (first + second)
        out["temperature_rise"] = rise
        out["heat_share"] = 100.0 * first / (first + second)
        if v["fluid_temperature"] is not None:
            out["face_temperature"] = v["fluid_temperature"] + rise
            if v["boiling_temperature"] is not None:
                out["boiling_margin"] = v["boiling_temperature"] - out["face_temperature"]
                if out["boiling_margin"] < 0.0:
                    ctx.warn(
                        "film_boils",
                        "The face is hotter than the boiling point at the sealed pressure. The film flashes, and the faces run dry.",
                    )
    if v["allowable_leakage"] is not None:
        out["utilization"] = out["leakage"] / v["allowable_leakage"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("leaks_too_much", "The leakage is above the allowed one.")
    closes = (cone < 0.0) == (v["pressure_side"] == "outside") and cone != 0.0
    if closes:
        ctx.warn(
            "gap_opens_inwards",
            "The gap gets wider along the flow. The film loses pressure at once and the faces tend to touch.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mechanical seal: leakage and face temperature",
        version="1.0.0",
        summary="Leakage through the gap of a mechanical seal, share of the pressure that the film carries, heat of film and contact, and temperature of the faces.",
        keywords=(
            "mechanical seal leakage",
            "seal face temperature",
            "face seal gap flow",
            "seal film thickness",
            "seal face heat",
            "seal face coning",
            "机械密封泄漏量",
            "端面密封泄漏",
            "端面温度",
            "密封端面发热",
            "端面液膜厚度",
        ),
        inputs=(
            positive("face_outer_diameter", "Outer diameter of the narrower face.", "mm", "d_a"),
            positive("face_inner_diameter", "Inner diameter of the narrower face.", "mm", "d_i"),
            positive("pressure", "Sealed pressure over the pressure on the other side.", "MPa", "p"),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            positive("viscosity", "Viscosity of the fluid in the gap.", "mPa*s", "η"),
            positive("film_thickness", "Gap between the faces at the inner edge.", "um", "h_i"),
            Param(
                "coning",
                "Gap at the outer edge less the gap at the inner edge.",
                unit="um",
                symbol="Δ h",
                default=0.0,
                default_reason="parallel faces",
            ),
            Param(
                "pressure_side",
                "Side of the sealed fluid.",
                kind="choice",
                choices=("outside", "inside"),
                default="outside",
                default_reason="the usual pump seal",
            ),
            Param(
                "density",
                "Density of the fluid.",
                unit="kg/m**3",
                symbol="ρ",
                default=1000.0,
                default_reason="water",
                hard_min=0.0,
            ),
            Param(
                "contact_pressure",
                "Pressure with which the solid faces touch, from the balance of the seal.",
                unit="MPa",
                symbol="p_f",
                default=0.0,
                default_reason="full film",
                hard_min=0.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient for this contact.",
                symbol="μ",
                default=0.1,
                default_reason="carbon on a hard face, wet",
                hard_min=0.0,
                hard_max=1.0,
            ),
            optional("heat_transfer", "Heat transfer coefficient between rings and fluid.", "W/(m**2*K)", "α"),
            Param(
                "conductivity_1",
                "Thermal conductivity of the first ring.",
                unit="W/(m*K)",
                symbol="λ_1",
                default=10.0,
                default_reason="carbon",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conductivity_2",
                "Thermal conductivity of the second ring.",
                unit="W/(m*K)",
                symbol="λ_2",
                default=100.0,
                default_reason="silicon carbide",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ring_length",
                "Length of each ring that the fluid washes.",
                unit="mm",
                symbol="L",
                default=10.0,
                default_reason="common ring",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluid_temperature", "Temperature of the fluid at the seal.", unit="degC", symbol="θ_f", required=False
            ),
            Param(
                "boiling_temperature",
                "Boiling point of the fluid at the sealed pressure.",
                unit="degC",
                symbol="θ_s",
                required=False,
            ),
            optional("allowable_leakage", "Allowed leakage.", "mL/h", "Q_zul"),
        ),
        outputs=(
            Output("leakage", "Leakage as liquid.", "mL/h", "Q"),
            Output("leakage_mass", "The same as mass.", "g/h", "Q_m"),
            Output("utilization", "Leakage over allowed leakage.", "1", "u"),
            Output("film_factor", "Share of the sealed pressure that the film carries on the face.", "1", "k_p"),
            Output("film_drag_power", "Heat from the drag of the film.", "W", "P_h"),
            Output("contact_power", "Heat from the contact of the faces.", "W", "P_f"),
            Output("heat", "All heat at the faces.", "W", "P"),
            Output("temperature_rise", "Rise of the face temperature over the fluid.", "delta_degC", "Δ θ"),
            Output("heat_share", "Heat that goes into the first ring.", "percent", "q_1"),
            Output("face_temperature", "Temperature of the faces.", "degC", "θ"),
            Output("boiling_margin", "Boiling point less face temperature.", "delta_degC", "Δ θ_s"),
            Output("sliding_speed", "Speed on the mean diameter.", "m/s", "v"),
            Output("largest_gap", "Largest gap.", "um", "h_max"),
        ),
        formulas=(
            "h(r) = h_i + Δh·(r − r_i)/(r_a − r_i), J = ∫dr/(r·h³) from r_i to r_a",
            "Q = π·p/(6·η·J); parallel faces: Q = π·p·h³/[6·η·ln(r_a/r_i)], Q_m = ρ·Q",
            "k_p = ∫|r_p² − r²|/(r·h³) dr/[J·(r_a² − r_i²)], r_p: radius of the edge without pressure",
            "P_h = 2·π·η·ω²·∫r³/h dr, P_f = μ·p_f·A·v, P = P_h + P_f",
            "G_j = √(α·U·λ_j·A)·tanh[L·√(α·U/(λ_j·A))], Δθ = P/(G_1 + G_2)",
            "A = π·(r_a² − r_i²), U = 2·π·r on the wet side, θ = θ_f + Δθ",
        ),
        assumptions=(
            "The flow is slow and even around the face, and the viscosity is the same everywhere in the gap.",
            "The gap is given. It follows from the balance of all forces and the roughness and is often below a micrometre.",
            "Both rings have the section of the narrower face, and only their wet cylinder gives off heat.",
        ),
        limitations=(
            "The leakage grows with the third power of the gap, so a small error in the gap changes it by a multiple.",
            "If the film boils or is a gas, the formulas do not hold.",
            "Waviness, grooves and misalignment are not contained.",
        ),
        sources=(GAP, FIN),
        related=("mechanical/M-8208", "mechanical/M-8207", "mechanical/M-8210"),
        formula=_formula,
    )
)
