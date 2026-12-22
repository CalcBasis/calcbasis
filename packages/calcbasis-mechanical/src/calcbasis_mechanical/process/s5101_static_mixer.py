"""mechanical/S-5101 — static mixer in a pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p303_friction_factor import friction_factor
from ._common import BLENDING, positive

CALC_ID = "mechanical/S-5101"

# Loss over the empty pipe and mixing constant per diameter: laminar loss, laminar mixing, turbulent loss and mixing.
MIXERS = {
    "KMS": (6.9, 0.87, 150.0, 0.50),
    "SMX": (37.5, 0.63, 500.0, 0.46),
    "SMXL": (7.8, 0.85, 100.0, 0.87),
    "SMF": (5.6, 0.83, 130.0, 0.40),
}


def _formula(v, ctx):
    d = v["pipe_diameter"] / 1000.0
    q1, q2 = v["main_flow"] / 3600.0, v["added_flow"] / 3600.0
    u = 4.0 * (q1 + q2) / (math.pi * d**2)
    re = v["density"] * u * d / (v["viscosity"] / 1000.0)
    laminar = re < 2000.0
    f = friction_factor(re, v["roughness"] / 1000.0 / d, "colebrook", ctx)
    loss_laminar, mix_laminar, loss_turbulent, mix_turbulent = MIXERS[v["mixer_type"]]
    loss, mix = (loss_laminar, mix_laminar) if laminar else (loss_turbulent, mix_turbulent)
    share = q2 / (q1 + q2)
    start = math.sqrt((1.0 - share) / share)
    ratio = v["mixer_length"] / 1000.0 / d
    end = start * mix**ratio
    pipe = f * v["density"] * u**2 / 2.0 / d
    target = v["target_variation"]
    needed = 0.0 if start <= target else math.log(target / start) / math.log(mix)
    drop = loss * pipe * v["mixer_length"] / 1000.0
    if end > target:
        ctx.warn("not_mixed", "The mixer is too short for the wanted uniformity.")
    return {
        "variation": end,
        "initial_variation": start,
        "pressure_drop": drop,
        "needed_length": needed * d * 1000.0,
        "power": drop * (q1 + q2),
        "velocity": u,
        "reynolds": re,
        "pipe_loss_ratio": loss,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Static mixer: uniformity and pressure loss",
        version="1.0.0",
        summary=(
            "How evenly a static mixer in a pipe blends a small stream into a large one, and the pressure it "
            "costs. For four common types of mixing element in laminar and turbulent flow, with the length for a "
            "wanted uniformity."
        ),
        keywords=(
            "static mixer",
            "motionless mixer",
            "in-line mixer pressure drop",
            "coefficient of variation mixing",
            "static mixer length",
            "KMS SMX mixer",
            "静态混合器",
            "静态混合器压降",
            "管道混合器",
            "混合均匀度",
            "变异系数",
        ),
        inputs=(
            Param(
                "mixer_type",
                "KMS: twisted ribbon; SMX: crossed bars at 45°; SMXL: crossed bars at 30°; SMF: three vanes that "
                "resist plugging.",
                kind="choice",
                choices=("KMS", "SMX", "SMXL", "SMF"),
            ),
            positive("main_flow", "Flow of the larger stream.", "m**3/h", "Q_1"),
            positive("added_flow", "Flow of the smaller stream.", "m**3/h", "Q_2"),
            positive("pipe_diameter", "Inside diameter of the pipe and mixer.", "mm", "d"),
            positive("mixer_length", "Length of the mixing elements.", "mm", "L"),
            positive("density", "Density of the mixture.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the mixture (water at 20 °C: 1 mPa·s).", "mPa*s", "μ"),
            positive(
                "target_variation",
                "Coefficient of variation wanted at the outlet.",
                "1",
                "C_a",
                required=False,
                default=0.05,
                default_reason="5 % spread of the concentration, a common target",
                hard_max=1.0,
            ),
            Param(
                "roughness",
                "Roughness of the pipe wall.",
                unit="mm",
                symbol="ε",
                required=False,
                default=0.046,
                default_reason="commercial steel pipe",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("variation", "Coefficient of variation at the outlet.", "1", "C_V"),
            Output("pressure_drop", "Pressure loss of the mixer.", "Pa", "Δp"),
            Output("needed_length", "Length for the wanted uniformity.", "mm", "L_n"),
            Output("initial_variation", "Coefficient of variation of the unmixed streams.", "1", "C_V0"),
            Output("power", "Power taken from the flow.", "W", "P"),
            Output("velocity", "Velocity in the empty pipe.", "m/s", "u"),
            Output("reynolds", "Reynolds number of the empty pipe.", "1", "Re"),
            Output("pipe_loss_ratio", "Pressure loss over that of the empty pipe.", "1", "K_L"),
        ),
        formulas=(
            "u = 4·(Q_1 + Q_2)/(π·d²), Re = ρ·u·d/μ",
            "C_V0 = √[(1 − x)/x], x = Q_2/(Q_1 + Q_2)",
            "C_V = C_V0·K_i^(L/d)",
            "L_n = d·ln(C_a/C_V0)/ln K_i",
            "Δp = K_L·f·(L/d)·ρ·u²/2, f = 64/Re or after Colebrook",
            "P = Δp·(Q_1 + Q_2)",
            "laminar (Re < 2000): K_L, K_i = 6.9, 0.87 (KMS); 37.5, 0.63 (SMX); 7.8, 0.85 (SMXL); 5.6, 0.83 (SMF)",
            "turbulent: K_L, K_i = 150, 0.50 (KMS); 500, 0.46 (SMX); 100, 0.87 (SMXL); 130, 0.40 (SMF)",
        ),
        assumptions=(
            (
                "Two liquids that mix fully, of similar viscosity; the small stream enters in the middle just "
                "before the mixer."
            ),
        ),
        limitations=(
            ("A thin liquid added to a thick one needs more length."),
            ("The constants are typical values; ask the maker for those of the element you buy."),
            ("Between laminar and turbulent flow the result is uncertain."),
        ),
        sources=(BLENDING,),
        related=(
            "mechanical/S-5005",
            "mechanical/P-301",
        ),
        formula=_formula,
    )
)
