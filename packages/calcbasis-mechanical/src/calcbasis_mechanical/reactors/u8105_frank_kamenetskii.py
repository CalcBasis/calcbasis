"""mechanical/U-8105 — critical size of a resting reactive material."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, bisect, missing, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-8105"


CRITICAL = {"slab": (0.8784576798, 1.1868425), "cylinder": (2.0, math.log(4.0)), "sphere": (3.3219921, 1.6074565)}


def _formula(v, ctx):
    base = v["reference_temperature"] + ZERO
    ratio = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    limit, centre = CRITICAL[v["shape"]]
    if v["surface_temperature"] is None and v["size"] is None:
        raise missing(CALC_ID, "a size or a temperature is needed.", "Give surface_temperature or size.")

    def log_parameter(kelvin, size):
        heat = math.log(v["heat_rate"]) + ratio * (1.0 / base - 1.0 / kelvin)
        return heat + math.log(ratio * v["density"] * size**2 / (v["conductivity"] * kelvin**2))

    out = {"critical_parameter": limit}
    kelvin = None
    if v["surface_temperature"] is not None:
        kelvin = v["surface_temperature"] + ZERO
        value = log_parameter(kelvin, 1.0)
        if abs(value) > 200.0:
            raise scope_error(CALC_ID, "the temperature is too far from the reference.", "Give a closer heat_rate.")
        out["critical_size"] = 1000.0 * math.sqrt(limit * math.exp(-value))
        if v["size"] is not None:
            out["parameter"] = math.exp(value) * (v["size"] / 1000.0) ** 2
            if out["parameter"] >= limit:
                ctx.warn("runs_away", "The material is larger than the critical size: it runs away.")
    if v["size"] is not None:
        size, top = v["size"] / 1000.0, ratio / 2.0
        if top > 20.0 and log_parameter(20.0, size) < math.log(limit) < log_parameter(top, size):
            found = bisect(lambda x: log_parameter(x, size) - math.log(limit), 20.0, top)
            out["critical_temperature"] = found - ZERO
            kelvin = found if kelvin is None else kelvin
        elif kelvin is None:
            raise scope_error(CALC_ID, "there is no critical temperature in a sensible range.", "Check the inputs.")
    out["centre_rise"] = centre * kelvin**2 / ratio
    if ratio / kelvin < 10.0:
        ctx.warn("flat", "The activation energy is so low that the expansion is inexact.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical size or temperature of a resting reactive material (Frank-Kamenetskii)",
        version="1.0.0",
        summary=(
            "Largest thickness or diameter in which a self-heating solid or thick liquid can be stored at a "
            "temperature without running away, or the critical temperature for a given size, for a slab, a long "
            "cylinder or a sphere."
        ),
        keywords=(
            "Frank-Kamenetskii",
            "critical size self-heating",
            "spontaneous ignition storage",
            "critical radius",
            "hot core storage",
            "bulk solid runaway",
            "弗兰克-卡门涅茨基",
            "临界尺寸",
            "自燃",
            "堆放尺寸",
            "自热",
            "临界半径",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the material.",
                kind="choice",
                choices=("slab", "cylinder", "sphere"),
                default="sphere",
                default_reason="also for compact heaps and drums, on the unsafe side for flat ones",
            ),
            positive("heat_rate", "Heat released per mass at the reference temperature.", "W/kg", "q_0"),
            temperature("reference_temperature", "Temperature of the heat release.", "t_0"),
            positive("activation_energy", "Activation energy of the heat release.", "kJ/mol", "E_a"),
            positive("density", "Bulk density.", "kg/m**3", "ρ"),
            positive("conductivity", "Thermal conductivity.", "W/(m*K)", "λ"),
            temperature(
                "surface_temperature", "Temperature of the surface, for the critical size.", "t_a", required=False
            ),
            positive(
                "size", "Half thickness of the slab or radius, for the critical temperature.", "mm", "R", required=False
            ),
        ),
        outputs=(
            Output("critical_size", "Critical half thickness or radius at the surface temperature.", "mm", "R_c"),
            Output("critical_temperature", "Critical surface temperature for the given size.", "degC", "t_c"),
            Output("parameter", "Parameter δ of the given size at the surface temperature.", "1", "δ"),
            Output("critical_parameter", "Critical value of the parameter.", "1", "δ_c"),
            Output("centre_rise", "Rise at the centre just before the runaway.", "delta_degC", "Δ t_o"),
        ),
        formulas=(
            "q(T) = q_0·exp[(E_a/R)·(1/T_0 − 1/T)]",
            "δ = E_a·ρ·q(T_a)·R²/(λ·R_g·T_a²)",
            "δ = δ_c; δ_c = 0.8785 (slab), 2 (cylinder), 3.3220 (sphere)",
            "Δt_o = y_o·R_g·T_a²/E_a; y_o = 1.1868 (slab), 1.3863 (cylinder), 1.6075 (sphere)",
        ),
        assumptions=(
            (
                "Heat moves by conduction only, the surface has the temperature of the surroundings, and the reactant "
                "is not used up."
            ),
            (
                "The exponent of the Arrhenius equation is expanded at the surface temperature, which is good for "
                "E_a/(R·T) above about 20."
            ),
        ),
        limitations=(
            (
                "Resistance at the surface makes the critical size smaller. Add it if packages stand close together "
                "or in still air."
            ),
            "Solids that take up oxygen from the air depend on its supply too.",
            "Moisture, melting and autocatalysis change the result.",
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            own(
                "Steady conduction with a heat release that grows exponentially",
                "Solved for the three shapes; the critical value is the largest parameter with a steady solution.",
            ),
        ),
        related=(
            "mechanical/U-8104",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
