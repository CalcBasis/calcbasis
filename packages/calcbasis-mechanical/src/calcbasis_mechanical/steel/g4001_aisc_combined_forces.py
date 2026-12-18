"""mechanical/G-4001 — interaction of axial force and flexure, AISC 360 section H1.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4001"

AISC_H1 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter H, sections H1.1 and H1.2 "
    "(doubly and singly symmetric members subject to flexure and axial force)",
    publisher="AISC",
    license_status="method_cited",
    note="Equation H1-1a for P_r/P_c ≥ 0.2 and H1-1b for P_r/P_c < 0.2, with required and available strengths "
    "on the same basis (LRFD or ASD). Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    mry, mcy = v["required_moment_y"], v["available_moment_y"]
    if (mry is None) != (mcy is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: required_moment_y and available_moment_y go together; one was given without the other.",
            hint="Give both for bending about the minor axis, or neither.",
        )
    axial = v["required_axial"] / v["available_axial"]
    bending = v["required_moment_x"] / v["available_moment_x"] + (0.0 if mry is None else mry / mcy)
    if axial >= 0.2:
        value, equation = axial + 8.0 / 9.0 * bending, 1.0
    else:
        value, equation = axial / 2.0 + bending, 2.0
    out = {"interaction": value, "equation": equation, "axial_ratio": axial, "bending_ratio": bending}
    if value > 1.0:
        ctx.warn("interaction_exceeded", f"The interaction value is {value:.2f}, above 1.0.")
    return out


def _force(name, description, unit, symbol, required=True, zero=False):
    extra = {} if required else {"required": False}
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Combined axial force and flexure, equations H1-1a and H1-1b (AISC 360)",
        version="1.0.0",
        summary=(
            "Interaction check of a doubly or singly symmetric steel member under axial force and bending by "
            "AISC 360 section H1.1: P_r/P_c + (8/9)·(M_rx/M_cx + M_ry/M_cy) ≤ 1.0 when P_r/P_c ≥ 0.2, and "
            "P_r/(2·P_c) + (M_rx/M_cx + M_ry/M_cy) ≤ 1.0 otherwise. The same equations serve axial tension "
            "with flexure (H1.2). Required strengths include second-order effects; available strengths come "
            "from chapters D, E and F on the same LRFD or ASD basis."
        ),
        keywords=(
            "AISC 360",
            "H1-1a",
            "H1-1b",
            "beam-column",
            "combined axial and bending",
            "interaction equation",
            "美标",
            "压弯构件",
            "拉弯构件",
            "相关公式",
            "轴力与弯矩共同作用",
        ),
        inputs=(
            _force(
                "required_axial",
                "Required axial strength (P_u for LRFD, P_a for ASD), compression or tension.",
                "kN",
                "P_r",
                zero=True,
            ),
            _force(
                "available_axial",
                "Available axial strength on the same basis: φ_c·P_n or P_n/Ω_c (φ_t, Ω_t in tension).",
                "kN",
                "P_c",
            ),
            _force(
                "required_moment_x",
                "Required flexural strength about the major axis, including second-order effects.",
                "kN*m",
                "M_rx",
                zero=True,
            ),
            _force("available_moment_x", "Available flexural strength about the major axis.", "kN*m", "M_cx"),
            _force(
                "required_moment_y",
                "Required flexural strength about the minor axis. Optional, with available_moment_y.",
                "kN*m",
                "M_ry",
                required=False,
                zero=True,
            ),
            _force(
                "available_moment_y",
                "Available flexural strength about the minor axis. Needed with required_moment_y.",
                "kN*m",
                "M_cy",
                required=False,
            ),
        ),
        outputs=(
            Output("interaction", "Value of the governing interaction equation; at most 1.0 to pass.", "1"),
            Output("equation", "1: equation H1-1a (P_r/P_c ≥ 0.2); 2: equation H1-1b.", "1"),
            Output("axial_ratio", "P_r/P_c.", "1", intermediate=True),
            Output("bending_ratio", "M_rx/M_cx + M_ry/M_cy.", "1", intermediate=True),
        ),
        formulas=(
            "P_r/P_c ≥ 0.2:   P_r/P_c + (8/9)·(M_rx/M_cx + M_ry/M_cy) ≤ 1.0",
            "P_r/P_c < 0.2:   P_r/(2·P_c) + (M_rx/M_cx + M_ry/M_cy) ≤ 1.0",
        ),
        assumptions=(
            "Doubly symmetric members, or singly symmetric members bent about a geometric axis, within the "
            "limits of section H1.",
        ),
        limitations=(
            "The strengths are inputs; second-order analysis and the chapter D, E and F strengths are separate.",
            "Unsymmetric members use the stress interaction of section H2.",
        ),
        sources=(AISC_H1,),
        related=("mechanical/G-2101", "mechanical/G-3001", "mechanical/G-4202"),
        formula=_formula,
    )
)
