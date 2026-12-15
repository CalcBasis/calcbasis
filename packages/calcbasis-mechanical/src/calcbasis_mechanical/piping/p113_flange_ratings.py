"""mechanical/P-113 — pressure-temperature rating of ASME B16.5 flanges, material group 1.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-113"

B16_5 = Source(
    title="ASME B16.5, Pipe Flanges and Flanged Fittings: pressure-temperature ratings for material group 1.1 in "
    "bar and °C, as reproduced by The Engineering ToolBox, 'Carbon Steel Flanges - Group 1.1 Pressure and "
    "Temperature Ratings'",
    license_status="method_cited",
    note="The numbers were read from the Engineering ToolBox page, which names ASME B16.5 without an edition. On "
    "2026-12-15 all 96 values of Classes 150, 300, 600, 900, 1500 and 2500 were checked against the ASTM A216 "
    "WCB (group 1.1) standard-class ratings in bar of Emerson's bulletin 'Pressure-Temperature Ratings per "
    "ASME B16.34', and agree; Class 400 is 4/3 of Class 300. "
    "The standard itself was not read. Values are stored per class in this project's own layout. Linear "
    "interpolation between tabulated temperatures is the rule the standard gives.",
    url="https://www.engineeringtoolbox.com/steel-flanges-pressure-rating-d_49.html",
)

TEMPERATURES_C = (38, 50, 100, 150, 200, 250, 300, 325, 350, 375, 400, 425, 450, 475, 500, 538)
MINIMUM_TEMPERATURE_C = -29.0

# material group -> class -> working pressure in bar at TEMPERATURES_C
RATINGS_BAR = {
    "1.1": {
        "150": (19.6, 19.2, 17.7, 15.8, 13.8, 12.1, 10.2, 9.3, 8.4, 7.4, 6.5, 5.5, 4.6, 3.7, 2.8, 1.4),
        "300": (51.1, 50.1, 46.6, 45.1, 43.8, 41.9, 39.8, 38.7, 37.6, 36.4, 34.7, 28.8, 23.0, 17.4, 11.8, 5.9),
        "400": (68.1, 66.8, 62.1, 60.1, 58.4, 55.9, 53.1, 51.6, 50.1, 48.5, 46.3, 38.4, 30.7, 23.2, 15.7, 7.9),
        "600": (102.1, 100.2, 93.2, 90.2, 87.6, 83.9, 79.6, 77.4, 75.1, 72.7, 69.4, 57.5, 46.0, 34.9, 23.5, 11.8),
        "900": (153.2, 150.4, 139.8, 135.2, 131.4, 125.8, 119.5, 116.1, 112.7, 109.1, 104.2, 86.3, 69.0, 52.3, 35.3, 17.7),
        "1500": (255.3, 250.6, 233.0, 225.4, 219.0, 209.7, 199.1, 193.6, 187.8, 181.8, 173.6, 143.8, 115.0, 87.2, 58.8, 29.5),
        "2500": (425.5, 417.7, 388.3, 375.6, 365.0, 349.5, 331.8, 322.6, 313.0, 303.1, 289.3, 239.7, 191.7, 145.3, 97.9, 49.2),
    },
}  # fmt: skip
CLASSES = tuple(RATINGS_BAR["1.1"])


def rating_bar(group: str, pressure_class: str, temp_c: float, calc_id: str) -> float:
    values = RATINGS_BAR[group][pressure_class]
    if temp_c < MINIMUM_TEMPERATURE_C or temp_c > TEMPERATURES_C[-1]:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {temp_c:g} °C is outside the rated range of material "
            f"group {group}, {MINIMUM_TEMPERATURE_C:g} to {TEMPERATURES_C[-1]:g} °C. No result is returned.",
            hint="Low-temperature service needs an impact-tested material group; higher temperatures need an "
            "alloy group.",
        )
    if temp_c <= TEMPERATURES_C[0]:
        return values[0]
    points = list(zip(TEMPERATURES_C, values, strict=True))
    for (t0, p0), (t1, p1) in zip(points, points[1:], strict=False):
        if temp_c <= t1:
            return p0 + (p1 - p0) * (temp_c - t0) / (t1 - t0)
    return values[-1]


def _formula(v, ctx):
    temp = v["temperature"]
    out = {}
    if v["pressure_class"] is not None:
        rated = rating_bar(v["material_group"], v["pressure_class"], temp, CALC_ID)
        out["rated_pressure"] = rated
        if v["design_pressure"] is not None:
            out["pressure_ratio"] = v["design_pressure"] / rated
            if v["design_pressure"] > rated:
                ctx.warn(
                    "pressure_exceeds_rating",
                    f"The design pressure ({v['design_pressure']:g} bar) is above the Class "
                    f"{v['pressure_class']} rating at {temp:g} °C ({rated:.1f} bar).",
                )
    if v["design_pressure"] is not None:
        fit = [c for c in CLASSES if rating_bar(v["material_group"], c, temp, CALC_ID) >= v["design_pressure"]]
        if fit:
            out["lowest_adequate_class"] = float(fit[0])
        else:
            ctx.warn(
                "no_class_adequate",
                f"No class up to 2500 is rated for {v['design_pressure']:g} bar at {temp:g} °C in material group "
                f"{v['material_group']}.",
            )
    elif v["pressure_class"] is None:
        raise CalcError(
            "missing_input",
            "Give pressure_class to get its rating, design_pressure to find the lowest adequate class, or both.",
            hint="For example pressure_class 300, or design_pressure 40 bar.",
        )
    if temp > 425.0:
        ctx.warn(
            "graphitization_range",
            "Carbon steel held above about 425 °C for long periods can graphitize; the standard permits but "
            "does not recommend prolonged use above this temperature.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flange pressure-temperature rating (ASME B16.5, group 1.1)",
        version="1.0.0",
        summary=(
            "Working pressure of ASME B16.5 flanges of material group 1.1 (carbon steel such as A105, A216 WCB, "
            "A350 LF2) for Classes 150 to 2500 at a given temperature, interpolated between tabulated "
            "temperatures. With a design pressure it also names the lowest class that is adequate."
        ),
        keywords=(
            "flange rating",
            "pressure temperature rating",
            "ASME B16.5 class",
            "Class 150 300 600",
            "A105 flange rating",
            "法兰压力温度额定值",
            "法兰磅级",
            "法兰等级选择",
        ),
        inputs=(
            Param(
                "temperature",
                "Design temperature of the flange.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
            ),
            Param(
                "pressure_class",
                "Flange class. Optional if a design pressure is given.",
                kind="choice",
                choices=CLASSES,
                required=False,
            ),
            Param(
                "design_pressure",
                "Design gauge pressure, to compare with the rating and to find the lowest adequate class. Optional.",
                unit="bar",
                symbol="P",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "material_group",
                "ASME B16.5 material group. Only group 1.1 is tabulated so far.",
                kind="choice",
                choices=tuple(RATINGS_BAR),
                default="1.1",
                default_reason="the common carbon steel group (A105 forgings, A216 WCB castings, A350 LF2); other "
                "groups have different ratings and are not yet included",
            ),
        ),
        outputs=(
            Output("rated_pressure", "Working pressure of the given class at the temperature.", "bar", "P_r"),
            Output("pressure_ratio", "Design pressure over the rating of the given class.", "1"),
            Output("lowest_adequate_class", "Lowest class rated for the design pressure at the temperature.", "1"),
        ),
        formulas=("P_r(T): linear interpolation between tabulated temperatures; constant from −29 to 38 °C",),
        assumptions=(
            "Standard B16.5 flanges NPS ½ to 24 of a group 1.1 material, used with suitable bolting and gaskets.",
            "The rating is a gauge pressure at the coincident temperature.",
        ),
        limitations=(
            "Only material group 1.1. Stainless steel groups (2.1, 2.2 and others) and low-temperature or alloy "
            "steels have lower or different ratings.",
            "Not for B16.47 large-diameter flanges, B16.34 valves with special class ratings, or flanges to EN "
            "1092-1 (PN).",
            "Does not check flange leakage under external moments or the bolting and gasket.",
            "Check the edition of the standard that governs the job; the page the data came from does not name one.",
        ),
        sources=(B16_5,),
        related=("mechanical/P-201", "mechanical/P-227"),
        formula=_formula,
    )
)
