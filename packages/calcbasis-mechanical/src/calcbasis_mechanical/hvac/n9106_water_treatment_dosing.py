"""mechanical/N-9106 — chemicals a cooling water system needs."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50050_DOSING

CALC_ID = "mechanical/N-9106"


def _formula(v, ctx):
    volume, dose = v["system_volume"], v["dose_concentration"]
    closed = v["system_type"] == "closed"
    losing = v["make_up"] if closed else v["blowdown"] + v["drift"]
    if losing <= 0.0:
        ctx.warn(
            "no_losses_given",
            "No water leaves the system, so the running dose comes out at zero and only the first charge is "
            "worked out.",
        )
    out = {
        "first_charge": volume * dose / 1000.0,
        "running_dose": losing * dose / 1000.0,
        "daily_dose": 24.0 * losing * dose / 1000.0,
    }
    flow = v["circulating_flow"]
    if flow is not None:
        out["biocide_dose"] = flow * v["biocide_concentration"] / 1000.0
    make_up_alkalinity, control_alkalinity = v["make_up_alkalinity"], v["control_alkalinity"]
    if make_up_alkalinity is not None and control_alkalinity is not None:
        make_up = v["make_up"]
        if make_up <= 0.0:
            ctx.warn(
                "no_make_up_for_acid",
                "The acid of clause 3.3.7 is dosed on the make-up water, which was given as zero.",
            )
        acid = (make_up_alkalinity - control_alkalinity / v["cycles"]) * make_up / 1000.0
        if acid < 0.0:
            ctx.warn(
                "no_acid_needed",
                "The make-up water is softer than the value the circulating water is held at, so no acid is "
                "needed to hold the alkalinity down.",
            )
            acid = 0.0
        out["acid_dose"] = acid
        out["acid_daily"] = 24.0 * acid
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scale inhibitor, biocide and sulphuric acid an industrial cooling water system needs (GB/T 50050)",
        version="1.0.0",
        summary=(
            "Chemicals an industrial recirculating cooling system has to be given, after clauses 3.3.5 to 3.3.7 "
            "and 3.5.6 of GB/T 50050: the first charge of the scale and corrosion inhibitor fills the whole water "
            "volume to the concentration of the formulation, the running dose only has to replace what leaves "
            "with the blowdown and the drift of an open system or with the make-up of a closed one, the oxidising "
            "biocide is dosed on the circulating flow, and the sulphuric acid takes the alkalinity of the make-up "
            "down to the value the circulating water is held at."
        ),
        keywords=(
            "dose of a scale and corrosion inhibitor",
            "first charge of water treatment chemicals",
            "oxidising biocide dose",
            "sulphuric acid dose of a cooling system",
            "chlorine dose",
            "阻垢缓蚀剂加药量",
            "首次加药量",
            "氧化型杀生剂加药量",
            "硫酸投加量",
            "循环冷却水加药",
        ),
        inputs=(
            Param(
                "system_type",
                "Kind of system. An indirect open system or a direct system loses chemicals with its blowdown and its drift; a closed system loses them with its make-up.",
                kind="choice",
                choices=["open", "closed"],
                default="open",
                default_reason="the indirect open system of clause 3.3.6",
            ),
            Param(
                "system_volume",
                "Water the whole system holds, which mechanical/N-9105 works out.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "dose_concentration",
                "Concentration of the scale and corrosion inhibitor the formulation is run at.",
                unit="mg/L",
                symbol="g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e4,
            ),
            Param(
                "blowdown",
                "Water bled off the system.",
                unit="m**3/h",
                symbol="Q_b",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no bleed given",
            ),
            Param(
                "drift",
                "Water the tower throws out as drift.",
                unit="m**3/h",
                symbol="Q_w",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no drift given",
            ),
            Param(
                "make_up",
                "Water the system is given, which a closed system loses the chemicals with.",
                unit="m**3/h",
                symbol="Q_m",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no make-up given",
            ),
            Param(
                "circulating_flow",
                "Water the pumps move round the system, which the biocide is dosed on. Leave it out not to work the biocide out.",
                unit="m**3/h",
                symbol="Q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "biocide_concentration",
                "Concentration of the oxidising biocide, as available chlorine. Clause 3.5.6 takes 0.2 mg/L to 0.5 mg/L where it is dosed all the time and 2 mg/L to 4 mg/L where it is shocked in.",
                unit="mg/L",
                symbol="g_o",
                hard_min=0.0,
                hard_max=100.0,
                default=0.5,
                default_reason="the top of the range clause 3.5.6 gives for continuous dosing",
            ),
            Param(
                "make_up_alkalinity",
                "Alkalinity of the make-up water, as calcium carbonate. Leave this and the two below out not to work the acid out.",
                unit="mg/L",
                symbol="M_m",
                hard_min=0.0,
                hard_max=1e4,
                required=False,
            ),
            Param(
                "control_alkalinity",
                "Alkalinity the circulating water is held at, as calcium carbonate, which annex C of the standard gives against the pH.",
                unit="mg/L",
                symbol="M_r",
                hard_min=0.0,
                hard_max=1e4,
                required=False,
            ),
            Param(
                "cycles",
                "Cycles of concentration the system runs at.",
                unit="1",
                symbol="N",
                hard_min=1.01,
                hard_max=20.0,
                default=5.0,
                default_reason="the value clause 3.1.11 asks for",
            ),
        ),
        outputs=(
            Output(
                "first_charge",
                "Scale and corrosion inhibitor the system takes to be filled to its concentration.",
                "kg",
                "G_f",
            ),
            Output(
                "running_dose",
                "Scale and corrosion inhibitor the system takes every hour while it runs.",
                "kg/h",
                "G_r",
            ),
            Output("daily_dose", "The same over a day.", "kg/d", "G_d"),
            Output(
                "biocide_dose", "Oxidising biocide the system takes every hour, as available chlorine.", "kg/h", "G_o"
            ),
            Output("acid_dose", "Sulphuric acid of 98 % the system takes every hour.", "kg/h", "A_c"),
            Output("acid_daily", "The same over a day.", "kg/d", "A_d"),
        ),
        formulas=(
            "G_f = V·g/1000",
            "open system: G_r = (Q_b + Q_w)·g/1000",
            "closed system: G_r = Q_m·g/1000",
            "G_o = Q_r·g_o/1000",
            "A_c = (M_m − M_r/N)·Q_m/1000",
        ),
        assumptions=(
            (
                "The chemicals are mixed through the whole volume, so what leaves with the water leaves at the "
                "concentration of the circulating water."
            ),
            (
                "The inhibitor is not used up by the reactions it takes part in, which is what lets the running dose "
                "stand for the losses alone."
            ),
            (
                "The acid only has to take the alkalinity the make-up brings in down to the value the circulating "
                "water is held at."
            ),
        ),
        limitations=(
            (
                "The concentration of the formulation and the time it may stay in the system come from a dynamic "
                "simulation test or from a plant that runs on the same water, as clause 3.3.1 says. They are not in "
                "the standard."
            ),
            (
                "The dose is the active formulation. A product that is sold diluted takes more of itself in the same "
                "measure."
            ),
            (
                "The acid of clause 3.3.7 is 98 % sulphuric acid. Another strength takes the dose divided by its own "
                "strength."
            ),
            (
                "A biocide that is not oxidising is dosed on the readings of the microbial monitoring, which clause "
                "3.5.7 leaves to the operator."
            ),
            (
                "Zinc salts in the formulation are held below 2.0 mg/L by clause 3.3.2 and phosphorus free "
                "formulations are preferred, neither of which is checked here."
            ),
        ),
        sources=(GB_50050_DOSING,),
        related=(
            "mechanical/N-9105",
            "mechanical/N-9103",
            "mechanical/N-9108",
            "mechanical/N-9001",
        ),
        formula=_formula,
    )
)
