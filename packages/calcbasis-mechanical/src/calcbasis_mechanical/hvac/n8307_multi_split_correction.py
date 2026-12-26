"""mechanical/N-8307 — capacity of a multi split system after the pipe correction."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JGJ_174_SYSTEM

CALC_ID = "mechanical/N-8307"


def _formula(v, ctx):
    capacity, power = v["rated_capacity"], v["rated_power"]
    factors = v["length_factor"] * v["ratio_factor"] * v["defrost_factor"]
    corrected = capacity * factors
    corrected_power = power * v["ratio_factor"] * v["defrost_factor"]
    if corrected_power <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The corrections leave the outdoor unit with no power, which cannot be.",
            hint="Check the correction factors: they are close to one in the tables of the makers.",
        )
    efficiency = corrected / corrected_power
    length = v["pipe_length"]
    out = {
        "corrected_capacity": corrected,
        "corrected_efficiency": efficiency,
        "rated_efficiency": capacity / power,
        "total_factor": factors,
        "meets_efficiency": 1.0 if efficiency >= 2.80 else 0.0,
        "meets_length": 1.0 if length <= 70.0 else 0.0,
    }
    if efficiency < 2.80 and length > 70.0:
        ctx.warn(
            "outside_clause_3_4_2",
            "The full load coefficient of performance is under 2.80 and the equivalent length is over 70 m, so "
            "the system meets neither of the two tests of clause 3.4.2.",
        )
    indoor = v["indoor_capacity"]
    if indoor is not None:
        out["capacity_ratio"] = indoor / capacity
    load = v["design_load"]
    if load is not None:
        out["margin"] = corrected - load
        if out["margin"] < 0.0:
            ctx.warn("short_of_capacity", "The corrected capacity is less than the load the system has to carry.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity a multi split system gives after the pipe, height and load corrections (JGJ 174)",
        version="1.0.0",
        summary=(
            "Capacity a variable refrigerant flow system really gives, after clause 3.4 of JGJ 174 of China: the "
            "capacity of the outdoor unit at the design temperatures is multiplied by the correction factors of "
            "the maker for the length of the refrigerant pipe, the height between the units, the ratio of the "
            "indoor capacity to the outdoor capacity and the defrost, and the standard asks that the full load "
            "coefficient of performance at the longest pipe stay at or above 2.80, with the equivalent length "
            "kept to 70 m where it does not."
        ),
        keywords=(
            "multi split system capacity correction",
            "variable refrigerant flow pipe length",
            "equivalent refrigerant pipe length",
            "capacity ratio of indoor units",
            "full load coefficient of performance",
            "多联机容量修正",
            "变制冷剂流量系统",
            "等效配管长度",
            "室内外机容量比",
            "满负荷性能系数",
        ),
        inputs=(
            Param(
                "rated_capacity",
                "Capacity of the outdoor unit at the design outdoor and indoor temperatures, before the corrections, from the table of the maker.",
                unit="W",
                symbol="Q_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e6,
            ),
            Param(
                "rated_power",
                "Power the outdoor unit takes at those temperatures and that capacity.",
                unit="W",
                symbol="N_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2e6,
            ),
            Param(
                "pipe_length",
                "Equivalent length of the refrigerant pipe from the outdoor unit to the farthest indoor unit, the fittings counted in.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "height_difference",
                "Height of the outdoor unit above the farthest indoor unit. Give it negative where the outdoor unit stands below.",
                unit="m",
                symbol="ΔH",
                hard_min=-200.0,
                hard_max=200.0,
                default=0.0,
                default_reason="the units on one level",
            ),
            Param(
                "length_factor",
                "Correction factor of the maker for that equivalent length and height, at the design condition. Leave it out to take the length alone against the limit of the clause.",
                unit="1",
                symbol="f_L",
                hard_min=0.3,
                hard_max=1.2,
                default=1.0,
                default_reason="no correction, which is what the table gives at the shortest pipe",
            ),
            Param(
                "ratio_factor",
                "Correction factor for the ratio of the indoor capacity to the outdoor capacity.",
                unit="1",
                symbol="f_R",
                hard_min=0.5,
                hard_max=1.3,
                default=1.0,
                default_reason="a ratio of one, where the table needs no correction",
            ),
            Param(
                "defrost_factor",
                "Correction factor for the defrost, which only bears on heating. Clause 3.4.4 asks for it where the outdoor unit has to defrost.",
                unit="1",
                symbol="f_D",
                hard_min=0.5,
                hard_max=1.0,
                default=1.0,
                default_reason="cooling, or heating with no defrost",
            ),
            Param(
                "indoor_capacity",
                "Capacity of all the indoor units added up, to work the ratio out. Leave it out not to work it out.",
                unit="W",
                symbol="Q_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e6,
                required=False,
            ),
            Param(
                "design_load",
                "Cooling or heating load the system has to carry. Leave it out not to compare.",
                unit="W",
                symbol="Q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e6,
                required=False,
            ),
        ),
        outputs=(
            Output("corrected_capacity", "Capacity the system really gives after every correction.", "W", "Q"),
            Output("corrected_efficiency", "Full load coefficient of performance at that capacity.", "1", "COP"),
            Output("rated_efficiency", "Coefficient of performance before the corrections.", "1", "COP_0"),
            Output("capacity_ratio", "Indoor capacity divided by the outdoor capacity.", "1", "R"),
            Output("total_factor", "The correction factors multiplied together.", "1", "f"),
            Output("margin", "Corrected capacity less the load. Below zero the system is short.", "W", "ΔQ"),
            Output(
                "meets_efficiency",
                "1 where the full load coefficient of performance is at or above 2.80, 0 where it is not.",
                "1",
                "m_e",
            ),
            Output(
                "meets_length", "1 where the equivalent length is at or inside 70 m, 0 where it is not.", "1", "m_L"
            ),
        ),
        formulas=(
            "Q = Q_0·f_L·f_R·f_D",
            "COP = Q/(N_0·f_R·f_D)",
            "R = Q_i/Q_0",
            "clause 3.4.2: COP ≥ 2.80 at the longest pipe, or L ≤ 70 m",
        ),
        assumptions=(
            (
                "The correction factors come from the tables of the maker of that machine, which clause 3.4.4 asks "
                "the designer to use."
            ),
            (
                "The power of the outdoor unit moves with the load it carries but not with the length of the pipe, so "
                "the pipe loss shows up as capacity it no longer gives."
            ),
            (
                "The equivalent length already holds the bends, the branch fittings and the height, worked out the "
                "way the maker sets out."
            ),
        ),
        limitations=(
            (
                "The correction factors themselves are the tables of one maker for one machine, which belong to that "
                "maker and are not reproduced here. They have to be read off the table of the machine that is being "
                "used."
            ),
            (
                "Clause 3.4.2 allows either test: a coefficient of performance at or above 2.80 at the longest pipe, "
                "or an equivalent length inside 70 m. Both are reported, and which one the project leans on is the "
                "designer’s choice."
            ),
            (
                "The standard is from 2010. A newer design rule for these systems, such as the energy grades of GB "
                "21454, was not read."
            ),
            (
                "The power is taken as moving with the ratio and the defrost in the same way as the capacity, which "
                "keeps the coefficient of performance of those two corrections unchanged. Where the maker gives a "
                "power correction of its own, it is the one to use."
            ),
            ("This is the capacity at one condition. The seasonal figure of such a system is worked out another way."),
        ),
        sources=(JGJ_174_SYSTEM,),
        related=(
            "mechanical/N-8303",
            "mechanical/N-8306",
            "mechanical/N-8302",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
