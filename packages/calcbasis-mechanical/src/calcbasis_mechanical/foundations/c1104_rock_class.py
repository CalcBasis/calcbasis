"""mechanical/C-1104 — Rock hardness and rock mass integrity (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, positive

CALC_ID = "mechanical/C-1104"


def _formula(v, ctx):
    strength, index = v["rock_strength"], v["integrity_index"]
    mass, block = v["mass_velocity"], v["block_velocity"]
    if index is None and (mass is None or block is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give integrity_index, or both mass_velocity and block_velocity.",
            hint="The index is the square of the P-wave velocity of the rock mass over that of the intact rock.",
        )
    if index is not None and (mass is not None or block is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give integrity_index or the two velocities, not both.",
            hint="Leave one of them out.",
        )
    if index is None:
        index = (mass / block) ** 2
    if index > 1.0 + 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the integrity index is above 1.",
            hint="Waves run slower in the rock mass than in an intact piece. Check the two velocities.",
        )
    hardness = 5.0 - sum(strength > limit * (1.0 + 1e-9) for limit in (5.0, 15.0, 30.0, 60.0))
    if index < 0.15 * (1.0 - 1e-9):
        integrity = 5.0
    else:
        integrity = 4.0 - sum(index > limit * (1.0 + 1e-9) for limit in (0.35, 0.55, 0.75))
    if hardness == 5.0 or integrity == 5.0:
        ctx.warn(
            "very_poor_rock",
            "This rock is extremely soft or extremely broken. Find its capacity with a plate load test (C-1208), not from the strength of rock cores.",
        )
    return {"hardness_class": hardness, "integrity_class": integrity, "integrity_index_used": index}


register(
    Calculation(
        id=CALC_ID,
        name="Rock hardness and rock mass integrity (GB 50007)",
        version="1.0.0",
        summary="Class of a rock by its saturated compressive strength and of the rock mass by its integrity index, from GB 50007-2011, Tables 4.1.3 and 4.1.4.",
        keywords=(
            "hard or soft rock",
            "rock hardness",
            "rock classification",
            "rock hardness",
            "rock mass integrity",
            "integrity index",
            "velocity ratio",
            "saturated uniaxial compressive strength",
            "岩石坚硬程度",
            "岩体完整程度",
            "完整性指数",
            "饱和单轴抗压强度",
            "纵波波速",
            "软岩",
            "极破碎",
            "GB 50007",
        ),
        inputs=(
            positive(
                "rock_strength", "Characteristic compressive strength of saturated rock cores, uniaxial.", "MPa", "f_rk"
            ),
            positive("integrity_index", "Integrity index of the rock mass, when it is known.", "1", "K_v", False),
            positive("mass_velocity", "P-wave velocity in the rock mass, on site.", "m/s", "v_pm", False),
            positive("block_velocity", "P-wave velocity in an intact piece of the same rock.", "m/s", "v_pr", False),
        ),
        outputs=(
            Output(
                "hardness_class",
                "Hardness: 1 hard, 2 fairly hard, 3 fairly soft, 4 soft, 5 extremely soft.",
                "1",
                "K_h",
            ),
            Output(
                "integrity_class",
                "Integrity: 1 intact, 2 fairly intact, 3 fairly broken, 4 broken, 5 extremely broken.",
                "1",
                "K_i",
            ),
            Output("integrity_index_used", "Integrity index behind the class.", "1", "K_v,u"),
        ),
        formulas=(
            "K_v,u = (v_pm/v_pr)², or K_v when given",
            "K_h: limits of f_rk at 60, 30, 15 and 5 MPa",
            "K_i: limits of K_v,u at 0.75, 0.55, 0.35 and 0.15",
        ),
        assumptions=(
            "The cores and the velocities stand for the same rock mass.",
            "A value on a limit goes to the weaker class. For the integrity the table leaves this open, except that only values below 0.15 are extremely broken.",
        ),
        limitations=(
            SCOPE,
            "Without tests, the hammer and the look of the rock decide (Appendix A of the standard).",
            "The class says nothing about joints that dip out of a slope, karst, or rock that softens in water.",
        ),
        sources=(gb50007("4.1.2 to 4.1.4, Tables 4.1.3 and 4.1.4", "Limits of the classes and the integrity index."),),
        related=(
            "mechanical/C-2103",
            "mechanical/C-1208",
            "mechanical/C-2101",
        ),
        formula=_formula,
    )
)
