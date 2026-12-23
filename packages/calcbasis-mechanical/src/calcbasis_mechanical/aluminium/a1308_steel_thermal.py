"""mechanical/A-1308 — temperature stresses of aluminium joined to steel (mechanics)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import choice, positive

CALC_ID = "mechanical/A-1308"


def _formula(v, ctx):
    one, two = v["youngs_modulus"] * v["aluminium_area"], v["steel_modulus"] * v["steel_area"]
    bend = v["youngs_modulus"] * v["aluminium_inertia"] + v["steel_modulus"] * v["steel_inertia"]
    half_a, half_s = v["aluminium_depth"] / 2.0, v["steel_depth"] / 2.0
    arm = half_a + half_s
    strain = (v["aluminium_expansion"] - v["steel_expansion"]) * v["temperature_change"]
    straight = v["bending"] == "prevented"
    force = strain / (1.0 / one + 1.0 / two + (0.0 if straight else arm**2 / bend))
    curvature = 0.0 if straight else force * arm / bend
    direct_a, direct_s = -force / v["aluminium_area"], force / v["steel_area"]
    turn_a, turn_s = v["youngs_modulus"] * curvature * half_a, v["steel_modulus"] * curvature * half_s
    out = {
        "free_difference": strain * v["length"],
        "force": force / 1.0e3,
        "aluminium_joint_stress": direct_a - turn_a,
        "aluminium_outer_stress": direct_a + turn_a,
        "steel_joint_stress": direct_s + turn_s,
        "steel_outer_stress": direct_s - turn_s,
        "length_change": (v["aluminium_expansion"] * v["temperature_change"] - force / one) * v["length"],
        "sag": curvature * v["length"] ** 2 / 8.0,
        "holding_moment": force * arm / 1.0e6 if straight else 0.0,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature stresses in aluminium fixed to steel",
        version="1.0.0",
        summary=(
            "Forces, stresses, bow and length change when an aluminium part and a steel part that are "
            "firmly joined along their length get warmer or colder."
        ),
        keywords=(
            "aluminium steel composite thermal stress",
            "bimetal aluminum steel temperature bow",
            "differential thermal expansion aluminium steel frame",
            "铝合金 钢 温差应力 组合构件",
            "铝钢 伸缩差 翘曲",
        ),
        inputs=(
            Param(
                "temperature_change",
                "Change from the temperature at which the parts were joined; warmer is positive.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=-200.0,
                hard_max=300.0,
            ),
            positive("length", "Length of the joined parts.", "mm", "L"),
            positive("aluminium_area", "Area of the aluminium part.", "mm**2", "A_1"),
            positive(
                "aluminium_inertia", "Second moment of area of the aluminium part about its own axis.", "mm**4", "I_1"
            ),
            positive("aluminium_depth", "Depth of the aluminium part, with its centroid at half depth.", "mm", "h_1"),
            positive("steel_area", "Area of the steel part.", "mm**2", "A_2"),
            positive("steel_inertia", "Second moment of area of the steel part about its own axis.", "mm**4", "I_2"),
            positive("steel_depth", "Depth of the steel part, with its centroid at half depth.", "mm", "h_2"),
            choice(
                "bending",
                "free if the pair can bow, prevented if supports hold it straight.",
                "free",
                "prevented",
                default="free",
                default_reason="Single span on two supports.",
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            positive(
                "steel_modulus",
                "Elastic modulus of the steel.",
                "MPa",
                "E_2",
                default=210000.0,
                default_reason="Value of EN 1993-1-1.",
            ),
            positive(
                "aluminium_expansion",
                "Thermal expansion of the aluminium.",
                "1/K",
                "α_1",
                default=2.3e-05,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
            positive(
                "steel_expansion",
                "Thermal expansion of the steel.",
                "1/K",
                "α_2",
                default=1.2e-05,
                default_reason="Value of EN 1993-1-1 for carbon steel; austenitic stainless steel has a larger one.",
            ),
        ),
        outputs=(
            Output("free_difference", "Difference in length if the parts were not joined.", "mm", "ΔL_0"),
            Output("force", "Force between the parts; positive presses the aluminium.", "kN", "N"),
            Output(
                "aluminium_joint_stress", "Stress in the aluminium at the joint; tension is positive.", "MPa", "σ_1i"
            ),
            Output("aluminium_outer_stress", "Stress in the aluminium at the far face.", "MPa", "σ_1o"),
            Output("steel_joint_stress", "Stress in the steel at the joint.", "MPa", "σ_2i"),
            Output("steel_outer_stress", "Stress in the steel at the far face.", "MPa", "σ_2o"),
            Output("length_change", "Length change at the centroid of the aluminium.", "mm", "ΔL"),
            Output("sag", "Bow at the middle; positive toward the aluminium.", "mm", "δ"),
            Output("holding_moment", "Moment that holds the pair straight.", "kN*m", "M_h"),
        ),
        formulas=(
            "ε_0 = (α_1 − α_2)·ΔT, ΔL_0 = ε_0·L",
            "z = (h_1 + h_2)/2",
            "N = ε_0/(1/(E·A_1) + 1/(E_2·A_2) + z²/(E·I_1 + E_2·I_2)); held straight: without z²",
            "κ = N·z/(E·I_1 + E_2·I_2), δ = κ·L²/8; held straight: κ = 0, M_h = N·z",
            "σ_1i, σ_1o = −N/A_1 ∓ E·κ·h_1/2",
            "σ_2i, σ_2o = N/A_2 ± E_2·κ·h_2/2",
            "ΔL = α_1·ΔT·L − N·L/(E·A_1)",
        ),
        assumptions=(
            "Both parts are elastic and have the same temperature.",
            "The joint does not slip, and the ends are free to move lengthwise.",
            "The far ends of the parts carry N into the joint over a short length at each end.",
        ),
        limitations=(
            "Slip in bolt holes makes the stresses smaller. Real joints often slip.",
            "The force N passes the joint near the ends: check the end fasteners or welds for it.",
        ),
        sources=(
            Source(
                title="Two joined elastic bars with different thermal expansion (own derivation)",
                license_status="own_derivation",
                note=(
                    "Equal strain at the joint and equal curvature of both parts, with no resultant force or "
                    "moment, give the force and the curvature (the bimetal strip of Timoshenko, for parts of any "
                    "section)."
                ),
            ),
        ),
        related=(
            "mechanical/A-1301",
            "mechanical/L-5405",
        ),
        formula=_formula,
    )
)
