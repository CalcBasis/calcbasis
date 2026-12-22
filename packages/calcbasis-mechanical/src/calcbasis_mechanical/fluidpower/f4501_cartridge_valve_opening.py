"""mechanical/F-4501 — forces and opening pressure of a two-way cartridge valve."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MECHANICS, pressure
from ._oil import positive

REXROTH_LC = Source(
    title="2-way cartridge valves, data sheet RE 21004-01 (2024-03)",
    publisher="Bosch Rexroth",
    license_status="method_cited",
    section="Areas, area ratios and cracking pressures of the directional function",
    url="https://paro.nl/library//storage/datasheets/BoschRexroth/EN/BR_RE%2021004-01_2024-03.pdf/datasheet.html",
    note="Read for the description of the forces and for areas and cracking pressures of the sizes 16 to 32, which are "
    "used as verification cases: the cracking pressures from A and from B follow from one spring force.",
)

CALC_ID = "mechanical/F-4501"


def _formula(v, ctx):
    a, b = v["area_a"], v["area_b"]
    x = v["pilot_area"] if v["pilot_area"] is not None else a + b
    spring = v["cracking_pressure"] * a
    pa, pb, px = v["pressure_a"], v["pressure_b"], v["pilot_pressure"]
    opening, closing = pa * a + pb * b, px * x + spring + v["flow_force"] / 10.0
    out = {
        "net_closing_force": 10.0 * (closing - opening),
        "opening_force": 10.0 * opening,
        "closing_force": 10.0 * closing,
        "spring_force": 10.0 * spring,
        "opening_pressure_a": max(0.0, (closing - pb * b) / a),
        "holding_pilot_pressure": max(0.0, (opening - spring - v["flow_force"] / 10.0) / x),
        "area_ratio": x / a,
    }
    if b > 0.0:
        out["opening_pressure_b"] = max(0.0, (closing - pa * a) / b)
        out["cracking_pressure_b"] = spring / b
    if opening > closing * (1.0 + 1e-9):
        ctx.warn("valve_open", "The valve is open: the pressures at A and B push harder than the pilot and the spring.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-way cartridge valve: opening pressure and pilot pressure to keep it closed",
        version="1.0.0",
        summary=(
            "Balance of forces on the poppet of a two-way cartridge valve (logic element): whether it is open or "
            "closed at the pressures at A, B and the pilot port X, the pressures at A and B that open it and the "
            "pilot pressure that keeps it closed."
        ),
        keywords=(
            "two-way cartridge valve area ratio",
            "logic element opening pressure",
            "slip-in cartridge valve cracking pressure",
            "cartridge valve pilot pressure",
            "poppet force balance A B X",
            "二通插装阀 面积比",
            "插装阀 开启压力",
            "逻辑阀 控制压力",
            "插装阀 关闭 控制压力",
            "盖板插装阀",
        ),
        inputs=(
            positive("area_a", "Area of the poppet at port A (seat area).", "cm**2", "A_A"),
            Param(
                "area_b",
                "Ring area of the poppet at port B; 0 for a poppet without one.",
                unit="cm**2",
                symbol="A_B",
                hard_min=0.0,
            ),
            positive(
                "pilot_area",
                "Area under the pilot pressure; without it A_A + A_B is taken.",
                "cm**2",
                "A_X",
                required=False,
            ),
            Param(
                "cracking_pressure",
                "Cracking pressure from A with B and X relieved, from the data sheet.",
                unit="bar",
                symbol="p_F",
                hard_min=0.0,
            ),
            pressure(
                "pressure_a",
                "Gauge pressure at port A.",
                "p_A",
                required=False,
                default=0.0,
                default_reason="relieved to the tank",
            ),
            pressure(
                "pressure_b",
                "Gauge pressure at port B.",
                "p_B",
                required=False,
                default=0.0,
                default_reason="relieved to the tank",
            ),
            pressure(
                "pilot_pressure",
                "Gauge pressure at the pilot port X.",
                "p_X",
                required=False,
                default=0.0,
                default_reason="relieved to the tank",
            ),
            Param(
                "flow_force",
                "Closing force of the oil that flows through, if known.",
                unit="N",
                symbol="F_s",
                required=False,
                default=0.0,
                default_reason="closed valve, no flow",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "net_closing_force", "Force that presses the poppet on its seat; negative: the valve opens.", "N", "F_R"
            ),
            Output("opening_force", "Force of the pressures at A and B.", "N", "F_o"),
            Output("closing_force", "Force of pilot pressure, spring and flow.", "N", "F_c"),
            Output("spring_force", "Force of the spring on the closed valve.", "N", "F_F"),
            Output("opening_pressure_a", "Pressure at A that opens the valve.", "bar", "p_Ao"),
            Output("opening_pressure_b", "Pressure at B that opens the valve.", "bar", "p_Bo"),
            Output("cracking_pressure_b", "Cracking pressure from B with A and X relieved.", "bar", "p_FB"),
            Output("holding_pilot_pressure", "Pilot pressure that just keeps the valve closed.", "bar", "p_Xh"),
            Output("area_ratio", "Pilot area over the area at A.", "1", "φ"),
        ),
        formulas=(
            "F_F = p_F·A_A",
            "F_o = p_A·A_A + p_B·A_B",
            "F_c = p_X·A_X + F_F + F_s, A_X = A_A + A_B unless given",
            "F_R = F_c − F_o, φ = A_X/A_A",
            "p_Ao = (F_c − p_B·A_B)/A_A ≥ 0",
            "p_Bo = (F_c − p_A·A_A)/A_B ≥ 0, p_FB = F_F/A_B",
            "p_Xh = (F_o − F_F − F_s)/A_X ≥ 0",
        ),
        assumptions=(("The poppet moves without friction, and the pressures act on their full areas."),),
        limitations=(
            (
                "Take the pilot pressure from the highest pressure around the valve, through a shuttle valve if "
                "need be: it must not fall when a load drops."
            ),
            (
                "The force of the flow closes the valve while oil runs through it; the full opening needs more "
                "than the opening pressure."
            ),
        ),
        sources=(
            REXROTH_LC,
            MECHANICS,
        ),
        related=(
            "mechanical/F-4502",
            "mechanical/F-4302",
            "mechanical/F-4109",
        ),
        formula=_formula,
    )
)
