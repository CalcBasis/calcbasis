"""mechanical/Y-1207 — electricity use of machining per part."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import POWER, scope_error

CALC_ID = "mechanical/Y-1207"


def _formula(v, ctx):
    cycle = v["cutting_time"] + v["idle_time"]
    cutting = v["cutting_power"] * v["cutting_time"] / 60.0
    base = v["base_power"] * cycle / 60.0
    energy = base + cutting / (v["drive_efficiency"] / 100.0)
    if energy <= 0.0:
        raise scope_error(CALC_ID, "both powers are zero.", "Give the base power or the cutting power.")
    out = {
        "part_energy": energy,
        "cutting_energy": cutting,
        "base_energy": base,
        "cutting_share": 100.0 * cutting / energy,
        "mean_power": 60.0 * energy / cycle,
        "total_energy": v["parts"] * energy,
    }
    if v["removed_volume"] is not None:
        out["volume_energy"] = 3600.0 * energy / v["removed_volume"]
    if v["energy_price"] is not None:
        out["cost"] = v["energy_price"] * v["parts"] * energy
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electricity use of machining per part",
        version="1.0.1",
        summary="Energy per part from base power, cutting power, drive efficiency and the times of a cycle, with the energy per volume removed, the share that really cuts, and the cost.",
        keywords=(
            "energy per part",
            "electricity use",
            "base load",
            "specific energy",
            "machine tool energy",
            "单件能耗",
            "切削用电",
            "基础功率",
            "比能耗",
        ),
        inputs=(
            Param("cutting_power", "Mean cutting power at the tool.", unit="kW", symbol="P_c", hard_min=0.0),
            Param(
                "cutting_time",
                "Time in the cut per part.",
                unit="min",
                symbol="t_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "base_power",
                "Power of the machine that runs without cutting: control, pumps, spindle idling.",
                unit="kW",
                symbol="P_0",
                hard_min=0.0,
            ),
            Param("idle_time", "Other time per part with the machine on.", unit="min", symbol="t_i", hard_min=0.0),
            Param(
                "drive_efficiency",
                "Efficiency from the mains to the tool.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "removed_volume",
                "Volume removed per part.",
                unit="cm**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("energy_price", "Price of one kilowatt hour.", symbol="k_e", required=False, hard_min=0.0),
            Param(
                "parts",
                "Parts, for the total.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one part",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("part_energy", "Energy per part.", "kW*hour", "E_1"),
            Output("cutting_energy", "Energy of the cut itself per part, at the cutting edge.", "kW*hour", "E_c"),
            Output("base_energy", "Energy of the base load per part.", "kW*hour", "E_0"),
            Output(
                "cutting_share",
                "Energy at the cutting edge over all. The losses of the drive are not part of it.",
                "percent",
                "q",
            ),
            Output("mean_power", "Mean power over the cycle.", "kW", "P_m"),
            Output("total_energy", "Energy of all parts.", "kW*hour", "E_N"),
            Output("volume_energy", "Energy per volume removed.", "kJ/cm**3", "e_V"),
            Output("cost", "Cost of the energy of all parts.", "1", "K"),
        ),
        formulas=(
            "E_1 = P_0·(t_c + t_i) + P_c·t_c/η",
            "q = P_c·t_c/E_1",
            "e_V = E_1/V",
            "K = k_e·N·E_1",
        ),
        assumptions=("Base and cutting power are means over their times.",),
        limitations=(
            "Compressed air, coolant treatment and lighting of the shop come on top.",
            "The peaks when the spindle speeds up are not included.",
        ),
        sources=(POWER,),
        related=(
            "mechanical/Y-1205",
            "mechanical/Y-9103",
        ),
        formula=_formula,
    )
)
