"""mechanical/U-4003 — residence time distribution of ideal reactors."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RTD_CHAPTER, bisect, exp_or_zero, missing, nonnegative, own, positive

CALC_ID = "mechanical/U-4003"


def _formula(v, ctx):
    tau, t, kind = v["space_time"], v["time"], v["reactor"]
    n = 1 if kind == "stirred_tank" else v["tanks"]
    if kind == "tanks_in_series" and n is None:
        raise missing(CALC_ID, "a row of tanks needs their number.", "Give tanks.")
    if kind == "laminar_tube":
        out = {"first_time": tau / 2.0}
        for share in (10, 50, 90):
            out[f"time_{share}"] = tau / (2.0 * math.sqrt(1.0 - share / 100.0))
        early = t < tau / 2.0
        inside = 1.0 if early else (tau / (2.0 * t)) ** 2
        out["density"] = 0.0 if early else 2.0 * inside / t
    else:
        n = int(n)

        def rest(z):
            """Share inside at z = N·t/τ."""
            if z == 0.0:
                return 1.0
            log, total = -z, 0.0
            for i in range(n):
                total += exp_or_zero(log)
                log += math.log(z / (i + 1))
            return min(total, 1.0)

        z = n * t / tau
        inside = rest(z)
        if z > 0.0:
            density = exp_or_zero((n - 1) * math.log(z) - z - math.lgamma(n)) * n / tau
        else:
            density = 1.0 / tau if n == 1 else 0.0
        out = {"density": density, "deviation": tau / math.sqrt(n), "first_time": 0.0}
        for share in (10, 50, 90):
            level = 1.0 - share / 100.0
            out[f"time_{share}"] = bisect(lambda a, b=level: b - rest(a), 0.0, 4.0 * n + 20.0) * tau / n
    return out | {"share_left": 1.0 - inside, "share_inside": inside}


register(
    Calculation(
        id=CALC_ID,
        name="Residence time distribution of ideal reactors",
        version="1.0.0",
        summary=(
            "Share of the fluid that has left a stirred tank, a row of stirred tanks or a tube with laminar flow "
            "after a time, the density E, the spread, and the times at which 10, 50 and 90 percent have left."
        ),
        keywords=(
            "ideal reactor RTD",
            "CSTR residence time distribution",
            "laminar flow reactor RTD",
            "tanks in series E curve",
            "washout of a stirred tank",
            "理想反应器停留时间分布",
            "全混流停留时间",
            "层流管停留时间",
            "多釜串联停留时间分布",
            "置换时间",
        ),
        inputs=(
            Param(
                "reactor",
                "One stirred tank, equal stirred tanks in series, or a tube with laminar flow and no diffusion.",
                kind="choice",
                choices=("stirred_tank", "tanks_in_series", "laminar_tube"),
            ),
            positive("space_time", "Space time of the whole reactor, volume over flow.", "min", "τ"),
            nonnegative("time", "Time since the fluid went in, or since a switch of the feed.", "min", "t"),
            positive("tanks", "Number of tanks in series.", "1", "N", required=False, whole=True, hard_max=200.0),
        ),
        outputs=(
            Output("share_left", "Share of the fluid that has left: outlet over feed after a switch.", "1", "F"),
            Output("share_inside", "Share that is still inside: what is left of the old feed in the outlet.", "1", "W"),
            Output("density", "Density of the residence times.", "1/min", "E"),
            Output("deviation", "Standard deviation; for the laminar tube it is endless and left out.", "min", "σ"),
            Output("time_10", "Time after which 10 % has left.", "min", "t_10"),
            Output("time_50", "Time after which half has left.", "min", "t_50"),
            Output("time_90", "Time after which 90 % has left.", "min", "t_90"),
            Output("first_time", "Shortest residence time.", "min", "t_f"),
        ),
        formulas=(
            "stirred_tank: F = 1 − e^(−t/τ), E = e^(−t/τ)/τ, σ = τ",
            (
                "tanks_in_series, z = N·t/τ: F = 1 − e^(−z)·Σ z^i/i! (i = 0 to N − 1), E = (N/τ)·z^(N − 1)·e^(−z)/(N "
                "− 1)!, σ = τ/√N"
            ),
            "laminar_tube, t ≥ τ/2: F = 1 − τ²/(4·t²), E = τ²/(2·t³), t_f = τ/2",
            "W = 1 − F",
        ),
        assumptions=(
            "Steady flow and constant density. The mean residence time is the space time in all three cases.",
        ),
        limitations=(
            (
                "In a tube diffusion across the flow narrows the spread; for slow flow in thin tubes use "
                "mechanical/U-4104."
            ),
            "A tube with ideal plug flow has no spread: all of the fluid leaves after the space time.",
        ),
        sources=(
            RTD_CHAPTER,
            own("Equal stirred tanks in series", "Derived by solving the balance of the tracer from tank to tank."),
        ),
        related=(
            "mechanical/U-4001",
            "mechanical/U-4002",
            "mechanical/U-4101",
        ),
        formula=_formula,
    )
)
