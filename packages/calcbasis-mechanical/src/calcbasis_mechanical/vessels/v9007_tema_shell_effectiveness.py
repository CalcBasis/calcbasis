"""mechanical/V-9007 — temperature effectiveness of TEMA E, G, H and J shells (P-NTU method)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9007"
SHELLS = ("E", "G", "H", "J")
PASSES = {"E": (1, 2, 4, 6, 8), "G": (1, 2), "H": (1, 2), "J": (1, 2, 4)}

P_NTU = Source(
    title="Shah, R. K. and Sekulić, D. P., Fundamentals of Heat Exchanger Design, Wiley, 2003, Table 3.6 "
    "(P-NTU relations for shell-and-tube exchangers); Thulukkanam, K., Heat Exchanger Design Handbook, 2nd ed.",
    license_status="method_cited",
    note="Closed-form relations P1 = f(NTU1, R1) with fluid 1 on the shell side, for a shell fluid mixed at "
    "every cross section. Neither book was read: the expressions were taken from the source code of the open "
    "ht library (C. Bell, MIT licence), which cites these tables, and re-implemented. They reproduce the four "
    "examples of the ht documentation, the common 1-2 formula, and for the J shell with one tube pass an "
    "independent calculation that splits the shell into a counterflow half and a parallel-flow half. For two "
    "tube passes in G and H shells the arrangement with the tube inlet at the shell outlet end is used.",
)


def _close(a: float, b: float) -> bool:
    return abs(a - b) < 1.0e-9


def counterflow(r: float, ntu: float) -> float:
    if _close(r, 1.0):
        return ntu / (1.0 + ntu)
    e = math.exp(-ntu * (1.0 - r))
    return (1.0 - e) / (1.0 - r * e)


def _e_shell(r: float, ntu: float, passes: int) -> float:
    if passes == 1:
        return counterflow(r, ntu)
    if passes == 2:
        root = math.sqrt(1.0 + r * r)
        return 2.0 / (1.0 + r + root / math.tanh(root * ntu / 2.0))
    # even number of passes, written for the tube side and converted
    r2, ntu2, half = 1.0 / r, ntu * r, passes / 2.0
    root = math.sqrt(1.0 + half * half * r2 * r2)
    c = root / half / math.tanh(ntu2 / (2.0 * half) * root)
    b = -1.0 / half / math.tanh(ntu2 / (2.0 * half))
    a = 1.0 + r2 + 1.0 / math.tanh(ntu2 / 2.0)
    return 2.0 / (a + b + c) / r


def _j_shell(r: float, ntu: float, passes: int) -> float:
    a = math.exp(ntu)
    if passes == 1:
        if _close(r, 2.0):
            return 0.5 * (1.0 - (1.0 + a**-2) / 2.0 / (1.0 + ntu))
        b = math.exp(-ntu * r / 2.0)
        return (1.0 - (2.0 - r) * (2.0 * a + r * b) / (2.0 + r) / (2.0 * a - r / b)) / r
    lam = math.sqrt(1.0 + r * r / (4.0 if passes == 2 else 16.0))
    d = 1.0 + lam * a ** ((lam - 1.0) / 2.0) / (a**lam - 1.0)
    c = a ** ((1.0 + lam) / 2.0) / (lam - 1.0 + (1.0 + lam) * a**lam)
    b = (a**lam + 1.0) / (a**lam - 1.0)
    if passes == 2:
        return 1.0 / (1.0 + r / 2.0 + lam * b - 2.0 * lam * c * d)
    e = math.exp(r * ntu / 2.0)
    return 1.0 / (1.0 + r / 4.0 * (1.0 + 3.0 * e) / (1.0 + e) + lam * b - 2.0 * lam * c * d)


def _g_shell(r: float, ntu: float, passes: int) -> float:
    if passes == 1:
        b = counterflow(r, ntu / 2.0)
        a = (1.0 - math.exp(-ntu * (1.0 + r) / 2.0)) / (1.0 + r)
        return a + b - a * b * (1.0 + r) + r * a * b * b
    if _close(r, 2.0):
        alpha = math.exp(-ntu)
        return (1.0 + 2.0 * ntu - alpha * alpha) / (4.0 + 4.0 * ntu - (1.0 - alpha) ** 2)
    beta = math.exp(-ntu * (2.0 - r) / 2.0)
    alpha = math.exp(-ntu * (2.0 + r) / 4.0)
    b = (4.0 - beta * (2.0 + r)) / (2.0 - r)
    a = -2.0 * r * (1.0 - alpha) ** 2 / (2.0 + r)
    return (b - alpha * alpha) / (a + 2.0 + r * b)


def _h_shell(r: float, ntu: float, passes: int) -> float:
    if passes == 1:
        a = (1.0 - math.exp(-ntu * (1.0 + r / 2.0) / 2.0)) / (1.0 + r / 2.0)
        if _close(r, 2.0):
            b = ntu / (2.0 + ntu)
        else:
            d = math.exp(-ntu * (1.0 - r / 2.0) / 2.0)
            b = (1.0 - d) / (1.0 - r * d / 2.0)
        e = (a + b - a * b * r / 2.0) / 2.0
        return e * (1.0 + (1.0 - b * r / 2.0) * (1.0 - a * r / 2.0 + a * b * r)) - a * b * (1.0 - b * r / 2.0)
    alpha = ntu * (4.0 + r) / 8.0
    beta = ntu * (4.0 - r) / 8.0
    d = (1.0 - math.exp(-alpha)) / (4.0 / r + 1.0)
    if _close(r, 4.0):
        e, h = ntu / 2.0, ntu
    else:
        e = (1.0 - math.exp(-beta)) / (4.0 / r - 1.0)
        h = (1.0 - math.exp(-2.0 * beta)) / (4.0 / r - 1.0)
    g = (1.0 - d) ** 2 * (d * d + e * e) + d * d * (1.0 + e) ** 2
    b = (1.0 + h) * (1.0 + e) ** 2
    return (1.0 - (1.0 - d) ** 4 / (b - 4.0 * g / r)) / r


def shell_effectiveness(shell: str, passes: int, r: float, ntu: float) -> float:
    """P1 of the shell-side stream for capacity ratio r = C_shell/C_tube and ntu = UA/C_shell."""
    return {"E": _e_shell, "G": _g_shell, "H": _h_shell, "J": _j_shell}[shell](r, ntu, passes)


def counterflow_ntu(p: float, r: float) -> float | None:
    """NTU a counterflow exchanger needs for the same P and R; None if it cannot reach it."""
    if p >= 1.0 or p * r >= 1.0:
        return None
    if _close(r, 1.0):
        return p / (1.0 - p)
    return math.log((1.0 - r * p) / (1.0 - p)) / (1.0 - r)


def _formula(v, ctx):
    shell, passes = v["shell_type"], int(v["tube_passes"])
    if passes not in PASSES[shell]:
        allowed = ", ".join(str(n) for n in PASSES[shell])
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {passes} tube passes in a TEMA {shell} shell; this "
            f"shell is covered for {allowed}.",
            hint="For other arrangements use a cell model or the manufacturer's rating.",
        )
    c1, c2 = v["shell_capacity_rate"], v["tube_capacity_rate"]
    r = c1 / c2
    ntu = v["conductance"] / c1
    if ntu > 50.0 or r > 100.0 or r < 0.01:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: NTU1 = {ntu:.3g} and R1 = {r:.3g} are outside the range "
            "in which the closed forms are evaluated (NTU1 up to 50, R1 from 0.01 to 100).",
            hint="For a condensing or boiling stream use mechanical/V-9006 with a capacity ratio of zero.",
        )
    p1 = shell_effectiveness(shell, passes, r, ntu)
    out = {"shell_effectiveness": p1, "tube_effectiveness": p1 * r, "capacity_ratio": r, "transfer_units": ntu}
    needed = counterflow_ntu(p1, r)
    if needed is not None:
        factor = needed / ntu
        out["correction_factor"] = factor
        if factor < 0.75:
            ctx.warn(
                "low_correction_factor",
                f"F = {factor:.3f} is below 0.75: the arrangement is working near a temperature cross and is "
                "sensitive to small changes; more shells in series or another arrangement is usual.",
            )
    t1, t2 = v["shell_inlet_temperature"], v["tube_inlet_temperature"]
    if (t1 is None) != (t2 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give both inlet temperatures or neither.",
            hint="With both inlet temperatures the outlet temperatures and the duty are returned.",
        )
    if t1 is not None:
        duty = p1 * c1 * (t1 - t2)  # W, positive when the shell fluid is the hot one
        out["shell_outlet_temperature"] = t1 - p1 * (t1 - t2)
        out["tube_outlet_temperature"] = t2 + p1 * r * (t1 - t2)
        out["heat_duty"] = abs(duty) / 1000.0
    return out


def _rate(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="W/K", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _temp(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, required=False, hard_min=-273.15, hard_max=2000.0)


register(
    Calculation(
        id=CALC_ID,
        name="TEMA E, G, H and J shells: temperature effectiveness (P-NTU)",
        version="1.0.0",
        summary=(
            "Temperature effectiveness of a shell-and-tube exchanger with a TEMA E, G (split flow), H (double "
            "split flow) or J (divided flow) shell from the two capacity rates and UA, with the equivalent "
            "correction factor F and, given the inlet temperatures, the outlet temperatures and the duty."
        ),
        keywords=(
            "P-NTU",
            "temperature effectiveness",
            "TEMA J shell",
            "divided flow",
            "split flow",
            "G shell",
            "H shell",
            "LMTD correction factor",
            "温度效率",
            "分流壳体",
            "J 型壳体",
            "G 型壳体",
            "H 型壳体",
            "温差修正系数",
        ),
        inputs=(
            Param("shell_type", "TEMA shell type.", kind="choice", choices=SHELLS),
            Param(
                "tube_passes",
                "Number of tube passes (E: 1, 2, 4, 6, 8; G and H: 1, 2; J: 1, 2, 4).",
                kind="choice",
                choices=("1", "2", "4", "6", "8"),
            ),
            _rate("shell_capacity_rate", "Mass flow times specific heat of the shell-side stream.", "C_1"),
            _rate("tube_capacity_rate", "Mass flow times specific heat of the tube-side stream.", "C_2"),
            _rate("conductance", "Overall coefficient times area, U·A (mechanical/V-9008).", "UA"),
            _temp("shell_inlet_temperature", "Shell-side inlet temperature (optional, with the tube one).", "T_1"),
            _temp("tube_inlet_temperature", "Tube-side inlet temperature (optional, with the shell one).", "t_1"),
        ),
        outputs=(
            Output("shell_effectiveness", "Shell-side temperature change over the inlet difference.", "1", "P_1"),
            Output("tube_effectiveness", "Tube-side temperature change over the inlet difference.", "1", "P_2"),
            Output("correction_factor", "Counterflow NTU for the same duty over the actual NTU.", "1", "F"),
            Output("shell_outlet_temperature", "Shell-side outlet (with the inlets).", "degC", "T_2"),
            Output("tube_outlet_temperature", "Tube-side outlet (with the inlets).", "degC", "t_2"),
            Output("heat_duty", "Heat transferred (with the inlets).", "kW", "Q"),
            Output("capacity_ratio", "Shell over tube capacity rate.", "1", "R_1", intermediate=True),
            Output("transfer_units", "UA over the shell capacity rate.", "1", "NTU_1", intermediate=True),
        ),
        formulas=(
            "R_1 = C_1/C_2, NTU_1 = UA/C_1, P_1 = f(shell, passes, NTU_1, R_1), P_2 = P_1·R_1",
            "E shell, 2 passes:  P_1 = 2/(1 + R_1 + √(1 + R_1²)·coth(NTU_1·√(1 + R_1²)/2))",
            "F = ln((1 − R_1·P_1)/(1 − P_1))/((1 − R_1)·NTU_1)",
            "T_2 = T_1 − P_1·(T_1 − t_1), t_2 = t_1 + P_2·(T_1 − t_1), Q = P_1·C_1·|T_1 − t_1|",
        ),
        assumptions=(
            "Constant capacity rates and overall coefficient; shell fluid mixed at each cross section; equal "
            "area in each pass; no leakage or bypass streams; no phase change.",
        ),
        limitations=(
            "F shells (two shell passes in pure counterflow) are in mechanical/V-9006 and V-9003; X shells "
            "(cross flow) in mechanical/V-9004.",
            "Odd numbers of tube passes above one, and the opposite nozzle orientation for two passes in G and "
            "H shells, are not covered.",
        ),
        sources=(P_NTU,),
        related=("mechanical/V-9003", "mechanical/V-9004", "mechanical/V-9006", "mechanical/V-9008"),
        formula=_formula,
    )
)
