"""Mass concrete: heat, shrinkage and stiffness of young concrete to GB 50496-2018 (IDs C-95xx)."""

from __future__ import annotations

from collections.abc import Sequence

from calcbasis import CalcError, Param

SCOPE = "Follows GB 50496-2018. Tests of the real mix come first; the formulas are for when there are none."
EXPANSION = 1.0e-5
GRADES = {
    "C25": (2.80e4, 1.78),
    "C30": (3.00e4, 2.01),
    "C35": (3.15e4, 2.20),
    "C40": (3.25e4, 2.39),
    "C50": (3.45e4, 2.64),
}


def share(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="percent",
        symbol=symbol,
        default=0.0,
        default_reason="not in the mix",
        hard_min=0.0,
        hard_max=50.0,
    )


FLY_ASH = share("fly_ash", "Share of fly ash in the mass of all binder. The tables end at 50 %.", "p_f")
SLAG = share("slag", "Share of ground slag in the mass of all binder. The tables end at 50 %.", "p_s")
AGE = Param("age", "Age of the concrete.", unit="day", symbol="t", hard_min=0.0, hard_min_exclusive=True)


def between(x: float, xs: Sequence[float], ys: Sequence[float]) -> float:
    """Straight line between the columns of a table, the end value outside."""
    x = min(max(x, xs[0]), xs[-1])
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


def check_shares(fly_ash: float, slag: float, calc_id: str) -> None:
    if fly_ash + slag >= 100.0:
        raise CalcError(
            "invalid_value", f"{calc_id}: fly ash and slag take the whole binder.", hint="Leave a share for the cement."
        )
