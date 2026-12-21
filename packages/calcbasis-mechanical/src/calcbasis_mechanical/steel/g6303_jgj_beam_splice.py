"""mechanical/G-6303 — design forces of a beam splice: full-strength ultimate requirement and elastic flange/web
moment split, JGJ 99-2015 clauses 8.1.3, 8.1.5 and 8.5.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6303"
# connection factor α for brace connections and member splices: (base metal or plate failure, HS bolt failure)
ALPHA = {"Q235": (1.25, 1.30), "Q345": (1.20, 1.25), "Q345GJ": (1.10, 1.15)}
PSI = 0.4
AXIAL_LIMIT = 0.13

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

JGJ_99 = Source(
    title="JGJ 99-2015, Technical specification for steel structure of tall buildings (高层民用建筑钢结构技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.1.3 (table 8.1.3), 8.1.5 (8.1.5-1, -2), 8.2.1 symbols, 8.5.2 (8.5.2-1 to -5), 8.5.3",
    note="Connection factor α for brace connections and member splices: Q235 1.25 (base metal or plate failure) and "
    "1.30 (high-strength bolt failure), Q345 1.20 and 1.25, Q345GJ 1.10 and 1.15; steels stronger than Q345 or "
    "Q345GJ use those rows. Ultimate capacity of a beam splice M_u ≥ α·M_p and V_u ≥ α(2M_p/l_n) + V_Gb, with V_Gb "
    "the simple-beam end shear under the representative gravity load and l_n the clear span. In seismic design M_p "
    "is replaced by M_pc for axial force (8.5.3): for H sections about the strong axis M_pc = M_p for N/N_y ≤ 0.13, "
    "else 1.15(1 − N/N_y)·M_p. For splices fully bolted with high-strength bolts, elastic moments M_f ≥ "
    "(1 − ψ·I_w/I_0)·M_j and M_w ≥ ψ·I_w/I_0·M_j with ψ = 0.4 and M_j = W_b·f_y, or where the moment at the "
    "splice is small not less than 0.5·W_b·f_y. Method cited; text not reproduced. Checked against a public online "
    "copy of JGJ 99-2015 on 2026-12-21.",
)


def reduced_plastic_moment(mp: float, axial_ratio: float) -> float:
    """M_pc of an H section about its strong axis or a box section, (8.1.5-1) and (8.1.5-2)."""
    return mp if axial_ratio <= AXIAL_LIMIT else 1.15 * (1.0 - axial_ratio) * mp


def _formula(v, ctx):
    w, fy = v["plastic_modulus"], v["yield_strength"]
    mp = w * fy / 1e6
    n_ratio = 0.0
    if v["axial_force"] > 0:
        n_ratio = v["axial_force"] * 1e3 / (_need(v, "area") * fy)
        if n_ratio >= 1.0:
            raise CalcError(
                "out_of_scope", f"N/N_y = {n_ratio:.2f}: the beam is fully used in axial force.", hint="Check N and A."
            )
    mpc = reduced_plastic_moment(mp, n_ratio)
    plate, bolt = ALPHA[v["steel"]]
    alpha = bolt if v["failure_mode"] == "bolt" else plate
    out = {
        "plastic_moment": mp,
        "reduced_plastic_moment": mpc,
        "connection_factor": alpha,
        "required_ultimate_moment": alpha * mpc,
        "axial_ratio": n_ratio,
    }
    if v["clear_span"] is not None:
        out["required_ultimate_shear"] = alpha * 2.0 * mpc / (v["clear_span"] / 1e3) + v["gravity_shear"]
        if v["splice_shear_capacity"] is not None:
            out["shear_ratio"] = out["required_ultimate_shear"] / v["splice_shear_capacity"]
    if v["splice_moment_capacity"] is not None:
        out["moment_ratio"] = out["required_ultimate_moment"] / v["splice_moment_capacity"]
    if v["web_inertia"] is not None:
        share = PSI * v["web_inertia"] / _need(v, "beam_inertia")
        if share >= PSI:
            raise CalcError("invalid_value", "I_w must be less than I_0.", hint="Check the web and beam inertias.")
        mj = mp if v["splice_moment"] is None else max(v["splice_moment"], 0.5 * mp)
        if v["splice_moment"] is not None and v["splice_moment"] < 0.5 * mp:
            ctx.warn("minimum_moment", "The design moment at the splice is below 0.5·W_b·f_y, so 0.5·W_b·f_y is used.")
        out["splice_design_moment"] = mj
        out["flange_moment"] = (1.0 - share) * mj
        out["web_moment"] = share * mj
    for key in ("moment_ratio", "shear_ratio"):
        if out.get(key, 0.0) > 1.0:
            ctx.warn("splice_too_weak", "The splice's ultimate capacity is below the required value.")
            break
    return out


def _need(v, name):
    if v[name] is None:
        raise CalcError("missing_input", f"This check needs {name}.", hint=f"Enter {name}.")
    return v[name]


def _opt(name, desc, unit, symbol, **kw):
    return Param(name, desc, unit=unit, symbol=symbol, required=False, **(kw or _POS))


register(
    Calculation(
        id=CALC_ID,
        name="Beam splice design forces: full-strength ultimate check and flange/web moment split (JGJ 99)",
        version="1.0.0",
        summary=(
            "Design forces for a rigid beam splice in a tall steel building by JGJ 99-2015: the required ultimate "
            "moment α·M_pc and shear α(2M_pc/l_n) + V_Gb with the connection factor of table 8.1.3 and the axial "
            "reduction of 8.1.5, and, for splices fully bolted with high-strength bolts, the elastic split of the "
            "splice moment between flanges and web with ψ = 0.4."
        ),
        keywords=(
            "beam splice design force",
            "beam splice flange web moment",
            "full strength splice connection factor",
            "梁拼接",
            "梁拼接 极限承载力",
            "拼接 连接系数",
            "梁拼接 翼缘 腹板 弯矩分配",
            "等强拼接",
        ),
        inputs=(
            Param("steel", "Beam steel grade row of table 8.1.3.", kind="choice", choices=tuple(ALPHA)),
            Param(
                "failure_mode",
                "Governing failure of the splice: base metal or splice plate, or high-strength bolts.",
                kind="choice",
                choices=("plate", "bolt"),
                default="bolt",
                default_reason="the larger factor of the row",
            ),
            Param("plastic_modulus", "Plastic section modulus of the beam.", unit="mm**3", symbol="W_b", **_POS),
            Param("yield_strength", "Yield strength of the beam steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "axial_force",
                "Axial force in the beam at the splice.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="no axial force",
                hard_min=0.0,
            ),
            _opt("area", "Section area of the beam, for N_y.", "mm**2", "A"),
            _opt("clear_span", "Clear span of the beam.", "mm", "l_n"),
            Param(
                "gravity_shear",
                "Simple-beam end shear under the representative gravity load.",
                unit="kN",
                symbol="V_Gb",
                default=0.0,
                default_reason="enter the value; zero gives only the seismic part",
                hard_min=0.0,
            ),
            _opt("splice_moment_capacity", "Ultimate moment capacity of the splice.", "kN*m", "M_u,sp"),
            _opt("splice_shear_capacity", "Ultimate shear capacity of the splice.", "kN", "V_u,sp"),
            _opt("web_inertia", "Second moment of area of the beam web.", "mm**4", "I_w"),
            _opt("beam_inertia", "Second moment of area of the beam.", "mm**4", "I_0"),
            _opt(
                "splice_moment",
                "Design moment at the splice where it is smaller than W_b·f_y.",
                "kN*m",
                "M",
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("required_ultimate_moment", "α·M_pc.", "kN*m", "M_u,req"),
            Output("required_ultimate_shear", "α(2M_pc/l_n) + V_Gb.", "kN", "V_u,req"),
            Output("moment_ratio", "α·M_pc over M_u,sp.", "1"),
            Output("shear_ratio", "Required shear over V_u,sp.", "1"),
            Output("flange_moment", "M_f = (1 − ψ·I_w/I_0)·M_j.", "kN*m", "M_f"),
            Output("web_moment", "M_w = ψ·I_w/I_0·M_j.", "kN*m", "M_w"),
            Output("splice_design_moment", "M_j.", "kN*m", "M_j"),
            Output("connection_factor", "α from table 8.1.3.", "1", "α"),
            Output("plastic_moment", "M_p = W_b·f_y.", "kN*m", "M_p", intermediate=True),
            Output("reduced_plastic_moment", "M_pc.", "kN*m", "M_pc", intermediate=True),
            Output("axial_ratio", "N/N_y.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "M_u,sp ≥ α·M_pc,   V_u,sp ≥ α·(2·M_pc/l_n) + V_Gb",
            "M_pc = M_p (N/N_y ≤ 0.13),   1.15·(1 − N/N_y)·M_p (N/N_y > 0.13)",
            "M_f ≥ (1 − ψ·I_w/I_0)·M_j,   M_w ≥ ψ·I_w/I_0·M_j,   ψ = 0.4",
            "M_j = M_p = W_b·f_y,  or ≥ 0.5·W_b·f_y where the moment at the splice is small",
        ),
        assumptions=(
            "The beam is an H section bent about its strong axis, so (8.1.5-1) and (8.1.5-2) apply.",
            "Steels stronger than Q345 or Q345GJ use the Q345 or Q345GJ row, as note 1 and 2 of table 8.1.3 say.",
        ),
        limitations=(
            "The splice's own capacities (bolts, welds, plates) are inputs, not calculated.",
            "The non-seismic splice designed for internal forces (8.5.3) and GB 50017 12.1 are not covered.",
        ),
        sources=(JGJ_99,),
        related=("mechanical/G-6302", "mechanical/G-8502"),
        formula=_formula,
    )
)
