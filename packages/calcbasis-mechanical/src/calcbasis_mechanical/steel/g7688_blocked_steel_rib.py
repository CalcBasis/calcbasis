"""mechanical/G-7688 — steel rib of a tunnel, blocked against the rock, own ring statics with FHWA-NHI-10-034, Table 6-11."""

from __future__ import annotations

from math import cos, pi, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7688"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    tunnel = v["tunnel_radius"] * 1000.0
    half = v["block_spacing"] * 1000.0 / (2.0 * tunnel)
    if half >= pi / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: fewer than three blocks would hold the rib. No result is returned.",
            hint="Enter the distance between blocks along the rock surface in metres.",
        )
    ring = tunnel - v["block_thickness"] - v["depth"] / 2.0
    if ring <= 5.0 * v["depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rib is too deep for its radius to act as a thin ring. No result is returned.",
            hint="Enter the radius of the excavated rock surface in metres and the depth of the rib in millimetres.",
        )
    area, inertia, modulus = v["area"], v["inertia"], v["elastic_modulus"]
    s, c = sin(half), cos(half)
    # Force of one block, in N
    force = v["pressure"] / 1000.0 * v["rib_spacing"] * 1000.0 * 2.0 * half * tunnel
    middle = force / (2.0 * s)
    at_block = middle * c
    m_block = middle * ring * (s / half - c)
    m_middle = middle * ring * (1.0 - s / half)
    section = inertia / (v["depth"] / 2.0)
    stress_block = at_block / area + m_block / section
    stress_middle = middle / area + m_middle / section
    stress = max(stress_block, stress_middle)
    sweep = half + s * c
    move = force * ring / (4.0 * s**2 * modulus) * (sweep / area + ring**2 * (sweep - 2.0 * s**2 / half) / inertia)
    if v["block_modulus"] is not None and v["block_width"] is not None:
        move += force * v["block_thickness"] / (v["block_modulus"] * v["block_width"] ** 2)
    out = {
        "stress": stress,
        "use": stress / v["allowable_stress"],
        "greatest_pressure": v["pressure"] * v["allowable_stress"] / stress,
        "block_force": force / 1000.0,
        "thrust": middle / 1000.0,
        "moment_at_block": m_block / 1.0e6,
        "moment_between": m_middle / 1.0e6,
        "movement": move,
        "support_stiffness": v["pressure"] / 1000.0 * tunnel / move,
        "hoop_stress": v["pressure"] / 1000.0 * v["rib_spacing"] * 1000.0 * tunnel / area,
    }
    if v["block_width"] is not None:
        out["block_stress"] = force / v["block_width"] ** 2
    if stress > v["allowable_stress"]:
        ctx.warn("overstressed", "The rib stress is above the allowable one. Set the blocks or the ribs closer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blocked steel rib of a tunnel: thrust, bending and support stiffness",
        version="1.0.0",
        summary="Thrust, moments and stress in a circular steel rib that is blocked against the rock at equal distances, with the greatest support pressure and the support stiffness.",
        keywords=(
            "tunnel steel rib design",
            "blocked steel sets support pressure",
            "steel arch support tunnel blocking points",
            "steel set support stiffness",
            "隧道 钢拱架 内力",
            "钢拱架 支护 刚度 支护压力",
            "隧道 型钢 钢架 楔块 间距",
        ),
        inputs=(
            Param("pressure", "Rock pressure on the support, equal all around.", unit="kPa", symbol="p", **_POS),
            Param(
                "tunnel_radius", "Radius of the excavated rock surface.", unit="m", symbol="r_i", hard_max=15.0, **_POS
            ),
            Param("rib_spacing", "Spacing of the ribs along the tunnel.", unit="m", symbol="S_r", hard_max=5.0, **_POS),
            Param("block_spacing", "Distance between blocks along the rock surface.", unit="m", symbol="a_b", **_POS),
            Param(
                "block_thickness",
                "Thickness of the blocks between rock and rib.",
                unit="mm",
                symbol="t_B",
                default=0.0,
                default_reason="Rib against the rock.",
                hard_min=0.0,
            ),
            Param("depth", "Depth of the rib section.", unit="mm", symbol="X", **_POS),
            Param("area", "Area of the rib section.", unit="mm^2", symbol="A", **_POS),
            Param("inertia", "Moment of inertia of the rib in the plane of the ring.", unit="mm^4", symbol="I", **_POS),
            Param(
                "allowable_stress", "Yield strength or allowable stress of the rib.", unit="MPa", symbol="f_a", **_POS
            ),
            Param("block_width", "Side of a square block.", unit="mm", symbol="W", required=False, **_POS),
            Param(
                "block_modulus",
                "Modulus of elasticity of the blocks.",
                unit="MPa",
                symbol="E_B",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("stress", "Greatest stress in the rib.", "MPa", "f"),
            Output("use", "Stress over the allowable stress. At most 1.", "1", "η"),
            Output(
                "greatest_pressure", "Support pressure at which the rib reaches the allowable stress.", "kPa", "p_max"
            ),
            Output("thrust", "Thrust halfway between two blocks.", "kN", "N"),
            Output("moment_at_block", "Moment at a block. It bends the rib inwards there.", "kN*m", "M_1"),
            Output("moment_between", "Moment halfway between two blocks, in the other direction.", "kN*m", "M_2"),
            Output("block_force", "Force of one block.", "kN", "F_B"),
            Output("block_stress", "Pressure on a block.", "MPa", "f_B"),
            Output("movement", "Inward movement of the rock at a block.", "mm", "u"),
            Output("support_stiffness", "Support stiffness: pressure over relative inward movement.", "MPa", "K"),
            Output(
                "hoop_stress", "Stress of a rib with full contact, without bending.", "MPa", "f_0", intermediate=True
            ),
        ),
        formulas=(
            "ϑ = a_b/(2·r_i); r = r_i − t_B − X/2",
            "F_B = p·S_r·2·ϑ·r_i; N = F_B/(2·sin ϑ)",
            "M_1 = N·r·(sin ϑ/ϑ − cos ϑ); M_2 = N·r·(1 − sin ϑ/ϑ)",
            "f = max(N·cos ϑ/A + M_1/S; N/A + M_2/S); S = 2·I/X",
            "g = ϑ + sin ϑ·cos ϑ",
            "u = F_B·r/(4·E·sin²ϑ)·(g/A + r²·(g − 2·sin²ϑ/ϑ)/I) + F_B·t_B/(E_B·W²)",
            "K = p·r_i/u; p_max = p·f_a/f",
        ),
        assumptions=(
            "The rib is a closed thin ring, pushed by equal radial forces at equal distances. All blocks touch, and the steel stays elastic.",
            "The rock between two blocks loads the rib only through these blocks.",
        ),
        limitations=(
            "Uneven rock loads, such as a loose roof, bend the rib far more. Use a frame analysis for them.",
            "The manual prints the stiffness without the term −1 in the bending part, and its formula for the greatest pressure rests on another model. Both are replaced here by ring statics.",
            "With shotcrete instead of blocks, the manual takes a distance between blocks of at most 508 mm.",
            "Horseshoe shapes, joints, footings and ground that keeps squeezing are not covered.",
            "The tie rods and collars between the ribs must stop sideways buckling. This is not checked here.",
        ),
        sources=(
            Source(
                title="Elastic thin ring under equal radial point loads: one redundant moment per sector, movement from the strain energy",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="N(x) = N·cos x and M(x) = N·r·(cos x − sin ϑ/ϑ) for x between −ϑ and ϑ; the rotation over the sector is zero; u = 2·U/F_B.",
            ),
            fhwa("tunnels", "Section 6.5.3 and Table 6-11, pages 6-29 and 6-41"),
        ),
        related=("mechanical/G-7683",),
        formula=_formula,
    )
)
