"""mechanical/R-5102 — Axial force ratio of a concrete wall and its limit (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    gb50011,
    jgj3,
)
from ._wall import (
    GEOMETRY,
    SCOPE_WALL,
    SHORT,
)

CALC_ID = "mechanical/R-5102"


def _formula(v, ctx):
    grade, nine = v["seismic_grade"], v["intensity_9"] == "yes"
    limit = {"one": 0.4 if nine else 0.5, "two": 0.6, "three": 0.6}[grade]
    if v["short_wall"] == "yes":
        limit = min(limit, {"one": 0.45, "two": 0.50, "three": 0.55}[grade])
        limit -= 0.10 if v["straight"] == "yes" else 0.0
    plain = {"one": 0.1 if nine else 0.2, "two": 0.3, "three": 0.3}[grade]
    fc = CONCRETE[v["concrete"]][0]
    area = v["length"] * v["thickness"] + v["flange_area"]
    force = v["load_factor"] * v["force"] * 1000.0
    ratio = force / (fc * area)
    result = {
        "axial_ratio": ratio,
        "limit": limit,
        "utilization": 100.0 * ratio / limit,
        "largest_force": limit * fc * area / v["load_factor"] / 1000.0,
        "needed_area": force / (limit * fc),
        "plain_end_limit": plain,
        "confined_ends": 1.0 if ratio > plain else 0.0,
    }
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn("above_limit", "The wall is pressed too hard for its grade.")
    if v["length"] <= 4.0 * v["thickness"]:
        ctx.warn(
            "design_as_column",
            "This wall is at most four times as long as thick. 7.1.7 asks for a design as a column (mechanical/R-4304).",
        )
    elif v["short_wall"] == "no" and v["thickness"] <= 300.0 and v["length"] <= 8.0 * v["thickness"]:
        ctx.warn(
            "short_wall", "This looks like a short wall (7.1.8). Set short_wall to yes if all its legs are like this."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Axial force ratio of a concrete wall and its limit (JGJ 3)",
        version="1.0.0",
        summary="Axial force ratio of a concrete shear wall under gravity, its limit by seismic grade, also for short walls, and whether the ends need confinement, to JGJ 3, 7.2.2, 7.2.13 and 7.2.14.",
        keywords=(
            "axial force ratio",
            "axial load ratio",
            "shear wall",
            "short wall",
            "轴压比",
            "剪力墙轴压比限值",
            "墙肢轴压比",
            "短肢剪力墙",
            "JGJ 3",
        ),
        inputs=(
            positive(
                "force",
                "Axial force from gravity, without a load factor: the dead load and the part of the live load that counts in an earthquake.",
                "kN",
                "N_G",
            ),
            Param(
                "load_factor",
                "Load factor on it.",
                unit="1",
                symbol="γ_G",
                default=1.2,
                default_reason="the value that the explanation of GB/T 50011, 6.4.2 names",
                hard_min=1.0,
                hard_max=1.5,
            ),
            *GEOMETRY,
            zero("flange_area", "Area of the flanges beside the wall itself.", "mm**2", "A_f", "a straight wall"),
            CONCRETE_GRADE,
            Param("seismic_grade", "Seismic grade of the wall.", kind="choice", choices=("one", "two", "three")),
            Param(
                "intensity_9",
                "yes: the site has intensity 9.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most places have less",
            ),
            SHORT,
            Param(
                "straight",
                "yes: a free wall with a plain rectangular section, without a flange or a column at its ends.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most walls meet others at their ends",
            ),
        ),
        outputs=(
            Output("axial_ratio", "Axial force ratio.", "1", "μ_N"),
            Output("limit", "Largest ratio.", "1", "μ_l"),
            Output("utilization", "Ratio over limit.", "percent", "η"),
            Output("largest_force", "Gravity force at the limit, without the load factor.", "kN", "N_l"),
            Output("needed_area", "Area of the wall that meets the limit.", "mm**2", "A_n"),
            Output("plain_end_limit", "Up to this ratio at the foot, ordinary ends are enough.", "1", "μ_p"),
            Output(
                "confined_ends",
                "1 if the ends in the bottom zone need confinement (mechanical/R-5103), 0 if mechanical/R-5104 is enough.",
                "1",
                "k_e",
            ),
        ),
        formulas=(
            "μ_N = γ_G·N_G/(f_c·A), A = b_w·h_w + A_f, η = μ_N/μ_l",
            "μ_l = 0.5 for grade one, 0.4 at intensity 9, 0.6 for two and three",
            "short walls: μ_l = 0.45, 0.50, 0.55 for one, two, three, 0.1 less for a straight one",
            "N_l = μ_l·f_c·A/γ_G, A_n = γ_G·N_G/(μ_l·f_c)",
            "μ_p = 0.2 for grade one, 0.1 at intensity 9, 0.3 for two and three; k_e = 1 for μ_N > μ_p",
        ),
        assumptions=("The axial force spreads evenly over the section.",),
        limitations=(
            SCOPE_WALL,
            "Grade four has no limit in JGJ 3.",
            "GB 55002-2021 uses a load factor of 1.3 for gravity in earthquake combinations. Enter it if your project wants the safer value.",
            "Walls on transfer storeys need confined ends at any ratio.",
        ),
        sources=(
            jgj3("7.2.2, 7.2.13, 7.2.14, 7.1.7, 7.1.8", "Limits of the axial force ratio."),
            gb50011("6.4.2", "Load factor in the axial force ratio."),
        ),
        related=(
            "mechanical/R-5103",
            "mechanical/R-5104",
            "mechanical/R-4304",
        ),
        formula=_formula,
    )
)
