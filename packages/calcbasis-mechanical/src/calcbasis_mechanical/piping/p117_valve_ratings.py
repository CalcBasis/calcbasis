"""mechanical/P-117 — pressure-temperature rating of ASME B16.34 standard class valves."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-117"

B16_34 = Source(
    title="ASME B16.34, Valves - Flanged, Threaded, and Welding End: standard class pressure-temperature "
    "ratings in bar and °C, as reproduced in Velan, 'Body Materials - Pressure-Temperature Ratings' (VEL 09-25), "
    "which cites ASME B16.34-2025",
    license_status="method_cited",
    note="The standard class tables for A105/A216 WCB, A182 F22/A217 WC9, A182 F304/A351 CF8 and A182 F316/A351 "
    "CF8M were read from the Velan document on 2026-12-15. Every row was checked for the fixed class ratios of "
    "the standard (Classes 300 to 4500 are in proportion 1 : 2 : 3 : 5 : 8.33 : 15); one value departs: WC9, Class "
    "300, 425 °C is printed as 36.8 bar while the other five classes all give 36.6 bar, so the lower, consistent "
    "36.6 bar is used. The values were also compared with Emerson bulletin "
    "VCBUL-04493 ('Pressure-Temperature Ratings per ASME B16.34', no edition named): that bulletin follows an "
    "earlier edition and differs by up to about 3 % for WCB and CF8 and more for WC9 above 300 °C, so it "
    "confirms the layout and magnitude but not the digits. The standard itself was not read. Special and "
    "limited class ratings are not included.",
    url="https://velan.com/wp-content/uploads/2025/10/BODY-MATERIALS-PT-RATINGS_-VEL-09-25.pdf",
)

MINIMUM_TEMPERATURE_C = {"wcb": -29.0, "wc9": -29.0, "cf8": -254.0, "cf8m": -254.0}
# material -> temperatures (°C) and, per class, working pressure in bar at those temperatures
RATINGS_BAR = {
    "cf8m": {
        "temperatures": (38, 50, 100, 150, 200, 250, 300, 325, 350, 375, 400, 425, 450, 475, 500, 538, 550, 575, 600, 625, 650, 675, 700, 725, 750, 775, 800, 816),
        "150": (19.1, 18.5, 16.2, 14.7, 13.7, 12.1, 10.2, 9.3, 8.4, 7.4, 6.5, 5.5, 4.6, 3.7, 2.8, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.2, 1),
        "300": (49.7, 48.3, 42.2, 38.4, 35.7, 33.4, 31.4, 31, 30.2, 29.8, 29.5, 29, 28.8, 28.6, 28.3, 26.7, 26.6, 25.3, 19.9, 15.8, 12.7, 10.3, 8.3, 7, 5.8, 4.6, 3.6, 3.1),
        "600": (99.4, 96.7, 84.3, 76.8, 71.3, 66.7, 62.9, 61.9, 60.5, 59.5, 59, 58.1, 57.6, 57.1, 56.6, 53.4, 53.2, 50.5, 39.7, 31.5, 25.3, 20.6, 16.7, 13.9, 11.7, 9.2, 7.1, 6.1),
        "900": (149.1, 145, 126.5, 115.2, 107, 100.1, 94.3, 92.9, 90.7, 89.3, 88.6, 87.1, 86.4, 85.7, 85, 80.1, 79.8, 75.8, 59.6, 47.3, 38, 31, 25, 20.9, 17.5, 13.8, 10.7, 9.2),
        "1500": (248.6, 241.7, 210.9, 192, 178.3, 166.8, 157.2, 154.8, 151.2, 148.8, 147.6, 145.2, 144, 142.8, 141.6, 133.5, 133, 126.3, 99.3, 78.9, 63.3, 51.6, 41.7, 34.8, 29.1, 23, 17.8, 15.3),
        "2500": (414.3, 402.9, 351.4, 320, 297.1, 278, 262, 258, 252, 248, 246, 242, 240, 238, 236, 222.6, 221.7, 210.6, 165.4, 131.4, 105.4, 86, 69.4, 58, 48.6, 38.3, 29.7, 25.4),
        "4500": (745.7, 725.1, 632.6, 576, 534.9, 500.4, 471.6, 464.4, 453.6, 446.4, 442.8, 435.6, 432, 428.4, 424.8, 400.6, 399.1, 379, 297.8, 236.6, 189.8, 154.8, 125, 104.4, 87.4, 68.9, 53.5, 45.8),
    },
    "cf8": {
        "temperatures": (38, 50, 100, 150, 200, 250, 300, 325, 350, 375, 400, 425, 450, 475, 500, 538, 550, 575, 600, 625, 650, 675, 700, 725, 750, 775, 800, 816),
        "150": (19.1, 18.5, 15.6, 14.2, 13.1, 12.1, 10.2, 9.3, 8.4, 7.4, 6.5, 5.5, 4.6, 3.7, 2.8, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.4, 1.2, 1),
        "300": (49.7, 48.3, 40.8, 37, 34.3, 32.2, 31, 30.2, 29.5, 29, 28.3, 28.1, 27.4, 26.9, 26.4, 24.4, 24, 21, 16.8, 13.7, 11.2, 9.3, 8, 6.7, 5.7, 4.8, 3.8, 3.3),
        "600": (99.4, 96.7, 81.6, 74.1, 68.6, 64.3, 61.9, 60.5, 59, 58.1, 56.6, 56.2, 54.7, 53.8, 52.8, 48.8, 48, 42, 33.6, 27.5, 22.5, 18.7, 16, 13.4, 11.5, 9.5, 7.6, 6.6),
        "900": (149.1, 145, 122.4, 111.1, 102.9, 96.5, 92.9, 90.7, 88.6, 87.1, 85, 84.2, 82.1, 80.6, 79.2, 73.2, 72, 62.9, 50.4, 41.2, 33.7, 28, 24.1, 20.2, 17.2, 14.3, 11.4, 9.9),
        "1500": (248.6, 241.7, 204, 185.1, 171.4, 160.8, 154.8, 151.2, 147.6, 145.2, 141.6, 140.4, 136.8, 134.4, 132, 122.1, 120, 104.9, 84, 68.7, 56.2, 46.6, 40.1, 33.6, 28.6, 23.8, 19, 16.4),
        "2500": (414.3, 402.9, 340, 308.6, 285.7, 268, 258, 252, 246, 242, 236, 234, 228, 224, 220, 203.4, 200, 174.9, 140, 114.6, 93.7, 77.7, 66.9, 56, 47.7, 39.7, 31.7, 27.4),
        "4500": (745.7, 725.1, 612, 555.4, 514.3, 482.4, 464.4, 453.6, 442.8, 435.6, 424.8, 421.2, 410.4, 403.2, 396, 366.2, 360, 314.7, 252, 206.2, 168.7, 139.9, 120.3, 100.8, 85.9, 71.5, 57.1, 49.3),
    },
    "wc9": {
        "temperatures": (38, 50, 100, 150, 200, 250, 300, 325, 350, 375, 400, 425, 450, 475, 500, 538, 550, 575, 600, 625, 649),
        "150": (19.8, 19.5, 17.7, 15.8, 13.8, 12.1, 10.2, 9.3, 8.4, 7.4, 6.5, 5.5, 4.6, 3.7, 2.8, 1.4, 1.4, 1.4, 1.4, 1.4, 1.1),
        "300": (51.7, 51.7, 51.5, 50.3, 48.6, 46.3, 45, 43.3, 41.9, 40.5, 38, 36.6, 35.4, 34.4, 30.7, 18.6, 15.4, 10.3, 6.8, 4.4, 2.8),
        "600": (103.4, 103.4, 103, 100.3, 97.2, 92.7, 90, 86.3, 83.6, 80.7, 76.2, 73.2, 71.1, 68.8, 61.3, 37.1, 30.8, 20.6, 13.5, 8.8, 5.7),
        "900": (155.1, 155.1, 154.6, 150.6, 145.8, 139, 135, 129.6, 125.5, 121.2, 114.2, 109.8, 106.5, 103.2, 92, 55.7, 46.2, 31, 20.3, 13.3, 8.5),
        "1500": (258.6, 258.6, 257.6, 250.8, 243.4, 231.8, 225.1, 215.9, 209.1, 201.9, 190.4, 183, 177.5, 171.6, 153.3, 92.8, 77, 51.6, 33.8, 22.1, 14.1),
        "2500": (430.9, 430.9, 429.4, 418.2, 405.4, 386.2, 375, 359.8, 348.7, 336.1, 317.1, 304.7, 295.9, 286.3, 255.4, 154.6, 128.3, 86, 56.3, 36.9, 23.6),
        "4500": (775.7, 775.7, 773, 752.8, 729.8, 694.8, 674.7, 647.5, 627.4, 605.1, 570.4, 548.3, 532.4, 515.2, 459.8, 278.3, 230.9, 154.8, 101.3, 66.3, 42.4),
    },
    "wcb": {
        "temperatures": (38, 50, 100, 150, 200, 250, 300, 325, 350, 375, 400, 425, 450, 475, 500, 538),
        "150": (19.6, 19.1, 17.7, 15.8, 13.8, 12.1, 10.2, 9.3, 8.4, 7.4, 6.5, 5.5, 4.6, 3.7, 2.8, 1.4),
        "300": (51, 49.8, 46.7, 45.1, 43.8, 42, 39.9, 38.7, 37.6, 36.4, 34.6, 28.7, 23, 17.5, 11.5, 5.8),
        "600": (102, 99.6, 93.4, 90.1, 87.6, 83.9, 79.8, 77.3, 75.3, 72.8, 69.3, 57.5, 45.9, 35, 23, 11.6),
        "900": (153.1, 149.3, 140.1, 135.2, 131.5, 125.9, 119.7, 116, 112.9, 109.2, 103.9, 86.2, 68.9, 52.5, 34.6, 17.4),
        "1500": (255.1, 248.9, 233.5, 225.3, 219.1, 209.8, 199.5, 193.4, 188.2, 182.1, 173.1, 143.7, 114.9, 87.4, 57.6, 29),
        "2500": (425.1, 414.9, 389.1, 375.4, 365.1, 349.7, 332.6, 322.3, 313.7, 303.4, 288.6, 239.4, 191.4, 145.7, 96, 48.4),
        "4500": (765.3, 746.7, 700.5, 675.8, 657.3, 629.5, 598.6, 580.1, 564.7, 546.2, 519.4, 431, 344.6, 262.3, 172.8, 87.1),
    },
}  # fmt: skip
MATERIALS = tuple(RATINGS_BAR)
CLASSES = ("150", "300", "600", "900", "1500", "2500", "4500")


def rating_bar(material: str, pressure_class: str, temp_c: float, calc_id: str = CALC_ID) -> float:
    """Standard class working pressure in bar, interpolated linearly between tabulated temperatures."""
    table = RATINGS_BAR[material]
    temps, values = table["temperatures"], table[pressure_class]
    if temp_c < MINIMUM_TEMPERATURE_C[material] or temp_c > temps[-1]:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {temp_c:g} °C is outside the tabulated range of "
            f"{MINIMUM_TEMPERATURE_C[material]:g} to {temps[-1]:g} °C for this material. No result is returned.",
            hint="Choose a material rated for the temperature.",
        )
    if temp_c <= temps[0]:
        return values[0]
    for i in range(1, len(temps)):
        if temp_c <= temps[i]:
            t0, t1, p0, p1 = temps[i - 1], temps[i], values[i - 1], values[i]
            return p0 + (p1 - p0) * (temp_c - t0) / (t1 - t0)
    return values[-1]


def _formula(v, ctx):
    material, temp = v["material"], v["temperature"]
    out = {}
    if v["pressure_class"] is None and v["design_pressure"] is None:
        raise CalcError(
            "missing_input",
            "Give pressure_class to get its rating, design_pressure to find the lowest adequate class, or both.",
            hint="For example pressure_class 600, or design_pressure 80 bar.",
        )
    if v["pressure_class"] is not None:
        rated = rating_bar(material, v["pressure_class"], temp)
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
        fit = [c for c in CLASSES if rating_bar(material, c, temp) >= v["design_pressure"]]
        if fit:
            out["lowest_adequate_class"] = float(fit[0])
        else:
            ctx.warn(
                "no_class_adequate",
                f"No standard class up to 4500 is rated for {v['design_pressure']:g} bar at {temp:g} °C in this "
                "material.",
            )
    if material == "wcb" and temp > 425.0:
        ctx.warn(
            "graphitization_range",
            "Carbon steel held above about 425 °C for long periods can graphitize; prolonged use above this "
            "temperature is permitted but not recommended.",
        )
    if material in ("cf8", "cf8m") and temp > 538.0:
        ctx.warn(
            "carbon_content_condition",
            "Above 538 °C the ratings of austenitic stainless steel apply only when the carbon content is 0.04 % "
            "or higher.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Valve pressure-temperature rating (ASME B16.34 standard class)",
        version="1.0.0",
        summary=(
            "Working pressure of ASME B16.34 standard class valves, Classes 150 to 4500, at a given temperature "
            "for four common body materials: carbon steel (A105, A216 WCB), 2¼Cr-1Mo (A182 F22, A217 WC9), 304 "
            "stainless (A182 F304, A351 CF8) and 316 stainless (A182 F316, A351 CF8M). Values are interpolated "
            "between tabulated temperatures; with a design pressure the lowest adequate class is named."
        ),
        keywords=(
            "valve pressure rating",
            "ASME B16.34",
            "standard class",
            "valve pressure temperature rating",
            "WCB valve rating",
            "CF8M valve rating",
            "Class 4500",
            "阀门压力温度额定值",
            "阀门磅级",
            "阀门压力等级",
        ),
        inputs=(
            Param(
                "material",
                "Body material: wcb (A105, A216 WCB), wc9 (A182 F22, A217 WC9), cf8 (A182 F304, A351 CF8) or "
                "cf8m (A182 F316, A351 CF8M).",
                kind="choice",
                choices=MATERIALS,
            ),
            Param(
                "temperature",
                "Design temperature of the valve body.",
                unit="degC",
                symbol="T",
            ),
            Param(
                "pressure_class",
                "Valve class. Optional if a design pressure is given.",
                kind="choice",
                choices=CLASSES,
                required=False,
            ),
            Param(
                "design_pressure",
                "Design gauge pressure, to compare with the rating and to find the lowest adequate class. Optional.",
                unit="bar",
                symbol="p",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("rated_pressure", "Standard class working gauge pressure at the temperature.", "bar", "p_r"),
            Output("pressure_ratio", "Design pressure over rated pressure.", "1"),
            Output("lowest_adequate_class", "Lowest standard class rated for the design pressure.", "1"),
        ),
        formulas=("p_r(T) = p_0 + (p_1 − p_0)·(T − T_0)/(T_1 − T_0)",),
        assumptions=(
            "Linear interpolation between tabulated temperatures; the value of the first column applies from "
            "the minimum temperature (−29 °C for wcb and wc9, −254 °C for cf8 and cf8m) to 38 °C.",
            "Standard class, as for flanged-end valves. Welding-end valves may use special class ratings, which "
            "are higher and are not tabulated.",
        ),
        limitations=(
            "Body rating only: seats, seals, packing and actuators often limit the valve to lower pressures or "
            "temperatures; use the manufacturer's rating for the complete valve.",
            "Four material groups only. The table follows the 2025 edition as reproduced by a manufacturer; "
            "earlier editions differ by a few percent.",
            "Flanged valves of Class 4500 are not made; that class applies to welding-end valves.",
        ),
        sources=(B16_34,),
        related=("mechanical/P-113", "mechanical/P-119", "mechanical/P-315"),
        formula=_formula,
    )
)
