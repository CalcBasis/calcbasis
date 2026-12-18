"""mechanical/G-2510 — elastic critical load of a column with a top load and a distributed axial load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2510"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
ENDS = ("cantilever", "pinned")
_STEPS = 200

STABILITY = Source(
    title="Buckling of a bar under distributed axial load (Timoshenko & Gere, Theory of Elastic Stability, "
    "2nd ed., arts. 2.12 and 2.13)",
    license_status="public_domain",
    note="Uniform axial load alone: (q·L)_cr = 7.837·E·I/L² for a cantilever fixed at the base, and "
    "18.6·E·I/L² for a pin-ended bar carried at the base. With a top load P as well the critical "
    "combination is found here by integrating E·I·y'''' + (N(x)·y')' = 0 numerically.",
)


def _integrate(deriv, state, n=_STEPS):
    h = 1.0 / n
    x = 0.0
    for _ in range(n):
        k1 = deriv(x, state)
        k2 = deriv(x + h / 2.0, [s + h / 2.0 * k for s, k in zip(state, k1, strict=True)])
        k3 = deriv(x + h / 2.0, [s + h / 2.0 * k for s, k in zip(state, k2, strict=True)])
        k4 = deriv(x + h, [s + h * k for s, k in zip(state, k3, strict=True)])
        state = [s + h / 6.0 * (a + 2.0 * b + 2.0 * c + d) for s, a, b, c, d in zip(state, k1, k2, k3, k4, strict=True)]
        x += h
    return state


def _residual(ends: str, p: float, q: float, factor: float) -> float:
    """Zero when factor·(p, q) is a buckling load; p = P·L²/(E·I), q = q·L³/(E·I), x from the base."""

    def axial(x):
        return factor * (p + q * (1.0 - x))

    if ends == "cantilever":
        # rotation θ: θ'' + n(x)·θ = 0, θ(0) = 0, θ'(1) = 0
        return _integrate(lambda x, s: [s[1], -axial(x) * s[0]], [0.0, 1.0])[1]
    # y''' = c − n(x)·y', with y(0) = y''(0) = 0; two base solutions (y'(0) = 1, c = 0) and (y'(0) = 0, c = 1)
    a = _integrate(lambda x, s: [s[1], s[2], -axial(x) * s[1]], [0.0, 1.0, 0.0])
    b = _integrate(lambda x, s: [s[1], s[2], 1.0 - axial(x) * s[1]], [0.0, 0.0, 0.0])
    return a[0] * b[2] - a[2] * b[0]


def critical_factor(ends: str, p: float, q: float) -> float:
    """Smallest multiplier of the loads (p, q) at which the column buckles."""
    euler = math.pi**2 / 4.0 if ends == "cantilever" else math.pi**2
    low = euler / (p + q)  # the whole column under the base force: a lower bound
    span = 3.4 if ends == "cantilever" else 2.0
    previous_x, previous = low * 0.98, _residual(ends, p, q, low * 0.98)
    for i in range(1, 201):
        x = low * (0.98 + (span - 0.98) * i / 200.0)
        value = _residual(ends, p, q, x)
        if previous * value <= 0.0:
            lo, hi, f_lo = previous_x, x, previous
            for _ in range(60):
                mid = (lo + hi) / 2.0
                f_mid = _residual(ends, p, q, mid)
                if f_lo * f_mid <= 0.0:
                    hi = mid
                else:
                    lo, f_lo = mid, f_mid
            return (lo + hi) / 2.0
        previous_x, previous = x, value
    raise CalcError(
        "no_solution",
        "No buckling load was found in the expected range.",
        hint="Check the inputs; if they are reasonable, report this case.",
    )


def _formula(v, ctx):
    ends = v["end_conditions"]
    if ends not in ENDS:
        raise CalcError(
            "invalid_value",
            f"end_conditions = {ends!r} is not one of {', '.join(ENDS)}.",
            hint="Use cantilever or pinned.",
        )
    top, w = v["top_load"] * 1.0e3, v["distributed_load"]  # N, N/mm
    if top == 0.0 and w == 0.0:
        raise CalcError(
            "invalid_value",
            "Both loads are zero.",
            hint="Give a top load, a distributed axial load, or both.",
        )
    length = v["length"] * 1.0e3
    ei = v["elastic_modulus"] * v["moment_of_inertia"]
    scale = length**2 / ei
    factor = critical_factor(ends, top * scale, w * length * scale)
    base = factor * (top + w * length)
    euler = math.pi**2 * ei / length**2
    return {
        "load_factor": factor,
        "critical_top_load": factor * top / 1.0e3,
        "critical_distributed_total": factor * w * length / 1.0e3,
        "critical_base_force": base / 1.0e3,
        "effective_length_factor": math.sqrt(euler / base),
        "euler_load": euler / 1.0e3,
        "base_force": (top + w * length) / 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Critical load of a column with a top load and a distributed axial load",
        version="1.0.0",
        summary=(
            "Elastic critical load of a uniform column whose axial force grows towards the base: a load at "
            "the top together with a uniformly distributed axial load such as self-weight, cladding or "
            "stored material hung along the height. Covers a cantilever fixed at the base and a pin-ended "
            "column carried at the base. Returns the factor by which both loads can be multiplied before "
            "buckling and the effective length factor referred to the force at the base."
        ),
        keywords=(
            "buckling under self weight",
            "distributed axial load buckling",
            "column with varying axial force",
            "critical height of column",
            "effective length varying axial force",
            "轴力沿长度变化的柱",
            "自重作用下压杆屈曲",
            "分布轴向荷载临界力",
            "变轴力柱计算长度",
            "临界高度",
        ),
        inputs=(
            Param(
                "end_conditions",
                "cantilever: fixed base, free top. pinned: both ends pinned.",
                kind="choice",
                choices=ENDS,
            ),
            Param("length", "Length of the column.", unit="m", symbol="L", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "moment_of_inertia",
                "Second moment of area about the axis of buckling.",
                unit="mm**4",
                symbol="I",
                **_POS,
            ),
            Param(
                "top_load",
                "Axial load applied at the top.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No load at the top.",
            ),
            Param(
                "distributed_load",
                "Axial load per unit length distributed uniformly along the column.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                default=0.0,
                default_reason="No distributed axial load.",
            ),
        ),
        outputs=(
            Output("load_factor", "Multiplier of both loads at elastic buckling.", "1", "α_cr"),
            Output("critical_base_force", "Axial force at the base at buckling.", "kN", "N_cr"),
            Output("effective_length_factor", "K such that N_cr = π²·E·I/(K·L)².", "1", "K"),
            Output("critical_top_load", "Top load at buckling.", "kN", "P_cr"),
            Output("critical_distributed_total", "Total distributed load at buckling.", "kN", "(q·L)_cr"),
            Output("euler_load", "π²·E·I/L².", "kN", "P_E", intermediate=True),
            Output("base_force", "Axial force at the base under the given loads.", "kN", "N", intermediate=True),
        ),
        formulas=(
            "N(x) = P + q·(L − x)",
            "E·I·y'''' + (N(x)·y')' = 0",
            "N_cr = α_cr·(P + q·L)",
            "K = √(π²·E·I/(N_cr·L²))",
            "(q·L)_cr = 7.837·E·I/L²  (cantilever, q only)",
        ),
        assumptions=(
            "The column is straight, elastic and of constant section; both loads keep their vertical "
            "direction and grow in proportion.",
            "The distributed load is carried at the base, so the axial force is largest there.",
            "The differential equation is integrated numerically (fourth-order Runge-Kutta, 200 steps).",
        ),
        limitations=(
            "This is the elastic critical load of the perfect column, not a design resistance.",
            "Loads applied at a few intermediate points and stepped columns are not covered.",
        ),
        sources=(STABILITY,),
        related=("mechanical/G-2501", "mechanical/G-2511", "mechanical/G-2108"),
        formula=_formula,
    )
)
