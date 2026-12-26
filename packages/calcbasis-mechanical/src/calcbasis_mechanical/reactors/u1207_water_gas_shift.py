"""mechanical/U-1207 — equilibrium of the water-gas shift."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ZERO, bisect, nonnegative, temperature
from ._equilibrium import Equilibrium
from ._thermo import LOW, NASA, check_temperature, enthalpy, log_equilibrium

CALC_ID = "mechanical/U-1207"


REACTION = ((1, "CO", -1.0), (2, "H2O", -1.0), (3, "CO2", 1.0), (4, "H2", 1.0))


def _formula(v, ctx):
    feed = {
        "CO": v["carbon_monoxide"],
        "H2O": v["steam"],
        "CO2": v["carbon_dioxide"],
        "H2": v["hydrogen"],
        "N2": v["nitrogen"],
        "CH4": v["methane"],
    }
    t0 = v["inlet_temperature"] + ZERO
    check_temperature(CALC_ID, t0)
    if feed["CO"] <= 0.0 or feed["H2O"] <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the feed needs carbon monoxide and steam.", hint="Give both.")
    change = {n: c for _, n, c in REACTION}
    balance = Equilibrium(
        CALC_ID,
        [change[n] for n in ("CO", "H2O", "CO2", "H2")],
        [feed[n] for n in ("CO", "H2O", "CO2", "H2")],
        1.0,
        True,
    )

    def after(extent):
        return {n: max(f + change.get(n, 0.0) * extent, 0.0) for n, f in feed.items()}

    def extent_at(t):
        return balance.extent(log_equilibrium(REACTION, t + v["approach"]))

    def total(flows, t):
        return sum(f * enthalpy(n, t) for n, f in flows.items())

    if v["mode"] == "isothermal":
        t1 = t0
    else:
        # A higher outlet temperature takes more heat and leaves less conversion, so the balance has one root.
        t1 = bisect(lambda t: total(after(extent_at(t)), t) - total(feed, t0), LOW, 3000.0)
    extent = extent_at(t1)
    flows = after(extent)
    dry = sum(f for n, f in flows.items() if n != "H2O")
    out = {
        "outlet_temperature": t1 - ZERO,
        "conversion": extent / feed["CO"],
        "equilibrium_constant": math.exp(log_equilibrium(REACTION, t1 + v["approach"])),
        "co_dry": flows["CO"] / dry,
        "steam_ratio": feed["H2O"] / feed["CO"],
        "hydrogen_out": flows["H2"],
        "co_out": flows["CO"],
        "steam_out": flows["H2O"],
        "co2_out": flows["CO2"],
    }
    if v["mode"] == "isothermal":
        out["heat_removed"] = (total(feed, t0) - total(flows, t0)) / 3600.0
    if extent < -1e-9 * feed["CO"]:
        ctx.warn("runs_backwards", "The feed lies beyond the equilibrium: carbon monoxide is formed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water-gas shift: equilibrium composition and outlet temperature",
        version="1.0.0",
        summary=(
            "Outlet composition, conversion of carbon monoxide and outlet temperature of a shift converter at "
            "equilibrium or with an approach to equilibrium, adiabatic or at constant temperature, from the NASA "
            "Glenn data."
        ),
        keywords=(
            "water-gas shift",
            "shift converter",
            "CO conversion",
            "steam to CO ratio",
            "approach to equilibrium temperature",
            "hydrogen production shift reactor",
            "水煤气变换",
            "变换炉",
            "CO变换率",
            "汽气比",
            "平衡温距",
            "制氢",
        ),
        inputs=(
            nonnegative("carbon_monoxide", "Carbon monoxide in the feed.", "kmol/h", "F_CO"),
            nonnegative("steam", "Steam in the feed.", "kmol/h", "F_w"),
            nonnegative(
                "carbon_dioxide",
                "Carbon dioxide in the feed.",
                "kmol/h",
                "F_C",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
            nonnegative(
                "hydrogen",
                "Hydrogen in the feed.",
                "kmol/h",
                "F_H",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
            nonnegative(
                "nitrogen",
                "Nitrogen in the feed.",
                "kmol/h",
                "F_N",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
            nonnegative(
                "methane",
                "Methane in the feed.",
                "kmol/h",
                "F_M",
                required=False,
                default=0.0,
                default_reason="none in the feed",
            ),
            temperature("inlet_temperature", "Inlet temperature.", "t_0"),
            Param(
                "mode",
                "Adiabatic bed, or constant temperature by cooling.",
                kind="choice",
                choices=("adiabatic", "isothermal"),
                default="adiabatic",
                default_reason="usual shift converter",
            ),
            Param(
                "approach",
                "Distance of the outlet from the temperature that belongs to its composition at equilibrium.",
                unit="delta_degC",
                symbol="Δ t_a",
                hard_min=0.0,
                hard_max=300.0,
                required=False,
                default=0.0,
                default_reason="full equilibrium",
            ),
        ),
        outputs=(
            Output("outlet_temperature", "Outlet temperature.", "degC", "t_1"),
            Output("conversion", "Conversion of the carbon monoxide.", "1", "X"),
            Output(
                "equilibrium_constant", "Equilibrium constant at the outlet temperature plus the approach.", "1", "K_w"
            ),
            Output("co_dry", "Carbon monoxide in the dry gas at the outlet.", "1", "y_CO"),
            Output("steam_ratio", "Steam per carbon monoxide in the feed.", "1", "r_w"),
            Output("hydrogen_out", "Hydrogen at the outlet.", "kmol/h", "F_H1"),
            Output("co_out", "Carbon monoxide at the outlet.", "kmol/h", "F_CO1"),
            Output("steam_out", "Steam at the outlet.", "kmol/h", "F_w1"),
            Output("co2_out", "Carbon dioxide at the outlet.", "kmol/h", "F_C1"),
            Output("heat_removed", "Heat to be removed at constant temperature.", "kW", "Q"),
        ),
        formulas=(
            "CO + H2O ⇌ CO2 + H2: (F_C + ξ)·(F_H + ξ) = K_w·(F_CO − ξ)·(F_w − ξ)",
            "K_w = exp[−ΣνG_i/(R·T)] at T = T_1 + Δt_a",
            "adiabatic: ΣF_i0·H_i(T_0) = ΣF_i·H_i(T_1)",
            "X = ξ/F_CO, y_CO = (F_CO − ξ)/Σ(dry gases)",
        ),
        assumptions=(
            "Ideal gases: heat capacity, enthalpy and entropy of each gas do not depend on the pressure.",
            "Only the shift reaction runs; methane and nitrogen take no part.",
        ),
        limitations=(
            (
                "The pressure does not matter for the equilibrium of an ideal gas, because the number of moles stays "
                "the same."
            ),
            (
                "Catalysts have a lowest and a highest temperature, and too little steam lets carbon or methane form: "
                "follow the catalyst supplier."
            ),
        ),
        sources=(NASA,),
        related=(
            "mechanical/U-1201",
            "mechanical/U-1203",
            "mechanical/U-1105",
            "mechanical/U-5103",
        ),
        formula=_formula,
    )
)
