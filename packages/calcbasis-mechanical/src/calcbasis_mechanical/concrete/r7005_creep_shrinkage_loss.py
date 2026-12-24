"""mechanical/R-7005 — Prestress loss from creep and shrinkage of the concrete (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._prestress import (
    METHOD,
    MODULUS,
    SCOPE,
    gb50010,
    interpolate,
    need_together,
)

CALC_ID = "mechanical/R-7005"
# days and share of the final loss, Table K.0.2
TIME = (
    (10.0, 0.33),
    (20.0, 0.37),
    (30.0, 0.40),
    (40.0, 0.43),
    (60.0, 0.50),
    (90.0, 0.60),
    (180.0, 0.75),
    (365.0, 0.85),
    (1095.0, 1.00),
)


def _formula(v, ctx):
    cube_now = v["release_cube_strength"]
    pre = v["method"] == "pretensioned"
    base, slope = (60.0, 340.0) if pre else (55.0, 300.0)
    dry = 1.3 if v["dry_air"] == "yes" else 1.0
    detailed = need_together(
        CALC_ID,
        "Leave both out for the simple formula.",
        creep_coefficient=v["creep_coefficient"],
        shrinkage_strain=v["shrinkage_strain"],
    )
    if detailed and v["concrete_modulus"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the detailed formula needs the elastic modulus of the concrete.",
            hint="Enter concrete_modulus, for example 34500 MPa for C50.",
        )
    result = {}

    def zone(stress, steel, tail):
        if stress > 0.5 * cube_now * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the concrete stress is above half of the cube strength at stressing.",
                hint="Creep would grow much faster then. Stress the tendons later, or use less prestress.",
            )
        reach = 1.0 + 15.0 * steel / 100.0
        simple = dry * (base + slope * max(stress, 0.0) / cube_now) / reach
        result["simple_loss" + tail] = simple
        loss = simple
        if detailed:
            ratio = v["tendon_modulus"] / v["concrete_modulus"]
            shrink = v["tendon_modulus"] * v["shrinkage_strain"] / 1e3
            loss = dry * (0.9 * ratio * max(stress, 0.0) * v["creep_coefficient"] + shrink) / reach
        result["loss" + tail] = loss
        return loss

    if v["concrete_stress"] < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the concrete at the main tendon must be in compression.",
            hint="Enter the compression as a positive number.",
        )
    loss = zone(v["concrete_stress"], v["steel_ratio"], "")
    if need_together(
        CALC_ID,
        "Both describe the tendons in the zone that is pressed in service.",
        top_stress=v["top_stress"],
        top_steel_ratio=v["top_steel_ratio"],
    ):
        zone(v["top_stress"], v["top_steel_ratio"], "_top")
    days = v["days"]
    if days is not None:
        if days < 10.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table of the standard starts at 10 days.",
                hint="Enter 10 days or more, or leave days out.",
            )
        factor = interpolate(TIME, days)
        result.update({"time_factor": factor, "loss_so_far": factor * loss, "loss_to_come": (1.0 - factor) * loss})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestress loss from creep and shrinkage of the concrete (GB/T 50010)",
        version="1.0.0",
        summary="Loss when concrete under prestress shrinks and creeps to GB/T 50010, 10.2.5, and the detailed formula of Annex K with your own creep and shrinkage.",
        keywords=(
            "creep loss",
            "shrinkage loss",
            "time-dependent loss",
            "prestress loss",
            "GB/T 50010 Annex K",
            "收缩徐变损失",
            "预应力损失",
            "徐变系数",
            "附录K",
        ),
        inputs=(
            METHOD,
            not_negative(
                "concrete_stress",
                "Compression of the concrete at the centre of the main tendons, after the first losses (mechanical/R-7201). The stress from the own weight may be taken off.",
                "MPa",
                "σ_pc",
            ),
            positive(
                "release_cube_strength", "Cube strength of the concrete when the prestress comes on.", "MPa", "f_cur"
            ),
            positive(
                "steel_ratio",
                "Area of tendons and bars in the tension zone over the section, transformed for pretensioned and net for post-tensioned members. For steel spread evenly in the section take half of all steel.",
                "percent",
                "ρ",
            ),
            Param(
                "dry_air",
                "yes: the mean humidity of the air is below 40 %.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="normal air",
            ),
            Param(
                "top_stress",
                "Compression of the concrete at the tendons in the zone that is pressed in service. Tension is negative and counts as zero.",
                unit="MPa",
                symbol="σ_pc2",
                required=False,
            ),
            not_negative("top_steel_ratio", "Steel ratio of that zone.", "percent", "ρ_2", False),
            positive(
                "creep_coefficient",
                "Final creep coefficient, for the detailed formula. From Table K.0.1-2 or mechanical/R-1101.",
                "1",
                "φ_c",
                False,
            ),
            positive(
                "shrinkage_strain",
                "Final shrinkage strain, for the detailed formula. From Table K.0.1-1 or mechanical/R-1102.",
                "mm/m",
                "ε_s",
                False,
            ),
            positive(
                "concrete_modulus", "Elastic modulus of the concrete, for the detailed formula.", "MPa", "E_c", False
            ),
            MODULUS,
            positive("days", "Days since the prestress came on, to get the loss up to then.", "day", "t", False),
        ),
        outputs=(
            Output(
                "loss",
                "Final loss of the main tendons. By the detailed formula if you gave creep and shrinkage.",
                "MPa",
                "σ_l5",
            ),
            Output("loss_top", "Final loss of the tendons in the pressed zone.", "MPa", "σ_l5t"),
            Output("simple_loss", "Loss of the main tendons by the simple formula.", "MPa", "σ_l5s"),
            Output("simple_loss_top", "Loss in the pressed zone by the simple formula.", "MPa", "σ_l5u"),
            Output("time_factor", "Share of the loss after these days.", "1", "β_t"),
            Output("loss_so_far", "Loss of the main tendons up to then.", "MPa", "σ_5t"),
            Output("loss_to_come", "Loss that still comes.", "MPa", "σ_5r"),
        ),
        formulas=(
            "Pretensioned: σ_l5s = (60 + 340·σ_pc/f_cur)/(1 + 15·ρ)",
            "Post-tensioned: σ_l5s = (55 + 300·σ_pc/f_cur)/(1 + 15·ρ)",
            "Detailed: σ_l5 = (0.9·α_p·σ_pc·φ_c + E_p·ε_s)/(1 + 15·ρ), α_p = E_p/E_c",
            "Pressed zone in the same way with σ_pc2 ≥ 0 and ρ_2",
            "Mean humidity below 40 %: 1.3 times the loss",
            "σ_pc ≤ 0.5·f_cur",
            "β_t = 0.33, 0.37, 0.40, 0.43, 0.50, 0.60, 0.75, 0.85, 1.00 after 10, 20, 30, 40, 60, 90, 180, 365, 1095 days",
            "σ_5t = β_t·σ_l5, σ_5r = (1 − β_t)·σ_l5",
        ),
        assumptions=(
            "The simple formula stands for 40 to 70 % humidity, a thickness 2·A/u of 200 mm, and stressing after 7 days (pretensioned) or 14 days (post-tensioned).",
            "Between the days of the table the share grows in a straight line.",
        ),
        limitations=(
            SCOPE,
            "The tables K.0.1-1 and K.0.1-2 with creep and shrinkage are not in this calculation. Read them in the standard. For C50 and above multiply them by √(32.4/f_ck).",
            "In humid air the simple formula gives too much loss, which is on the safe side for cracks.",
            "The losses in the detailed formula need the concrete stress from the whole prestress.",
        ),
        sources=(
            gb50010("10.2.5", "Simple formulas for creep and shrinkage."),
            gb50010("K.0.1, K.0.2", "Detailed formula and share of the loss over time."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7004",
            "mechanical/R-7007",
            "mechanical/R-1101",
            "mechanical/R-1102",
        ),
        formula=_formula,
    )
)
