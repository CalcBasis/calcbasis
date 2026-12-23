"""mechanical/D-6002 — countercurrent leaching or washing (decantation) of solids."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, one_of, positive, scope_error, share

CALC_ID = "mechanical/D-6002"

MAX_STAGES = 200


def last_excess(n: int, ratio: float) -> float:
    """Excess of the last stage over that of the first: z_n/z_1 with z_(n+1) = 0."""
    if n == 1:
        return 1.0
    total = sum(ratio**k for k in range(n))  # z_1/z_n
    return 1.0 / total


def _formula(v, ctx):
    solid, keep, wash = v["solid_flow"], v["solution_retention"], v["wash_flow"]
    under = solid * keep
    solute = v["solute_flow"]
    entering = v["feed_solution"] if v["feed_solution"] is not None else under
    over = wash + entering - under
    if over <= 0.0:
        raise scope_error(
            CALC_ID, "the solids would keep more solution than enters: nothing overflows.", "Use more solvent."
        )
    if solute > entering + 1e-12 * under:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the solution of the feed includes its solute, so it cannot be less.",
            hint="Give feed_solution as solvent and solute together.",
        )
    ys = v["wash_concentration"]
    ratio = wash / under

    def final(n: int) -> tuple[float, float]:
        """Concentrations of the first and the last stage."""
        share_left = last_excess(n, ratio)
        # solute + wash·ys = over·(ys + z1) + under·(ys + z1·share_left)
        z1 = (solute + wash * ys - (over + under) * ys) / (over + under * share_left)
        return ys + z1, ys + z1 * share_left

    if one_of(CALC_ID, v, ("stage_count", "wanted_recovery")) == "stage_count":
        n = int(v["stage_count"])
    else:
        for n in range(1, MAX_STAGES + 1):
            if 1.0 - under * final(n)[1] / solute >= v["wanted_recovery"] - 1e-12:
                break
        else:
            raise scope_error(
                CALC_ID, f"even {MAX_STAGES} stages do not reach this recovery.", "Use more or purer solvent."
            )
    y1, yn = final(n)
    lost = under * yn
    if ratio <= 1.0:
        ctx.warn("little_wash", "The wash is not more than the solution in the underflow: further stages hardly help.")
    return {
        "stages": n,
        "recovery": 1.0 - lost / solute,
        "product_concentration": y1,
        "product_flow": over,
        "final_underflow_concentration": yn,
        "solute_lost": lost,
        "underflow_solution": under,
        "wash_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Countercurrent leaching and washing of solids",
        version="1.0.0",
        summary=(
            "Recovery of a solute from solids in a chain of mixers and thickeners with countercurrent wash "
            "liquid, or the number of ideal stages for a wanted recovery, when the solids keep the same amount of "
            "solution in each stage."
        ),
        keywords=(
            "countercurrent leaching",
            "countercurrent decantation",
            "CCD circuit",
            "washing thickeners",
            "leaching stages",
            "wash ratio",
            "逆流浸取",
            "逆流倾析",
            "CCD洗涤",
            "浸取级数",
            "洗涤效率",
            "浓密机洗涤",
        ),
        inputs=(
            positive("solid_flow", "Insoluble solids.", "kg/h", "B"),
            positive(
                "solution_retention",
                "Solution that the solids carry from stage to stage, kg per kg of solids. For an underflow with 50 % solids it is 1.",
                "1",
                "k_u",
            ),
            positive("solute_flow", "Solute that enters with the feed.", "kg/h", "m_A"),
            positive(
                "feed_solution",
                "Solution that enters with the feed, solvent and solute together. Leave it out if it equals that of the underflow.",
                "kg/h",
                "F_L",
                required=False,
            ),
            positive("wash_flow", "Fresh solvent or wash liquid to the last stage.", "kg/h", "S"),
            share(
                "wash_concentration",
                "Mass fraction of solute in the wash liquid.",
                "y_S",
                required=False,
                default=0.0,
                default_reason="pure solvent",
            ),
            positive(
                "stage_count",
                "Number of ideal stages. Give this or the recovery.",
                "1",
                "n",
                required=False,
                whole=True,
                hard_max=200,
            ),
            Param(
                "wanted_recovery",
                "Share of the solute that should leave with the product. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="η_w",
                required=False,
                hard_min_exclusive=True,
                hard_min=0.0,
                hard_max=0.9999,
            ),
        ),
        outputs=(
            Output("stages", "Ideal stages, the first one with the feed included.", "1", "N"),
            Output("recovery", "Share of the solute of the feed in the product.", "1", "η"),
            Output("product_concentration", "Mass fraction of solute in the product solution.", "1", "y_1"),
            Output("product_flow", "Overflow of the first stage.", "kg/h", "V_1"),
            Output(
                "final_underflow_concentration",
                "Mass fraction of solute in the solution that leaves with the solids.",
                "1",
                "y_N",
            ),
            Output("solute_lost", "Solute that leaves with the solids.", "kg/h", "m_l"),
            Output("underflow_solution", "Solution carried by the solids.", "kg/h", "L"),
            Output("wash_ratio", "Wash over the solution in the underflow.", "1", "R"),
        ),
        formulas=(
            "L = B·k_u, V_1 = S + F_L − L, R = S/L",
            "g_N = 1/(1 + R + R² + … + R^(N−1))",
            "z_1 = [m_A − (V_1 + L − S)·y_S]/(V_1 + L·g_N)",
            "y_1 = y_S + z_1, y_N = y_S + z_1·g_N",
            "m_l = L·y_N, η = 1 − m_l/m_A",
        ),
        assumptions=(
            ("In each stage all solution has the same composition, and the solids keep the same amount of it."),
            ("The solute is dissolved in the first stage; the solids hold nothing back."),
        ),
        limitations=(
            ("If the solution gets much thicker with the solute, the solids keep more of it in the first stages."),
            ("Real thickeners reach less than an ideal stage: divide by the stage efficiency from tests."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-6001",
            "mechanical/D-5103",
        ),
        formula=_formula,
    )
)
