"""mechanical/P-315 — control valve sizing for liquids: Kv/Cv with choked flow and fittings (IEC 60534-2-1 form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import FLOW

CALC_ID = "mechanical/P-315"

N1 = 0.1  # Kv with m³/h and kPa
N2 = 1.6e-3  # Kv with mm
RHO_REF = 999.10  # water at 15 °C, kg/m³
KV_PER_CV = 0.865

IEC = Source(
    title="Sizing equations for control valves, incompressible turbulent flow (form of IEC 60534-2-1 / ISA-75.01.01)",
    license_status="method_cited",
    note="Kv = Q/(N1·F_P)·√((ρ/ρ₀)/Δp), with choked flow when Δp reaches (F_LP/F_P)²·(p₁ − F_F·p_v), "
    "F_F = 0.96 − 0.28·√(p_v/p_c), and the piping factors F_P and F_LP from the reducer loss coefficients. "
    "N1 = 0.1 and N2 = 0.0016 for Kv, m³/h, kPa and mm. Written from the equations as implemented in the "
    "open-source fluids library (MIT licence), whose documentation reproduces the standard's worked examples "
    "1 and 2; those two examples are validation cases here. The standard itself was not read.",
    url="https://fluids.readthedocs.io/fluids.control_valve.html",
)


def _pressure(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="kPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def piping_losses(valve_d: float, inlet_d: float, outlet_d: float) -> tuple[float, float]:
    """(ζ_1 + ζ_B1 for the inlet side, Σζ for both sides)."""
    r1, r2 = (valve_d / inlet_d) ** 2, (valve_d / outlet_d) ** 2
    inlet = (1.0 - r1**2) + 0.5 * (1.0 - r1) ** 2
    total = inlet + (1.0 - r2) ** 2 - (1.0 - r2**2)
    return inlet, total


def _formula(v, ctx):
    q, rho = v["volumetric_flow"], v["density"]
    p1, p2, pv, pc = v["inlet_pressure"], v["outlet_pressure"], v["vapour_pressure"], v["critical_pressure"]
    fl = v["pressure_recovery_factor"]
    sizes = (v["valve_size"], v["inlet_pipe_diameter"], v["outlet_pipe_diameter"])
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet pressure ({p2:g} kPa) must be below the inlet pressure ({p1:g} kPa).",
            hint="Both are absolute pressures at the valve.",
        )
    if pv >= pc:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the vapour pressure ({pv:g} kPa) must be below the critical pressure ({pc:g} kPa).",
            hint="Check both values; water has a critical pressure of 22 064 kPa.",
        )
    ff = 0.96 - 0.28 * math.sqrt(pv / pc)
    if p1 <= ff * pv:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the inlet pressure ({p1:g} kPa) is not above F_F·p_v ({ff * pv:g} kPa): the liquid is at "
            "or near saturation at the inlet and would enter the valve as a two-phase mixture.",
            hint="This calculation needs subcooled liquid at the valve inlet.",
        )
    given = [s is not None for s in sizes]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give valve_size, inlet_pipe_diameter and outlet_pipe_diameter together, or none of them.",
            hint="Without the three sizes the valve is taken as line size (F_P = 1).",
        )
    relative = rho / RHO_REF
    c_plain = q / N1 * math.sqrt(relative / (p1 - p2))
    c_choked_plain = q / (N1 * fl) * math.sqrt(relative / (p1 - ff * pv))
    if all(given):
        d, d1, d2 = sizes
        if d > d1 or d > d2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the valve size ({d:g} mm) cannot be larger than the pipe ({d1:g} mm inlet, {d2:g} mm "
                "outlet).",
                hint="The piping factors are for a valve between reducers.",
            )
        inlet, total = piping_losses(d, d1, d2)
        # C = C_plain/F_P(C) and C = C_choked_plain·F_L/F_LP(C) both solve in closed form for C².
        den = 1.0 - total * c_plain**2 / (N2 * d**4)
        den_choked = 1.0 - fl**2 * inlet * c_choked_plain**2 / (N2 * d**4)
        if den <= 0.0 or den_choked <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no valve of {d:g} mm between these reducers can pass the flow: the reducers alone "
                "take the available pressure drop.",
                hint="Use a larger valve size or check the flow and pressures.",
            )
        c_free = c_plain / math.sqrt(den)
        c_choked = c_choked_plain / math.sqrt(den_choked)
    else:
        d, inlet, total = None, 0.0, 0.0
        c_free, c_choked = c_plain, c_choked_plain
    kv = max(c_free, c_choked)
    if d is None:
        fp, flp = 1.0, fl
    else:
        fp = 1.0 / math.sqrt(1.0 + total / N2 * (kv / d**2) ** 2)
        flp = fl / math.sqrt(1.0 + fl**2 * inlet / N2 * (kv / d**2) ** 2)
    choked_dp = (flp / fp) ** 2 * (p1 - ff * pv)
    if c_choked >= c_free:
        ctx.warn(
            "choked_flow",
            f"The flow is choked: the pressure drop of {p1 - p2:g} kPa is at or above the choked drop of "
            f"{choked_dp:.4g} kPa, so lowering the outlet pressure further gives no more flow. The liquid "
            "vaporises in the valve (cavitation if the outlet pressure is above the vapour pressure, flashing if "
            "below): expect noise and trim damage and select the valve and trim for it.",
        )
    elif p2 < pv:
        ctx.warn(
            "flashing_outlet",
            f"The outlet pressure ({p2:g} kPa) is below the vapour pressure ({pv:g} kPa): part of the liquid "
            "leaves as vapour. The Kv is still the non-choked value; size the outlet piping for two-phase flow.",
        )
    out = {
        "kv": kv,
        "cv": kv / KV_PER_CV,
        "choked_pressure_drop": choked_dp,
        "critical_pressure_ratio_factor": ff,
        "piping_geometry_factor": fp,
        "combined_recovery_factor": flp,
    }
    if d is not None:
        out["relative_capacity"] = kv / d**2
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Control valve sizing for liquids",
        version="1.0.0",
        summary=(
            "Required flow coefficient Kv (and Cv) of a control valve for a liquid in turbulent flow: "
            "Kv = Q/(N1·F_P)·√((ρ/ρ₀)/Δp), limited by choked flow when the pressure drop reaches "
            "(F_LP/F_P)²·(p₁ − F_F·p_v) with F_F = 0.96 − 0.28·√(p_v/p_c). Reducers on either side of a valve "
            "smaller than the line are covered by the piping geometry factor F_P and the combined factor F_LP."
        ),
        keywords=(
            "control valve sizing liquid",
            "Kv Cv calculation",
            "choked flow control valve",
            "IEC 60534 sizing",
            "liquid pressure recovery factor FL",
            "调节阀口径计算",
            "阻塞流",
            "流量系数 Kv",
        ),
        inputs=(
            FLOW,
            _pressure("inlet_pressure", "Absolute pressure at the valve inlet.", "p_1"),
            _pressure("outlet_pressure", "Absolute pressure at the valve outlet.", "p_2"),
            Param(
                "density",
                "Liquid density at inlet temperature. No default.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _pressure(
                "vapour_pressure",
                "Absolute vapour pressure of the liquid at inlet temperature (mechanical/P-122 for water). No default.",
                "p_v",
            ),
            _pressure(
                "critical_pressure",
                "Absolute thermodynamic critical pressure of the liquid (water 22 064 kPa). No default.",
                "p_c",
            ),
            Param(
                "pressure_recovery_factor",
                "Liquid pressure recovery factor F_L of the valve without fittings, from the valve maker at the "
                "sizing travel. Typical full-open values: globe about 0.9, butterfly and segmented ball about 0.6. "
                "No default: it decides when the flow chokes.",
                symbol="F_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.3,
                range_reason="published F_L values lie between about 0.3 and 0.95.",
            ),
            Param(
                "valve_size",
                "Nominal valve size (inside diameter of the valve ends). Give it with both pipe diameters when the "
                "valve is smaller than the line.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pipe_diameter",
                "Inside diameter of the upstream pipe.",
                unit="mm",
                symbol="D_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pipe_diameter",
                "Inside diameter of the downstream pipe.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("kv", "Required Kv (m³/h of water at 1 bar drop).", "1", "K_v"),
            Output("cv", "Required Cv (US gal/min of water at 1 psi drop), Kv/0.865.", "1", "C_v"),
            Output("choked_pressure_drop", "Pressure drop at which the flow chokes.", "kPa", "Δp_choked"),
            Output("critical_pressure_ratio_factor", "Liquid critical pressure ratio factor.", "1", "F_F"),
            Output("piping_geometry_factor", "Piping geometry factor (1 without reducers).", "1", "F_P"),
            Output("combined_recovery_factor", "Recovery factor with fittings (F_L without reducers).", "1", "F_LP"),
            Output(
                "relative_capacity",
                "Kv/d² with d in mm, a measure of how large the capacity is for the size.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_F = 0.96 − 0.28·√(p_v/p_c)",
            "Kv = Q/(N1·F_P)·√((ρ/ρ₀)/(p₁ − p₂)) (not choked)",
            "Kv = Q/(N1·F_LP)·√((ρ/ρ₀)/(p₁ − F_F·p_v)) (choked)",
            "F_P = 1/√(1 + Σζ/N2·(Kv/d²)²), F_LP = F_L/√(1 + F_L²·ζ₁/N2·(Kv/d²)²)",
            "Δp_choked = (F_LP/F_P)²·(p₁ − F_F·p_v)",
        ),
        assumptions=(
            "Newtonian liquid in fully turbulent flow through the valve (valve Reynolds number above 10 000), "
            "so the Reynolds number factor is 1.",
            "Reducers are short concentric reducers directly on the valve; their loss coefficients are "
            "0.5·(1 − (d/D₁)²)² at the inlet and (1 − (d/D₂)²)² at the outlet, plus the velocity-head terms.",
            "The required Kv is the larger of the non-choked and choked values, which is the same test as "
            "comparing the pressure drop with the choked drop.",
        ),
        limitations=(
            "Viscous or very low flows (laminar or transitional flow in the valve) need the Reynolds number "
            "factor F_R and are not covered.",
            "This is the required Kv at one operating point. Selecting a valve also needs the maker's Kv "
            "against travel, the rangeability and the F_L at that travel.",
            "No noise prediction and no cavitation index: a choked-flow warning is the only cavitation signal.",
            "Gases and vapours need the expansion factor and the pressure differential ratio factor x_T and are not "
            "covered here.",
        ),
        sources=(IEC,),
        related=("mechanical/P-314", "mechanical/P-316", "mechanical/P-122", "mechanical/P-322"),
        formula=_formula,
    )
)
