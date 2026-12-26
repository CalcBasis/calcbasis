"""mechanical/N-3301 — particle limit of clean room classes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50073, missing, scope_error

CALC_ID = "mechanical/N-3301"


def _formula(v, ctx):
    base = (0.1 / v["particle_size"]) ** 2.08
    if v["room_class"] is None and v["measured"] is None:
        raise missing(CALC_ID, "nothing to find.", "Give room_class, measured, or both.")
    out = {}
    if v["room_class"] is not None:
        number = v["room_class"]
        if abs(10.0 * number - round(10.0 * number)) > 1e-6:
            raise scope_error(CALC_ID, "classes go in steps of 0.1.", "Round room_class.")
        limit = 10.0**number * base
        if limit < 1.0:
            raise scope_error(
                CALC_ID, "the class allows less than one such particle per m³.", "Take a smaller particle_size."
            )
        if limit < 10.0:
            ctx.warn("few_particles", "So few particles cannot be counted well. Take a smaller particle size.")
        out["limit"] = limit
        out["rounded_limit"] = float(f"{limit:.2e}")
        out["limit_per_litre"] = limit / 1000.0
    if v["measured"] is not None:
        found = math.log10(v["measured"] / base)
        if not 0.0 < found <= 9.0:
            raise scope_error(CALC_ID, f"the class number would be {found:.2f}.", "The classes go up to 9.")
        out["measured_class"] = found
        out["reached_class"] = max(1.0, math.ceil(10.0 * found - 1e-9) / 10.0)
        if "limit" in out:
            out["utilization"] = v["measured"] / out["limit"]
            if out["utilization"] > 1.0 + 1e-9:
                ctx.warn("class_not_met", "The measured concentration is above the limit of the class.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clean room class: limit of airborne particles (GB 50073-2013, ISO 14644-1)",
        version="1.0.0",
        summary=(
            "Largest number of airborne particles per cubic metre of a clean room class for a particle size, and "
            "the class that a measured concentration belongs to, by the formula of GB 50073-2013."
        ),
        keywords=(
            "clean room class",
            "ISO 14644-1",
            "airborne particle concentration",
            "cleanliness class",
            "particle limit",
            "洁净度等级",
            "洁净室",
            "粒子最大允许浓度",
            "悬浮粒子",
            "ISO 5级",
            "百级",
        ),
        inputs=(
            Param(
                "room_class",
                "Class number, in steps of 0.1. ISO 5 was class 100 in the old American standard.",
                symbol="N",
                hard_min=1.0,
                hard_max=9.0,
                required=False,
            ),
            Param(
                "particle_size",
                "Particle size: all particles of this size and larger are counted.",
                unit="um",
                symbol="D",
                hard_min=0.1,
                hard_max=5.0,
            ),
            Param(
                "measured",
                "Measured concentration of particles of this size and larger.",
                unit="1/m**3",
                symbol="C_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("limit", "Largest concentration of the class.", "1/m**3", "C_n"),
            Output("rounded_limit", "The same with three digits, as in the table of the code.", "1/m**3", "C_r"),
            Output("limit_per_litre", "Largest concentration per litre.", "1/L", "C_l"),
            Output("measured_class", "Class number that belongs to the measured concentration.", "1", "N_m"),
            Output("reached_class", "Lowest class in steps of 0.1 that the measured concentration meets.", "1", "N_r"),
            Output("utilization", "Measured concentration over the limit.", "1", "u"),
        ),
        formulas=(
            "C_n = 10^N·(0.1/D)^2.08",
            "C_r = C_n with three digits",
            "C_l = C_n/1000",
            "N_m = lg[C_m/(0.1/D)^2.08]",
            "N_r = N_m, rounded up to 0.1",
            "u = C_m/C_n",
        ),
        assumptions=(
            "0.1 in the formula is in µm. The formula is for sizes of 0.1 to 5 µm.",
            "The class is for a stated state: as built, at rest or in operation.",
        ),
        limitations=(
            (
                "A class is always stated with the particle sizes and the state. When two sizes are checked, the "
                "larger is at least 1.5 times the smaller."
            ),
            (
                "For few particles the measurement needs a large sample. The number of points and the sample volume "
                "follow annex A of the code."
            ),
            (
                "The table of the code leaves out sizes that make no sense for a class, such as 5 µm for the cleanest "
                "classes."
            ),
            "For the air flow of the room use mechanical/N-3302.",
        ),
        sources=(GB_50073,),
        related=(
            "mechanical/N-3302",
            "mechanical/N-3304",
        ),
        formula=_formula,
    )
)
