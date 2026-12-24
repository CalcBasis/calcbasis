"""mechanical/M-1405 — load that a track of a given hardness takes under a cam follower or track roller."""

from __future__ import annotations

import math
from bisect import bisect_right

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1405"
IKO = Source(
    title="IKO Cam Followers: track capacity and track capacity factor",
    publisher="Nippon Thompson (IKO), reprinted by Acomee",
    license_status="method_cited",
    section="Track capacity, table 6",
    url="https://acomee.com.mx/catalogos/catalogosi/IKO%20CAM%20FOLLOWERS.pdf",
    note="Read on 2026-12-23: tensile strength and factors for 20 to 58 HRC. The catalog capacity is for a track of 40 HRC.",
)
RBC = Source(
    title="RBC cam followers and track rollers, technical information: track capacity",
    publisher="RBC Bearings, reprinted by Rodavigo",
    license_status="method_cited",
    url="https://rodavigo.net/catalogos/RBC/06%20Rodillos%20de%20levas%20y%20de%20apoyo/03%20Informaci%C3%B3n%20t%C3%A9cnica.pdf",
    section="Contact stress, example 1",
    note="Read on 2026-12-23: the tensile strength of the track must reach the largest contact stress. RBC gives other factors than "
    "IKO, 1.78 instead of 1.99 at 50 HRC and 2.78 instead of 3.39 at 58 HRC.",
)
HERTZ = Source(
    title="Line contact of a steel cylinder on a steel plane (own arithmetic with the formula of Hertz)",
    license_status="own_derivation",
    note="E = 206 000 MPa and ν = 0.3 for both bodies.",
)
HARDNESS = (20.0, 25.0, 30.0, 35.0, 38.0, 40.0, 42.0, 44.0, 46.0, 48.0, 50.0, 52.0, 54.0, 56.0, 58.0)
STRENGTH = (
    760.0,
    840.0,
    950.0,
    1080.0,
    1180.0,
    1250.0,
    1340.0,
    1435.0,
    1530.0,
    1635.0,
    1760.0,
    1880.0,
    2015.0,
    2150.0,
    2290.0,
)
FACTORS = {
    "crowned": (0.22, 0.31, 0.45, 0.65, 0.85, 1.0, 1.23, 1.52, 1.85, 2.27, 2.80, 3.46, 4.21, 5.13, 6.26),
    "cylindrical": (0.37, 0.46, 0.58, 0.75, 0.89, 1.0, 1.15, 1.32, 1.51, 1.73, 1.99, 2.29, 2.61, 2.97, 3.39),
}
MODULUS = 206000.0 / (2.0 * (1.0 - 0.3**2))


def interpolate(x: float, xs: tuple[float, ...], ys: tuple[float, ...]) -> float:
    i = min(max(bisect_right(xs, x) - 1, 0), len(xs) - 2)
    return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])


