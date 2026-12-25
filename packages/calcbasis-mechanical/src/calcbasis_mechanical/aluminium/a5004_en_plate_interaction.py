"""mechanical/A-5004 — flat aluminium plates under combined forces in their plane (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-5004"


def _formula(v, ctx):
    axial = v["force"] / need(v, "axial_resistance", "An axial force") if v["force"] else 0.0
    moment = v["moment"] / need(v, "moment_resistance", "A moment") if v["moment"] else 0.0
    slide = v["shear"] / need(v, "shear_resistance", "A shear force") if v["shear"] else 0.0
    extra = (2.0 * slide - 1.0) ** 2 if slide > 0.5 else 0.0
    value = axial + moment + extra
    use = max(value, slide)
    passes(ctx, use, "The plate")
    return {
        "utilization": use,
        "interaction": value,
        "axial_ratio": axial,
        "moment_ratio": moment,
        "shear_ratio": slide,
        "shear_term": extra,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flat aluminium plates under combined loads (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of an unstiffened aluminium plate under compression, moment and shear in its plane at "
            "the same time, by Eurocode 9."
        ),
        keywords=(
            "plate combined compression bending shear aluminium",
            "interaction unstiffened plate aluminum",
            "EN 1999 6.5.6 combined action plate",
            "铝合金 无加劲板 共同作用",
            "欧标 铝板 压弯剪 组合",
        ),
        inputs=(
            load("force", "Design axial force.", "kN", "N_Ed", default=0.0, default_reason="No axial force."),
            load("moment", "Design moment in the plane.", "kN*m", "M_Ed", default=0.0, default_reason="No moment."),
            load("shear", "Design shear force.", "kN", "V_Ed", default=0.0, default_reason="No shear force."),
            positive("axial_resistance", "Resistance to compression alone (A-5001).", "kN", "N_c,Rd", required=False),
            positive("moment_resistance", "Resistance to the moment alone (A-5002).", "kN*m", "M_c,Rd", required=False),
            positive("shear_resistance", "Resistance to shear alone (A-5003).", "kN", "V_Rd", required=False),
        ),
        outputs=(
            Output("utilization", "Larger of the interaction and the shear ratio; at most 1.", "1", "U"),
            Output("interaction", "Value of the interaction.", "1", "K"),
            Output("axial_ratio", "Axial force over resistance.", "1", "n"),
            Output("moment_ratio", "Moment over resistance.", "1", "m"),
            Output("shear_ratio", "Shear force over resistance.", "1", "v"),
            Output("shear_term", "Share of the shear force in the interaction.", "1", "K_v", intermediate=True),
        ),
        formulas=(
            "n = N_Ed/N_c,Rd, m = M_Ed/M_c,Rd, v = V_Ed/V_Rd",
            "K_v = (2·v − 1)² for v > 0.5, otherwise 0",
            "K = n + m + K_v, U = max(K; v)",
        ),
        assumptions=("Each resistance is for that load alone, with its own class.",),
        limitations=(
            EN_NOTE,
            (
                "The code prints the condition for the shear term as V_Ed > V_Rd. The sentence before it sets "
                "the limit at half the resistance, and that is used."
            ),
        ),
        sources=(en1999("6.5.6", "Unstiffened plates under combined action."),),
        related=(
            "mechanical/A-5001",
            "mechanical/A-5002",
            "mechanical/A-5003",
        ),
        formula=_formula,
    )
)
