"""mechanical/F-2008 — volumetric efficiency at another working point."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import efficiency
from ._oil import NPTEL_FILM, positive

CALC_ID = "mechanical/F-2008"

SLIP = Source(
    title="CalcBasis derivation: laminar leakage of a pump or motor carried over to another working point",
    license_status="own_derivation",
    note="Leakage through narrow gaps grows with the pressure and falls with the viscosity; the speed does not change "
    "it, but changes the flow it is compared with. This is the idea of the slip coefficient of W. E. Wilson.",
)


def _formula(v, ctx):
    pump = v["machine"] == "pump"
    tested = v["tested_efficiency"]
    share = 1.0 - tested if pump else 1.0 / tested - 1.0
    scale = (
        v["pressure_difference"]
        / v["tested_pressure"]
        * v["tested_viscosity"]
        / v["viscosity"]
        * v["tested_speed"]
        / v["speed"]
        / v["displacement_setting"]
    )
    new = share * scale
    if pump and new >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at this point the leakage would be as large as the flow of the pump. No result is returned.",
            hint="The pump turns too slowly or the oil is too thin for this pressure.",
        )
    result = 1.0 - new if pump else 1.0 / (1.0 + new)
    if result < 0.7:
        ctx.warn(
            "efficiency_low", "The volumetric efficiency is below 70 %; the simple leakage model gets rough there."
        )
    return {
        "volumetric_efficiency": result,
        "leakage_share": new,
        "tested_leakage_share": share,
        "leakage_scale": scale,
        "leakage_flow_scale": scale * v["speed"] / v["tested_speed"] * v["displacement_setting"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Volumetric efficiency of a pump or motor at another pressure, viscosity or speed",
        version="1.0.0",
        summary=(
            "Carries the volumetric efficiency of a hydraulic pump or motor from a tested point, such as the one "
            "on the data sheet, to another pressure, oil viscosity, speed and displacement setting."
        ),
        keywords=(
            "Wilson model",
            "slip coefficient",
            "pump efficiency at low speed",
            "efficiency hot oil",
            "leakage model pump",
            "part displacement efficiency",
            "容积效率随压力变化",
            "泵低速容积效率",
            "Wilson 模型",
            "油温升高泵效率下降",
            "泄漏系数",
        ),
        inputs=(
            Param(
                "machine",
                "pump or motor: a pump loses flow, a motor takes more flow.",
                kind="choice",
                choices=("pump", "motor"),
            ),
            efficiency("tested_efficiency", "Volumetric efficiency at the tested point.", "η_1"),
            positive("tested_pressure", "Pressure difference of the test.", "bar", "Δp_1"),
            positive("tested_viscosity", "Kinematic viscosity of the oil in the test.", "mm**2/s", "ν_1"),
            positive("tested_speed", "Speed of the test.", "rpm", "n_1"),
            positive("pressure_difference", "Pressure difference at the new point.", "bar", "Δp"),
            positive("viscosity", "Kinematic viscosity at the new point.", "mm**2/s", "ν"),
            positive("speed", "Speed at the new point.", "rpm", "n"),
            Param(
                "displacement_setting",
                "Displacement at the new point over that of the test.",
                symbol="ε",
                required=False,
                default=1.0,
                default_reason="same displacement as in the test",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("volumetric_efficiency", "Volumetric efficiency at the new point.", "1", "η_v"),
            Output("leakage_share", "Leakage over the geometric flow at the new point.", "1", "λ"),
            Output("leakage_flow_scale", "Leakage flow at the new point over that of the test.", "1", "k_Q"),
            Output(
                "tested_leakage_share", "Leakage over the geometric flow in the test.", "1", "λ_1", intermediate=True
            ),
            Output(
                "leakage_scale", "Leakage share at the new point over that of the test.", "1", "k_λ", intermediate=True
            ),
        ),
        formulas=(
            "pump: λ_1 = 1 − η_1; motor: λ_1 = 1/η_1 − 1",
            "k_λ = (Δp/Δp_1)·(ν_1/ν)·(n_1/n)/ε",
            "λ = k_λ·λ_1",
            "pump: η_v = 1 − λ; motor: η_v = 1/(1 + λ)",
            "k_Q = (Δp/Δp_1)·(ν_1/ν)",
        ),
        assumptions=(
            ("All leakage runs through narrow gaps in laminar flow, and the gaps stay the same."),
            ("The density of the oil is the same at both points."),
        ),
        limitations=(
            ("At high pressure the oil is compressed and the gaps widen: the real efficiency falls a little faster."),
            (
                "At high speed a poor filling of the pump adds a loss that is not covered. Use the diagram of the "
                "maker where there is one."
            ),
        ),
        sources=(
            SLIP,
            NPTEL_FILM,
        ),
        related=(
            "mechanical/F-2002",
            "mechanical/F-2203",
            "mechanical/F-1105",
            "mechanical/F-2001",
        ),
        formula=_formula,
    )
)