def _formula(v, ctx):
    ring, hardness, load = v["outer_ring"], v["track_hardness"], v["load"]
    factors = FACTORS[ring]
    strength = interpolate(hardness, HARDNESS, STRENGTH)
    factor = interpolate(hardness, HARDNESS, factors)
    out = {"tensile_strength": strength, "capacity_factor": factor}
    if v["track_capacity"] is not None:
        out["allowed_load"] = factor * v["track_capacity"]
        out["load_use"] = load / out["allowed_load"]
        needed = load / v["track_capacity"]
        if needed <= factors[-1]:
            out["needed_hardness"] = max(interpolate(needed, factors, HARDNESS), HARDNESS[0])
        if out["load_use"] > 1.0 + 1e-9:
            ctx.warn("track_overloaded", "The load is above the track capacity at this hardness.")
    if v["contact_length"] is not None:
        if ring == "crowned":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a crowned ring does not touch along its whole width.",
                hint="Leave contact_length out and give track_capacity, or use M-1403 with the crown radius.",
            )
        if v["outer_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: outer_diameter is needed for the contact pressure.",
                hint="Give outer_diameter together with contact_length.",
            )
        radius = v["outer_diameter"] / 2.0
        pressure = math.sqrt(1000.0 * load * MODULUS / (math.pi * radius * v["contact_length"]))
        out["contact_pressure"] = pressure
        out["pressure_use"] = pressure / strength
        out["pressure_load"] = load * (strength / pressure) ** 2
        if pressure <= STRENGTH[-1]:
            out["pressure_hardness"] = max(interpolate(pressure, STRENGTH, HARDNESS), HARDNESS[0])
        if pressure > strength * (1.0 + 1e-9):
            ctx.warn(
                "pressure_high", "The contact pressure is above the tensile strength of the track. It will wear out."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Track capacity of cam followers and track rollers for the hardness of the track",
        version="1.0.0",
        summary="Load that a steel track takes under a cam follower, from its hardness and the catalog capacity at 40 HRC, with the "
        "contact pressure and the hardness that your load needs.",
        keywords=(
            "track capacity",
            "cam follower track hardness",
            "track capacity factor",
            "allowable rolling contact pressure",
            "track roller load on soft track",
            "track load capacity",
            "滚动接触许用压力",
            "滚轮轨道 许用载荷",
            "凸轮随动器 轨道硬度",
            "轨道负荷能力",
            "轨道承载系数",
        ),
        inputs=(
            Param(
                "outer_ring",
                "Shape of the outer ring: crowned rings take tilting, cylindrical ones more load.",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            positive("load", "Radial load on the follower.", "kN", "F"),
            Param(
                "track_hardness",
                "Rockwell C hardness of the track.",
                unit="1",
                symbol="H",
                hard_min=HARDNESS[0],
                hard_max=HARDNESS[-1],
                range_reason="the table runs from 20 to 58 HRC",
            ),
            optional("track_capacity", "Track capacity from the catalog, for a track of 40 HRC.", "kN", "C_40"),
            optional("outer_diameter", "Outside diameter of the outer ring.", "mm", "D"),
            optional("contact_length", "Length on which a cylindrical ring touches the track.", "mm", "l"),
        ),
        outputs=(
            Output("tensile_strength", "Tensile strength of steel with this hardness.", "MPa", "R_m"),
            Output("capacity_factor", "Track capacity factor for this hardness.", "1", "f_H"),
            Output("allowed_load", "Load that the track takes.", "kN", "F_a"),
            Output("load_use", "Load over the load that the track takes.", "1", "u_F"),
            Output("needed_hardness", "Hardness (HRC) at which the track capacity equals the load.", "1", "H_F"),
            Output("contact_pressure", "Largest contact pressure under a cylindrical ring.", "MPa", "p_0"),
            Output("pressure_use", "Contact pressure over the tensile strength of the track.", "1", "u_p"),
            Output("pressure_load", "Load at which the pressure reaches the tensile strength.", "kN", "F_p"),
            Output("pressure_hardness", "Hardness (HRC) whose tensile strength equals the pressure.", "1", "H_p"),
        ),
        formulas=(
            "R_m and f_H from the table for the hardness H, straight lines between the rows",
            "F_a = f_H·C_40, u_F = F/F_a",
            "p_0 = √(F·E*/(π·R·l)), R = D/2, E* = E/(2·(1 − ν²)), E = 206 000 MPa, ν = 0.3",
            "u_p = p_0/R_m, F_p = F·(R_m/p_0)²",
        ),
        assumptions=(
            "Steel ring on a flat steel track. The ring is hardened, so the track is the weaker part.",
            "Many passes: the largest contact pressure stays below the tensile strength of the track.",
        ),
        limitations=(
            "Check the follower itself too: its load ratings and the bending of its stud.",
            "Makers give different factors. RBC allows about a tenth less at 50 HRC and a fifth less at 58 HRC.",
            "A thin hard layer on a soft core can break through. The layer has to reach below the largest shear stress (M-1404).",
        ),
        sources=(IKO, RBC, HERTZ),
        related=("mechanical/M-1402", "mechanical/M-1403", "mechanical/M-1404", "mechanical/M-1406"),
        formula=_formula,
    )
)
