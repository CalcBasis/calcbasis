"""mechanical/H-5002 — economic thickness of flat insulation to GB 50264."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50264 import AIR, ECONOMIC_INPUTS, MEDIUM, economic, gb50264

CALC_ID = "mechanical/H-5002"


ECONOMIC = gb50264(
    "Clauses 5.1.1, 5.3.2, 5.4.3, 5.5.1 and 6.2.3",
    "Read for the equation of the economic thickness of flat walls, the permitted surface temperature, the rule for a "
    "thickness that loses too much, and the steps of 10 mm.",
)


def _formula(v, ctx):
    return economic(CALC_ID, v, ctx, None)


register(
    Calculation(
        id=CALC_ID,
        name="Economic thickness of insulation on flat walls and ducts (GB 50264)",
        version="1.0.0",
        summary=(
            "Economic thickness of hot or cold insulation on flat equipment walls and ducts after GB 50264-2013, "
            "checked against the permitted heat loss and surface temperature, with the loss and the yearly costs."
        ),
        keywords=(
            "GB 50264 economic thickness flat",
            "economic insulation thickness flat wall",
            "duct insulation economic thickness",
            "平面型绝热层经济厚度",
            "平壁保温经济厚度",
            "设备保温经济厚度",
            "烟风道保温经济厚度",
            "GB 50264 平面",
            "保冷经济厚度",
        ),
        inputs=(
            MEDIUM,
            AIR,
            *ECONOMIC_INPUTS,
        ),
        outputs=(
            Output("annual_share", "Share of the investment paid per year.", "1", "S"),
            Output("economic_thickness", "Economic thickness.", "mm", "δ_e"),
            Output("limit_thickness", "Thickness from the permitted loss, when it governs.", "mm", "δ_Q"),
            Output("thickness", "Thickness needed.", "mm", "δ"),
            Output("rounded_thickness", "Next step of 10 mm.", "mm", "δ_r"),
            Output(
                "heat_flux",
                "Heat flow per outer area with the rounded thickness; negative when heat flows in.",
                "W/m**2",
                "Q",
            ),
            Output(
                "surface_temperature", "Temperature of the outer surface with the rounded thickness.", "degC", "T_s"
            ),
            Output("energy_cost", "Cost of the heat lost per year and area.", "1/m**2", "C_E"),
            Output("capital_cost", "Yearly cost of the insulation per area.", "1/m**2", "C_T"),
        ),
        formulas=(
            "S = i·(1 + i)^n/[(1 + i)^n − 1], S = 1/n for i = 0",
            "δ_e = 1.8975·10⁻³·√[P_E·λ·t·|T_0 − T_a|/(P_T·S)] − λ/α_s",
            "if Q(δ_e) > Q_m: δ_Q = λ·[|T_0 − T_a|/(x_Q·Q_m) − 1/α_s]",
            "δ = δ_e, or δ_Q when the limit governs; δ_r = 10 mm·⌈δ/10 mm⌉",
            "Q = (T_0 − T_a)/(δ_r/λ + 1/α_s), T_s = T_a + Q/α_s",
            "C_E = 3.6·10⁻⁶·|Q|·t·P_E, C_T = δ_r·P_T·S",
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            "The surface coefficient is the same all round and does not change with the thickness.",
            "The price of the insulation is one price per volume that includes the jacket, as the code sets it.",
        ),
        limitations=(
            (
                "The 2013 edition has no diameter from which a vessel counts as flat: use mechanical/H-5001 for "
                "everything round."
            ),
            (
                "For cold insulation the code first sizes for the permitted cold loss, mechanical/H-5003, and then "
                "adjusts by this thickness."
            ),
            ("GB/T 4272-2024 and GB/T 8175-2025 are newer than this code and were not read: check their limits too."),
            "Stiffeners and supports add to the loss: see mechanical/H-5103.",
        ),
        sources=(ECONOMIC,),
        related=(
            "mechanical/H-5001",
            "mechanical/H-5003",
            "mechanical/H-5014",
            "mechanical/H-5111",
        ),
        formula=_formula,
    )
)
