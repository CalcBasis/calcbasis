"""mechanical/G-8507 — buckling restrained brace: strength, yield and ultimate capacity, restraint ratio and bending of
the restraining unit, JGJ 99-2015 appendix E."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8507"
# core steel: (η_y, w)
CORE_STEEL = {"Q235": (1.25, 1.5), "Q195": (1.15, 1.5), "low_yield": (1.10, 2.0)}
RESTRAINT_RATIO = 1.95
CONNECTION_FACTOR = 1.2

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

JGJ_99 = Source(
    title="JGJ 99-2015, Technical specification for steel structure of tall buildings (高层民用建筑钢结构技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="appendix E.2, expressions (E.2.2) to (E.2.7-2) and tables E.2.3 and E.2.4",
    note="N ≤ A_1·f; N_ysc = η_y·f_y·A_1 with η_y = 1.25 (Q235), 1.15 (Q195), 1.10 (low yield point steel, "
    "f_y ≤ 160 MPa); N_ymax = w·N_ysc with w = 1.5 (Q195, Q235) and 2.0 (low yield point); connection N_c ≥ "
    "1.2·N_ymax. Restraint ratio ζ = N_cm/N_ysc ≥ 1.95, N_cm = π²(α·E_1·I_1 + K·E_r·I_r)/L_t², E_r·I_r = "
    "E_c·I_c + E_2·I_2 (concrete-filled tube), E_c·I_c + E_s·I_s (reinforced concrete), E_2·I_2 (all steel); K = 1 "
    "for filled tube and all steel, K = B_s/(E_r·I_r) with B_s = (0.22 + 3.75·α_E·ρ_s)·E_c·I_c for reinforced "
    "concrete; α the post-yield stiffness ratio of the core, usually 0.02 to 0.05. Restraining unit: M ≤ M_u, "
    "M = N_cmax·N_cm·a/(N_cm − N_cmax), N_cmax = 2·N_ysc, a = max(L_t/500, b/30). Method cited; text not reproduced. "
    "Checked against a public online copy of JGJ 99-2015 on 2026-12-21.",
)


def _formula(v, ctx):
    eta, w = CORE_STEEL[v["core_steel"]]
    if v["core_steel"] == "low_yield" and v["yield_strength"] > 160.0:
        raise CalcError(
            "invalid_value",
            f"Low yield point steel in table E.2.3 has f_y ≤ 160 MPa, not {v['yield_strength']:g} MPa.",
            hint="Choose Q235 or Q195, or check the yield strength.",
        )
    a1 = v["core_area"]
    n_ysc = eta * v["yield_strength"] * a1 / 1e3
    n_ymax = w * n_ysc
    out = {
        "yield_capacity": n_ysc,
        "ultimate_capacity": n_ymax,
        "connection_demand": CONNECTION_FACTOR * n_ymax,
        "overstrength_factor": eta,
        "strain_hardening_factor": w,
    }
    if v["axial_force"] is not None:
        if v["design_strength"] is None:
            raise CalcError(
                "missing_input", "The strength check needs the design strength f.", hint="Enter design_strength."
            )
        out["strength_ratio"] = v["axial_force"] / (a1 * v["design_strength"] / 1e3)
        if out["strength_ratio"] > 1.0:
            ctx.warn("strength_exceeded", f"N is {out['strength_ratio']:.2f} times A_1·f.")
    if v["connection_capacity"] is not None:
        out["connection_ratio"] = out["connection_demand"] / v["connection_capacity"]
        if out["connection_ratio"] > 1.0:
            ctx.warn("connection_weak", "The connection segment is weaker than 1.2·N_ymax.")
    kind = v["restraint_type"]
    if kind is not None:
        ec_ic = v["concrete_modulus"] * v["concrete_inertia"] if v["concrete_inertia"] is not None else 0.0
        if kind == "filled_tube":
            er_ir, k = ec_ic + v["steel_modulus"] * _need(v, "tube_inertia"), 1.0
        elif kind == "reinforced_concrete":
            if v["concrete_inertia"] is None:
                _need(v, "concrete_inertia")
            er_ir = ec_ic + v["steel_modulus"] * _need(v, "rebar_inertia")
            alpha_e = v["steel_modulus"] / v["concrete_modulus"]
            b_s = (0.22 + 3.75 * alpha_e * _need(v, "rebar_ratio")) * ec_ic
            k = b_s / er_ir
        else:
            er_ir, k = v["steel_modulus"] * _need(v, "tube_inertia"), 1.0
        lt = _need(v, "total_length")
        core = v["post_yield_ratio"] * v["steel_modulus"] * _need(v, "core_inertia")
        n_cm = math.pi**2 * (core + k * er_ir) / lt**2 / 1e3
        out["buckling_load"] = n_cm
        out["restraint_ratio"] = n_cm / n_ysc
        out["stiffness_reduction"] = k
        if out["restraint_ratio"] < RESTRAINT_RATIO:
            ctx.warn(
                "restraint_too_weak", f"ζ = {out['restraint_ratio']:.2f} is below 1.95: stiffen the restraining unit."
            )
        n_cmax = 2.0 * n_ysc
        if n_cm <= n_cmax:
            ctx.warn(
                "bending_unbounded",
                "N_cm does not exceed N_cmax = 2·N_ysc, so the bending moment of (E.2.7-2) is unbounded.",
            )
        else:
            b = v["section_size"] if v["section_size"] is not None else 0.0
            a = max(lt / 500.0, b / 30.0)
            moment = n_cmax * n_cm * a / (n_cm - n_cmax) / 1e3
            out["initial_deflection"] = a
            out["restraint_moment"] = moment
            if v["restraint_moment_capacity"] is not None:
                out["moment_ratio"] = moment / v["restraint_moment_capacity"]
                if out["moment_ratio"] > 1.0:
                    ctx.warn("restraint_bending_fails", f"M is {out['moment_ratio']:.2f} times M_u.")
    return out


def _need(v, name):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"The restraint ratio check for this restraint type needs {name}.",
            hint=f"Enter {name}, or leave out restraint_type to skip the restraint checks.",
        )
    return v[name]


def _opt(name, desc, unit, symbol):
    return Param(name, desc, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Buckling restrained brace: capacities, restraint ratio and restraining unit bending (JGJ 99)",
        version="1.0.0",
        summary=(
            "Designs a buckling restrained brace by JGJ 99-2015 appendix E: elastic strength N ≤ A_1·f, yield capacity "
            "N_ysc = η_y·f_y·A_1 and ultimate capacity N_ymax = w·N_ysc for Q235, Q195 or low yield point core steel, "
            "connection demand 1.2·N_ymax, the restraint ratio ζ = N_cm/N_ysc ≥ 1.95 for concrete-filled tube, "
            "reinforced concrete or all-steel restraining units, and the bending moment in the restraining unit."
        ),
        keywords=(
            "buckling restrained brace",
            "BRB design",
            "BRB restraint ratio",
            "BRB yield capacity overstrength",
            "屈曲约束支撑",
            "屈曲约束支撑 约束比",
            "屈曲约束支撑 极限承载力",
            "防屈曲支撑",
        ),
        inputs=(
            Param("core_steel", "Core steel grade per table E.2.3.", kind="choice", choices=tuple(CORE_STEEL)),
            Param("core_area", "Area of the yielding segment of the core.", unit="mm**2", symbol="A_1", **_POS),
            Param("yield_strength", "Yield strength of the core steel.", unit="MPa", symbol="f_y", **_POS),
            _opt("design_strength", "Design strength of the core steel.", "MPa", "f"),
            Param(
                "axial_force", "Design axial force in the brace.", unit="kN", symbol="N", required=False, hard_min=0.0
            ),
            _opt("connection_capacity", "Axial design capacity of the connection segment.", "kN", "N_c"),
            Param(
                "restraint_type",
                "Restraining unit: concrete-filled steel tube, reinforced concrete or all steel.",
                kind="choice",
                choices=("filled_tube", "reinforced_concrete", "all_steel"),
                required=False,
            ),
            _opt("total_length", "Total length of the brace.", "mm", "L_t"),
            _opt("core_inertia", "Second moment of area of the core.", "mm**4", "I_1"),
            Param(
                "post_yield_ratio",
                "Post-yield stiffness ratio α of the core steel.",
                symbol="α",
                default=0.02,
                default_reason="the low end of the usual range 0.02 to 0.05, which gives the smaller N_cm",
                **_POS,
            ),
            Param(
                "steel_modulus",
                "Elastic modulus of the core, tube, rebar or steel restraint.",
                unit="MPa",
                symbol="E_s",
                default=206000.0,
                default_reason="the value of GB 50017 table 4.4.8",
                **_POS,
            ),
            _opt("tube_inertia", "Second moment of area of the steel tube or all-steel restraint.", "mm**4", "I_2"),
            _opt("concrete_inertia", "Second moment of area of the concrete of the restraint.", "mm**4", "I_c"),
            Param(
                "concrete_modulus",
                "Elastic modulus of the concrete.",
                unit="MPa",
                symbol="E_c",
                default=30000.0,
                default_reason="C30 concrete; enter the value of the concrete used",
                **_POS,
            ),
            _opt(
                "rebar_inertia",
                "Second moment of area of the rebars of a reinforced concrete restraint.",
                "mm**4",
                "I_s",
            ),
            Param(
                "rebar_ratio",
                "Longitudinal rebar ratio on one side, A_s/(b·h_0).",
                symbol="ρ_s",
                required=False,
                **_POS,
            ),
            _opt("section_size", "Larger outer side, or diameter, of the brace section.", "mm", "b"),
            _opt("restraint_moment_capacity", "Bending capacity of the restraining unit.", "kN*m", "M_u"),
        ),  # fmt: skip
        outputs=(
            Output("yield_capacity", "N_ysc = η_y·f_y·A_1.", "kN", "N_ysc"),
            Output("ultimate_capacity", "N_ymax = w·N_ysc.", "kN", "N_ymax"),
            Output("connection_demand", "1.2·N_ymax.", "kN", "N_c,req"),
            Output("strength_ratio", "N/(A_1·f).", "1"),
            Output("connection_ratio", "1.2·N_ymax/N_c.", "1"),
            Output("restraint_ratio", "ζ = N_cm/N_ysc, at least 1.95.", "1", "ζ"),
            Output("buckling_load", "N_cm.", "kN", "N_cm"),
            Output("restraint_moment", "M in the restraining unit, (E.2.7-2).", "kN*m", "M"),
            Output("moment_ratio", "M/M_u.", "1"),
            Output("initial_deflection", "a = max(L_t/500, b/30).", "mm", "a", intermediate=True),
            Output("stiffness_reduction", "K.", "1", "K", intermediate=True),
            Output("overstrength_factor", "η_y.", "1", "η_y", intermediate=True),
            Output("strain_hardening_factor", "w.", "1", "w", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "N ≤ A_1·f,   N_ysc = η_y·f_y·A_1,   N_ymax = w·N_ysc,   N_c ≥ 1.2·N_ymax",
            "ζ = N_cm/N_ysc ≥ 1.95,   N_cm = π²(α·E_1·I_1 + K·E_r·I_r)/L_t²",
            "E_r·I_r = E_c·I_c + E_2·I_2 (filled tube),  E_c·I_c + E_s·I_s (RC),  E_2·I_2 (steel)",
            "K = 1 (filled tube, steel),   K = B_s/(E_r·I_r),  B_s = (0.22 + 3.75·α_E·ρ_s)·E_c·I_c (RC)",
            "M = N_cmax·N_cm·a/(N_cm − N_cmax) ≤ M_u,   N_cmax = 2·N_ysc,   a = max(L_t/500, b/30)",
        ),
        assumptions=(
            "One elastic modulus is used for the core, the tube, the rebars and an all-steel restraint.",
            "Without a section size the initial deflection is L_t/500.",
        ),
        limitations=(
            "Only the clauses of appendix E.2 that have formulas; the general and detailing rules are not checked.",
            "M_u of the restraining unit is an input, from JGJ 138, GB 50010 or GB 50017 as the clause says.",
            "The AISC 341 F4 provisions are in mechanical/G-7718.",
        ),
        sources=(JGJ_99,),
        related=("mechanical/G-8505", "mechanical/G-8506"),
        formula=_formula,
    )
)
