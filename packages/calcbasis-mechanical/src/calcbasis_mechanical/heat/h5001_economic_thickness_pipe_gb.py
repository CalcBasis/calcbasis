"""mechanical/H-5001 — economic thickness of pipe insulation to GB 50264."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import positive
from ._gb50264 import AIR, ECONOMIC_INPUTS, MEDIUM, economic, gb50264

CALC_ID = "mechanical/H-5001"


ECONOMIC = gb50264(
    "Clauses 5.1.1, 5.3.1, 5.3.2, 5.4.3, 5.5.1 and 6.2.3",
    "Read for the equation of the economic thickness of cylinders, the permitted surface temperature, the rule for a "
    "thickness that loses too much, and the steps of 10 mm. The text writes S as compound interest over the years.",
)


def _formula(v, ctx):
    return economic(CALC_ID, v, ctx, v["pipe_diameter"] / 1000.0)


register(
    Calculation(
        id=CALC_ID,
        name="Economic thickness of insulation on pipes and round equipment (GB 50264)",
        version="1.0.0",
        summary=(
            "Economic thickness of hot or cold insulation on a pipe after GB 50264-2013, checked against the "
            "permitted heat loss and the permitted surface temperature, with the loss and the yearly costs of the "
            "rounded thickness."
        ),
        keywords=(
            "GB 50264 economic thickness pipe",
            "economic insulation thickness Chinese code",
            "pipe insulation thickness GB 50264",
            "圆筒型绝热层经济厚度",
            "管道保温经济厚度",
            "GB 50264 经济厚度",
            "保温厚度计算 国标",
            "管道绝热层厚度",
            "投资年摊销率",
        ),
        inputs=(
            positive("pipe_diameter", "Outer diameter of the pipe or vessel under the insulation.", "mm", "D_0"),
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
            Output("line_loss", "Heat flow per length with the rounded thickness.", "W/m", "q"),
            Output("energy_cost", "Cost of the heat lost per year and metre of pipe.", "1/m", "C_E"),
            Output("capital_cost", "Yearly cost of the insulation per metre of pipe.", "1/m", "C_T"),
        ),
        formulas=(
            "S = i·(1 + i)^n/[(1 + i)^n − 1], S = 1/n for i = 0",
            "D_1·ln(D_1/D_0) = 3.795·10⁻³·√[P_E·λ·t·|T_0 − T_a|/(P_T·S)] − 2·λ/α_s, δ_e = (D_1 − D_0)/2",
            "if Q(δ_e) > Q_m: D_1·ln(D_1/D_0) = 2·λ·[|T_0 − T_a|/(x_Q·Q_m) − 1/α_s]",
            "δ = δ_e, or δ_Q when the limit governs; δ_r = 10 mm·⌈δ/10 mm⌉",
            "Q = (T_0 − T_a)/[D_1/(2·λ)·ln(D_1/D_0) + 1/α_s], q = π·D_1·Q, T_s = T_a + Q/α_s",
            "C_E = 3.6·10⁻⁶·|q|·t·P_E, C_T = π/4·(D_1² − D_0²)·P_T·S, with D_1 = D_0 + 2·δ_r",
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            "The surface coefficient is the same all round and does not change with the thickness.",
            "The price of the insulation is one price per volume that includes the jacket, as the code sets it.",
        ),
        limitations=(
            (
                "Take the ambient temperature as the code does: the yearly mean outdoors, 20 °C indoors, 20, 30 or 40 "
                "°C in a trench for a pipe of up to 80, up to 110 and above 110 °C."
            ),
            (
                "For cold insulation the code first sizes for the permitted cold loss, mechanical/H-5003, and then "
                "adjusts by this thickness."
            ),
            ("GB/T 4272-2024 and GB/T 8175-2025 are newer than this code and were not read: check their limits too."),
            (
                "The relation takes the surface coefficient into account only approximately, as the code does; a "
                "search for the least cost is in mechanical/P-806."
            ),
        ),
        sources=(ECONOMIC,),
        related=(
            "mechanical/H-5002",
            "mechanical/H-5003",
            "mechanical/H-5014",
            "mechanical/H-5013",
            "mechanical/P-806",
        ),
        formula=_formula,
    )
)
