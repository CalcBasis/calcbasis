"""mechanical/H-8101 — radiation loss through furnace openings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._combustion import DOE_HEATING
from ._common import own, positive, scope_error, temperature
from ._radiation import AHTT_VIEW, emissive_power
from .h4101_rectangle_view_factor import parallel

CALC_ID = "mechanical/H-8101"


RINGS = 48
TUNNEL = own(
    "Radiation through an opening with reradiating sides",
    "Derived from the balance of each ring of the sides, with view factors between the rings from that of two "
    "parallel faces; compared with ray tracing and with the known values for round tubes.",
)


def passage(factor, depth: float, area: float, perimeter: float) -> tuple[float, float]:
    """Share of the radiation at one end that leaves at the other, and the share that does so directly."""
    if depth == 0.0:
        return 1.0, 1.0
    step = depth / RINGS
    f = [1.0] + [factor(step * i) for i in range(1, RINGS + 2)]
    ratio = area / (perimeter * step)
    to_end = [f[i] - f[i + 1] for i in range(RINGS)]
    between = [ratio * (f[i] - 2.0 * f[i + 1] + f[i + 2]) for i in range(RINGS)]  # rings with i rings in between
    itself = 1.0 - 2.0 * ratio * (1.0 - f[1])
    rows = []
    for i in range(RINGS):
        row = [-between[abs(i - j) - 1] if i != j else 1.0 - itself for j in range(RINGS)]
        rows.append([*row, ratio * to_end[i]])
    for i in range(RINGS):
        for k in range(i + 1, RINGS):
            share = rows[k][i] / rows[i][i]
            rows[k] = [a - share * b for a, b in zip(rows[k], rows[i], strict=True)]
    power = [0.0] * RINGS
    for i in reversed(range(RINGS)):
        known = sum(rows[i][j] * power[j] for j in range(i + 1, RINGS))
        power[i] = (rows[i][RINGS] - known) / rows[i][i]
    return f[RINGS] + sum(p * e for p, e in zip(power, reversed(to_end), strict=True)), f[RINGS]


def _formula(v, ctx):
    hot, air = v["furnace_temperature"], v["ambient_temperature"]
    if hot <= air:
        raise scope_error(CALC_ID, "the furnace is not hotter than its surroundings.", "Check the temperatures.")
    b, d = v["width"] / 1000.0, v["wall_thickness"] / 1000.0
    if v["shape"] == "circle":
        if v["height"] is not None:
            raise CalcError("invalid_value", f"{CALC_ID}: a circle has no height.", hint="Give width as its diameter.")
        area, perimeter = math.pi * b * b / 4.0, math.pi * b

        def factor(x):
            s = 2.0 + (2.0 * x / b) ** 2
            return 2.0 / (s + math.sqrt(s * s - 4.0))

    else:
        if v["height"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a rectangle needs height.", hint="Give both sides.")
        h = v["height"] / 1000.0
        area, perimeter = b * h, 2.0 * (b + h)

        def factor(x):
            return parallel(b / x, h / x)

        if not 0.01 <= b / h <= 100.0:
            raise scope_error(CALC_ID, "one side is more than 100 times the other.", "Divide the gap into parts.")
    size = 4.0 * area / perimeter
    if d > 10.0 * size:
        raise scope_error(
            CALC_ID, "the wall is more than ten times as thick as the opening is wide.", "Hardly anything passes."
        )
    share, direct = passage(factor, d, area, perimeter) if d > 0.005 * size else (1.0, 1.0)
    flux = emissive_power(hot) - emissive_power(air)
    full = v["count"] * share * area * flux / 1000.0
    loss = full * v["open_share"] * (1.0 - v["screen_share"])
    out = {
        "heat_loss": loss,
        "loss_while_open": full,
        "black_flux": flux / 1000.0,
        "opening_factor": share,
        "direct_factor": direct,
        "area": area,
        "effective_area": share * area,
    }
    if v["hours"] is not None:
        out["yearly_loss"] = loss * v["hours"] * 3.6e-3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiation loss through a furnace door, slot or peephole",
        version="1.0.0",
        summary=(
            "Heat radiated out of a furnace through a round or rectangular opening in a thick wall, with the "
            "effective area that the depth of the opening leaves, for a door that is open part of the time, a gap "
            "or a screened opening."
        ),
        keywords=(
            "furnace opening radiation loss",
            "furnace door open heat loss",
            "effective area of furnace opening",
            "peephole radiation loss",
            "opening factor thick wall",
            "炉门辐射热损失",
            "炉口辐射散热",
            "开孔辐射损失",
            "炉门开启热损失",
            "炉墙孔口有效面积",
        ),
        inputs=(
            temperature("furnace_temperature", "Temperature of the furnace behind the opening.", "t_f"),
            temperature("ambient_temperature", "Temperature of the surroundings.", "t_a"),
            Param("shape", "Shape of the opening.", kind="choice", choices=("rectangle", "circle")),
            positive("width", "Width of a rectangular opening, or its diameter when round.", "mm", "b"),
            positive("height", "Height of a rectangular opening.", "mm", "h", required=False),
            Param(
                "wall_thickness",
                "Depth of the opening, that is the thickness of the wall.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
            ),
            Param(
                "open_share",
                "Share of the time the opening is open.",
                unit="1",
                symbol="x_t",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="always open",
            ),
            Param(
                "screen_share",
                "Share of the radiation that a curtain or screen holds back.",
                unit="1",
                symbol="x_s",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="no curtain",
            ),
            positive(
                "count", "Number of openings alike.", "1", "n", default=1.0, default_reason="one opening", whole=True
            ),
            Param(
                "hours",
                "Hours at temperature per year.",
                unit="hour",
                symbol="τ",
                hard_min=0.0,
                hard_max=8784.0,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_loss", "Mean heat loss.", "kW", "Q"),
            Output("loss_while_open", "Heat loss while open, without a screen.", "kW", "Q_o"),
            Output(
                "black_flux",
                "Radiation of a black surface at the furnace temperature less that of the surroundings.",
                "kW/m**2",
                "q_b",
            ),
            Output("opening_factor", "Share of the radiation entering the opening that leaves it.", "1", "φ"),
            Output("direct_factor", "Share that leaves without touching the sides.", "1", "F_d"),
            Output("area", "Area of one opening.", "m**2", "A"),
            Output("effective_area", "Area of a hole in a thin wall with the same loss.", "m**2", "A_e"),
            Output("yearly_loss", "Heat lost per year.", "GJ", "E"),
        ),
        formulas=(
            "q_b = σ·(T_f⁴ − T_a⁴), Q_o = n·φ·A·q_b, A_e = φ·A",
            "F(x): view factor between the two ends of an opening of depth x, F_d = F(d)",
            (
                "sides in N rings of depth δ, P: perimeter; F_ei = F(x_i) − F(x_i + δ), F_ij = A/(P·δ)·(F(g) − 2·F(g "
                "+ δ) + F(g + 2·δ))"
            ),
            "J_i = F_ie + Σ_j F_ij·J_j, F_ie = A/(P·δ)·F_ei (furnace side 1, room side 0)",
            "φ = F_d + Σ_i J_i·F_ei (room side)",
            "Q = Q_o·x_t·(1 − x_s), E = Q·τ",
        ),
        assumptions=(
            "The furnace radiates like a black body, as closed spaces of even temperature do.",
            (
                "The sides of the opening conduct no heat away: they give back what they receive, each ring with one "
                "temperature."
            ),
            "The sides scatter evenly in all directions.",
        ),
        limitations=(
            "Gas that streams through the opening carries more heat: see mechanical/H-8102.",
            "The cold door that comes back and the load near the opening cool the furnace; that is not counted.",
        ),
        sources=(
            TUNNEL,
            DOE_HEATING,
            AHTT_VIEW,
        ),
        related=(
            "mechanical/H-8102",
            "mechanical/H-8103",
            "mechanical/H-4109",
            "mechanical/H-4101",
        ),
        formula=_formula,
    )
)
