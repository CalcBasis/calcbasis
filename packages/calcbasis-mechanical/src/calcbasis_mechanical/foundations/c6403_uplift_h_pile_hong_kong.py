"""mechanical/C-6403 — Driven H-piles in uplift, and lateral stiffness of the soil (Hong Kong)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import hk_foundations, not_negative, positive
from ._mass import between

CALC_ID = "mechanical/C-6403"
SCOPE = "Follows the Code of Practice for Foundations 2017 of the Buildings Department, Hong Kong."
# Table 5.1 in kN/m³: dry or moist, submerged
STIFFNESS = ((10.0, 2200.0, 1300.0), (30.0, 6600.0, 4400.0), (50.0, 17600.0, 10700.0))


def _formula(v, ctx):
    method, tested, permanent = v["method"], v["trial_piles"] == "yes", v["duration"] == "permanent"
    force = 0.0
    doubt = False
    for row in v["layers"]:
        number = row["spt"]
        if method == "uniform":
            stress = 2.0 * v["uniform_friction"] if number >= 10.0 else 0.0
        elif method == "beta":
            stress = min(v["beta"] * row["effective_stress"], 120.0)
            doubt = doubt or number < 20.0 or v["beta"] > 0.2 * (1.0 + 1e-9)
        else:
            stress = min(1.5 * number, 120.0) if tested else min(0.75 * number, 60.0)
        force += v["perimeter"] * row["thickness"] * stress
    if doubt and not tested:
        ctx.warn("trial_piles_needed", "Trial piles are needed: a layer has N below 20, or β is above 0.2.")
    if permanent and method != "uniform":
        force *= 0.5
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no layer gives shaft friction.",
            hint="The uniform method needs N of 10 or more.",
        )
    result = {"shaft_ultimate": force}
    ground = v["ground_weight"]
    held = force
    if ground is not None:
        held = min(force, ground)
        if ground < force:
            ctx.warn("ground_lifts", "The weight of the soil around the pile sets the limit, not the friction.")
    safety = 2.0 if method == "uniform" else v["safety_factor"]
    if method != "uniform" and safety < 3.0 * (1.0 - 1e-9) and not tested:
        ctx.warn("small_safety", "A safety factor below 3 needs trial piles.")
    own = v["pile_weight"]
    allowed = held / safety + own
    result |= {"ultimate": held + own, "allowable": allowed, "shaft_allowable": held / safety}
    load = v["load"]
    if load is not None:
        use = 100.0 * load / allowed
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The uplift load is {use:.4g} % of the allowable resistance.")
    if v["lateral_spt"] is not None:
        number = v["lateral_spt"]
        if not 4.0 <= number <= 50.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table for the lateral stiffness holds for N from 4 to 50.",
                hint="Leave lateral_spt out.",
            )
        row = next(r for r in STIFFNESS if number <= r[0])
        single = row[2] if v["submerged"] == "yes" else row[1]
        ratio, group = v["spacing_ratio"], 1.0
        if ratio is not None:
            if ratio < 3.0 * (1.0 - 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the group factors start at a spacing of 3 diameters.",
                    hint="The code asks for another method, for example an elastic continuum.",
                )
            group = between(min(ratio, 8.0), (3.0, 4.0, 6.0, 8.0), (0.25, 0.40, 0.70, 1.00))
        result |= {"subgrade_constant": single * group, "single_constant": single, "group_factor": group}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Driven H-piles in uplift, and lateral stiffness of the soil (Hong Kong)",
        version="1.0.0",
        summary="Ultimate and allowable uplift resistance of a driven steel H-pile in granular soil by three methods, and the constant of horizontal subgrade reaction for laterally loaded piles, to the Hong Kong Code of Practice for Foundations 2017, 5.3.3 and 5.3.4.",
        keywords=(
            "香港 工字钢桩 上拔",
            "工字钢桩",
            "pull on a steel pile in Hong Kong",
            "uplift pile",
            "tension pile",
            "H-pile",
            "shaft friction",
            "beta method",
            "SPT",
            "Hong Kong foundation code",
            "horizontal subgrade reaction",
            "pile group factor",
            "anchorage resistance",
            "香港地基守则",
            "抗拔桩",
            "H型钢桩",
            "桩侧摩阻力",
            "水平地基反力系数",
            "群桩折减",
            "标准贯入",
            "上拔",
        ),
        inputs=(
            Param(
                "method",
                "How the friction is found. uniform: the same friction in all layers with N of 10 or more. beta: from the effective stress. spt: from N.",
                kind="choice",
                choices=("uniform", "beta", "spt"),
                default="uniform",
                default_reason="needs no trial piles",
            ),
            Param(
                "layers",
                "Layers of granular soil along the pile.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "thickness",
                        "Length of the pile in the layer.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("spt", "Uncorrected mean N value.", unit="1", symbol="N_i", hard_min=0.0),
                    Param(
                        "effective_stress",
                        "Mean vertical effective stress in the layer. Used by the beta method.",
                        unit="kPa",
                        symbol="σ_v'",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive("perimeter", "Perimeter of the pile that the soil grips.", "m", "U"),
            Param(
                "uniform_friction",
                "Allowable friction of the uniform method, 10 kPa or less.",
                unit="kPa",
                symbol="f_a",
                hard_min=0.0,
                hard_max=10.0,
                default=10.0,
                default_reason="largest value of the code",
            ),
            Param(
                "beta",
                "Shaft coefficient of the beta method, 0.1 to 0.4.",
                unit="1",
                symbol="β",
                hard_min=0.05,
                hard_max=0.4,
                default=0.2,
                default_reason="largest value without trial piles",
            ),
            Param(
                "trial_piles",
                "yes if trial piles have proved the friction.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="on the safe side",
            ),
            Param(
                "duration",
                "Duration of the uplift load.",
                kind="choice",
                choices=("transient", "permanent"),
                default="permanent",
                default_reason="halves the friction, on the safe side",
            ),
            Param(
                "safety_factor",
                "Safety factor of the beta and spt methods. Never below 2.",
                unit="1",
                symbol="F_s",
                hard_min=2.0,
                hard_max=6.0,
                default=3.0,
                default_reason="general value of the code",
            ),
            not_negative("pile_weight", "Effective weight of the pile.", "kN", "W_p"),
            positive(
                "ground_weight",
                "Effective weight of the soil cone and column that one pile of a close group can lift. Leave it out for a single pile.",
                "kN",
                "W_g",
                False,
            ),
            positive("load", "Uplift load.", "kN", "T", False),
            positive(
                "lateral_spt", "N value of the soil near the pile head, for the lateral stiffness.", "1", "N_h", False
            ),
            Param(
                "submerged",
                "yes if this soil lies below the water.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="gives the softer soil",
            ),
            positive(
                "spacing_ratio",
                "Pile spacing in the direction of the lateral load over the pile diameter.",
                "1",
                "s_d",
                False,
            ),
        ),
        outputs=(
            Output("allowable", "Allowable uplift resistance.", "kN", "R_a"),
            Output("ultimate", "Ultimate uplift resistance.", "kN", "R_u"),
            Output("shaft_ultimate", "Ultimate friction of the shaft.", "kN", "Q_u"),
            Output("shaft_allowable", "Allowable part without the weight of the pile.", "kN", "Q_a"),
            Output("utilization", "Load over allowable resistance.", "percent", "η"),
            Output(
                "subgrade_constant",
                "Constant of horizontal subgrade reaction, with the group factor.",
                "kN/m**3",
                "n_h",
            ),
            Output("single_constant", "The same for a single pile.", "kN/m**3", "n_h1"),
            Output("group_factor", "Factor for the group.", "1", "R_g"),
        ),
        formulas=(
            "uniform: τ_s = 2·f_a",
            "beta: τ_s = min(β·σ_v', 120 kPa)",
            "spt: τ_s = min(1.5·N_i, 120 kPa), without trial piles min(0.75·N_i, 60 kPa)",
            "Q_u = U·Σ τ_s·l_i, half of it for permanent load with beta and spt",
            "Q_a = min(Q_u, W_g)/F_s, F_s = 2 for uniform",
            "R_u = min(Q_u, W_g) + W_p, R_a = Q_a + W_p",
            "n_h = R_g·n_h1",
        ),
        assumptions=(
            "The three methods hold for driven steel H-piles in granular soil.",
            "The limit from the weight of the soil is set on the ultimate resistance, and the safety factor is then used on it too.",
            "A value of N between two rows of the table for n_h uses the row above it.",
        ),
        limitations=(
            SCOPE,
            "The code normally asks for a proof test of tension piles.",
            "Rock sockets use the bond between grout and rock instead (C-6401).",
            "If the pile head moves more than 25 mm sideways, the code asks for second-order effects.",
            "The soil cone opens 1 in 4 for N of 30 or more, and not at all for softer soil.",
        ),
        sources=(
            hk_foundations(
                "5.3.3 and 5.3.4, Tables 5.1 and 5.2", "Uplift friction, weight of the soil cone, lateral stiffness."
            ),
        ),
        related=(
            "mechanical/C-6401",
            "mechanical/C-6503",
            "mechanical/C-6602",
        ),
        formula=_formula,
    )
)
