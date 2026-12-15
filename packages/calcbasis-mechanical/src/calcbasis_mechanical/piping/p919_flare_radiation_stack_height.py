"""mechanical/P-919 — flare thermal radiation by the point-source method, and the stack height it requires."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-919"

POINT_SOURCE = Source(
    title="API Standard 521 (and API RP 521 since 1969): flare radiation by the simple point-source method",
    license_status="method_cited",
    note="D = √(τ·F·Q/(4·π·K)), with all radiation taken to leave one point at the flame centre. The standard "
    "itself was not read. The equation and the 1969 radiant fractions (0.16 to 0.20 for methane, 0.30 for "
    "heavier gases) were checked against the review 'Heat Radiation from Flares' published by Alberta "
    "Environment (open.alberta.ca), which reproduces them. The flame length and the wind deflection come "
    "from figures of the standard and are inputs here, as are the radiant fraction and the transmissivity.",
)
GEOMETRY = Source(
    title="Geometry of the flame centre, the stack and a receiver on the downwind side",
    license_status="own_derivation",
    note="D² = (R − x_c)² + (H + y_c − h_r)², with x_c and y_c the horizontal and vertical offsets of the flame "
    "centre from the flare tip. The standard places the centre at half the wind deflections of the flame, "
    "x_c = ½·ΣΔx and y_c = ½·ΣΔy; in still air x_c = 0 and y_c is half the flame length.",
)


def _formula(v, ctx):
    q_kw = v["mass_flow"] / 3600.0 * v["lower_heating_value"] * 1e3
    radiated = v["transmissivity"] * v["radiant_fraction"] * q_kw
    xc, yc = v["flame_centre_horizontal_offset"], v["flame_centre_vertical_offset"]
    run = v["distance"] - xc
    receiver = v["receiver_elevation"]
    allowable, height = v["allowable_radiation"], v["stack_height"]
    if (allowable is None) == (height is None):
        raise CalcError(
            "missing_input" if allowable is None else "invalid_value",
            f"{CALC_ID}: give either allowable_radiation (to get the stack height) or stack_height (to get the "
            "radiation), " + ("neither was given." if allowable is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )
    out = {"heat_release": q_kw / 1e3}
    if allowable is not None:
        d = math.sqrt(radiated / (4.0 * math.pi * allowable))
        out["flame_centre_distance"] = d
        if d <= abs(run):
            out["stack_height"] = 0.0
            ctx.warn(
                "distance_alone_is_enough",
                f"The receiver is {abs(run):.1f} m horizontally from the flame centre, further than the "
                f"{d:.1f} m needed, so radiation at this point sets no minimum stack height.",
            )
        else:
            needed = math.sqrt(d**2 - run**2) - yc + receiver
            if needed <= 0.0:
                out["stack_height"] = 0.0
                ctx.warn(
                    "distance_alone_is_enough",
                    "The flame centre is already high enough above the receiver with a stack of zero height; "
                    "radiation at this point sets no minimum stack height.",
                )
            else:
                out["stack_height"] = needed
        return out
    rise = height + yc - receiver
    if rise <= 0.0 and run == 0.0:
        raise CalcError(
            "out_of_scope",
            "The receiver is at the flame centre.",
            hint="Check the stack height, the receiver elevation and the distance.",
        )
    d2 = run**2 + rise**2
    out["flame_centre_distance"] = math.sqrt(d2)
    out["radiation"] = radiated / (4.0 * math.pi * d2)
    if rise > 0.0:
        out["radiation_below_flame"] = radiated / (4.0 * math.pi * rise**2)
    else:
        ctx.warn(
            "receiver_above_flame_centre",
            "The receiver elevation is at or above the flame centre; the radiation below the flame is not given.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flare radiation and stack height (point source)",
        version="1.0.0",
        summary=(
            "Thermal radiation from an elevated flare at a point on the ground or on a platform by the simple "
            "point-source method of API 521, or the stack height needed to keep it at an allowable level, "
            "with the flame centre displaced from the tip by the flame length and the wind."
        ),
        keywords=(
            "flare radiation",
            "flare stack height",
            "point source radiation",
            "API 521 flare thermal radiation",
            "radiant heat fraction",
            "sterile radius",
            "火炬热辐射",
            "火炬高度",
            "火炬筒体高度",
            "热辐射强度",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Flow of gas burned in the governing relief scenario.",
                unit="kg/h",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_heating_value",
                "Lower (net) heating value of the gas, per unit mass.",
                unit="MJ/kg",
                symbol="LHV",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=5.0,
                soft_max=125.0,
                range_reason="Hydrocarbons lie near 45 to 50 MJ/kg, hydrogen at 120 MJ/kg; much lower values "
                "mean a stream diluted with inerts, which may not sustain a flame.",
            ),
            Param(
                "radiant_fraction",
                "Fraction of the heat release that leaves the flame as radiation. Depends on the gas, the tip "
                "and the exit velocity; take it from the flare maker or the project basis. No default.",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.1,
                soft_max=0.4,
                range_reason="Published values run from about 0.15 for hydrogen and methane to 0.3 or more "
                "for heavier hydrocarbons.",
            ),
            Param(
                "transmissivity",
                "Fraction of the radiation that passes through the atmosphere to the receiver. 1 neglects "
                "absorption and is conservative; lower values come from the humidity relation of the "
                "standard. No default.",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.6,
                range_reason="Absorption by humid air over flare distances rarely removes more than a third.",
            ),
            Param(
                "flame_centre_horizontal_offset",
                "Horizontal distance from the flare tip to the flame centre, towards the receiver (downwind). "
                "Half the horizontal wind deflection of the flame; 0 in still air.",
                unit="m",
                symbol="x_c",
                hard_min=0.0,
            ),
            Param(
                "flame_centre_vertical_offset",
                "Height of the flame centre above the flare tip. Half the vertical extent of the flame: half "
                "the flame length in still air, less in wind.",
                unit="m",
                symbol="y_c",
                hard_min=0.0,
            ),
            Param(
                "distance",
                "Horizontal distance from the stack axis to the receiver.",
                unit="m",
                symbol="R",
                hard_min=0.0,
            ),
            Param(
                "receiver_elevation",
                "Height of the receiver above the stack base.",
                unit="m",
                symbol="h_r",
                default=0.0,
                default_reason="a person or equipment at grade, level with the stack base; give the height for "
                "a platform or a neighbouring structure",
            ),
            Param(
                "allowable_radiation",
                "Radiation level permitted at the receiver, from the flare alone unless solar radiation has "
                "been deducted. Give this to get the stack height.",
                unit="kW/m**2",
                symbol="K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1.0,
                soft_max=16.0,
                range_reason="Design levels for personnel and equipment exposure lie within this range.",
            ),
            Param(
                "stack_height",
                "Height of the flare tip above the stack base. Give this to get the radiation.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stack_height", "Smallest tip height that keeps the receiver at the allowable level.", "m", "H"),
            Output("radiation", "Radiation at the receiver.", "kW/m**2", "K"),
            Output(
                "radiation_below_flame",
                "Radiation at receiver elevation directly below the flame centre, the highest at that level.",
                "kW/m**2",
                "K_max",
            ),
            Output("flame_centre_distance", "Distance from the flame centre to the receiver.", "m", "D"),
            Output("heat_release", "Heat released by the flame.", "MW", "Q", intermediate=True),
        ),
        formulas=(
            "Q = W·LHV",
            "D = √(τ·F·Q/(4·π·K))",
            "D² = (R − x_c)² + (H + y_c − h_r)²",
            "K = τ·F·Q/(4·π·D²)",
            "K_max = τ·F·Q/(4·π·(H + y_c − h_r)²)",
        ),
        assumptions=(
            "All radiation leaves one point at the flame centre and spreads equally in all directions.",
            "The receiver faces the flame squarely, and lies in the vertical plane through the stack and the "
            "wind direction, on the downwind side.",
            "The flame length and its deflection by the wind have been found beforehand.",
        ),
        limitations=(
            "A point source overstates radiation close to the flame, within about one flame length; flare "
            "makers use multi-point or proprietary models there.",
            "Solar radiation is not added; whether the allowable level includes it is a project decision.",
            "Stack height is often governed by dispersion of unburned gas or by flame-out, not by radiation.",
            "Ground flares, enclosed flares and multi-tip staged flares are not covered.",
        ),
        sources=(POINT_SOURCE, GEOMETRY),
        related=("mechanical/P-918", "mechanical/P-909", "mechanical/P-901"),
        formula=_formula,
    )
)
