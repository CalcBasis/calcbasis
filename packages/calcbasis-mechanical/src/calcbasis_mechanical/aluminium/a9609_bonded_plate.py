"""mechanical/A-9609 — aluminium beam strengthened with a bonded carbon-fibre or metal plate."""

from __future__ import annotations

from math import cosh, sqrt, tanh

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, GAMMA_1, YOUNG, bad, load, passes, positive

CALC_ID = "mechanical/A-9609"


def _formula(v, ctx):
    area, inertia, low, high = v["area"], v["inertia"], v["bottom_distance"], v["top_distance"]
    glue, plate, width = v["glue_thickness"], v["plate_thickness"], v["plate_width"]
    span, start, line = v["span"], v["plate_end"], v["added_load"]
    if start >= span / 2.0 * (1.0 - EPS):
        raise bad(
            "The plate ends beyond midspan.", "plate_end is the distance from the support to the end of the plate."
        )
    section = width * plate
    arm = low + glue + plate / 2.0
    # strain of the beam at the plate per unit force in the plate, plus the strain of the plate itself
    give = 1.0 / (YOUNG * area) + arm**2 / (YOUNG * inertia) + 1.0 / (v["plate_modulus"] * section)
    warm = (v["beam_expansion"] - v["plate_expansion"]) * 1.0e-6 * v["temperature_rise"]
    middle = line * span**2 / 8.0  # N·mm, line in N/mm
    decay = sqrt(v["glue_shear_modulus"] * width / glue * give)  # 1/mm
    half = span / 2.0 - start
    # full composite force at midspan, less the small share that slip takes away
    bend = arm / (YOUNG * inertia)
    drop = 1.0 / cosh(min(decay * half, 700.0))
    curve = bend * line / decay**2
    end_moment = line * start * (span - start) / 2.0
    force = (bend * middle + warm - curve - (bend * end_moment + warm - curve) * drop) / give
    before = v["existing_moment"] * 1.0e6
    total = before + middle
    bottom = total * low / inertia - force * (1.0 / area + arm * low / inertia)
    top = -total * high / inertia + force * (arm * high / inertia - 1.0 / area)
    end_shear = line * (span / 2.0 - start)
    stiff = v["glue_shear_modulus"] / glue
    peak = stiff * (bend * end_moment + warm - curve) * tanh(decay * half) / decay + stiff * bend * end_shear / decay**2
    allowed = v["proof_strength"] / v["gamma_m1"]
    fibre = v["plate_reduction"] * v["plate_strength"] / v["plate_factor"]
    bond = v["glue_strength"] / v["glue_factor"]
    uses = {
        "beam_utilization": max(abs(bottom), abs(top)) / allowed,
        "plate_utilization": abs(force) / section / fibre,
        "glue_utilization": abs(peak) / bond,
    }
    bare = max(low, high) * total / inertia / allowed
    composite = inertia + arm**2 / (1.0 / area + YOUNG / (v["plate_modulus"] * section))
    if abs(v["temperature_rise"]) < EPS and abs(v["beam_expansion"] - v["plate_expansion"]) > 5.0:
        ctx.warn(
            "temperature_open",
            "The plate and the beam expand differently. Enter the temperature change since bonding, it can govern the glue.",
        )
    use = max(uses.values())
    passes(ctx, use, "The strengthened beam")
    return {
        "utilization": use,
        **uses,
        "bare_utilization": bare,
        "bottom_stress": bottom,
        "top_stress": top,
        "plate_force": force / 1.0e3,
        "plate_stress": force / section,
        "end_shear_stress": peak,
        "composite_inertia": composite,
        "total_moment": total / 1.0e6,
        "decay_rate": decay * 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beam strengthened with a bonded carbon-fibre or metal plate",
        version="1.0.0",
        summary=(
            "Stresses in a simply supported aluminium beam, in a plate bonded to its lower side, and in the glue at the end of "
            "the plate, for the load that comes after bonding and for a change of temperature."
        ),
        keywords=(
            "CFRP strengthened aluminium beam",
            "bonded plate strengthening aluminium adhesive shear stress plate end",
            "carbon fibre laminate aluminium beam debonding thermal stress",
            "碳纤维板 加固 铝合金梁",
            "铝梁 粘贴钢板 加固 胶层 剪应力",
            "CFRP 铝合金 温度应力 端部剥离",
        ),
        inputs=(
            positive("area", "Cross-section area of the beam.", "mm**2", "A"),
            positive("inertia", "Second moment of area of the beam.", "mm**4", "I"),
            positive("bottom_distance", "Centroid to the lower face, where the plate goes.", "mm", "y_b"),
            positive("top_distance", "Centroid to the upper face.", "mm", "y_t"),
            positive(
                "proof_strength", "0.2 % proof strength of the beam, or its strength beside a weld.", "MPa", "f_o"
            ),
            positive("plate_width", "Width of the bonded plate.", "mm", "b_p"),
            positive("plate_thickness", "Thickness of the bonded plate.", "mm", "t_p"),
            positive("plate_modulus", "Modulus of elasticity of the plate along the beam.", "MPa", "E_p"),
            positive(
                "plate_strength",
                "Characteristic tensile strength of the plate; for a metal plate its yield strength.",
                "MPa",
                "f_pk",
            ),
            positive("glue_thickness", "Thickness of the glue.", "mm", "t_g"),
            positive("glue_shear_modulus", "Shear modulus of the glue.", "MPa", "G_g"),
            positive(
                "glue_strength", "Characteristic strength of the glue for the peak at the plate end.", "MPa", "τ_k"
            ),
            positive("span", "Span of the simply supported beam.", "mm", "L"),
            load("plate_end", "Support to the end of the plate, the same on both sides.", "mm", "a"),
            load("added_load", "Design line load that comes after bonding.", "kN/m", "q"),
            load(
                "existing_moment",
                "Design moment at midspan that the beam already carries when the plate is bonded.",
                "kN*m",
                "M_0",
                default=0.0,
                default_reason="Beam unloaded or propped while the glue sets.",
            ),
            Param(
                "temperature_rise",
                "Temperature change since the glue set; negative for cooling.",
                unit="delta_degC",
                symbol="ΔT",
                default=0.0,
                default_reason="No change of temperature.",
            ),
            load(
                "beam_expansion",
                "Thermal expansion of the beam in millionths per kelvin.",
                "1",
                "α_a",
                default=23.0,
                default_reason="Value of EN 1999-1-1 for aluminium.",
            ),
            Param(
                "plate_expansion",
                "Thermal expansion of the plate along the fibres in millionths per kelvin: near 0 for carbon, 12 for steel.",
                unit="1",
                symbol="α_p",
            ),
            GAMMA_1,
            positive(
                "plate_reduction",
                "Share of the plate strength that lasts, for surroundings and long loading.",
                "1",
                "k_p",
                hard_max=1.0,
                default=0.68,
                default_reason="Carbon outdoors, 0.85, times permanent load, 0.80, in CNR-DT 202. Enter 1 for a metal plate.",
            ),
            positive(
                "plate_factor",
                "Partial factor of the plate.",
                "1",
                "γ_p",
                hard_min=1.0,
                hard_min_exclusive=False,
                default=1.25,
                default_reason="Uncertified system in CNR-DT 202; 1.10 if certified.",
            ),
            positive(
                "glue_factor",
                "Partial factor of the glue.",
                "1",
                "γ_g",
                hard_min=1.0,
                hard_min_exclusive=False,
                default=1.5,
                default_reason="Uncertified application in CNR-DT 202; 1.20 if certified.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the three checks.", "1", "U"),
            Output("beam_utilization", "Stress in the aluminium over design strength.", "1", "U_a"),
            Output("plate_utilization", "Stress in the plate over design strength.", "1", "U_p"),
            Output("glue_utilization", "Shear stress in the glue at the plate end over design strength.", "1", "U_g"),
            Output("bare_utilization", "The same beam with the same loads but no plate.", "1", "U_0"),
            Output("bottom_stress", "Stress at the lower face at midspan; tension positive.", "MPa", "σ_b"),
            Output("top_stress", "Stress at the upper face at midspan.", "MPa", "σ_t"),
            Output("plate_stress", "Stress in the plate at midspan.", "MPa", "σ_p"),
            Output("end_shear_stress", "Shear stress in the glue at the end of the plate.", "MPa", "τ_0"),
            Output("composite_inertia", "Second moment of area with the plate, in aluminium units.", "mm**4", "I_c"),
            Output("plate_force", "Force in the plate at midspan.", "kN", "F_p", intermediate=True),
            Output("total_moment", "Moment at midspan.", "kN*m", "M", intermediate=True),
            Output("decay_rate", "How fast the glue passes the force on, per metre.", "1/m", "λ", intermediate=True),
        ),
        formulas=(
            "z = y_b + t_g + t_p/2, S = 1/(E·A) + z²/(E·I) + 1/(E_p·b_p·t_p), e_T = (α_a − α_p)·10⁻⁶·ΔT",
            "λ² = G_g·b_p·S/t_g, c = L/2 − a, k = z/(E·I), e_q = k·q/λ²",
            "M = M_0 + q·L²/8, M_a = q·a·(L − a)/2, V_a = q·(L/2 − a)",
            "F_p = [k·q·L²/8 + e_T − e_q − (k·M_a + e_T − e_q)/cosh(λ·c)]/S, σ_p = F_p/(b_p·t_p)",
            "σ_b = M·y_b/I − F_p·(1/A + z·y_b/I), σ_t = −M·y_t/I + F_p·(z·y_t/I − 1/A)",
            "τ_0 = (G_g/t_g)·[(k·M_a + e_T − e_q)·tanh(λ·c)/λ + k·V_a/λ²]",
            "I_c = I + z²/(1/A + E/(E_p·b_p·t_p))",
            "U_a = max(|σ_b|, |σ_t|)·γ_M1/f_o, U_p = |σ_p|·γ_p/(k_p·f_pk), U_g = |τ_0|·γ_g/τ_k",
            "U = max(U_a, U_p, U_g), U_0 = max(y_b, y_t)·M·γ_M1/(I·f_o)",
        ),
        assumptions=(
            "Plane sections, elastic metal, and a glue that only passes on shear. The formulas are derived from this.",
            "The guideline CNR-DT 202 uses the same model. It speaks of iron and steel, so its factors are only a guide for aluminium.",
            "E = 70 000 MPa for the beam.",
        ),
        limitations=(
            "Peeling stress at the plate end is not calculated. It adds to the shear stress, so keep a margin or clamp the end.",
            "Bonding with carbon fibre needs an insulating layer, otherwise the aluminium corrodes.",
            "Check lateral buckling, local buckling and the shear of the web on their own. The plate does not help there.",
            "Test the glue on the prepared surface. Fatigue, moisture and heat weaken it.",
        ),
        sources=(
            Source(
                title="CNR-DT 202/2005, Guidelines for the design and construction of externally bonded FRP systems for "
                "strengthening existing structures: metallic structures, preliminary study",
                publisher="Italian National Research Council",
                url="https://www.cnr.it/en/node/2638",
                license_status="method_cited",
                section="Section 3 (factors, tables 3-1, 3-2, 3-4 and 3-5), sections 5 and 6 (model)",
                note="Model and factors. Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-3001", "mechanical/A-6401", "mechanical/A-8301"),
        formula=_formula,
    )
)
