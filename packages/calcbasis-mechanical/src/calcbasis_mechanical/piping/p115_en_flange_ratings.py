"""mechanical/P-115 — pressure-temperature rating of EN 1092-1 steel flanges."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-115"

EN_1092_1 = Source(
    title="EN 1092-1, Flanges and their joints - Circular flanges for pipes, valves, fittings and accessories, PN "
    "designated - Part 1: Steel flanges: pressure-temperature ratings, as reproduced in the Bosch Industriekessel "
    "planning guide (boiler-planning.com, 'Pipework'), which cites EN 1092-1:2013-04 Tables G.2.2, G.3.2 and "
    "G.4.1, and in Siemens manual 47574-EN for material group 13E0",
    license_status="method_cited",
    note="Groups 3E0, 3E1, 4E0, 12E0 and 15E0 for PN 10 to PN 63 were read from the Bosch planning guide on "
    "2026-12-16; group 13E0 (316L) for PN 16 to PN 100 from the Siemens manual on 2026-12-15. Checks made: within "
    "each group every PN row is in proportion to PN to within rounding; the 15E0 rows for PN 10 to PN 40 agree "
    "digit for digit from 150 to 550 °C with the 1.4571 table in SAMSON data sheet T 8000-2. The carbon steel "
    "groups 3E0 and 3E1 and group 4E0 rest on the one reproduction plus the proportionality check. The standard "
    "itself was not read.",
    url="https://www.boiler-planning.com/tools/steam-systems/pipework.html",
)

ROOM_TEMPERATURE_MAX_C = 50.0
MINIMUM_TEMPERATURE_C = -10.0
_FERRITIC_T = (50, 100, 150, 200, 250, 300, 350, 400, 450, 460, 470, 480, 490, 500, 510, 520, 530)
_AUSTENITIC_T = (50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 560, 570, 580, 590, 600)
_13E0_T = (50, 100, 150, 200, 250, 300, 350, 400)
# group -> temperatures (°C; the first column is "RT", −10 to 50 °C) and, per PN, the allowable pressure in bar
RATINGS_BAR = {
    "3e0": {
        "temperatures": _FERRITIC_T[:9],
        "10": (10.0, 9.2, 8.8, 8.3, 7.6, 6.9, 6.4, 5.9, 3.2),
        "16": (16.0, 14.8, 14.0, 13.3, 12.1, 11.0, 10.2, 9.5, 5.2),
        "25": (25.0, 23.2, 22.0, 20.8, 19.0, 17.2, 16.0, 14.8, 8.2),
        "40": (40.0, 37.1, 35.2, 33.3, 30.4, 27.6, 25.7, 23.8, 13.1),
        "63": (63.0, 58.5, 55.5, 52.5, 48.0, 43.5, 40.5, 37.5, 20.7),
    },
    "3e1": {
        "temperatures": _FERRITIC_T[:9],
        "10": (10.0, 10.0, 10.0, 10.0, 9.7, 8.8, 8.0, 7.3, 4.0),
        "16": (16.0, 16.0, 16.0, 16.0, 15.6, 14.0, 12.9, 11.8, 6.4),
        "25": (25.0, 25.0, 25.0, 25.0, 24.4, 22.0, 20.2, 18.4, 10.1),
        "40": (40.0, 40.0, 40.0, 40.0, 39.0, 35.2, 32.3, 29.5, 16.1),
        "63": (63.0, 63.0, 63.0, 63.0, 61.5, 55.5, 51.0, 46.5, 25.5),
    },
    "4e0": {
        "temperatures": _FERRITIC_T,
        "10": (10.0, 10.0, 10.0, 10.0, 9.7, 8.5, 8.0, 7.4, 6.9, 6.4, 5.9, 5.4, 4.9, 4.4, 3.5, 2.8, 2.2),
        "16": (16.0, 16.0, 16.0, 16.0, 15.6, 13.7, 12.9, 11.9, 11.0, 10.2, 9.4, 8.6, 7.8, 7.0, 5.6, 4.4, 3.5),
        "25": (25.0, 25.0, 25.0, 25.0, 24.4, 21.4, 20.2, 18.6, 17.2, 16.0, 14.7, 13.5, 12.3, 11.0, 8.8, 7.0, 5.5),
        "40": (40.0, 40.0, 40.0, 40.0, 39.0, 34.2, 32.3, 29.9, 27.6, 25.6, 23.6, 21.6, 19.7, 17.7, 14.0, 11.2, 8.9),
        "63": (63.0, 63.0, 63.0, 63.0, 61.5, 54.0, 51.0, 47.1, 43.5, 40.3, 37.2, 34.1, 31.0, 27.9, 22.2, 17.7, 14.1),
    },
    "12e0": {
        "temperatures": _AUSTENITIC_T,
        "10": (10.0, 9.9, 9.3, 8.8, 8.4, 7.9, 7.6, 7.4, 7.2, 7.0, 6.7, 6.1, 5.6, 5.0, 4.5, 4.0),
        "16": (16.0, 15.8, 14.9, 14.1, 13.4, 12.7, 12.2, 11.8, 11.6, 11.3, 10.8, 9.8, 8.9, 8.1, 7.3, 6.5),
        "25": (25.0, 24.7, 23.3, 22.1, 21.0, 19.8, 19.1, 18.5, 18.1, 17.7, 16.9, 15.3, 14.0, 12.7, 11.4, 10.2),
        "40": (40.0, 39.6, 37.3, 35.4, 33.7, 31.8, 30.6, 29.7, 29.0, 28.3, 27.0, 24.5, 22.4, 20.3, 18.2, 16.3),
        "63": (63.0, 62.4, 58.8, 55.8, 53.1, 50.1, 48.3, 46.8, 45.7, 44.7, 42.6, 38.7, 35.4, 32.1, 28.8, 25.8),
    },
    "13e0": {
        "temperatures": _13E0_T,
        "16": (16.0, 14.2, 12.8, 11.7, 10.9, 10.3, 9.9, 9.6),
        "25": (25.0, 22.2, 20.0, 18.3, 17.0, 16.1, 15.4, 15.0),
        "40": (40.0, 35.6, 32.0, 29.3, 27.2, 25.8, 24.7, 24.0),
        "63": (63.0, 56.0, 50.4, 46.2, 42.8, 40.6, 38.9, 37.8),
        "100": (100.0, 88.9, 80.0, 73.3, 68.0, 64.4, 61.8, 60.0),
    },
    "15e0": {
        "temperatures": _AUSTENITIC_T,
        "10": (10.0, 10.0, 9.8, 9.3, 8.8, 8.3, 8.0, 7.8, 7.6, 7.5, 7.4, 7.4, 7.3, 6.7, 6.0, 5.5),
        "16": (16.0, 16.0, 15.6, 14.9, 14.1, 13.3, 12.8, 12.4, 12.2, 12.0, 11.9, 11.8, 11.7, 10.7, 9.7, 8.8),
        "25": (25.0, 25.0, 24.5, 23.3, 22.1, 20.8, 20.1, 19.5, 19.1, 18.8, 18.6, 18.5, 18.3, 16.7, 15.2, 13.8),
        "40": (40.0, 40.0, 39.2, 37.3, 35.4, 33.3, 32.1, 31.2, 30.6, 30.0, 29.9, 29.6, 29.3, 26.8, 24.3, 22.0),
        "63": (63.0, 63.0, 61.8, 58.8, 55.8, 52.5, 50.7, 49.2, 48.3, 47.4, 47.1, 46.6, 46.2, 42.3, 38.4, 34.8),
    },
}  # fmt: skip
GROUPS = tuple(RATINGS_BAR)
PN_VALUES = ("10", "16", "25", "40", "63", "100")


def rating_bar(group: str, pn: str, temp_c: float, calc_id: str = CALC_ID) -> float:
    table = RATINGS_BAR[group]
    if pn not in table:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: PN {pn} is not tabulated for group {group.upper()}. No "
            "result is returned.",
            hint="PN 100 is tabulated only for 13E0; PN 10 is not tabulated for 13E0.",
        )
    temps, values = table["temperatures"], table[pn]
    if temp_c < MINIMUM_TEMPERATURE_C or temp_c > temps[-1]:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {temp_c:g} °C is outside the tabulated range of "
            f"{MINIMUM_TEMPERATURE_C:g} to {temps[-1]:g} °C for group {group.upper()}. No result is returned.",
            hint="Choose a material group rated for the temperature; use below −10 °C needs the conditions of the "
            "standard and is not covered.",
        )
    if temp_c <= temps[0]:
        return values[0]
    for i in range(1, len(temps)):
        if temp_c <= temps[i]:
            t0, t1, p0, p1 = temps[i - 1], temps[i], values[i - 1], values[i]
            return p0 + (p1 - p0) * (temp_c - t0) / (t1 - t0)
    return values[-1]


def _formula(v, ctx):
    group, temp = v["material_group"], v["temperature"]
    if v["pn"] is None and v["design_pressure"] is None:
        raise CalcError(
            "missing_input",
            "Give pn to get its rating, design_pressure to find the lowest adequate PN, or both.",
            hint="For example pn 16, or design_pressure 12 bar.",
        )
    out = {}
    if v["pn"] is not None:
        rated = rating_bar(group, v["pn"], temp)
        out["rated_pressure"] = rated
        if v["design_pressure"] is not None:
            out["pressure_ratio"] = v["design_pressure"] / rated
            if v["design_pressure"] > rated:
                ctx.warn(
                    "pressure_exceeds_rating",
                    f"The design pressure ({v['design_pressure']:g} bar) is above the PN {v['pn']} rating at "
                    f"{temp:g} °C ({rated:.1f} bar).",
                )
    if v["design_pressure"] is not None:
        tabulated = [pn for pn in PN_VALUES if pn in RATINGS_BAR[group]]
        fit = [pn for pn in tabulated if rating_bar(group, pn, temp) >= v["design_pressure"]]
        if fit:
            out["lowest_adequate_pn"] = float(fit[0])
        else:
            ctx.warn(
                "no_pn_adequate",
                f"No tabulated PN up to PN {tabulated[-1]} is rated for {v['design_pressure']:g} bar at {temp:g} °C "
                f"in group {group.upper()}.",
            )
    if group in ("3e0", "3e1") and temp > 400.0:
        ctx.warn(
            "creep_range",
            "Above 400 °C the rating of carbon steel flanges is governed by creep and falls steeply; a "
            "creep-resisting group such as 4E0 is the usual choice.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flange pressure-temperature rating (EN 1092-1, PN designated)",
        version="1.0.0",
        summary=(
            "Allowable pressure of EN 1092-1 steel flanges at a given temperature for material groups 3E0 "
            "(P245GH, P250GH), 3E1 (P280GH), 4E0 (16Mo3), 12E0 (1.4541), 13E0 (1.4404, 316L) and 15E0 (1.4571), "
            "PN 10 to PN 63 (PN 16 to PN 100 for 13E0). Values are interpolated linearly between tabulated "
            "temperatures; with a design pressure the lowest adequate PN is named."
        ),
        keywords=(
            "EN 1092-1 pressure temperature rating",
            "PN flange rating",
            "PN 16 flange temperature derating",
            "PN 40 flange allowable pressure",
            "P250GH flange rating",
            "1.4571 flange rating",
            "material group 3E0",
            "法兰压力温度额定值",
            "PN 法兰",
            "欧标法兰压力等级",
        ),
        inputs=(
            Param(
                "material_group",
                "EN 1092-1 material group: 3e0 (P245GH, P250GH), 3e1 (P280GH), 4e0 (16Mo3), 12e0 (1.4541, 1.4550), "
                "13e0 (1.4404, 1.4435, 316L) or 15e0 (1.4571, 1.4580).",
                kind="choice",
                choices=GROUPS,
            ),
            Param("temperature", "Design temperature of the flange.", unit="degC", symbol="T"),
            Param(
                "pn",
                "PN designation. Optional if a design pressure is given.",
                kind="choice",
                choices=PN_VALUES,
                required=False,
            ),
            Param(
                "design_pressure",
                "Design gauge pressure, to compare with the rating and to find the lowest adequate PN. Optional.",
                unit="bar",
                symbol="p",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("rated_pressure", "Allowable gauge pressure of the flange at the temperature.", "bar", "PS"),
            Output("pressure_ratio", "Design pressure over rated pressure.", "1"),
            Output("lowest_adequate_pn", "Lowest tabulated PN rated for the design pressure.", "1"),
        ),
        formulas=("PS(T) = PS_0 + (PS_1 − PS_0)·(T − T_0)/(T_1 − T_0)",),
        assumptions=(
            "Linear interpolation between tabulated temperatures, as the standard intends; the room temperature "
            "value applies from −10 °C to 50 °C.",
            "The values are those for the smaller wall thickness range of the flange material; thick flanges of "
            "large sizes can have lower allowable pressures.",
        ),
        limitations=(
            "Six material groups only; PN 2.5, PN 6 and PN 160 and above are not tabulated, and PN 100 only for 13E0.",
            "Use below −10 °C is subject to the conditions of the standard and is refused here.",
            "Flange rating only: the gasket, bolting and the connected valve or equipment can limit the joint further.",
            "Follows the 2013 edition as reproduced by manufacturers; check against the edition in force.",
        ),
        sources=(EN_1092_1,),
        related=("mechanical/P-113", "mechanical/P-117", "mechanical/P-119"),
        formula=_formula,
    )
)
