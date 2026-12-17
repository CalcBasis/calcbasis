"""mechanical/V-6201 — load on the legs of a leg-supported vessel under weight and overturning moment."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6201"
G = 9.80665

THEORY = Source(
    title="Distribution of weight and overturning moment to equally spaced supports on a circle (statics); "
    "the usual treatment of leg-supported vessels, for example Moss, Pressure Vessel Design Manual, "
    "procedure for unbraced legs",
    license_status="method_cited",
    note="N equally spaced legs on a circle of diameter D have the second moment N·D²/8 about any axis "
    "through the centre (N of 3 or more), so the leg furthest from the axis carries 4·M/(N·D) from the "
    "moment, added to or taken from its share W/N of the weight. The value is the largest over all "
    "directions of the moment. The horizontal force is shared equally when the legs are alike in the "
    "direction of the force; a leg held against rotation at the vessel and pinned at the base then bends "
    "with F·L/N at its top, half of that with a fixed base. Statics restated from memory; the book was not read.",
)


def _formula(v, ctx):
    count, circle = v["leg_count"], v["leg_circle_diameter"]
    weight = v["mass"] * G
    force, height, length = v["lateral_force"], v["force_height"], v["leg_length"]
    moment = v["overturning_moment"]
    if moment is None:
        if force is None or height is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give overturning_moment, or lateral_force with force_height.",
                hint="The moment is taken at the level of the leg base plates.",
            )
        moment = force * height / 1e3  # kN·m
    elif height is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: overturning_moment and force_height were both given.",
            hint="Give the moment, or the force and its height, not both.",
        )
    from_moment = 4.0 * moment * 1e6 / (count * circle)  # N
    share = weight / count
    out = {
        "maximum_leg_load": (share + from_moment) / 1e3,
        "minimum_leg_load": (share - from_moment) / 1e3,
        "moment_load_per_leg": from_moment / 1e3,
        "weight_per_leg": share / 1e3,
        "overturning_moment_used": moment,
    }
    if share - from_moment < 0.0:
        ctx.warn(
            "leg_uplift",
            f"The least loaded leg is in tension ({(share - from_moment) / 1e3:.4g} kN): its anchor bolts and "
            "base plate must carry the uplift.",
        )
    if force is not None:
        out["shear_per_leg"] = force / count
        if length is not None:
            out["leg_bending_moment"] = force * length / count / 1e3
    elif length is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: leg_length was given without lateral_force.",
            hint="The bending moment in a leg needs the horizontal force.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leg loads of a leg-supported vessel",
        version="1.0.0",
        summary=(
            "Largest compression and smallest load (or uplift) in the legs of a vessel on equally spaced "
            "legs under weight and an overturning moment from wind or earthquake, with the shear and the "
            "bending moment per leg from the horizontal force."
        ),
        keywords=(
            "leg supports",
            "vessel legs",
            "leg load",
            "support legs",
            "uplift",
            "overturning moment",
            "unbraced legs",
            "支腿",
            "支腿载荷",
            "腿式支座",
            "单腿最大压力",
            "支腿拉力",
        ),
        inputs=(
            Param(
                "mass",
                "Mass of the vessel for the load case: operating for the largest compression, empty for the "
                "largest uplift.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
            ),
            Param("leg_count", "Number of legs, equally spaced.", unit="1", symbol="N", whole=True, hard_min=3.0),
            Param(
                "leg_circle_diameter",
                "Diameter of the circle through the leg centroids.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overturning_moment",
                "Overturning moment at the leg base plates (give this, or the force and its height).",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "lateral_force",
                "Horizontal force from wind or earthquake (optional).",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "force_height",
                "Height of the horizontal force above the leg base plates: the centre of wind area, or the "
                "centre of gravity for earthquake (optional, with the force, instead of the moment).",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "leg_length",
                "Free length of a leg from the base plate to its attachment (optional, with the force).",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("maximum_leg_load", "Largest compression in a leg.", "kN", "Q_max"),
            Output("minimum_leg_load", "Load in the least loaded leg; negative means uplift.", "kN", "Q_min"),
            Output("shear_per_leg", "Horizontal force per leg.", "kN", "V"),
            Output("leg_bending_moment", "Bending moment at the top of a leg pinned at its base.", "kN*m", "M_leg"),
            Output("moment_load_per_leg", "Leg load from the moment alone, 4·M/(N·D).", "kN", "Q_M", intermediate=True),
            Output("weight_per_leg", "Share of the weight, W/N.", "kN", "W/N", intermediate=True),
            Output("overturning_moment_used", "Overturning moment used.", "kN*m", "M", intermediate=True),
        ),
        formulas=(
            "M = F·H when the moment is not given",
            "Q_max = W/N + 4·M/(N·D);  Q_min = W/N − 4·M/(N·D), with W = m·g",
            "V = F/N;  M_leg = F·L/N",
        ),
        assumptions=(
            "Three or more identical legs equally spaced on a circle; the vessel is rigid against the legs.",
            "The horizontal force is shared equally; legs pinned at the base and held against rotation by "
            "the vessel. A fixed base halves the bending moment.",
        ),
        limitations=(
            "Legs with a strong and a weak axis share the horizontal force by stiffness, not equally; "
            "braced legs carry it in the bracing.",
            "Local stresses in the shell at the leg attachment, the leg as a beam-column and the base plate "
            "are not checked.",
        ),
        sources=(THEORY,),
        related=("mechanical/V-6104", "mechanical/V-6304", "mechanical/V-6107"),
        formula=_formula,
    )
)
