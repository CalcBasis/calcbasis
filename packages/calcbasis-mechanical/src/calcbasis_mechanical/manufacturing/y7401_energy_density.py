"""mechanical/Y-7401 — energy density and build rate of laser powder bed fusion."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ENERGY, need

CALC_ID = "mechanical/Y-7401"


def _formula(v, ctx):
    hatch, layer = v["hatch_distance"] / 1000.0, v["layer_thickness"] / 1000.0
    line = v["laser_power"] / v["scan_speed"]
    energy = line / (hatch * layer)
    share = overlap = 0.0
    if v["density"] is not None or v["melting_heat"] is not None:
        need(CALC_ID, v, ("density", "melting_heat"), "the share of the melting heat")
        share = 100.0 * v["density"] * v["melting_heat"] / 1000.0 / energy
        if share > 100.0:
            ctx.warn("not_enough_energy", "The laser gives less energy than the powder needs to melt.")
    if v["spot_diameter"] is not None:
        overlap = v["spot_diameter"] / v["hatch_distance"]
    return {
        "volume_energy": energy,
        "area_energy": line / hatch,
        "line_energy": line,
        "build_rate": 3.6 * v["lasers"] * v["scan_speed"] * hatch * layer,
        "melting_share": share,
        "overlap": overlap,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Energy density and build rate of laser powder bed fusion",
        version="1.0.0",
        summary="Energy per volume, per area and per length from laser power, scan speed, hatch distance and layer thickness, the build rate, and the share of the energy that is needed to melt the powder.",
        keywords=(
            "energy density",
            "laser powder bed fusion",
            "selective laser melting",
            "hatch distance",
            "build rate",
            "体能量密度",
            "激光选区熔化",
            "扫描间距",
            "成形速率",
            "3D打印",
        ),
        inputs=(
            Param("laser_power", "Power of one laser.", unit="W", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param("scan_speed", "Scan speed.", unit="mm/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hatch_distance",
                "Distance of the scan lines.",
                unit="um",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "layer_thickness", "Thickness of a layer.", unit="um", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "lasers",
                "Lasers that work at the same time.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one laser",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spot_diameter",
                "Diameter of the laser spot.",
                unit="um",
                symbol="d_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the solid metal.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "melting_heat",
                "Heat to bring one kilogram from bed to melt.",
                unit="kJ/kg",
                symbol="Δh",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume_energy", "Energy per volume.", "J/mm**3", "E_v"),
            Output("area_energy", "Energy per area.", "J/mm**2", "E_a"),
            Output("line_energy", "Energy per length.", "J/mm", "E_l"),
            Output("build_rate", "Volume scanned per hour, all lasers.", "cm**3/hour", "B"),
            Output("melting_share", "Heat to melt over laser energy; zero without density and heat.", "percent", "x_m"),
            Output("overlap", "Spot over hatch distance; zero without a spot.", "1", "o"),
        ),
        formulas=(
            "E_v = P/(v·h·t)",
            "E_a = P/(v·h), E_l = P/v",
            "B = n·v·h·t, x_m = ρ·Δh/E_v",
        ),
        assumptions=(
            "The laser is on all the time and each point is counted once.",
            "Reflection is not taken off the laser energy.",
        ),
        limitations=(
            "The same energy density can give very different melt pools; use it to compare nearby settings only.",
            "The real build rate is lower because of jumps, contours and layer changes; see mechanical/Y-7402.",
            "Only a part of the laser light is absorbed, so the melting share must stay well below 100 %.",
        ),
        sources=(ENERGY,),
        related=(
            "mechanical/Y-7402",
            "mechanical/Y-7405",
        ),
        formula=_formula,
    )
)
