"""mechanical/Q-6008 — power of a fan at part load: speed control, inlet vanes or damper."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FAN_PART_LOAD, LOAD_PROFILE, scope_error

CALC_ID = "mechanical/Q-6008"


CURVES = {
    "speed": (0.0015302446, 0.0052080574, 1.1086242, -0.11635563),
    "vane": (0.35071223, 0.30850535, -0.54137364, 0.87198823),
    "damper": (0.37073425, 0.97250253, -0.34240761, 0.0),
}


def _formula(v, ctx):
    full = v["full_power"]
    shares = {name: (lambda x, c=c: c[0] + x * (c[1] + x * (c[2] + x * c[3]))) for name, c in CURVES.items()}
    points = [(r["flow_share"], r["power_share"]) for r in v["own_curve"] or ()]
    if any(b[0] <= a[0] for a, b in zip(points, points[1:], strict=False)):
        raise CalcError("invalid_value", f"{CALC_ID}: the flows of own_curve must rise.", hint="Sort the rows by flow.")
    if points:

        def own(x):
            if not points[0][0] <= x <= points[-1][0]:
                raise scope_error(
                    CALC_ID, f"own_curve does not reach the flow share {x:g}.", "Add points to own_curve."
                )
            for (xa, ya), (xb, yb) in zip(points, points[1:], strict=False):
                if x <= xb:
                    return ya + (yb - ya) * (x - xa) / (xb - xa)
            return points[-1][1]

        shares["own"] = own
    out = {}
    for name, share in shares.items():
        out[f"{name}_share"] = share(v["flow_share"])
        out[f"{name}_power"] = full * out[f"{name}_share"]
        if v["profile"]:
            out[f"{name}_energy"] = full * sum(share(r["flow_share"]) * r["hours"] for r in v["profile"])
    if v["profile"]:
        out["saved_against_vanes"] = out["vane_energy"] - out["speed_energy"]
        out["saved_against_damper"] = out["damper_energy"] - out["speed_energy"]
        if sum(r["hours"] for r in v["profile"]) > 8784.0:
            ctx.warn("long_year", "The profile has more hours than a year.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power of a fan at part load: speed control, inlet vanes or damper",
        version="1.0.0",
        summary="Power of a fan at reduced flow with a variable speed motor, inlet vanes or a discharge damper from the curves of EnergyPlus, or from a curve of your own such as that of variable pitch blades, with the energy of a load profile and the saving of speed control.",
        keywords=(
            "fan part load",
            "variable speed fan",
            "inlet guide vanes",
            "discharge damper",
            "variable pitch fan",
            "fan energy saving",
            "VFD fan",
            "风机部分负荷",
            "风机变频节能",
            "进口导叶",
            "出口挡板",
            "动叶可调",
            "风机耗电量",
        ),
        inputs=(
            Param(
                "full_power",
                "Electric power at full flow.",
                unit="kW",
                symbol="P_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("flow_share", "Flow over the full flow.", symbol="x", hard_min=0.0, hard_max=1.0),
            Param(
                "profile",
                "Load profile for the energy.",
                kind="table",
                fields=(
                    Param("flow_share", "Flow over the full flow.", symbol="x_i", hard_min=0.0, hard_max=1.0),
                    Param("hours", "Hours at this flow.", unit="hour", symbol="t_i", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=40,
                required=False,
            ),
            Param(
                "own_curve",
                "Your own control: points of flow and power as shares of the full values, with rising flow.",
                kind="table",
                fields=(
                    Param("flow_share", "Flow over the full flow.", symbol="x_j", hard_min=0.0, hard_max=1.0),
                    Param("power_share", "Power over the full power.", symbol="y_j", hard_min=0.0),
                ),
                min_rows=2,
                max_rows=20,
                required=False,
            ),
        ),
        outputs=(
            Output("speed_share", "Share of the full power with a variable speed motor.", "1", "y_s"),
            Output("vane_share", "The same with inlet vanes.", "1", "y_v"),
            Output("damper_share", "The same with a discharge damper.", "1", "y_d"),
            Output("own_share", "The same with your own curve.", "1", "y_o"),
            Output("speed_power", "Power with a variable speed motor.", "kW", "P_s"),
            Output("vane_power", "Power with inlet vanes.", "kW", "P_v"),
            Output("damper_power", "Power with a discharge damper.", "kW", "P_d"),
            Output("own_power", "Power with your own curve.", "kW", "P_o"),
            Output("speed_energy", "Energy of the profile with a variable speed motor.", "kWh", "E_s"),
            Output("vane_energy", "The same with inlet vanes.", "kWh", "E_v"),
            Output("damper_energy", "The same with a discharge damper.", "kWh", "E_d"),
            Output("own_energy", "The same with your own curve.", "kWh", "E_o"),
            Output("saved_against_vanes", "Energy that speed control saves against inlet vanes.", "kWh", "S_v"),
            Output("saved_against_damper", "Energy that speed control saves against a damper.", "kWh", "S_d"),
        ),
        formulas=(
            "y_v = 0.35071223 + 0.30850535·x − 0.54137364·x² + 0.87198823·x³",
            "y_d = 0.37073425 + 0.97250253·x − 0.34240761·x²",
            "y_s = 0.0015302446 + 0.0052080574·x + 1.1086242·x² − 0.11635563·x³",
            "P = y·P_0, E = P_0·Σ y(x_i)·t_i",
        ),
        assumptions=(
            "The duct system has no fixed pressure: with less flow the fan needs less pressure, as in the curves of the source.",
            "The flow stays above zero while the fan runs; a stopped fan needs no hours in the profile.",
        ),
        limitations=(
            "Average curves for ventilation fans in building simulation. A given fan can differ much: use the data of the maker as own_curve where they are known.",
            "With a set pressure held in the duct, speed control saves less than this.",
        ),
        sources=(
            FAN_PART_LOAD,
            LOAD_PROFILE,
        ),
        related=(
            "mechanical/Q-1105",
            "mechanical/Q-6005",
            "mechanical/Q-9106",
            "mechanical/Q-1108",
        ),
        formula=_formula,
    )
)
