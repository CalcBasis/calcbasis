"""mechanical/Q-2206 — slurry pumps in series: casing pressures."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SLURRY_TRAIN, G

CALC_ID = "mechanical/Q-2206"


def _formula(v, ctx):
    slurry, water = v["slurry_density"] * G / 1000.0, v["water_density"] * G / 1000.0  # kPa/m
    head, before = v["head_ratio"] * v["water_head"], v["suction_pressure"]
    rise, between_pumps = v["height_between"], v["height_between"] + v["loss_between"]

    def behind(count, weight, one, step):
        return before + weight * (count * one - (count - 1.0) * step)

    count = v["pumps"]
    # the pressure along the train rises or falls evenly, so the first or the last pump carries the most
    out = {
        "first_pressure": behind(1.0, slurry, head, between_pumps),
        "last_pressure": behind(count, slurry, head, between_pumps),
        "water_pressure": behind(count, water, v["water_head"], between_pumps),
    }
    loads = [(slurry, head, between_pumps), (water, v["water_head"], between_pumps)]
    if v["shutoff_head"] is not None:
        if v["shutoff_head"] < v["water_head"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the head at zero flow is below the duty head.",
                hint="Check the pump curve.",
            )
        out["closed_pressure"] = behind(count, slurry, v["shutoff_head"], rise)
        loads.append((slurry, v["shutoff_head"], rise))
    if head < between_pumps and count > 1.0:
        ctx.warn(
            "falling_pressure", "Each pump gives less head than the way to the next one takes: use shorter distances."
        )
    largest = max(behind(n, *load) for load in loads for n in (1.0, count))
    out["largest_pressure"] = largest
    if v["allowed_pressure"] is not None:
        out["pressure_use"] = largest / v["allowed_pressure"]
        if largest > v["allowed_pressure"] * (1.0 + 1e-12):
            ctx.warn("casing_overload", "The last casing carries more than allowed: space the pumps along the line.")
        limits = []
        for weight, one, step in loads:
            if behind(1.0, weight, one, step) > v["allowed_pressure"] * (1.0 + 1e-12):
                limits.append(0.0)
            elif one > step:
                limits.append((v["allowed_pressure"] - before - weight * step) / (weight * (one - step)))
        if limits and min(limits) < 1e6:
            out["allowed_pumps"] = math.floor(min(limits) + 1e-9)
    if (v["flow"] is None) != (v["efficiency"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the power needs flow and efficiency.", hint="Give both.")
    if v["flow"] is not None:
        out["shaft_power"] = slurry * v["flow"] / 3600.0 * head / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slurry pumps in series: casing pressures",
        version="1.0.0",
        summary="Pressure at the outlet of the first and the last of several equal pumps in series, on slurry, on water and against a closed valve, the number of pumps that the casing allows at one place, and the shaft power of each pump.",
        keywords=(
            "slurry pumps in series",
            "casing pressure",
            "booster pump train",
            "multistage slurry pumping",
            "渣浆泵串联",
            "浆体泵",
            "壳体承压",
            "多级串联",
        ),
        inputs=(
            Param("pumps", "Number of equal pumps in series.", symbol="z", hard_min=1.0, whole=True, hard_max=100.0),
            Param(
                "water_head",
                "Head of one pump on water at the duty flow.",
                unit="m",
                symbol="H_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_ratio",
                "Head on slurry over head on water.",
                symbol="R_H",
                required=False,
                default=1.0,
                default_reason="no loss of head by the solids",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "slurry_density",
                "Density of the slurry.",
                unit="kg/m**3",
                symbol="ρ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_density",
                "Density of water.",
                unit="kg/m**3",
                symbol="ρ_w",
                required=False,
                default=998.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Gauge pressure before the first pump.",
                unit="kPa",
                symbol="p_s",
                required=False,
                default=0.0,
                default_reason="atmospheric sump",
            ),
            Param(
                "height_between",
                "Height from one pump to the next.",
                unit="m",
                symbol="z_p",
                required=False,
                default=0.0,
                default_reason="all pumps at one level",
            ),
            Param(
                "loss_between",
                "Head lost in the pipe from one pump to the next, in metres of the liquid.",
                unit="m",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="short pipes",
                hard_min=0.0,
            ),
            Param(
                "shutoff_head",
                "Head of one pump on water at zero flow.",
                unit="m",
                symbol="H_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_pressure",
                "Gauge pressure allowed in the casing.",
                unit="kPa",
                symbol="p_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow", "Duty flow.", unit="m**3/h", symbol="Q", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "efficiency",
                "Efficiency of the pump on slurry.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("first_pressure", "Gauge pressure behind the first pump, on slurry.", "kPa", "p_1"),
            Output("last_pressure", "Gauge pressure behind the last pump, on slurry.", "kPa", "p_n"),
            Output("water_pressure", "Gauge pressure behind the last pump, on water.", "kPa", "p_w"),
            Output(
                "closed_pressure", "Gauge pressure in the last pump against a closed valve, on slurry.", "kPa", "p_c"
            ),
            Output("largest_pressure", "Largest of these pressures.", "kPa", "p_max"),
            Output("pressure_use", "Largest pressure over the allowed one.", "1", "y"),
            Output("allowed_pumps", "Number of pumps that the casing allows.", "1", "z_z"),
            Output("shaft_power", "Shaft power of one pump.", "kW", "P"),
        ),
        formulas=(
            "H_m = R_H·H_w, p_1 = p_s + ρ_m·g·H_m",
            "p_n = p_s + ρ_m·g·[z·H_m − (z − 1)·(z_p + h_f)]",
            "p_c = p_s + ρ_m·g·[z·H_0 − (z − 1)·z_p]",
            "P = ρ_m·g·Q·H_m/η",
        ),
        assumptions=(
            "All pumps are equal and pass the same flow.",
            "At a closed valve the pipe still holds slurry and the pumps give their head on water, which is on the safe side.",
        ),
        limitations=(
            "Water hammer after a trip comes on top.",
            "The seal water must have more pressure than the casing of its pump.",
            "The head ratio depends on size, share and density of the solids; take it from tests or the maker.",
        ),
        sources=(SLURRY_TRAIN,),
        related=(
            "mechanical/P-327",
            "mechanical/Q-2008",
            "mechanical/Q-2011",
        ),
        formula=_formula,
    )
)
