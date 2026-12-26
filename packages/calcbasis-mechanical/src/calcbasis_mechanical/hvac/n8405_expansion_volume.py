"""mechanical/N-8405 — expansion volume of the solution of an ice storage system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_158_SYSTEM, missing, scope_error

CALC_ID = "mechanical/N-8405"


def _pressure_factor(calc_id, v):
    if v["low_pressure"] is None or v["high_pressure"] is None:
        raise missing(
            calc_id,
            "a diaphragm vessel needs the lowest and the highest pressure.",
            "Give both as absolute pressures, or pick the open tank.",
        )
    if v["high_pressure"] <= v["low_pressure"]:
        raise scope_error(
            calc_id,
            "the highest pressure is not above the lowest one.",
            "The make-up pump has to stop above the pressure where it starts.",
        )
    return 1.0 - v["low_pressure"] / v["high_pressure"]


def _formula(v, ctx):
    diaphragm = v["device"] == "diaphragm"
    factor = _pressure_factor(CALC_ID, v) if diaphragm else 1.0
    out = {"pressure_factor": factor if diaphragm else 1.0}
    if v["system"] == "no_phase_change":
        if v["system_volume"] is None or v["cold_density"] is None or v["warm_density"] is None:
            raise missing(
                CALC_ID,
                "a store with no phase change needs the volume of the system and both densities.",
                "Give the volume and the densities at the lowest and the highest temperature.",
            )
        if v["cold_density"] <= v["warm_density"]:
            raise scope_error(
                CALC_ID,
                "the solution at the lowest temperature is not denser than at the highest one.",
                "Swap the two densities.",
            )
        gain = v["system_volume"] * (v["cold_density"] / v["warm_density"] - 1.0)
        volume = v["margin"] * gain / factor if diaphragm else gain
        out["expansion"] = gain
        out["expansion_share"] = gain / v["system_volume"]
    else:
        if v["capsule_volume"] is None or v["capsules"] is None:
            raise missing(
                CALC_ID, "a store with phase change needs the volume of one capsule and their number.", "Give both."
            )
        total = v["capsules"] * v["capsule_volume"]
        volume = 1.2 * 0.09 * total / factor if diaphragm else 0.09 * total
        out["capsule_total"] = total
        out["expansion"] = 0.09 * total
        if v["system_volume"] is not None:
            out["expansion_share"] = 0.09 * total / v["system_volume"]
    out["volume"] = volume
    out["tank_volume"] = volume
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Expansion device of an ice storage system: volume of the solution that expands (JGJ 158)",
        version="1.0.0",
        summary=(
            "Useful volume of the expansion tank or vessel of the secondary refrigerant of an ice storage system "
            "after clause 3.3.27 of JGJ 158, for a system with no phase change and for one with capsules, with a "
            "diaphragm vessel or an open tank."
        ),
        keywords=(
            "expansion tank ice storage",
            "secondary refrigerant expansion",
            "diaphragm expansion vessel",
            "open expansion tank",
            "capsule ice storage expansion",
            "膨胀罐容积",
            "蓄冰系统膨胀量",
            "载冷剂膨胀",
            "隔膜膨胀罐",
            "开式膨胀水箱",
        ),
        inputs=(
            Param(
                "system",
                "no_phase_change: a coil type store where the solution only changes temperature. phase_change: a capsule store, where the water in the capsules freezes.",
                kind="choice",
                choices=("no_phase_change", "phase_change"),
                default="no_phase_change",
                default_reason="a coil type store",
            ),
            Param(
                "device",
                "diaphragm: a closed vessel with a diaphragm, under pressure. open_tank: an open tank at the top of the system.",
                kind="choice",
                choices=("diaphragm", "open_tank"),
                default="diaphragm",
                default_reason="the closed vessel the standard prefers",
            ),
            Param(
                "system_volume",
                "Volume of the secondary refrigerant in the system, for a store with no phase change.",
                unit="m**3",
                symbol="V_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
                required=False,
            ),
            Param(
                "cold_density",
                "Density of the secondary refrigerant at the lowest temperature.",
                unit="kg/m**3",
                symbol="ρ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
                required=False,
            ),
            Param(
                "warm_density",
                "Density of the secondary refrigerant at the highest temperature.",
                unit="kg/m**3",
                symbol="ρ_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
                required=False,
            ),
            Param(
                "capsule_volume",
                "Volume of one capsule of the store, for a store with phase change.",
                unit="m**3",
                symbol="V_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                required=False,
            ),
            Param(
                "capsules",
                "Number of capsules in the store.",
                symbol="n",
                hard_min=1.0,
                hard_max=2000000.0,
                whole=True,
                required=False,
            ),
            Param(
                "margin",
                "Volume factor β of the clause, for the diaphragm vessel of a store with no phase change.",
                unit="1",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                default=1.05,
                default_reason="the 1.05 the clause gives for a diaphragm vessel",
            ),
            Param(
                "low_pressure",
                "Lowest pressure: the static pressure at the highest point of the system plus 35 kPa, which is where the make-up pump starts. Absolute.",
                unit="kPa",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2000.0,
                required=False,
            ),
            Param(
                "high_pressure",
                "Highest working pressure of the system, where the make-up pump stops. Absolute.",
                unit="kPa",
                symbol="P_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2500.0,
                required=False,
            ),
        ),
        outputs=(
            Output("volume", "Useful volume of the expansion device.", "m**3", "V"),
            Output("expansion", "Volume the solution gains between the two temperatures.", "m**3", "ΔV"),
            Output("expansion_share", "That volume over the volume of the system.", "1", "e"),
            Output("pressure_factor", "Factor 1 − P_1/P_2 of a diaphragm vessel.", "1", "f_p"),
            Output("capsule_total", "Volume of all the capsules.", "m**3", "V_n"),
            Output(
                "tank_volume",
                "Volume of the whole vessel, with the usual rule that the useful volume is what the formula gives.",
                "m**3",
                "V_t",
            ),
        ),
        formulas=(
            "no phase change, diaphragm vessel: V = β·V_s·(ρ_1/ρ_2 − 1)/(1 − P_1/P_2)",
            "no phase change, open tank: V = V_s·(ρ_1/ρ_2 − 1)",
            "phase change, diaphragm vessel: V = 1.2·0.09·n·V_c/(1 − P_1/P_2)",
            "phase change, open tank: V = 0.09·n·V_c",
        ),
        assumptions=(
            (
                "The water in a capsule gains about 9 % of its volume when it freezes, which is the 0.09 of the "
                "clause, and the 1.2 is the margin the clause puts on the system."
            ),
            "The system is closed and the pressure is held by a make-up pump between the two pressures.",
            "The density of the solution follows its temperature alone, at the concentration in use.",
        ),
        limitations=(
            (
                "The formulas of the clause are for the secondary refrigerant of an ice storage system, whose "
                "expansion is far larger than that of a chilled water system. Do not use them for ordinary chilled "
                "water; for that use the expansion calculations of the S group."
            ),
            (
                "The volume is the useful volume. A diaphragm vessel is chosen with its nominal volume, which is "
                "larger, and the pressures have to be absolute."
            ),
            (
                "The expansion of the solution of a store with phase change is left out of the capsule formula: the "
                "clause counts the ice alone."
            ),
            (
                "The densities belong to the concentration of the solution, which the annex of the standard gives. A "
                "wrong concentration moves the volume more than the choice of the vessel."
            ),
        ),
        sources=(JGJ_158_SYSTEM,),
        related=(
            "mechanical/N-8401",
            "mechanical/N-8403",
            "mechanical/S-5001",
            "mechanical/N-7201",
        ),
        formula=_formula,
    )
)
