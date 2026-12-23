"""mechanical/G-7675 — longitudinal restrainers at a bridge expansion joint, after FHWA-HRT-06-032, 8.4.2.1."""

from __future__ import annotations

from math import ceil, cos, pi, radians, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7675"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_G = 9806.65


def _damped(ductility):
    root = sqrt(ductility)
    damping = 0.05 + (1.0 - 0.95 / root - 0.05 * root) / pi
    return damping, 1.5 / (40.0 * damping + 1.0) + 0.5


def _correlation(damping, ratio):
    top = 8.0 * damping**2 * (1.0 + ratio) * ratio**1.5
    return top / ((1.0 - ratio**2) ** 2 + 4.0 * damping**2 * ratio * (1.0 + ratio) ** 2)


def _joined(link, stiff, masses, damping, spectrum):
    # Two masses joined by the restrainers: modal displacements across the joint, combined with their signs
    first, second = (stiff[0] + link) / masses[0], (stiff[1] + link) / masses[1]
    middle = (first + second) / 2.0
    spread = sqrt(((first - second) / 2.0) ** 2 + link**2 / (masses[0] * masses[1]))
    moves, periods = [], []
    for square in (middle - spread, middle + spread):
        shape = (link, stiff[0] + link - square * masses[0])
        push = shape[0] * masses[0] + shape[1] * masses[1]
        weight = shape[0] ** 2 * masses[0] + shape[1] ** 2 * masses[1]
        period = 2.0 * pi / sqrt(square)
        moves.append(push * (shape[1] - shape[0]) / (square * weight) * spectrum(period))
        periods.append(period)
    cross = 2.0 * _correlation(damping, periods[0] / periods[1]) * moves[0] * moves[1]
    return sqrt(max(0.0, moves[0] ** 2 + moves[1] ** 2 + cross))


