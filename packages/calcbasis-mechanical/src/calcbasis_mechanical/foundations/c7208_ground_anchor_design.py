"""mechanical/C-7208 — Ground anchor: bond length, free length and tendon (FHWA GEC 4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec4, not_negative, positive

CALC_ID = "mechanical/C-7208"
SCOPE = "Follows FHWA GEC 4 of 1999. For first sizes of small straight anchors grouted without pressure; every anchor must be load tested."
# ultimate load transfer in kN/m (Tables 6 and 8)
SOIL = {
    "sand_gravel_loose": 145.0,
    "sand_gravel_medium": 220.0,
    "sand_gravel_dense": 290.0,
    "sand_loose": 100.0,
    "sand_medium": 145.0,
    "sand_dense": 190.0,
    "silty_sand_loose": 70.0,
    "silty_sand_medium": 100.0,
    "silty_sand_dense": 130.0,
    "silt_clay_stiff": 30.0,
    "silt_clay_hard": 60.0,
}
ROCK = {
    "granite_basalt": 730.0,
    "dolomitic_limestone": 580.0,
    "soft_limestone": 440.0,
    "sandstone": 440.0,
    "slate_hard_shale": 360.0,
    "soft_shale": 150.0,
}
OWN = {"own_soil": 2.0, "own_weak_rock": 2.0, "own_rock": 3.0}


def _formula(v, ctx):
    ground, load, tendon = v["ground"], v["design_load"], v["tendon"]
    if ground in OWN:
        transfer, safety = v["load_transfer"], OWN[ground]
        if transfer is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this ground needs load_transfer.",
                hint="Ultimate load per metre: bond stress times the circumference of the hole.",
            )
    elif v["load_transfer"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: load_transfer goes only with own_soil, own_weak_rock or own_rock.",
            hint="Leave load_transfer out to use the value of the table.",
        )
    else:
        transfer, safety = (SOIL[ground], 2.0) if ground in SOIL else (ROCK[ground], 3.0)
    soil = ground in SOIL or ground == "own_soil"
    needed = load * safety / transfer
    least, most = (4.5, 12.0) if soil else (3.0, 10.0)
    bond = max(needed, least)
    if needed > most * (1.0 + 1e-9):
        ctx.warn(
            "bond_too_long", f"More than {most:g} m of bond adds little. Use more anchors or a better anchor type."
        )
    beyond = max(v["wall_height"] / 5.0, 1.5) if v["wall_height"] is not None else 1.5
    free = max(
        v["surface_distance"] + beyond if v["surface_distance"] is not None else 0.0, 4.5 if tendon == "strand" else 3.0
    )
    unit = v["tendon_strength"]
    if unit is None:
        if tendon == "bar":
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a bar needs tendon_strength.",
                hint="Ultimate strength f_pu·A_ps of one bar, such as 835 kN for 32 mm of grade 150.",
            )
        unit = 260.7
    test = v["test_factor"]
    limit = min(0.6, 0.8 / test)
    count = max(math.ceil(load / (limit * unit) * (1.0 - 1e-9)), 1)
    result = {
        "bond_length": bond,
        "bond_length_needed": needed,
        "free_length": free,
        "total_length": free + bond,
        "tendon_count": float(count),
        "tendon_utilization": 100.0 * load / (count * limit * unit),
        "tendon_capacity": count * limit * unit,
        "test_load": test * load,
        "largest_lock_off": 0.7 * count * unit,
        "load_transfer_used": transfer,
        "safety_factor": safety,
    }
    if v["head_depth"] is not None:
        cover = v["head_depth"] + (free + bond / 2.0) * math.sin(math.radians(v["inclination"]))
        result["cover"] = cover
        if soil and cover < 4.5 * (1.0 - 1e-9):
            ctx.warn(
                "little_cover",
                f"The middle of the bond zone lies {cover:.4g} m deep. In soil at least 4.5 m are needed.",
            )
    if not 10.0 <= v["inclination"] <= 45.0:
        ctx.warn("unusual_slope", "Anchors usually slope down by 10 to 45 degrees.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ground anchor: bond length, free length and tendon (FHWA GEC 4)",
        version="1.0.0",
        summary="Bond length of a grouted ground anchor in soil or rock, its free length, the number of strands or bars and the depth of the bond zone, to FHWA GEC 4 (1999), 5.3.",
        keywords=(
            "ground anchor",
            "tieback",
            "tiedown",
            "bond length",
            "unbonded length",
            "free length",
            "strand",
            "prestressing bar",
            "load transfer",
            "FHWA GEC 4",
            "地锚",
            "锚索",
            "锚固段长度",
            "自由段长度",
            "钢绞线根数",
            "预应力锚杆",
        ),
        inputs=(
            positive("design_load", "Design load of the anchor along its axis, without load factors.", "kN", "T_d"),
            Param(
                "ground",
                "Ground along the bond length. loose, medium and dense mean SPT 4 to 10, 11 to 30 and 31 to 50; stiff and hard 10 to 20 and 21 to 40. own_ kinds take load_transfer.",
                kind="choice",
                choices=(*SOIL, *ROCK, *OWN),
            ),
            positive(
                "load_transfer",
                "Your own ultimate load per metre of bond length, for the own_ kinds of ground.",
                "kN/m",
                "q_u",
                False,
            ),
            Param(
                "tendon",
                "Steel of the anchor.",
                kind="choice",
                choices=("strand", "bar"),
                default="strand",
                default_reason="the longer free length",
            ),
            positive(
                "tendon_strength",
                "Ultimate strength of one strand or bar, f_pu·A_ps. Without it a strand of 15 mm, grade 270, with 260.7 kN is used.",
                "kN",
                "F_pu",
                False,
            ),
            positive(
                "surface_distance",
                "Distance along the anchor from its head to the critical failure surface.",
                "m",
                "x_s",
                False,
            ),
            positive("wall_height", "Height of the wall, for the length beyond the failure surface.", "m", "H", False),
            not_negative("head_depth", "Depth of the anchor head below the ground behind it.", "m", "z_h", False),
            Param(
                "inclination",
                "Slope of the anchor below the horizontal.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=90.0,
                default=15.0,
                default_reason="the slope that the manual assumes for first sizes",
            ),
            Param(
                "test_factor",
                "Largest test load over the design load.",
                unit="1",
                symbol="f_t",
                hard_min=1.0,
                hard_max=2.0,
                default=1.33,
                default_reason="the usual test load of the manual",
            ),
        ),
        outputs=(
            Output("bond_length", "Bond length to use.", "m", "L_b"),
            Output("bond_length_needed", "Bond length that the load needs.", "m", "L_n"),
            Output("free_length", "Least free length.", "m", "L_u"),
            Output("total_length", "Free length and bond length.", "m", "L"),
            Output("tendon_count", "Number of strands or bars.", "1", "n"),
            Output("tendon_utilization", "Design load over the allowed force of the tendon.", "percent", "η"),
            Output("tendon_capacity", "Allowed design load of the tendon.", "kN", "T_a"),
            Output("test_load", "Largest test load.", "kN", "T_t"),
            Output("largest_lock_off", "Largest lock-off load that the steel allows.", "kN", "T_l"),
            Output("cover", "Ground above the middle of the bond length.", "m", "z_b"),
            Output("load_transfer_used", "Ultimate load per metre used.", "kN/m", "q"),
            Output("safety_factor", "Safety factor on the bond.", "1", "F_s"),
        ),
        formulas=(
            "L_n = T_d·F_s/q, F_s = 2 in soil and weak rock, 3 in rock",
            "L_b = max(L_n, 4.5 m) in soil, max(L_n, 3 m) in rock",
            "L_u = max(x_s + max(H/5, 1.5 m), L_min), L_min = 4.5 m for strand, 3 m for bar",
            "T_a = n·min(0.6, 0.8/f_t)·F_pu",
            "T_t = f_t·T_d, T_l = 0.7·n·F_pu",
            "z_b = z_h + (L_u + L_b/2)·sin(α)",
            "η = T_d/T_a, L = L_u + L_b",
        ),
        assumptions=(
            "The load per metre is the same over the whole bond length.",
            "The ground behind the wall is level.",
        ),
        limitations=(
            SCOPE,
            "The tables hold for holes up to about 150 mm. Pressure grouting and regrouting can carry much more.",
            "Soils that creep, organic soils and soft clays need special tests.",
            "In strong rock most of the load goes into the upper 1.5 to 3 m of the bond length.",
            "Spacing, corrosion protection, overall stability and the capacity of the wall need their own checks.",
            "GEC 4 is the edition of 1999. Check whether your owner asks for a later rule, such as the AASHTO bridge code.",
        ),
        sources=(
            gec4("5.3.4, 5.3.6 to 5.3.8, Tables 6, 8 and 10", "Free length, bond length, cover and tendon."),
            gec4("Appendix A", "Two worked examples."),
        ),
        related=(
            "mechanical/C-7202",
            "mechanical/C-7203",
            "mechanical/C-7204",
        ),
        formula=_formula,
    )
)
