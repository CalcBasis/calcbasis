"""mechanical/N-3106 — air a spray booth has to exhaust."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OSHA_SPRAY

CALC_ID = "mechanical/N-3106"


def _formula(v, ctx):
    limit = 100.0 * v["explosive_limit"]
    ratio = 4.0 * (100.0 - limit) * v["vapour_ratio"] / limit
    out = {"dilution_ratio": ratio}
    dilution = None
    if v["liquid_flow"] is not None:
        dilution = ratio * v["liquid_flow"]
        out["dilution_flow"] = dilution
        out["vapour_flow"] = v["vapour_ratio"] * v["liquid_flow"]
    table = {
        ("electrostatic_no_operator", "large"): (50.0, 50.0, 75.0),
        ("electrostatic_no_operator", "small"): (100.0, 75.0, 125.0),
        ("air_operated_light_draught", "large"): (100.0, 75.0, 125.0),
        ("air_operated_light_draught", "small"): (150.0, 125.0, 175.0),
        ("air_operated_strong_draught", "large"): (150.0, 125.0, 175.0),
        ("air_operated_strong_draught", "small"): (200.0, 150.0, 250.0),
    }[(v["operation"], v["booth_size"])]
    velocity = table[0] * 0.00508
    out["design_velocity"] = velocity
    out["velocity_low"] = table[1] * 0.00508
    out["velocity_high"] = table[2] * 0.00508
    face = None
    if v["opening_area"] is not None:
        face = 3600.0 * velocity * v["opening_area"]
        out["face_flow"] = face
    both = [x for x in (dilution, face) if x is not None]
    if both:
        out["governing_flow"] = max(both)
    if v["crossdraft"] is not None and v["crossdraft"] > 100.0 * 0.00508:
        ctx.warn(
            "crossdraft_too_strong",
            "The draught across the booth is above the 100 feet a minute the rule says should not be allowed, "
            "which carries the spray out of the booth whatever the exhaust is.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Air a spray booth has to exhaust, by solvent dilution and by the velocity into its openings (29 CFR "
            "1910.94)"
        ),
        version="1.0.0",
        summary=(
            "Air a spray booth has to exhaust, after paragraph (c)(6) of 29 CFR 1910.94: enough to hold the "
            "solvent vapour at a quarter of its lower explosive limit, which the rule writes as four times the "
            "air the limit alone would need, and at the same time enough to keep the velocity into the openings "
            "of the booth at the value table G-10 asks for."
        ),
        keywords=(
            "spray booth ventilation",
            "solvent dilution ventilation",
            "lower explosive limit",
            "spray booth face velocity",
            "paint booth exhaust",
            "喷漆室排风",
            "溶剂稀释通风",
            "爆炸下限",
            "喷漆室风速",
            "喷涂通风",
        ),
        inputs=(
            Param(
                "vapour_ratio",
                "Volume of vapour that one volume of the liquid gives off. The rule prints 30.4 cubic feet for each gallon of toluene, which is 227 volumes of vapour for each volume of liquid.",
                unit="1",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "explosive_limit",
                "Lower explosive limit of the solvent, as a share of the air by volume. Toluene is 0.014, which the rule writes as 1.4 %.",
                unit="1",
                symbol="L",
                hard_min=0.0001,
                hard_max=0.5,
            ),
            Param(
                "liquid_flow",
                "Liquid that evaporates in the booth. Leave it out to get the air for each volume of liquid alone.",
                unit="m**3/h",
                symbol="V_l",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "opening_area",
                "Area of the openings of the booth that the air comes in through. Leave it out not to work the velocity side out.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "booth_size",
                "Size of the booth, as table G-10 splits it. The table calls a booth large when it is big enough for the operator to be inside it.",
                kind="choice",
                choices=["large", "small"],
                default="large",
                default_reason="a booth the operator can stand in",
            ),
            Param(
                "operation",
                "Line of table G-10 the work falls on: electrostatic or automatic airless guns with nobody in the booth and almost no draught across it, air operated guns with a draught of up to 50 feet a minute, or air operated guns with a draught of up to 100 feet a minute.",
                kind="choice",
                choices=["electrostatic_no_operator", "air_operated_light_draught", "air_operated_strong_draught"],
                default="air_operated_light_draught",
                default_reason="hand held air operated guns in an ordinary draught",
            ),
            Param(
                "crossdraft",
                "Draught across the booth, to check it against the rule. Leave it out not to check.",
                unit="m/s",
                symbol="v_c",
                hard_min=0.0,
                hard_max=10.0,
                required=False,
            ),
        ),
        outputs=(
            Output("dilution_ratio", "Air each volume of liquid needs.", "1", "R"),
            Output("dilution_flow", "Air the dilution needs.", "m**3/h", "L_d"),
            Output("design_velocity", "Velocity table G-10 asks for into the openings.", "m/s", "v_t"),
            Output("velocity_low", "Lower end of the range that line of the table gives.", "m/s", "v_lo"),
            Output("velocity_high", "Upper end of that range.", "m/s", "v_hi"),
            Output("face_flow", "Air that velocity needs over the openings.", "m**3/h", "L_f"),
            Output("governing_flow", "The larger of the two, which the booth has to be built for.", "m**3/h", "L_g"),
            Output("vapour_flow", "Vapour the liquid gives off.", "m**3/h", "V_v"),
        ),
        formulas=(
            "R = 4·(100 − 100·L)·V_r/(100·L)",
            "L_d = R·V_l",
            "L_f = 3600·v_t·A",
            "L_g = the larger of L_d and L_f",
        ),
        assumptions=(
            "All the solvent that is sprayed evaporates inside the booth, which is what the rule takes.",
            (
                "The vapour mixes evenly with the air of the booth, so the mean concentration stands for the worst "
                "place in it."
            ),
            (
                "The volume of vapour each volume of liquid gives is the one the rule tabulates for the solvent, at "
                "room temperature."
            ),
        ),
        limitations=(
            (
                "The rule is a United States federal regulation. A design in another country follows its own rule, "
                "and the figures of table G-10 may differ."
            ),
            (
                "The four in the formula is what holds the mean concentration at a quarter of the lower explosive "
                "limit. A spray gun makes a cloud far richer than the mean right at its nozzle, which no dilution "
                "figure covers."
            ),
            (
                "The rule says a draught across the booth above 100 feet a minute, which is 0.51 m/s, should not be "
                "allowed at all, whatever the exhaust is."
            ),
            (
                "Where a booth holds several guns or several solvents, the air of each of them has to be added up, "
                "which this does not do."
            ),
        ),
        sources=(OSHA_SPRAY,),
        related=(
            "mechanical/N-3105",
            "mechanical/N-3103",
            "mechanical/N-3102",
            "mechanical/N-3001",
        ),
        formula=_formula,
    )
)
