"""mechanical/M-1418 — sliding wear by Archard's law."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import exactly_one, positive
from ._strength import need, optional

CALC_ID = "mechanical/M-1418"
ARCHARD = Source(
    title="Archard's wear law",
    license_status="own_derivation",
    note="The real area of contact is the load over the hardness, F/H. Of the material that slides over one contact length only the share "
    "K breaks away, so the volume is K·F·s/H. With k = K/H the same line describes a test in which only volume, load and way were measured.",
)


def _formula(v, ctx):
    load, area = v["normal_load"], v["wearing_area"]
    if exactly_one(CALC_ID, v, "specific_wear_rate", "wear_coefficient") == "wear_coefficient":
        need(CALC_ID, v, "wear_coefficient", "hardness")
        rate = v["wear_coefficient"] / v["hardness"] * 1e3
    else:
        rate = v["specific_wear_rate"]
    if exactly_one(CALC_ID, v, "sliding_distance", "operating_time") == "operating_time":
        need(CALC_ID, v, "operating_time", "sliding_speed")
        way = v["operating_time"] * 3600.0 * v["sliding_speed"]
    else:
        way = v["sliding_distance"]
    speed = v["sliding_speed"]
    volume = rate * load * way
    pressure, depth = load / area, volume / area
    out = {
        "wear_depth": depth,
        "wear_volume": volume,
        "contact_pressure": pressure,
        "distance": way,
        "wear_rate": rate,
    }
    if speed is not None:
        out["depth_per_hour"] = rate * pressure * speed * 3600.0 * 1e3
        out["friction_pv"] = pressure * speed
    if v["hardness"] is not None:
        out["coefficient"] = rate * v["hardness"] / 1e3
        if pressure >= v["hardness"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pressure of {pressure:.4g} MPa is not below the hardness of the softer part.",
                hint="The whole surface would yield. Check normal_load, wearing_area and hardness (in MPa, not in HB or HRC).",
            )
        if out["coefficient"] > 1.0:
            ctx.warn(
                "coefficient_above_one", "More material would wear off than touches. Check the wear rate and its unit."
            )
    if v["allowable_depth"] is not None:
        out["life_distance"] = v["allowable_depth"] / (rate * pressure) / 1e3
        if speed is not None:
            out["life_hours"] = out["life_distance"] * 1e3 / speed / 3600.0
        if depth > v["allowable_depth"] * (1.0 + 1e-9):
            ctx.warn("worn_out", "The wear depth is above the allowable depth.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sliding wear and wear life (Archard)",
        version="1.0.0",
        summary="Worn volume and depth of a sliding contact from load, way and wear rate, and the way or the time until an allowable "
        "depth is worn off.",
        keywords=(
            "Archard wear",
            "sliding wear",
            "wear depth",
            "specific wear rate",
            "wear coefficient",
            "wear life",
            "磨损量",
            "阿查德磨损",
            "磨损深度",
            "磨损率",
            "磨损寿命",
        ),
        inputs=(
            positive("normal_load", "Force that presses the two parts together.", "N", "F"),
            positive("wearing_area", "Area of the part that wears, always in contact.", "mm**2", "A"),
            optional(
                "specific_wear_rate",
                "Worn volume per load and way, from a test with the same pair.",
                "mm**3/(N*m)",
                "k",
            ),
            optional("wear_coefficient", "Wear coefficient without unit, instead of specific_wear_rate.", None, "K"),
            optional("hardness", "Hardness of the wearing part as a pressure; HV 200 is 1961 MPa.", "MPa", "H"),
            optional("sliding_distance", "Way of sliding. Give this or operating_time.", "m", "s"),
            optional("operating_time", "Time of sliding, with sliding_speed.", "h", "t"),
            optional("sliding_speed", "Sliding speed.", "m/s", "v"),
            optional("allowable_depth", "Depth that may wear off, for the life.", "mm", "h_zul"),
        ),
        outputs=(
            Output("wear_depth", "Depth worn off.", "mm", "h"),
            Output("wear_volume", "Volume worn off.", "mm**3", "V"),
            Output("life_distance", "Way until the allowable depth is worn off.", "km", "s_L"),
            Output("life_hours", "Time until the allowable depth is worn off.", "h", "t_L"),
            Output("depth_per_hour", "Depth worn off per hour.", "um/h", "h_1"),
            Output("contact_pressure", "Mean pressure.", "MPa", "p"),
            Output("friction_pv", "Pressure times speed.", "MPa*m/s", "pv"),
            Output("distance", "Way of sliding.", "m", "s_0"),
            Output("wear_rate", "Worn volume per load and way.", "mm**3/(N*m)", "k_0"),
            Output("coefficient", "Wear coefficient without unit.", "1", "K_0"),
        ),
        formulas=(
            "k_0 = k or K/H; s_0 = s or v·t",
            "V = k_0·F·s_0, p = F/A, h = V/A = k_0·p·s_0",
            "s_L = h_zul/(k_0·p), t_L = s_L/v, h_1 = k_0·p·v",
        ),
        assumptions=(
            "The wear rate stays the same over the whole way; running in is not counted.",
            "The part wears evenly over the area and the area does not change.",
        ),
        limitations=(
            "The wear rate of one pair changes by powers of ten with lubrication, dirt, heat and surface. Take it from a test close to the real case.",
            "Above a limit of pressure or speed mild wear turns into severe wear and the line no longer holds.",
            "If the contact runs over a longer track, the track wears by its own share of the way.",
        ),
        sources=(ARCHARD,),
        related=("mechanical/M-3404", "mechanical/M-7313", "mechanical/M-1402"),
        formula=_formula,
    )
)
