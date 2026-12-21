"""mechanical/G-9608 — road transport envelope of fabricated steel pieces: legal dimensions and segmenting."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9608"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
INCH = 25.4  # mm

# Limits without a permit, mm (None: no limit set at this level).
CHINA = {"height": 4000.0, "width": 2550.0, "length": 18100.0}
EU_LENGTH = {"articulated_vehicle": 16500.0, "road_train": 18750.0, "rigid_motor_vehicle": 12000.0}
EU = {"height": 4000.0, "width": 2550.0}
US = {"height": None, "width": 102.0 * INCH, "length": None}
# China, Article 3: gross mass by axles, kg.
CHINA_MASS = {
    "2_axle_truck": 18000.0,
    "3_axle_truck": 25000.0,
    "3_axle_combination": 27000.0,
    "4_axle_truck": 31000.0,
    "4_axle_combination": 36000.0,
    "5_axle_combination": 43000.0,
    "6_axle_combination": 49000.0,
}

CN = Source(
    title="超限运输车辆行驶公路管理规定 (Regulations on oversize and overweight vehicles on highways), Ministry of "
    "Transport Order 2016 No. 62 as amended by Order 2021 No. 12, Article 3",
    license_status="public_domain",
    note="A vehicle is oversize or overweight when: total height of vehicle and load from the ground over 4 m; total "
    "width over 2.55 m; total length over 18.1 m; gross mass of a two-axle truck over 18,000 kg, three-axle truck "
    "25,000 kg, three-axle combination 27,000 kg, four-axle truck 31,000 kg, four-axle combination 36,000 kg, "
    "five-axle combination 43,000 kg, six or more axles 49,000 kg (46,000 kg when the tractor has a single drive "
    "axle; single tyres and axle groups reduce the limit, not covered here). Read on the gov.cn text.",
)
EUR = Source(
    title="Council Directive 96/53/EC (consolidated 2019), Annex I, maximum authorised dimensions",
    license_status="public_domain",
    note="1.1 maximum length: motor vehicle 12.00 m, articulated vehicle 16.50 m, road train 18.75 m; 1.2 maximum "
    "width 2.55 m (2.60 m for conditioned superstructures); 1.3 maximum height (any vehicle) 4.00 m, a limit Member "
    "States may set differently for national traffic. Read on EUR-Lex.",
)
USA = Source(
    title="23 CFR 658.15, Width (US federal size and weight limits on the National Network)",
    license_status="public_domain",
    note="States may not set a width limit of more or less than 102 inches on the National Network (Hawaii 108 in), "
    "and may issue permits for wider loads. Part 658 sets no federal height limit; heights and overall lengths for "
    "loads come from each state, so they are user inputs here.",
)
OWN = Source(
    title="Load envelope and segmenting (geometry)",
    license_status="own_derivation",
    note="Loaded height = deck height + piece height (+ blocking); the piece width and the vehicle length with the "
    "piece (front and rear overhang included) are compared with the limits. Number of segments n = ⌈L_m / L_max⌉ "
    "for a member of length L_m when the longest piece that fits is L_max.",
)


def _formula(v, ctx):
    region = v["region"]
    lim = {"china": CHINA, "eu": EU, "us_federal": US}[region].copy()
    if region == "eu":
        lim["length"] = EU_LENGTH[v["eu_vehicle"]]
    for key in ("height", "width", "length"):
        if v[f"{key}_limit"] is not None:
            lim[key] = v[f"{key}_limit"]
    height = v["deck_height"] + v["piece_height"] + v["blocking_height"]
    out = {"loaded_height": height, "height_limit_used": lim["height"], "width_limit_used": lim["width"],
           "length_limit_used": lim["length"], "height_margin": None, "width_margin": None, "length_margin": None,
           "segments": None, "gross_mass_limit": None}  # fmt: skip
    oversize = 0
    if lim["height"] is not None:
        out["height_margin"] = lim["height"] - height
        if height > lim["height"] + 1e-9:
            oversize = 1
            ctx.warn("over_height", f"Loaded height {height:.0f} mm exceeds {lim['height']:.0f} mm.")
    else:
        ctx.warn("no_height_limit", "No federal height limit: enter the state limit as height_limit.")
    out["width_margin"] = lim["width"] - v["piece_width"]
    if v["piece_width"] > lim["width"] + 1e-9:
        oversize = 1
        ctx.warn("over_width", f"Width {v['piece_width']:.0f} mm exceeds {lim['width']:.0f} mm.")
    if v["vehicle_length"] is not None:
        if lim["length"] is None:
            ctx.warn("no_length_limit", "No federal overall length limit: enter the state limit as length_limit.")
        else:
            out["length_margin"] = lim["length"] - v["vehicle_length"]
            if v["vehicle_length"] > lim["length"] + 1e-9:
                oversize = 1
                ctx.warn("over_length", f"Vehicle length {v['vehicle_length']:.0f} mm exceeds {lim['length']:.0f} mm.")
    if v["gross_mass"] is not None:
        if region != "china":
            raise CalcError("invalid_value", "The mass check is implemented for the China rule only.",
                            hint="Leave gross_mass empty for the EU and US rules.")  # fmt: skip
        m_lim = CHINA_MASS[v["axles"]]
        out["gross_mass_limit"] = m_lim
        if v["gross_mass"] > m_lim + 1e-9:
            oversize = 1
            ctx.warn("over_mass", f"Gross mass {v['gross_mass']:.0f} kg exceeds {m_lim:.0f} kg.")
    if v["member_length"] is not None:
        if v["max_piece_length"] is None:
            raise CalcError("missing_input", "Segmenting needs the longest piece that fits.",
                            hint="Give max_piece_length.")  # fmt: skip
        out["segments"] = math.ceil(v["member_length"] / v["max_piece_length"] - 1e-9)
    out["permit_required"] = oversize
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Road transport size of steel pieces: legal limits and segmenting",
        version="1.0.0",
        summary=(
            "Loaded height, width and length of a fabricated steel piece on a trailer against the limits without a "
            "permit in China (4 m, 2.55 m, 18.1 m and gross mass by axles), the EU (4.00 m, 2.55 m, 16.50 m or "
            "18.75 m) or the US federal width rule (102 in), and the number of segments a long member needs."
        ),
        keywords=(
            "transport size limit",
            "oversize load",
            "shipping piece length",
            "超限运输",
            "运输尺寸",
            "构件分段 运输",
        ),
        inputs=(
            Param(
                "region", "Rule to check against.", kind="choice", choices=("china", "eu", "us_federal"), symbol="rule"
            ),
            Param("piece_height", "Height of the piece as loaded.", unit="mm", symbol="h_p", **_POS),
            Param("piece_width", "Overall width of the load (or vehicle, if wider).", unit="mm", symbol="b", **_POS),
            Param("deck_height", "Trailer deck height above the road.", unit="mm", symbol="h_d", hard_min=0.0),
            Param(
                "blocking_height",
                "Dunnage or blocking under the piece.",
                unit="mm",
                symbol="h_b",
                required=False,
                default=0.0,
                default_reason="Piece on the deck.",
                hard_min=0.0,
            ),
            Param(
                "vehicle_length",
                "Overall length of vehicle and load, overhangs included.",
                unit="mm",
                symbol="L_v",
                required=False,
                **_POS,
            ),
            Param(
                "eu_vehicle",
                "EU vehicle kind, for its length limit.",
                kind="choice",
                choices=tuple(EU_LENGTH),
                symbol="veh",
                required=False,
                default="articulated_vehicle",
                default_reason="Tractor and semi-trailer.",
            ),
            Param(
                "gross_mass",
                "Gross mass of vehicle and load (China rule).",
                unit="kg",
                symbol="m",
                required=False,
                **_POS,
            ),
            Param(
                "axles",
                "Vehicle and axle count (China rule).",
                kind="choice",
                choices=tuple(CHINA_MASS),
                symbol="axles",
                required=False,
                default="6_axle_combination",
                default_reason="Six-axle tractor and semi-trailer.",
            ),
            Param(
                "member_length",
                "Length of the whole member to be split.",
                unit="mm",
                symbol="L_m",
                required=False,
                **_POS,
            ),
            Param(
                "max_piece_length",
                "Longest piece the vehicle can carry within the limits.",
                unit="mm",
                symbol="L_max",
                required=False,
                **_POS,
            ),
            Param(
                "height_limit",
                "Override the height limit (for example a state or route limit).",
                unit="mm",
                symbol="H_lim",
                required=False,
                **_POS,
            ),
            Param("width_limit", "Override the width limit.", unit="mm", symbol="B_lim", required=False, **_POS),
            Param("length_limit", "Override the length limit.", unit="mm", symbol="L_lim", required=False, **_POS),
        ),  # fmt: skip
        outputs=(
            Output("loaded_height", "h_d + h_b + h_p.", "mm", "H"),
            Output("height_margin", "Height limit − H.", "mm", "ΔH"),
            Output("width_margin", "Width limit − b.", "mm", "Δb"),
            Output("length_margin", "Length limit − L_v.", "mm", "ΔL"),
            Output("permit_required", "1 when any limit is exceeded.", "1", "permit"),
            Output("segments", "Pieces the member must be split into.", "1", "n"),
            Output("height_limit_used", "Height limit.", "mm", "H_lim", intermediate=True),
            Output("width_limit_used", "Width limit.", "mm", "B_lim", intermediate=True),
            Output("length_limit_used", "Length limit.", "mm", "L_lim", intermediate=True),
            Output("gross_mass_limit", "Gross mass limit (China).", "kg", "m_lim", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "H = h_d + h_b + h_p ≤ 4.0 m (China, EU),   b ≤ 2.55 m (China, EU), 102 in (US)",
            "L_v ≤ 18.1 m (China), 16.50 m articulated / 18.75 m road train (EU)",
            "n = ⌈L_m / L_max⌉",
        ),
        assumptions=("The piece is centred on the trailer; overhangs are included in the vehicle length given.",),
        limitations=(
            "Route clearances, bridge loads, axle loads, escort rules, permit conditions and US state limits are not "
            "covered; enter state or route limits as overrides.",
        ),
        sources=(CN, EUR, USA, OWN),
        related=("mechanical/G-9306", "mechanical/G-9307"),
        formula=_formula,
    )
)
