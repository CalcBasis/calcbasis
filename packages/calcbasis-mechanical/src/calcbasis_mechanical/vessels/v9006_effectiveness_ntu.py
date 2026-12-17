"""mechanical/V-9006 — effectiveness-NTU method for two-stream heat exchangers."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9002_lmtd import COLD_IN, HOT_IN

CALC_ID = "mechanical/V-9006"

ARRANGEMENTS = (
    "counterflow",
    "parallel_flow",
    "shell_and_tube",
    "crossflow_unmixed",
    "crossflow_hot_mixed",
    "crossflow_cold_mixed",
)

KAYS_LONDON = Source(
    title="Kays, W. M., London, A. L., Compact Heat Exchangers; the relations as tabulated in Incropera and "
    "DeWitt, Fundamentals of Heat and Mass Transfer, chapter 11 (effectiveness-NTU method)",
    license_status="method_cited",
    note="Effectiveness ε = Q/Q_max as a function of NTU = UA/C_min and C_r = C_min/C_max for counterflow, "
    "parallel flow, shell-and-tube exchangers with n shell passes and an even number of tube passes, and "
    "single-pass crossflow. The crossflow relation for both fluids unmixed is the usual approximation "
    "ε = 1 − exp[(NTU^0.22/C_r)·(exp(−C_r·NTU^0.78) − 1)], not the exact series. The books were not read for "
    "this entry. Checked on 2026-12-17 against the open-source ht library: its documented values at "
    "NTU = 5, C_r = 0.7 (parallel flow 0.588116, counterflow 0.920670, one shell 0.683498, fifty shells "
    "0.920506; crossflow unmixed 0.844480 by this approximation against 0.844482 by the exact series) and "
    "its reproduction of Holman's examples 10-8 and 10-9 (crossflow, larger stream mixed: "
    "ε = 0.608696 at NTU = 1.104084).",
    url="https://ht.readthedocs.io/en/release/ht.hx.html",
)


def effectiveness(arrangement: str, ntu: float, cr: float, shells: int = 1, cmax_mixed: bool = True) -> float:
    """ε(NTU, C_r). For the crossflow arrangements with one fluid mixed, cmax_mixed says which one."""
    if ntu <= 0.0:
        return 0.0
    if cr < 1e-12:
        return -math.expm1(-ntu)
    if arrangement == "counterflow":
        if abs(1.0 - cr) < 1e-12:
            return ntu / (1.0 + ntu)
        e = math.exp(-ntu * (1.0 - cr))
        return (1.0 - e) / (1.0 - cr * e)
    if arrangement == "parallel_flow":
        return -math.expm1(-ntu * (1.0 + cr)) / (1.0 + cr)
    if arrangement == "shell_and_tube":
        s = math.sqrt(1.0 + cr * cr)
        e = math.exp(-ntu / shells * s)
        one = 2.0 / (1.0 + cr + s * (1.0 + e) / (1.0 - e))
        if shells == 1:
            return one
        if abs(1.0 - cr) < 1e-12:
            return shells * one / (1.0 + (shells - 1) * one)
        g = ((1.0 - one * cr) / (1.0 - one)) ** shells
        return (g - 1.0) / (g - cr)
    if arrangement == "crossflow_unmixed":
        return -math.expm1(ntu**0.22 / cr * math.expm1(-cr * ntu**0.78))
    if cmax_mixed:
        return -math.expm1(cr * math.expm1(-ntu)) / cr
    return -math.expm1(math.expm1(-cr * ntu) / cr)


NTU_MAX = 1000.0


def _formula(v, ctx):
    arrangement = v["flow_arrangement"]
    c_hot, c_cold = v["hot_capacity_rate"], v["cold_capacity_rate"]
    c_min, c_max = min(c_hot, c_cold), max(c_hot, c_cold)
    cr = c_min / c_max
    shells = 1
    if arrangement == "shell_and_tube":
        if v["shell_passes"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a shell-and-tube exchanger needs shell_passes.",
                hint="Give 1 for a 1-2 exchanger, 2 for a 2-4 exchanger or two shells in series.",
            )
        shells = int(v["shell_passes"])
    cmax_mixed = (arrangement == "crossflow_hot_mixed") == (c_hot >= c_cold)

    def eps(ntu: float) -> float:
        return effectiveness(arrangement, ntu, cr, shells, cmax_mixed)

    ua, target = v["overall_conductance"], v["effectiveness"]
    if (ua is None) == (target is None):
        raise CalcError(
            "invalid_value" if ua is not None else "missing_input",
            f"{CALC_ID}: give either overall_conductance (to rate an exchanger) or effectiveness (to size "
            "one), not both and not neither.",
            hint="Leave out the one to be calculated.",
        )
    limit = eps(NTU_MAX)
    if ua is not None:
        ntu = ua / c_min
        e = eps(ntu)
    else:
        e = target
        if e >= limit * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: an effectiveness of {e:.4g} cannot be reached "
                f"with this arrangement at C_r = {cr:.4g}; its limit for an infinitely large exchanger is "
                f"{limit:.4g}. No result is returned.",
                hint="Use counterflow, add shell passes, or lower the required effectiveness.",
            )
        low, high = 0.0, NTU_MAX
        for _ in range(200):
            mid = 0.5 * (low + high)
            if eps(mid) < e:
                low = mid
            else:
                high = mid
            if high - low <= 1e-13 * high:
                break
        ntu = 0.5 * (low + high)
        ua = ntu * c_min
    if e > 0.95 * limit and limit < 0.999:
        ctx.warn(
            "near_effectiveness_limit",
            f"The effectiveness is within 5 % of the limit of this arrangement ({limit:.3f} at "
            f"C_r = {cr:.3f}); more area brings almost nothing. Consider counterflow or more shell passes.",
        )
    out = {
        "effectiveness_result": e,
        "number_of_transfer_units": ntu,
        "capacity_ratio": cr,
        "overall_conductance_result": ua,
        "effectiveness_limit": limit,
    }
    t_hot, t_cold = v["hot_inlet_temperature"], v["cold_inlet_temperature"]
    if (t_hot is None) != (t_cold is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: hot_inlet_temperature and cold_inlet_temperature go together.",
            hint="Give both to get the duty and the outlet temperatures, or neither.",
        )
    if t_hot is not None:
        if t_hot <= t_cold:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hot stream enters at {t_hot:g} °C, not above the cold inlet at {t_cold:g} °C.",
                hint="Check that the hot and cold streams are not exchanged.",
            )
        duty = e * c_min * (t_hot - t_cold)
        out.update(
            heat_duty=duty / 1e3,
            hot_outlet_temperature=t_hot - duty / c_hot,
            cold_outlet_temperature=t_cold + duty / c_cold,
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effectiveness-NTU method for heat exchangers",
        version="1.0.0",
        summary=(
            "Effectiveness of a two-stream heat exchanger from its conductance UA and the heat capacity "
            "rates of the streams (rating), or the NTU and UA needed for a required effectiveness (sizing), "
            "for counterflow, parallel flow, shell-and-tube and single-pass crossflow arrangements. With the "
            "inlet temperatures it returns the duty and both outlet temperatures."
        ),
        keywords=(
            "effectiveness NTU",
            "epsilon NTU",
            "number of transfer units",
            "heat exchanger effectiveness",
            "heat exchanger rating",
            "outlet temperatures",
            "capacity ratio",
            "crossflow",
            "效能",
            "传热单元数",
            "效能-传热单元数法",
            "换热器校核",
            "出口温度",
            "错流",
            "热容流率比",
        ),
        inputs=(
            Param(
                "flow_arrangement",
                "Flow arrangement: counterflow, parallel_flow, shell_and_tube (even number of tube passes per "
                "shell), crossflow_unmixed (both fluids unmixed, e.g. a finned-tube coil with a plate-fin "
                "air side), crossflow_hot_mixed or crossflow_cold_mixed (that fluid mixed, the other unmixed).",
                kind="choice",
                choices=ARRANGEMENTS,
            ),
            Param(
                "hot_capacity_rate",
                "Heat capacity rate of the hot stream, mass flow times specific heat. For a condensing stream "
                "give a value at least 1000 times that of the other stream.",
                unit="W/K",
                symbol="C_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cold_capacity_rate",
                "Heat capacity rate of the cold stream, mass flow times specific heat. For a boiling stream "
                "give a value at least 1000 times that of the other stream.",
                unit="W/K",
                symbol="C_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overall_conductance",
                "Overall coefficient times area, U·A, of the exchanger. Give this or effectiveness, not both.",
                unit="W/K",
                symbol="UA",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effectiveness",
                "Required effectiveness, heat exchanged over the most that could be exchanged. Give this or "
                "overall_conductance, not both.",
                unit="1",
                symbol="ε",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shell_passes",
                "Number of shell passes (shells in series). Required for shell_and_tube; no default.",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                HOT_IN.name,
                "Inlet temperature of the hot stream (optional; with the cold inlet it gives duty and outlets).",
                unit="degC",
                symbol=HOT_IN.symbol,
                required=False,
                hard_min=-273.15,
                hard_max=2000.0,
            ),
            Param(
                COLD_IN.name,
                "Inlet temperature of the cold stream (optional).",
                unit="degC",
                symbol=COLD_IN.symbol,
                required=False,
                hard_min=-273.15,
                hard_max=2000.0,
            ),
        ),
        outputs=(
            Output("effectiveness_result", "Effectiveness of the exchanger.", "1", "ε"),
            Output("number_of_transfer_units", "UA over the smaller heat capacity rate.", "1", "NTU"),
            Output("capacity_ratio", "Smaller over larger heat capacity rate.", "1", "C_r"),
            Output("overall_conductance_result", "Overall coefficient times area.", "W/K", "UA"),
            Output("heat_duty", "Heat exchanged (with the inlet temperatures).", "kW", "Q"),
            Output("hot_outlet_temperature", "Outlet temperature of the hot stream.", "degC", "T_h2"),
            Output("cold_outlet_temperature", "Outlet temperature of the cold stream.", "degC", "T_c2"),
            Output(
                "effectiveness_limit",
                "Effectiveness of an infinitely large exchanger of this arrangement.",
                "1",
                "ε_∞",
                intermediate=True,
            ),
        ),
        formulas=(
            "NTU = UA/C_min, C_r = C_min/C_max, Q = ε·C_min·(T_h1 − T_c1)",
            "ε = [1 − exp(−NTU·(1 − C_r))]/[1 − C_r·exp(−NTU·(1 − C_r))]; ε = NTU/(1 + NTU) for C_r = 1   (counterflow)",
            "ε = [1 − exp(−NTU·(1 + C_r))]/(1 + C_r)   (parallel flow)",
            "ε_1 = 2/{1 + C_r + S·[1 + exp(−NTU_1·S)]/[1 − exp(−NTU_1·S)]}, S = √(1 + C_r²), NTU_1 = NTU/n   (one shell)",
            "ε = (G − 1)/(G − C_r), G = [(1 − ε_1·C_r)/(1 − ε_1)]^n; ε = n·ε_1/[1 + (n − 1)·ε_1] for C_r = 1   (n shells)",
            "ε = 1 − exp{(NTU^0.22/C_r)·[exp(−C_r·NTU^0.78) − 1]}   (crossflow, both unmixed)",
            "ε = (1/C_r)·{1 − exp[−C_r·(1 − exp(−NTU))]}   (crossflow, C_max mixed)",
            "ε = 1 − exp{−(1/C_r)·[1 − exp(−C_r·NTU)]}   (crossflow, C_min mixed)",
            "ε = 1 − exp(−NTU)   (C_r = 0, any arrangement)",
        ),
        assumptions=(
            "Constant specific heats and overall coefficient, no heat loss, no phase change within a stream "
            "unless it is isothermal (then its capacity rate is taken as very large).",
            "Shell-and-tube: one shell pass and an even number of tube passes per shell, shell fluid mixed, "
            "the same NTU in every shell.",
            "In sizing, the NTU is found numerically from the same relations.",
        ),
        limitations=(
            "The relation for crossflow with both fluids unmixed is an approximation, within a few percent "
            "of the exact series over the usual range.",
            "Crossflow with both fluids mixed, multipass crossflow and plate exchanger pass arrangements are "
            "not covered.",
            "U must be known: it depends on the flows and temperatures (mechanical/V-9008).",
        ),
        sources=(KAYS_LONDON,),
        related=("mechanical/V-9002", "mechanical/V-9003", "mechanical/V-9001", "mechanical/V-9008"),
        formula=_formula,
    )
)
