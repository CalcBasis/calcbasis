"""mechanical/H-5109 — saving and payback of insulating a bare surface."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._insulation import AMBIENT, BODY, CONDUCTIVITY, COVER, DIAMETER, SURFACE, THICKNESS, base_diameter, cover

CALC_ID = "mechanical/H-5109"


def _formula(v, ctx):
    drop = abs(v["surface_temperature"] - v["ambient_temperature"])
    if drop == 0.0:
        raise scope_error(CALC_ID, "surface and air have the same temperature.", "Check the temperatures.")
    resistance, wider = cover(base_diameter(CALC_ID, v), v["insulation_thickness"], v["conductivity"])
    bare = v["bare_coefficient"] * v["area"] * drop / 1000.0
    left = v["area"] * drop / (resistance + 1.0 / (v["coefficient"] * wider)) / 1000.0
    if left >= bare:
        raise scope_error(
            CALC_ID, "the insulation would not lower the loss.", "Check the coefficients, or see mechanical/P-807."
        )
    bought = v["operating_hours"] / v["supply_efficiency"]
    energy = (bare - left) * bought
    out = {
        "bare_loss": bare,
        "insulated_loss": left,
        "reduction": 1.0 - left / bare,
        "energy_saved": energy,
        "money_saved": energy * v["energy_price"],
        "bare_cost": bare * bought * v["energy_price"],
    }
    if v["investment"] is not None:
        out["payback"] = v["investment"] / out["money_saved"]
    if v["emission_factor"] is not None:
        out["emission_saved"] = energy * v["emission_factor"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bare or damaged insulation: loss, saving and payback",
        version="1.0.0",
        summary=(
            "Heat and money lost by a bare surface, what is left of the loss once it is insulated, and how long "
            "the insulation takes to pay for itself: valves, flanges, manholes, stripped or wet pipe runs, "
            "furnace doors."
        ),
        keywords=(
            "insulation payback period",
            "bare surface heat loss cost",
            "missing insulation cost",
            "insulation repair saving",
            "uninsulated valve energy cost",
            "裸露保温损失",
            "保温节能回收期",
            "保温破损热损失",
            "未保温阀门散热",
            "保温改造投资回收",
        ),
        inputs=(
            BODY,
            DIAMETER,
            positive("area", "Bare area to be insulated.", "m**2", "A"),
            temperature("surface_temperature", "Temperature of the bare surface.", "t_w"),
            AMBIENT,
            coefficient("bare_coefficient", "Surface coefficient of the bare surface now, radiation included.", "h_b"),
            THICKNESS,
            CONDUCTIVITY,
            SURFACE,
            positive("operating_hours", "Hours per year at temperature.", "h", "τ", hard_max=8784.0),
            positive(
                "energy_price", "Price of the energy bought, per kilowatt-hour, in any currency.", "1/(kW*h)", "c_E"
            ),
            Param(
                "supply_efficiency",
                "Heat delivered over energy bought: boiler and distribution; for cold the coefficient of performance.",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            positive("investment", "Cost of the insulation in the same currency.", "1", "C", required=False),
            positive("emission_factor", "Carbon dioxide per energy bought.", "kg/(kW*h)", "f", required=False),
        ),
        outputs=(
            Output("bare_loss", "Heat flow of the bare surface.", "kW", "Q_b"),
            Output("insulated_loss", "Heat flow once insulated.", "kW", "Q_i"),
            Output("reduction", "Share of the loss avoided.", "1", "x"),
            Output("energy_saved", "Energy bought that is saved per year.", "kW*h", "E"),
            Output("money_saved", "Money saved per year.", "1", "S"),
            Output("bare_cost", "Yearly cost of the bare surface.", "1", "K_b"),
            Output("payback", "Time until the investment is recovered.", "year", "T"),
            Output("emission_saved", "Carbon dioxide saved per year.", "kg", "m_CO2"),
        ),
        formulas=(
            "Q_b = h_b·A·|t_w − t_a|",
            (
                "Q_i = A·|t_w − t_a|/(R + 1/(h·x_o)); flat: R = s/k, x_o = 1; cylinder: R = D/(2·k)·ln(x_o), x_o = 1 "
                "+ 2·s/D"
            ),
            "x = 1 − Q_i/Q_b, E = (Q_b − Q_i)·τ/η",
            "S = E·c_E, K_b = Q_b·τ·c_E/η, T = C/S, m_CO2 = f·E",
        ),
        assumptions=(
            "The surface keeps its temperature when it is insulated.",
            "Prices stay as they are; no interest is counted.",
        ),
        limitations=(
            "A valve or flange box covers more area than the metal below it; take the area of the metal.",
            "Interest, maintenance and taxes are left out: see mechanical/H-5111 for a yearly charge.",
        ),
        sources=(COVER,),
        related=(
            "mechanical/H-5111",
            "mechanical/H-4008",
            "mechanical/P-806",
            "mechanical/P-801",
        ),
        formula=_formula,
    )
)
