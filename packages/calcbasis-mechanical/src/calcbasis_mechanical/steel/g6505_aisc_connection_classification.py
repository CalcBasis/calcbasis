"""mechanical/G-6505 — AISC classification of moment connections as FR, PR or simple, Commentary B3.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6505"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, Commentary",
    publisher="AISC",
    license_status="method_cited",
    section="Commentary B3.4 (C-B3-7), figures C-B3.2 and C-B3.3",
    note="Secant stiffness at service loads K_s = M_s/θ_s. K_sL/EI ≥ 20: fully restrained; K_sL/EI ≤ 2: "
    "simple; between: partially restrained. Connections transmitting less than 20% of the beam's fully "
    "plastic moment at 0.02 rad may be taken as having no flexural strength; without a peak the "
    "strength is the moment at 0.02 rad. In the absence of an accurate analysis a rotation capacity θ_u "
    "of 0.03 rad is considered adequate. L and EI are those of the beam. Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def _formula(v, ctx):
    ks = v["service_moment"] / v["service_rotation"]
    index = ks * v["beam_length"] / (v["elastic_modulus"] * v["beam_inertia"]) * 1e9
    if index >= 20.0:
        cls = 1
    elif index <= 2.0:
        cls = 3
    else:
        cls = 2
        ctx.warn(
            "pr_analysis", "Partially restrained: include the connection's moment-rotation response in the analysis."
        )
    out = {"secant_stiffness": ks, "stiffness_index": index, "connection_type": cls}
    if v["connection_strength"] is not None and v["beam_plastic_moment"] is not None:
        ratio = v["connection_strength"] / v["beam_plastic_moment"]
        out["strength_ratio"] = ratio
        if ratio < 0.2:
            ctx.warn(
                "no_flexural_strength", "Below 20% of M_p at 0.02 rad: may be treated as having no flexural strength."
            )
    if v["rotation_capacity"] is not None:
        out["rotation_ratio"] = v["rotation_capacity"] / v["required_rotation"]
        if out["rotation_ratio"] < 1.0:
            ctx.warn("rotation_short", "θ_u is below the rotation required.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moment connection classification FR, PR or simple from the secant stiffness (AISC 360 Commentary B3.4)",
        version="1.1.0",
        summary=(
            "Classifies a beam-to-column connection as fully restrained, partially restrained or simple from "
            "its secant stiffness at service loads, K_s = M_s/θ_s, against K_sL/EI = 20 and 2 (AISC 360-22 "
            "Commentary B3.4), with the 20% of M_p strength floor and the 0.03 rad rotation capacity."
        ),
        keywords=(
            "AISC 360 B3.4",
            "fully restrained FR",
            "partially restrained PR",
            "simple connection",
            "secant stiffness Ks",
            "KsL/EI",
            "美标",
            "连接分类",
            "部分约束连接",
            "割线刚度",
        ),
        inputs=(
            Param("service_moment", "Connection moment M_s at service loads.", unit="kN*m", symbol="M_s", **_POS),
            Param("service_rotation", "Connection rotation θ_s at service loads.", unit="rad", symbol="θ_s", **_POS),
            Param("beam_length", "Beam length L.", unit="m", symbol="L", **_POS),
            Param("beam_inertia", "Beam second moment of area I.", unit="mm**4", symbol="I", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "connection_strength",
                "Connection strength M_n: peak moment, or the moment at 0.02 rad if there is no peak.",
                unit="kN*m",
                symbol="M_n",
                required=False,
                **_POS,
            ),
            Param(
                "beam_plastic_moment",
                "Fully plastic moment M_p of the beam.",
                unit="kN*m",
                symbol="M_p",
                required=False,
                **_POS,
            ),
            Param(
                "rotation_capacity",
                "Connection rotation capacity θ_u (drop to 0.8M_n, or 0.03 rad).",
                unit="rad",
                symbol="θ_u",
                required=False,
                **_POS,
            ),
            Param(
                "required_rotation",
                "Rotation required at the strength limit state.",
                unit="rad",
                symbol="θ_req",
                default=0.03,
                default_reason="0.03 rad, adequate without an accurate analysis (Commentary B3.4)",
                **_POS,
            ),
        ),
        outputs=(
            Output("connection_type", "1 = fully restrained, 2 = partially restrained, 3 = simple.", "1"),
            Output("stiffness_index", "K_sL/EI.", "1", "K_sL/EI"),
            Output("secant_stiffness", "K_s = M_s/θ_s.", "kN*m", "K_s"),
            Output("strength_ratio", "M_n/M_p.", "1", "M_n/M_p"),
            Output("rotation_ratio", "θ_u over the rotation required.", "1", "θ_u/θ_req"),
        ),
        formulas=(
            "K_s = M_s/θ_s",
            "K_sL/EI ≥ 20: fully restrained;   K_sL/EI ≤ 2: simple",
            "M_n < 0.2M_p: no flexural strength",
            "θ_u ≥ 0.03 rad without an accurate analysis",
        ),
        assumptions=(
            "M_s and θ_s come from a moment-rotation curve of the connection (tests, databases or component models).",
        ),
        limitations=(
            "The commentary limits are guidance, not specification requirements; a PR connection needs its moment-rotation "
            "response in the frame analysis.",
            "Seismic connection requirements (AISC 341) are not covered.",
        ),
        sources=(AISC,),
        related=("mechanical/G-6502", "mechanical/G-6504", "mechanical/G-6506"),
        formula=_formula,
    )
)
