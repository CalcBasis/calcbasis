"""mechanical/G-4002 — separate in-plane and out-of-plane checks for single-axis flexure and compression, AISC 360 H1.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4002"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H13 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter H, section H1.3 (doubly symmetric "
    "rolled compact members under single-axis flexure and compression)",
    publisher="AISC",
    license_status="method_cited",
    note="In-plane instability: equations H1-1 with P_c the in-plane compressive strength and M_cx the flexural "
    "strength for yielding. Out-of-plane buckling: P_r/P_cy·(1.5 − 0.5·P_r/P_cy) + (M_rx/(C_b·M_cx))² ≤ 1.0, "
    "with P_cy the out-of-plane compressive strength and M_cx the lateral-torsional strength found with "
    "C_b = 1.0. Method cited; text not reproduced. Equation H1-3. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def in_plane(axial: float, bending: float) -> float:
    """Equations H1-1a and H1-1b for the ratios P_r/P_c and M_r/M_c."""
    return axial + 8.0 / 9.0 * bending if axial >= 0.2 else axial / 2.0 + bending


def _formula(v, ctx):
    pr, mr, cb = v["required_axial"], v["required_moment"], v["cb"]
    in_axial = pr / v["available_axial_in_plane"]
    in_value = in_plane(in_axial, mr / v["available_moment_in_plane"])
    out_axial = pr / v["available_axial_out_of_plane"]
    out_bending = mr / (cb * v["available_moment_ltb"])
    out_value = out_axial * (1.5 - 0.5 * out_axial) + out_bending**2
    out = {
        "utilization": max(in_value, out_value),
        "in_plane_interaction": in_value,
        "out_of_plane_interaction": out_value,
        "in_plane_axial_ratio": in_axial,
        "out_of_plane_axial_ratio": out_axial,
        "out_of_plane_bending_ratio": out_bending,
    }
    if out_axial > 1.0:
        ctx.warn(
            "axial_strength_exceeded",
            f"P_r is {out_axial:.2f} times the out-of-plane compressive strength; the member fails as a column.",
        )
    if out["utilization"] > 1.0:
        which = "in-plane" if in_value >= out_value else "out-of-plane"
        ctx.warn("interaction_exceeded", f"The {which} interaction value is {out['utilization']:.2f}, above 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="In-plane and out-of-plane checks for flexure about one axis with compression (AISC 360 H1.3)",
        version="1.0.0",
        summary=(
            "For doubly symmetric rolled compact members bent mainly about the major axis and compressed, AISC "
            "360 section H1.3 allows two separate checks instead of the single interaction of H1.1. In plane: "
            "equations H1-1 with the in-plane column strength and the yielding moment strength. Out of plane: "
            "P_r/P_cy·(1.5 − 0.5·P_r/P_cy) + (M_rx/(C_b·M_cx))² ≤ 1.0, with the lateral-torsional strength "
            "found with C_b = 1.0. This is usually less conservative than H1.1."
        ),
        keywords=(
            "AISC 360",
            "H1.3",
            "H1-3",
            "in-plane instability",
            "out-of-plane buckling",
            "beam-column",
            "lateral-torsional buckling interaction",
            "LRFD",
            "ASD",
            "美标",
            "压弯构件",
            "平面内稳定",
            "平面外稳定",
        ),
        inputs=(
            Param(
                "required_axial",
                "Required compressive strength, including second-order effects.",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
            ),
            Param(
                "required_moment",
                "Required flexural strength about the major axis, including second-order effects.",
                unit="kN*m",
                symbol="M_rx",
                hard_min=0.0,
            ),
            Param(
                "available_axial_in_plane",
                "Available compressive strength for buckling in the plane of bending (about the major axis).",
                unit="kN",
                symbol="P_cx",
                **_POS,
            ),
            Param(
                "available_axial_out_of_plane",
                "Available compressive strength for buckling out of the plane of bending (minor axis or torsional).",
                unit="kN",
                symbol="P_cy",
                **_POS,
            ),
            Param(
                "available_moment_in_plane",
                "Available flexural strength about the major axis for the limit state of yielding (φ_b·M_p or "
                "M_p/Ω_b for a compact shape).",
                unit="kN*m",
                symbol="M_cx,p",
                **_POS,
            ),
            Param(
                "available_moment_ltb",
                "Available lateral-torsional buckling strength about the major axis, found with C_b = 1.0.",
                unit="kN*m",
                symbol="M_cx",
                **_POS,
            ),
            Param(
                "cb",
                "Lateral-torsional buckling modification factor of the segment (see G-3001).",
                symbol="C_b",
                default=1.0,
                default_reason="uniform moment, the conservative case",
                hard_min=1.0,
                soft_max=3.0,
                range_reason="C_b lies between 1.0 and 3.0 for the usual moment diagrams.",
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two interaction values; 1.0 or less passes.", "1"),
            Output("in_plane_interaction", "Value of equation H1-1a or H1-1b for in-plane instability.", "1"),
            Output("out_of_plane_interaction", "Value of the out-of-plane equation.", "1"),
            Output("in_plane_axial_ratio", "P_r/P_cx.", "1", intermediate=True),
            Output("out_of_plane_axial_ratio", "P_r/P_cy.", "1", intermediate=True),
            Output("out_of_plane_bending_ratio", "M_rx/(C_b·M_cx).", "1", intermediate=True),
        ),
        formulas=(
            "in plane, P_r/P_cx ≥ 0.2: P_r/P_cx + (8/9)·M_rx/M_cx,p ≤ 1.0",
            "in plane, P_r/P_cx < 0.2: P_r/(2·P_cx) + M_rx/M_cx,p ≤ 1.0",
            "out of plane: P_r/P_cy·(1.5 − 0.5·P_r/P_cy) + (M_rx/(C_b·M_cx))² ≤ 1.0",
        ),
        assumptions=(
            "Doubly symmetric rolled compact member with the effective length for torsional buckling not above "
            "that for minor-axis flexural buckling.",
            "The moment about the minor axis is negligible: M_ry/M_cy below 0.05. Otherwise use section H1.1 (G-4001).",
            "All strengths are on the same LRFD or ASD basis.",
            "C_b·M_cx may be larger than the yielding strength; the in-plane check then limits the moment.",
        ),
        limitations=(
            "The available strengths are inputs; they come from chapters E and F (G-2101, G-3001).",
            "Built-up, singly symmetric and non-compact members are outside this section.",
        ),
        sources=(AISC_H13,),
        related=("mechanical/G-4001", "mechanical/G-2101", "mechanical/G-3001"),
        formula=_formula,
    )
)