def _formula(v, ctx):
    ductility, long, short = v["ductility"], v["long_period_acceleration"], v["short_period_acceleration"]
    stiff = [v["stiffness_1"] / ductility, v["stiffness_2"] / ductility]
    masses = [v["weight_1"] / _G, v["weight_2"] / _G]
    damping, factor = _damped(ductility)

    def spectrum(period):
        level = long / period
        return _G * factor * (level if short is None else min(level, short))

    periods = [2.0 * pi * sqrt(m / k) for m, k in zip(masses, stiff, strict=True)]
    moves = [(t / (2.0 * pi)) ** 2 * spectrum(t) for t in periods]
    ratio = min(periods) / max(periods)
    cross = 2.0 * _correlation(damping, 1.0 / ratio) * moves[0] * moves[1]
    free = sqrt(max(0.0, moves[0] ** 2 + moves[1] ** 2 - cross))
    stretch = v["yield_stress"] * v["length"] / v["elastic_modulus"]
    allowed = stretch + v["slack"]
    limit = 2.0 / 3.0 * v["seat_width"]
    out = {
        "unrestrained_displacement": free,
        "permitted_displacement": limit,
        "restrainer_displacement": allowed,
        "yield_elongation": stretch,
        "period_1": periods[0],
        "period_2": periods[1],
        "period_ratio": ratio,
        "displacement_1": moves[0],
        "displacement_2": moves[1],
        "effective_damping": damping,
        "spectrum_factor": factor,
    }
    if allowed > 1.001 * limit:
        ctx.warn(
            "restrainer_too_long",
            "The restrainers yield only after the span has used up two thirds of its seat. Shorten them, cut the slack or widen the seat.",
        )
    if free <= limit:
        return out | {"restrainer_stiffness": 0.0, "restrainers": 0.0}
    if ratio <= 0.3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the period ratio is 0.3 or less. The manual asks for a nonlinear dynamic analysis. No result is returned.",
            hint="Stiffen the softer frame, widen the seats or run a time history analysis.",
        )
    joint = stiff[0] * stiff[1] / (stiff[0] + stiff[1])
    share = allowed / free
    each = v["yield_stress"] * v["area"] / 1000.0
    skew = 1.0 / cos(radians(v["skew"]))
    if allowed >= free:
        return out | {"restrainer_stiffness": 0.0, "restrainers": 0.0}
    low, high = 0.0, joint
    while _joined(high, stiff, masses, damping, spectrum) > allowed:
        high *= 2.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if _joined(middle, stiff, masses, damping, spectrum) > allowed:
            low = middle
        else:
            high = middle
    needed = high * allowed * skew / each
    out |= {"restrainer_stiffness": high, "restrainers": float(ceil(needed - 1e-9)), "restrainers_exact": needed}
    if ratio > 0.6 and 0.2 <= share <= 0.5:
        single = joint * (0.5 + (0.5 - share**2) / share)
        out |= {"single_step_stiffness": single, "single_step_restrainers": single * allowed * skew / each}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bridge expansion joint: number of restrainer cables or bars",
        version="1.0.0",
        summary="Longitudinal displacement of two bridge frames or spans at an expansion joint in an earthquake and the restrainers that keep the span on its seat.",
        keywords=(
            "bridge joint restrainer cables number",
            "seismic retrofit hinge restrainer design",
            "relative displacement expansion joint two frames CQC",
            "unseating prevention restrainer stiffness",
            "桥梁 防落梁 拉索 限位",
            "伸缩缝 相邻联 相对位移 地震",
            "纵向限位装置 钢绞线 根数",
        ),
        inputs=(
            Param(
                "stiffness_1",
                "Longitudinal stiffness of the first frame, uncracked by ductility.",
                unit="kN/mm",
                symbol="K_1",
                **_POS,
            ),
            Param("stiffness_2", "Longitudinal stiffness of the second frame.", unit="kN/mm", symbol="K_2", **_POS),
            Param("weight_1", "Weight of the first frame.", unit="kN", symbol="W_1", **_POS),
            Param("weight_2", "Weight of the second frame.", unit="kN", symbol="W_2", **_POS),
            Param(
                "ductility", "Displacement ductility of the frames.", unit="1", symbol="μ", hard_min=1.0, hard_max=8.0
            ),
            Param(
                "long_period_acceleration",
                "Spectral acceleration at 1 s with site factor, F_v·S_1, as a fraction of gravity.",
                unit="1",
                symbol="S_D1",
                hard_max=5.0,
                **_POS,
            ),
            Param(
                "short_period_acceleration",
                "Plateau of the spectrum, F_a·S_s, as a fraction of gravity. Left out: no plateau.",
                unit="1",
                symbol="S_DS",
                required=False,
                hard_max=10.0,
                **_POS,
            ),
            Param(
                "seat_width",
                "Available seat width: the seat less the joint gap and the concrete cover on both faces.",
                unit="mm",
                symbol="D_as",
                **_POS,
            ),
            Param(
                "length",
                "Length of the restrainers from the anchor to the fixed point.",
                unit="mm",
                symbol="L_r",
                **_POS,
            ),
            Param("slack", "Slack for thermal movement.", unit="mm", symbol="D_rs", hard_min=0.0),
            Param(
                "area",
                "Area of one restrainer.",
                unit="mm^2",
                symbol="A_r",
                default=143.0,
                default_reason="Cable of 19 mm (3/4 in).",
                **_POS,
            ),
            Param(
                "yield_stress",
                "Yield stress of the restrainers.",
                unit="MPa",
                symbol="f_y",
                default=1214.0,
                default_reason="Cable of 19 mm, 176 ksi.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the restrainers.",
                unit="MPa",
                symbol="E",
                default=69000.0,
                default_reason="Cable before its first stretching. Use 200,000 MPa for bars.",
                **_POS,
            ),
            Param(
                "skew",
                "Skew angle of the joint.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="Joint at right angles.",
                hard_min=0.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("restrainers", "Number of restrainers, rounded up. 0 where none is needed.", "1", "N_r"),
            Output("restrainer_stiffness", "Stiffness of all restrainers together.", "kN/mm", "K_r"),
            Output("unrestrained_displacement", "Relative displacement without restrainers.", "mm", "D_eq0"),
            Output("permitted_displacement", "Two thirds of the available seat width.", "mm", "D_lim"),
            Output("restrainer_displacement", "Displacement at which the restrainers yield.", "mm", "D_r"),
            Output("yield_elongation", "Elongation at yield.", "mm", "D_y"),
            Output("restrainers_exact", "Number of restrainers before rounding.", "1", "N_0"),
            Output("period_ratio", "Shorter over longer period of the frames.", "1", "ρ_T"),
            Output("single_step_stiffness", "Stiffness by the single step method, where it is valid.", "kN/mm", "K_s"),
            Output("single_step_restrainers", "Number by the single step method, before rounding.", "1", "N_s"),
            Output("period_1", "Effective period of the first frame.", "s", "T_1"),
            Output("period_2", "Effective period of the second frame.", "s", "T_2"),
            Output("displacement_1", "Displacement of the first frame.", "mm", "D_1"),
            Output("displacement_2", "Displacement of the second frame.", "mm", "D_2"),
            Output("effective_damping", "Effective damping ratio.", "1", "ξ", intermediate=True),
            Output("spectrum_factor", "Damping factor of the spectrum.", "1", "c_d", intermediate=True),
        ),
        formulas=(
            "D_y = f_y·L_r/E; D_r = D_y + D_rs",
            "ξ = 0.05 + (1 − 0.95/√μ − 0.05·√μ)/π; c_d = 1.5/(40·ξ + 1) + 0.5",
            "T_i = 2·π·√(W_i·μ/(g·K_i)); D_i = (T_i/(2·π))²·g·c_d·S_a(T_i)",
            "S_a = min(S_D1/T; S_DS)",
            "ρ = 8·ξ²·(1 + β)·β^1.5/((1 − β²)² + 4·ξ²·β·(1 + β)²), β = T_2/T_1",
            "D_eq0 = √(D_1² − 2·ρ·D_1·D_2 + D_2²)",
            "K_r: joint displacement of the two masses joined by K_r equals D_r",
            "N_r = K_r·D_r/(f_y·A_r·cos α)",
            "K_s = K_m·(0.5 + (0.5 − η²)/η), η = D_r/D_eq0",
            "K_m = K_1·K_2/(μ·(K_1 + K_2))",
        ),
        assumptions=(
            "Each frame is one mass on one spring, softened by its ductility.",
            "The bearings at the joint have failed and carry no horizontal force.",
            "The restrainers stay elastic and work as a linear spring in both directions.",
        ),
        limitations=(
            "The slack is counted in the permitted displacement but not in the stiffness, as in the manual.",
            "The manual prints a plus sign in the general rule for D_eq0 and a minus sign in Examples 8.1 and 8.3, because the frames move in opposite directions across the joint. The minus sign is used here.",
            "Anchorages must be designed for 125 % of the breaking strength of the restrainers.",
            "Pounding, travelling waves, abutments and piers between simple spans are not covered.",
            "The manual dates from 2006 and serves the retrofit of existing highway bridges. Check the rules that your project uses.",
        ),
        sources=(
            fhwa(
                "seismic_retrofit",
                "8.4.2.1(a), (b), (f) and (g)",
                "Equations 8-3 to 8-18 with Examples 8.1 to 8.3. The iteration of the manual is solved to its end.",
            ),
        ),
        related=(
            "mechanical/G-7668",
            "mechanical/G-7677",
            "mechanical/G-7639",
        ),
        formula=_formula,
    )
)
