"""mechanical/J-5203 — adjusted design value of wood (NDS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, missing, nds2024, scope_error

CALC_ID = "mechanical/J-5203"


_DURATIONS = {
    "permanent": 0.9,
    "ten_years": 1.0,
    "two_months": 1.15,
    "seven_days": 1.25,
    "ten_minutes": 1.6,
    "impact": 2.0,
}
_TIME_EFFECTS = {
    "dead": 0.6,
    "storage": 0.7,
    "occupancy": 0.8,
    "impact": 1.25,
    "roof": 0.8,
    "wind_earthquake": 1.0,
}
_LRFD = {  # format conversion and resistance factor, Tables 2.3.5 and 2.3.6
    "bending": (2.54, 0.85),
    "tension": (2.70, 0.80),
    "shear": (2.88, 0.75),
    "compression": (2.40, 0.90),
    "bearing": (1.67, 0.90),
    "modulus": (1.0, 1.0),
    "modulus_min": (1.76, 0.85),
}
_TIMED = ("bending", "tension", "shear", "compression")
# Which properties and which material each factor belongs to, Tables 4.3.1 and 5.3.1
_USES = {
    "size_factor": (("bending", "tension", "compression"), "sawn"),
    "timber_depth": (("bending",), "sawn"),
    "flat_use_factor": (("bending",), None),
    "stability_factor": (("bending", "compression"), None),
    "volume_factor": (("bending",), "glulam"),
    "bearing_area_factor": (("bearing",), None),
    "stiffness_factor": (("modulus_min",), "sawn"),
}


def _temperature_factor(name: str, celsius: float, wet: bool) -> float:
    fahrenheit = 1.8 * celsius + 32.0
    if fahrenheit <= 100.0 + 1e-6:
        return 1.0
    if name in ("tension", "modulus", "modulus_min"):
        return 0.9
    if fahrenheit <= 125.0 + 1e-6:
        return 0.7 if wet else 0.8
    return 0.5 if wet else 0.7


def _formula(v, ctx):
    name, sawn, wet = v["property"], v["material"] == "sawn", v["moisture"] == "wet"
    for key, (names, material) in _USES.items():
        if v[key] not in (None, 1.0) and (name not in names or material not in (None, v["material"])):
            raise scope_error(CALC_ID, f"{key} does not belong to {name} of {v['material']}.", "Leave it out.")
    asd = v["method"] == "asd"
    duration = 1.0
    if name in _TIMED:
        duration = _DURATIONS[v["load_duration"]] if asd else _TIME_EFFECTS[v["time_effect"]]
        if v["treated"] == "yes":
            duration = min(duration, 1.6 if asd else 1.0)
    conversion, resistance = (1.0, 1.0) if asd else _LRFD[name]
    if wet and v["wet_factor"] is None:
        raise missing(CALC_ID, "wet use needs wet_factor.", "Take C_M from the table of the reference value.")
    moisture = v["wet_factor"] if wet else 1.0
    heat = _temperature_factor(name, v["temperature"], wet)
    incising = 1.0
    if v["incised"] == "yes":
        if not sawn:
            raise scope_error(CALC_ID, "the incising factor is for sawn dimension lumber.", "Leave incised out.")
        incising = {"bearing": 1.0, "modulus": 0.95, "modulus_min": 0.95}.get(name, 0.8)
    size = v["size_factor"]
    if v["timber_depth"] is not None:
        size *= min(1.0, (304.8 / v["timber_depth"]) ** (1.0 / 9.0))
    others = size * v["flat_use_factor"] * v["bearing_area_factor"] * v["stiffness_factor"]
    others *= min(v["stability_factor"], v["volume_factor"])
    if v["repetitive"] == "yes":
        if not (sawn and name == "bending"):
            raise scope_error(CALC_ID, "the repetitive member factor is for bending of sawn lumber.", "Leave it out.")
        others *= 1.15
    if v["shear_reduction"] == "yes":
        if sawn or name != "shear":
            raise scope_error(CALC_ID, "the shear reduction factor is for glulam in shear.", "Leave it out.")
        others *= 0.72
    total = duration * conversion * resistance * moisture * heat * incising * others
    return {
        "adjusted_value": total * v["reference_value"],
        "total_factor": total,
        "duration_factor": duration,
        "temperature_factor": heat,
        "incising_factor": incising,
        "size_factor_used": size,
        "format_factor": conversion,
        "resistance_factor": resistance,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adjusted design value of wood (NDS)",
        version="1.0.0",
        summary="Design value of sawn lumber or glulam from the reference value with the factors for load duration, moisture, temperature, incising, size, repetitive use and stability, by ASD or LRFD.",
        keywords=(
            "adjusted design value",
            "reference design value",
            "load duration factor",
            "wet service factor",
            "temperature factor",
            "incising factor",
            "repetitive member factor",
            "time effect factor",
            "调整系数",
            "荷载持续时间系数",
            "湿使用系数",
            "温度系数",
            "重复构件系数",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "material",
                "sawn: sawn lumber. glulam: structural glued laminated timber.",
                kind="choice",
                choices=("sawn", "glulam"),
                required=False,
                default="sawn",
                default_reason="sawn lumber",
            ),
            Param(
                "property",
                "bending F_b, tension F_t, shear F_v, compression F_c, bearing F_c across the grain, modulus E, modulus_min E_min.",
                kind="choice",
                choices=("bending", "tension", "shear", "compression", "bearing", "modulus", "modulus_min"),
            ),
            Param(
                "reference_value",
                "Reference design value from the NDS Supplement.",
                unit="MPa",
                symbol="F_ref",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "method",
                "asd or lrfd.",
                kind="choice",
                choices=("asd", "lrfd"),
                required=False,
                default="asd",
                default_reason="allowable stress design",
            ),
            Param(
                "load_duration",
                "ASD: shortest load in the combination. permanent: dead. ten_years: floor live. two_months: snow. seven_days: construction. ten_minutes: wind, earthquake.",
                kind="choice",
                choices=("permanent", "ten_years", "two_months", "seven_days", "ten_minutes", "impact"),
                required=False,
                default="ten_years",
                default_reason="floor live load",
            ),
            Param(
                "time_effect",
                "LRFD: leading load of the combination. dead: 1.4 D. storage, occupancy or impact live load, roof: roof live, snow or rain, wind_earthquake.",
                kind="choice",
                choices=("dead", "storage", "occupancy", "impact", "roof", "wind_earthquake"),
                required=False,
                default="occupancy",
                default_reason="floor live load",
            ),
            Param(
                "moisture",
                "wet: sawn lumber above 19 % or glulam at 16 % and more in use.",
                kind="choice",
                choices=("dry", "wet"),
                required=False,
                default="dry",
                default_reason="covered structure",
            ),
            Param(
                "wet_factor",
                "Wet service factor from the table of the reference value. Needed in wet use.",
                symbol="C_M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Sustained temperature of the wood.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_max=65.6,
            ),
            Param(
                "incised",
                "yes: dimension lumber incised for treatment.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="not incised",
            ),
            Param(
                "treated",
                "yes: pressure-treated with water-borne preservative. Caps the impact factors.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="untreated",
            ),
            Param(
                "repetitive",
                "yes: at least 3 joists, studs, rafters or planks at 610 mm or less that share the load. Bending of dimension lumber.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="single member",
            ),
            Param(
                "size_factor",
                "Size factor C_F from the table, for bending, tension and compression of sawn lumber.",
                symbol="C_F",
                required=False,
                default=1.0,
                default_reason="no size factor",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber_depth",
                "Depth of a sawn beam 5 in or thicker. Works out C_F for bending.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flat_use_factor",
                "Flat use factor for a load on the wide face, in bending.",
                symbol="C_fu",
                required=False,
                default=1.0,
                default_reason="load on the narrow face",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stability_factor",
                "C_L of a beam (J-6701) for bending, or C_P of a column (J-6703) for compression.",
                symbol="C_S",
                required=False,
                default=1.0,
                default_reason="held against buckling",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "volume_factor",
                "Volume factor of a glulam beam, for bending. The lesser of it and C_L counts.",
                symbol="C_V",
                required=False,
                default=1.0,
                default_reason="no volume factor",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "shear_reduction",
                "yes: glulam in shear at notches, connections, tapers or under impact.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="prismatic beam under steady load",
            ),
            Param(
                "bearing_area_factor",
                "Bearing area factor from J-6705.",
                symbol="C_b",
                required=False,
                default=1.0,
                default_reason="bearing at an end or 6 in long",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness_factor",
                "Buckling stiffness factor C_T of a truss chord, for E_min.",
                symbol="C_T",
                required=False,
                default=1.0,
                default_reason="no sheathing counted",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("adjusted_value", "Adjusted design value.", "MPa", "F_adj"),
            Output("total_factor", "Product of all factors.", "1", "K"),
            Output("duration_factor", "Load duration factor (ASD) or time effect factor (LRFD).", "1", "C_D"),
            Output("temperature_factor", "Temperature factor.", "1", "C_t"),
            Output("incising_factor", "Incising factor.", "1", "C_i"),
            Output("size_factor_used", "Size factor that counts.", "1", "C_F"),
            Output("format_factor", "Format conversion factor, 1 for ASD.", "1", "K_F"),
            Output("resistance_factor", "Resistance factor, 1 for ASD.", "1", "φ"),
        ),
        formulas=(
            "ASD: F' = F·C_D·C_M·C_t·C_i·(C_F, C_fu, C_r, C_L, C_V, C_P, C_b, C_T)",
            "LRFD: F' = F·K_F·φ·λ·C_M·C_t·C_i·(C_F, ...)",
            "C_D = 0.9, 1.0, 1.15, 1.25, 1.6, 2.0 (Table 2.3.2)",
            "λ = 0.6, 0.7, 0.8, 1.25, 0.8, 1.0 (Table N3)",
            "C_F = (12 in/d)^(1/9) ≤ 1 for d > 12 in",
            "K_F = 2.54 (F_b), 2.70 (F_t), 2.88 (F_v), 2.40 (F_c), 1.67 (F_c⊥), 1.76 (E_min)",
            "φ = 0.85 (F_b), 0.80 (F_t), 0.75 (F_v), 0.90 (F_c, F_c⊥), 0.85 (E_min)",
        ),
        assumptions=(
            "The reference value comes from the current NDS Supplement for the species, grade and size.",
            "Lumber is incised at most as deep, long and dense as 4.3.8 states.",
        ),
        limitations=(
            NDS_SCOPE,
            "The curvature and taper factors of glulam are not here.",
            "Decking values already hold the repetitive factor: leave repetitive at no for them.",
            "Fire-retardant treatment needs the values of its maker.",
        ),
        sources=(nds2024("2.3, 4.3, 5.3, Appendix N", "Adjustment factors of sawn lumber and glulam, ASD and LRFD."),),
        related=(
            "mechanical/J-6701",
            "mechanical/J-6703",
            "mechanical/J-6705",
        ),
        formula=_formula,
    )
)
