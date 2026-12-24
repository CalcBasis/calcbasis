"""mechanical/K-6104 — jib of a portal slewing crane under working loads (IS 4594)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BIS, GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6104"


def _formula(v, ctx):
    length, tilt, guy = v["jib_length"], math.radians(v["jib_angle"]), math.radians(v["rope_angle"])
    apart = tilt - guy
    if apart <= math.radians(1.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the luffing rope runs along the jib and cannot hold it.",
            hint="rope_angle must be at least 1 degree smaller than jib_angle.",
        )
    load, own = v["load_mass"] * GRAVITY, v["jib_mass"] * GRAVITY
    pull = (load + own / 2.0) * math.cos(tilt) / math.sin(apart)
    axial = load * math.sin(tilt) + pull * math.cos(apart) + load / v["rope_parts"]
    middle, foot = axial + own * math.sin(tilt) / 2.0, axial + own * math.sin(tilt)
    sag = own * math.cos(tilt) * length / 8.0
    rate = v["brake_factor"] * v["slewing_acceleration"]
    head = v["load_mass"] * rate
    jib = v["jib_mass"] * rate / 2.0
    wind = v["wind_pressure"] * v["wind_area"] / 1000.0
    side_foot = head * length + jib * length * 2.0 / 3.0 + wind * length / 2.0
    side_middle = head * length / 2.0 + jib * length * 5.0 / 24.0 + wind * length / 8.0
    area = v["section_area"] / 10.0
    first = middle / area + sag * 1000.0 / v["modulus_up"] + side_middle * 1000.0 / v["modulus_side_middle"]
    second = foot / area + side_foot * 1000.0 / v["modulus_side_foot"]
    out = {
        "rope_force": pull,
        "axial_middle": middle,
        "axial_foot": foot,
        "moment_up": sag,
        "moment_side_middle": side_middle,
        "moment_side_foot": side_foot,
        "side_shear": head + jib + wind,
        "lacing_shear": head + jib + wind + 0.025 * foot,
        "stress_middle": first,
        "stress_foot": second,
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = 100.0 * max(first, second) / v["allowable_stress"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The stress in the jib is above the permissible stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Jib stresses of a portal slewing crane",
        version="1.0.0",
        summary="Axial force, moments, lacing shear and stresses in the jib of a portal slewing crane from load, self weight, slewing, wind and braking, with the list of loads of IS 4594.",
        keywords=(
            "portal slewing crane jib stress",
            "IS 4594 jib design loads",
            "jib axial force slewing side load wind",
            "门座起重机 臂架 应力",
            "臂架 回转 惯性力 风 侧向弯矩",
            "港口起重机 臂架工况",
        ),
        inputs=(
            positive("load_mass", "Load with hook block.", "t", "m_Q"),
            positive(
                "rope_parts",
                "Parts of hoisting rope at the hook. One rope runs back along the jib.",
                None,
                "n",
                whole=True,
            ),
            positive("jib_length", "Length of the jib.", "m", "L"),
            Param("jib_angle", "Angle of the jib above level.", unit="deg", symbol="θ", hard_min=5.0, hard_max=88.0),
            Param(
                "rope_angle",
                "Angle of the luffing rope below the jib head, from level.",
                unit="deg",
                symbol="δ",
                hard_min=-60.0,
                hard_max=80.0,
            ),
            positive("jib_mass", "Mass of the jib, spread along its length.", "t", "m_J"),
            optional_zero(
                "slewing_acceleration", "Sideways acceleration of the jib head.", "m/s**2", "a", "no slewing"
            ),
            positive(
                "brake_factor",
                "Factor for a sudden stop of the slewing gear.",
                None,
                "k",
                default=1.0,
                default_reason="smooth start",
            ),
            optional_zero("wind_area", "Side area of the jib times its force coefficient.", "m**2", "A_w", "no wind"),
            positive(
                "wind_pressure",
                "Wind pressure at work.",
                "Pa",
                "q",
                default=245.16625,
                default_reason="25 kg/m² in clause 5.1 of IS 4594",
            ),
            positive("section_area", "Area of the chords.", "cm**2", "A"),
            positive("modulus_up", "Section modulus at mid-length for bending up and down.", "cm**3", "W_v"),
            positive("modulus_side_middle", "Section modulus at mid-length for sideways bending.", "cm**3", "W_m"),
            positive("modulus_side_foot", "Section modulus at the foot for sideways bending.", "cm**3", "W_f"),
            positive("allowable_stress", "Permissible stress, with buckling.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("rope_force", "Force in the luffing rope.", "kN", "T"),
            Output("axial_middle", "Compression at mid-length.", "kN", "N_m"),
            Output("axial_foot", "Compression at the foot.", "kN", "N_f"),
            Output("moment_up", "Moment at mid-length from self weight.", "kN*m", "M_v"),
            Output("moment_side_middle", "Sideways moment at mid-length.", "kN*m", "M_m"),
            Output("moment_side_foot", "Sideways moment at the foot.", "kN*m", "M_f"),
            Output("side_shear", "Sideways force at the foot.", "kN", "F_s"),
            Output("lacing_shear", "Shear for the lacing, with 2.5 percent of the axial force.", "kN", "V"),
            Output("stress_middle", "Compression stress at mid-length.", "MPa", "σ_m"),
            Output("stress_foot", "Compression stress at the foot.", "MPa", "σ_f"),
            Output("utilization", "Largest stress in percent of the permissible stress.", "percent", "η"),
        ),
        formulas=(
            "T = (m_Q + m_J/2)·g·cos θ/sin(θ − δ)",
            "N_0 = m_Q·g·sin θ + T·cos(θ − δ) + m_Q·g/n, N_m = N_0 + m_J·g·sin θ/2, N_f = N_0 + m_J·g·sin θ",
            "M_v = m_J·g·L·cos θ/8",
            "F_s = k·a·(m_Q + m_J/2) + q·A_w, V = F_s + 0.025·N_f",
            "M_f = k·a·L·(m_Q + m_J/3) + q·A_w·L/2, M_m = k·a·L·(m_Q/2 + 5·m_J/48) + q·A_w·L/8",
            "σ_m = N_m/A + M_v/W_v + M_m/W_m, σ_f = N_f/A + M_f/W_f, η = max(σ_m, σ_f)/σ_a",
        ),
        assumptions=(
            "The jib is hinged at its foot up and down, and fixed there sideways. The ropes give no support sideways.",
            "The jib foot is near the slewing axis, so its acceleration grows evenly from the foot to the head.",
            "Load, slewing and wind act at the same time and in the worst direction.",
        ),
        limitations=(
            "Follows IS 4594:1968, an old Indian Standard. Whether it is still in force was not checked. Newer codes add load factors.",
            "The moments do not grow with the sideways bending of the jib here. For slender jibs use the page for sideways buckling.",
            "Level-luffing cranes with a rocking jib need the page for their forces.",
            "Local bending of chords and the head and foot joints need their own check.",
        ),
        sources=(
            Source(
                title="IS 4594:1968, Code of practice for design of portal and semi-portal wharf cranes (electrical)",
                publisher="Bureau of Indian Standards",
                license_status="method_cited",
                year=1968,
                section="clause 5.1",
                url=f"{BIS}is.4594.1968.pdf",
                note="List of loads for the jib, wind pressure at work, and shear of 2.5 percent of the axial force.",
            ),
            STATICS,
        ),
        related=("mechanical/K-6102", "mechanical/K-1205", "mechanical/K-4004", "mechanical/K-4208"),
        formula=_formula,
    )
)
