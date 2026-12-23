"""mechanical/G-9410 — pallet rack in the down-aisle direction: stiffness, second-order effect, period and drift."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9410"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GRAVITY = 9.80665


def _formula(v, ctx):
    connector, count, bases = v["connector_stiffness"], v["connections"], v["bases"]
    base = v["base_stiffness"] if v["base_stiffness"] is not None else connector
    modulus = v["elastic_modulus"]
    beam_end = 6.0 * modulus * v["beam_inertia"] * 1e4 / (v["beam_span"] * 1e3) / 1e6
    post_end = 4.0 * modulus * v["post_inertia"] * 1e4 / (v["first_level"] * 1e3) / 1e6
    beam_joint = connector * beam_end / (connector + beam_end)
    post_joint = base * post_end / (base + post_end)
    total = count * beam_joint + bases * post_joint
    levels = v["levels"]
    heights = [row["height"] for row in levels]
    if sorted(set(heights)) != heights:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the heights must increase from level to level. No result is returned.",
            hint="List the levels from the lowest to the highest.",
        )
    first = sum(row["weight"] * row["height"] for row in levels)
    second = sum(row["weight"] * row["height"] ** 2 for row in levels)
    alpha = first / total
    out = {"second_order_ratio": alpha, "amplification": 1.0 + alpha, "critical_load_factor": 1.0 / alpha}
    period = 2.0 * pi * sqrt(v["mass_share"] * second / (GRAVITY * total))
    out |= {
        "period": period,
        "beam_joint_stiffness": beam_joint,
        "base_joint_stiffness": post_joint,
        "rack_stiffness": total,
        "beam_end_stiffness": beam_end,
        "post_end_stiffness": post_end,
    }
    out["base_moment_ratio"] = post_joint / beam_joint
    if alpha >= 1.0:
        ctx.warn(
            "unstable", "The rack sways over under its own load. Use stiffer connectors or bases, or brace the rack."
        )
    elif alpha > 0.1:
        ctx.warn(
            "second_order", "Second-order effects add more than 10 percent. The posts need a second-order analysis."
        )
    if v["spectral_acceleration"] is not None:
        drift = GRAVITY * v["spectral_acceleration"] * period / (4.0 * pi**2 * v["damping_factor"])
        out["displacement"] = drift * (1.0 + alpha) * 1e3
        out["rotation_demand"] = drift * (1.0 + alpha) / (0.72 * heights[-1])
        if v["rotation_capacity"] is not None:
            out["rotation_use"] = out["rotation_demand"] / v["rotation_capacity"]
            if out["rotation_use"] > 1.0:
                ctx.warn(
                    "rotation_exceeded",
                    "The connectors must turn further than they can. The rack may collapse in this earthquake.",
                )
    elif v["rotation_capacity"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the rotation check needs the earthquake. No result is returned.",
            hint="Enter spectral_acceleration, or leave out rotation_capacity.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pallet rack, down-aisle: sway stiffness, second-order effect, period and drift (FEMA 460)",
        version="1.0.0",
        summary="Sway behaviour of an unbraced steel pallet rack along the aisle from the turning stiffness of the beam connectors and base plates: second-order ratio, elastic critical load factor, natural period, and the connector rotation in an earthquake, by the simplified model of FEMA 460.",
        keywords=(
            "pallet rack stability",
            "storage rack down-aisle",
            "beam to upright connector stiffness",
            "rack fundamental period",
            "FEMA 460 storage rack",
            "rack P-delta amplification",
            "RMI rack connector rotation",
            "selective pallet racking sway",
            "货架 稳定",
            "托盘货架 顺巷道 侧移",
            "货架立柱 横梁 节点刚度",
            "货架 自振周期",
            "货架 P-Δ 放大",
        ),
        inputs=(
            Param(
                "levels",
                "Loaded levels from the lowest to the highest, for the whole rack or for the part whose joints are counted.",
                kind="table",
                fields=(
                    Param("weight", "Weight of all pallets on this level.", unit="kN", hard_min=0.0),
                    Param("height", "Height of the centre of these pallets above the floor.", unit="m", hard_min=0.0),
                ),
            ),
            Param(
                "connector_stiffness",
                "Turning stiffness of one beam-to-post connector, from tests. For the earthquake check use the secant value at the largest moment.",
                unit="kN*m/rad",
                symbol="k_c",
                **_POS,
            ),
            Param(
                "base_stiffness",
                "Turning stiffness of one base plate. Leave out to use the connector value, which needs at least one bolt on each side of the post along the aisle.",
                unit="kN*m/rad",
                symbol="k_b",
                required=False,
                **_POS,
            ),
            Param(
                "connections",
                "Number of beam-to-post connections in the front and rear frames together. A beam has two.",
                unit="1",
                symbol="N_c",
                hard_min=1.0,
            ),
            Param("bases", "Number of base plates.", unit="1", symbol="N_b", hard_min=1.0),
            Param(
                "beam_inertia",
                "Second moment of area of one beam for vertical bending.",
                unit="cm^4",
                symbol="I_b",
                **_POS,
            ),
            Param("beam_span", "Clear span of the beams.", unit="m", symbol="L", **_POS),
            Param(
                "post_inertia",
                "Second moment of area of one post for bending along the aisle.",
                unit="cm^4",
                symbol="I_c",
                **_POS,
            ),
            Param("first_level", "Clear height of the post below the first beam.", unit="m", symbol="H", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel.",
                **_POS,
            ),
            Param(
                "mass_share",
                "Share of the pallet weight that moves with the rack in an earthquake. FEMA 460 uses 0.67, because the pallets slide. Use 1 for small vibrations.",
                unit="1",
                symbol="ψ",
                default=0.67,
                default_reason="Value of FEMA 460.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "spectral_acceleration",
                "Spectral acceleration at a period of 1 s for the largest earthquake considered, as a multiple of g.",
                unit="1",
                symbol="S_M1",
                required=False,
                **_POS,
            ),
            Param(
                "damping_factor",
                "Factor for damping: 1.0 at 5 percent, 1.2 at 10, 1.5 at 20 and 1.7 at 30 percent.",
                unit="1",
                symbol="B",
                default=1.0,
                default_reason="Damping of 5 percent, on the safe side.",
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "rotation_capacity",
                "Rotation of the connector at its largest moment, from cyclic tests.",
                unit="rad",
                symbol="θ_max",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "second_order_ratio",
                "Overturning moment of the pallets over the resisting stiffness of all joints. At 1 the rack is unstable.",
                "1",
                "α",
            ),
            Output(
                "critical_load_factor", "Factor on the pallet load at which the rack becomes unstable.", "1", "α_cr"
            ),
            Output("amplification", "Factor on the drift for second-order effects.", "1", "1+α"),
            Output("period", "Natural period along the aisle.", "s", "T_1"),
            Output("displacement", "Displacement at the effective height in the earthquake.", "mm", "D_max"),
            Output("rotation_demand", "Rotation of the connectors in the earthquake.", "rad", "θ"),
            Output("rotation_use", "Rotation over the rotation capacity.", "1", "U"),
            Output("rack_stiffness", "Turning stiffness of all joints together.", "kN*m/rad", "K"),
            Output(
                "beam_joint_stiffness",
                "Stiffness of one connector with its beam end.",
                "kN*m/rad",
                "k_bu",
                intermediate=True,
            ),
            Output(
                "base_joint_stiffness",
                "Stiffness of one base plate with its post end.",
                "kN*m/rad",
                "k_u",
                intermediate=True,
            ),
            Output("beam_end_stiffness", "Stiffness of the beam end.", "kN*m/rad", "k_be", intermediate=True),
            Output("post_end_stiffness", "Stiffness of the post end.", "kN*m/rad", "k_ce", intermediate=True),
            Output(
                "base_moment_ratio",
                "Moment of one base plate over the moment of one connector.",
                "1",
                "M_b/M_c",
                intermediate=True,
            ),
        ),
        formulas=(
            "k_be = 6·E·I_b/L, k_ce = 4·E·I_c/H",
            "k_bu = k_c·k_be/(k_c + k_be), k_u = k_b·k_ce/(k_b + k_ce)",
            "K = N_c·k_bu + N_b·k_u",
            "α = Σ W·h/K, α_cr = 1/α",
            "T_1 = 2·π·√(ψ·Σ W·h²/(g·K))",
            "D_max = (1 + α)·g·S_M1·T_1/(4·π²·B), T_1 over 1 s",
            "θ = D_max/(0.72·h_top)",
        ),
        assumptions=(
            "All joints turn by the same angle, so the rack leans in a straight line.",
            "The bays are equal, the levels are evenly spaced and all connectors are the same.",
            "The second-order ratio counts the full pallet weight.",
            "The factor 1 + α is the first step of the second-order effect. For a large α the static sway grows by 1/(1 − α) instead.",
        ),
        limitations=(
            "The strength of beams, posts, connectors and base plates is not checked.",
            "The cross-aisle direction, with its braced frames, is not covered.",
            "Against finite element models, the period was close for connectors of 113 to 1130 kN·m/rad and too long for softer ones.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="FEMA 460, Seismic considerations for steel storage racks located in areas accessible to the public (2005)",
                publisher="Federal Emergency Management Agency",
                url="https://nehrpsearch.nist.gov/static/files/FEMA/PB2008108250.pdf",
                license_status="method_cited",
                section="Section 6.5.1 and appendix A, equations (A-1) to (A-23), table A-1",
                note="Work of the National Institute of Building Sciences for FEMA. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/L-6407",
            "mechanical/G-7315",
        ),
        formula=_formula,
    )
)
