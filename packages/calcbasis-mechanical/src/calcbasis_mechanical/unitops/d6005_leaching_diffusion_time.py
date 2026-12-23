"""mechanical/D-6005 — leaching time when diffusion inside the solid sets the pace."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DIFFUSION, bisect, one_of, positive, scope_error, share
from .d4006_diffusion_drying import moisture_left

CALC_ID = "mechanical/D-6005"


def _formula(v, ctx):
    shape, half = v["shape"], 0.5 * v["particle_size"] / 1000.0
    pace = v["diffusivity"] / half**2  # 1/s
    if one_of(CALC_ID, v, ("wanted_share", "time")) == "wanted_share":
        got = v["wanted_share"]
        if not 1e-4 <= got <= 0.9999:
            raise scope_error(CALC_ID, "the share must lie between 0.01 and 99.99 %.", "Ask for a share in this range.")
        fourier = bisect(lambda f: 1.0 - got - moisture_left(shape, f), 0.0, 10.0)
        time = fourier / pace / 3600.0
    else:
        time = v["time"]
        fourier = pace * time * 3600.0
        got = 1.0 - moisture_left(shape, fourier)
    half_way = bisect(lambda f: 0.5 - moisture_left(shape, f), 0.0, 10.0) / pace / 3600.0
    return {
        "leaching_time": time,
        "extracted_share": got,
        "fourier_number": fourier,
        "time_half_size": time / 4.0,
        "size_for_half_time": v["particle_size"] / 2.0**0.5,
        "half_time": half_way,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Leaching time by diffusion in slices, sticks and grains",
        version="1.0.0",
        summary=(
            "Time to leach a wanted share from slices, cylinders or grains when the solute diffuses through the "
            "solid, or the share after a given time, and what cutting the material finer brings."
        ),
        keywords=(
            "leaching diffusion time",
            "extraction from slices",
            "cossette extraction",
            "Fick diffusion extraction",
            "herb extraction time",
            "浸取时间",
            "扩散浸出",
            "切片浸提",
            "甜菜丝",
            "药材提取时间",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the pieces: thin slices, long sticks or grains.",
                kind="choice",
                choices=("slab", "cylinder", "sphere"),
                required=True,
            ),
            positive("particle_size", "Thickness of the slices, or diameter of the sticks or grains.", "mm", "d_p"),
            positive("diffusivity", "Diffusivity of the solute in the solid, from a test.", "m**2/s", "D"),
            share(
                "wanted_share",
                "Share of the soluble matter to be leached. Give this or the time.",
                "y_w",
                required=False,
            ),
            positive("time", "Leaching time.", "hour", "t_g", required=False),
        ),
        outputs=(
            Output("leaching_time", "Leaching time.", "hour", "t"),
            Output("extracted_share", "Share leached.", "1", "y"),
            Output("fourier_number", "Fourier number.", "1", "Fo"),
            Output("time_half_size", "Time for the same share with pieces of half the size.", "hour", "t_2"),
            Output("size_for_half_time", "Size of the pieces that would halve the time.", "mm", "d_2"),
            Output("half_time", "Time for half of the soluble matter.", "hour", "t_50"),
        ),
        formulas=(
            "Fo = 4·D·3600·t/(d_p/1000)²",
            "1 − y = Σ 8/[(2·k − 1)²·π²]·exp[−(2·k − 1)²·π²·Fo/4] (slab)",
            "1 − y = Σ 4/β_k²·exp(−β_k²·Fo), J_0(β_k) = 0 (cylinder)",
            "1 − y = Σ 6/(k²·π²)·exp(−k²·π²·Fo) (sphere)",
            "t_2 = t/4, d_2 = d_p/2^0.5",
        ),
        assumptions=(
            ("The pieces are alike and evenly filled at the start, and both sides of a slice are wetted."),
            ("The liquid is stirred and so plentiful that its solute content stays near zero."),
        ),
        limitations=(
            (
                "Little liquid slows the leaching down and limits the share: add the balance of the stages from "
                "mechanical/D-6001 or mechanical/D-6002."
            ),
            ("Whole plant cells hold the solute back. Heating or grinding that opens them changes the diffusivity."),
        ),
        sources=(DIFFUSION,),
        related=(
            "mechanical/D-4006",
            "mechanical/D-6006",
            "mechanical/D-6001",
        ),
        formula=_formula,
    )
)
