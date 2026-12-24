"""mechanical/R-7201 — Concrete stress from prestress (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._prestress import (
    CONTROL,
    METHOD,
    SCOPE,
    gb50010,
    signed,
)

CALC_ID = "mechanical/R-7201"


def _formula(v, ctx):
    pre = v["method"] == "pretensioned"
    area, inertia = v["section_area"], v["inertia"]
    down, height = v["bottom_distance"], v["height"]
    if down >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the centroid lies outside the section.",
            hint="bottom_distance is below height.",
        )
    up = height - down
    control, loss = v["control_stress"], v["loss"]
    zone = v["top_tendon_area"]
    top_control = control if v["top_control_stress"] is None else v["top_control_stress"]
    top_loss = loss if v["top_loss"] is None else v["top_loss"]
    if loss >= control or (zone > 0.0 and top_loss >= top_control):
        raise CalcError("invalid_value", f"{CALC_ID}: the loss is above the control stress.", hint="Check the losses.")
    for name in ("tendon_distance", "bar_distance"):
        if v[name] is not None and v[name] > down:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} is outside the section.",
                hint="Distances are measured from the centroid.",
            )
    for part, place in (
        ("top_tendon_area", "top_tendon_distance"),
        ("bar_area", "bar_distance"),
        ("top_bar_area", "top_bar_distance"),
    ):
        if v[part] > 0.0 and v[place] is None:
            raise CalcError("missing_input", f"{CALC_ID}: {part} needs {place}.", hint=f"Enter {place}.")
    main, high = control - loss, top_control - top_loss
    creep, top_creep = v["creep_loss"], v["top_creep_loss"]
    parts = (
        (main * v["tendon_area"], v["tendon_distance"]),
        (high * zone, -(v["top_tendon_distance"] or 0.0)),
        (-creep * v["bar_area"], v["bar_distance"] or 0.0),
        (-top_creep * v["top_bar_area"], -(v["top_bar_distance"] or 0.0)),
    )
    force = sum(a for a, _ in parts)
    moment = sum(a * y for a, y in parts)
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no prestressing force is left.",
            hint="Creep in the bars takes more than the tendons give.",
        )
    other = 0.0 if v["secondary_moment"] is None else v["secondary_moment"] * 1e6
    if pre and other:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: secondary moments belong to post-tensioned members.",
            hint="Leave secondary_moment out.",
        )

    def stress(y):
        return force / area + (moment - other) * y / inertia

    at_main, at_top = stress(v["tendon_distance"]), stress(-(v["top_tendon_distance"] or 0.0))
    ratio = v["modulus_ratio"]
    result = {
        "prestressing_force": force / 1e3,
        "eccentricity": moment / force,
        "bottom_stress": stress(down),
        "top_stress": stress(-up),
        "tendon_level_stress": at_main,
        "effective_stress": main - ratio * at_main if pre else main,
        "zero_stress": main if pre else main + ratio * at_main,
    }
    if zone > 0.0:
        result["top_level_stress"] = at_top
        result["top_effective_stress"] = high - ratio * at_top if pre else high
        result["top_zero_stress"] = high if pre else high + ratio * at_top
    if min(result["bottom_stress"], result["top_stress"]) < 0.0:
        ctx.warn(
            "tension_from_prestress",
            "The prestress alone puts one edge in tension. Check it for the time of construction with mechanical/R-7206.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete stress from prestress (GB/T 50010)",
        version="1.0.0",
        summary="Prestressing force, its eccentricity, the stress of the concrete at both edges and at the tendons, and the effective stress of the tendons to GB/T 50010, 10.1.6 and 10.1.7.",
        keywords=(
            "concrete stress",
            "effective prestress",
            "decompression stress",
            "eccentricity of prestress",
            "pretensioned",
            "post-tensioned",
            "GB/T 50010",
            "混凝土法向预应力",
            "有效预应力",
            "预加力",
            "消压",
        ),
        inputs=(
            METHOD,
            positive(
                "section_area",
                "Area of the section: transformed A_0 for pretensioned, net A_n for post-tensioned members.",
                "mm**2",
                "A",
            ),
            positive("inertia", "Second moment of area of the same section.", "mm**4", "I"),
            positive("bottom_distance", "Distance from its centroid to the bottom edge.", "mm", "y_b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("tendon_area", "Area of the tendons near the bottom.", "mm**2", "A_p"),
            signed("tendon_distance", "Distance of these tendons below the centroid.", "mm", "y_p"),
            CONTROL,
            not_negative(
                "loss",
                "Loss at the stage in question (mechanical/R-7007): the first losses, or all of them.",
                "MPa",
                "σ_l",
            ),
            Param(
                "modulus_ratio",
                "Elastic modulus of the tendon over that of the concrete.",
                unit="1",
                symbol="α_E",
                default=5.65,
                default_reason="strands in C50 concrete, 195000/34500",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero("top_tendon_area", "Area of tendons near the top.", "mm**2", "A_p2", "no tendons at the top"),
            positive("top_tendon_distance", "Distance of these tendons above the centroid.", "mm", "y_p2", False),
            positive(
                "top_control_stress",
                "Control stress of the tendons at the top. Left out: the same as below.",
                "MPa",
                "σ_con2",
                False,
            ),
            not_negative(
                "top_loss", "Loss of the tendons at the top. Left out: the same as below.", "MPa", "σ_l2", False
            ),
            zero("bar_area", "Area of plain bars near the bottom.", "mm**2", "A_s", "no bars counted"),
            positive("bar_distance", "Distance of these bars below the centroid.", "mm", "y_s", False),
            zero(
                "creep_loss",
                "Part of the loss that comes from creep and shrinkage near the bottom, for the bars. Zero at the first stage.",
                "MPa",
                "σ_l5",
                "first stage",
            ),
            zero("top_bar_area", "Area of plain bars near the top.", "mm**2", "A_s2", "no bars counted"),
            positive("top_bar_distance", "Distance of these bars above the centroid.", "mm", "y_s2", False),
            zero(
                "top_creep_loss",
                "The same part near the top. Zero if there are no tendons at the top.",
                "MPa",
                "σ_l5t",
                "no tendons at the top",
            ),
            Param(
                "secondary_moment",
                "Secondary moment of a continuous post-tensioned beam (mechanical/R-7111), positive for tension at the bottom.",
                unit="kN*m",
                symbol="M_2",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "bottom_stress", "Stress of the concrete at the bottom edge. Compression is positive.", "MPa", "σ_pcb"
            ),
            Output("top_stress", "Stress of the concrete at the top edge.", "MPa", "σ_pct"),
            Output("prestressing_force", "Force of all steel on the section.", "kN", "N_p"),
            Output("eccentricity", "Distance of this force below the centroid.", "mm", "e_p"),
            Output("tendon_level_stress", "Stress of the concrete at the lower tendons.", "MPa", "σ_pc"),
            Output("effective_stress", "Effective stress of the lower tendons.", "MPa", "σ_pe"),
            Output(
                "zero_stress", "Stress of the lower tendons when the concrete around them has no stress.", "MPa", "σ_p0"
            ),
            Output("top_level_stress", "Stress of the concrete at the upper tendons.", "MPa", "σ_pc2"),
            Output("top_effective_stress", "Effective stress of the upper tendons.", "MPa", "σ_pe2"),
            Output(
                "top_zero_stress", "Stress of the upper tendons when the concrete there has no stress.", "MPa", "σ_p02"
            ),
        ),
        formulas=(
            "σ_1 = σ_con − σ_l, σ_2 = σ_con2 − σ_l2",
            "N_p = σ_1·A_p + σ_2·A_p2 − σ_l5·A_s − σ_l5t·A_s2",
            "e_p = (σ_1·A_p·y_p − σ_2·A_p2·y_p2 − σ_l5·A_s·y_s + σ_l5t·A_s2·y_s2)/N_p",
            "σ_pc(y) = N_p/A + (N_p·e_p − M_2)·y/I, y is positive downwards",
            "σ_pcb = σ_pc(y_b), σ_pct = σ_pc(y_b − h)",
            "Pretensioned: σ_pe = σ_1 − α_E·σ_pc, σ_p0 = σ_1",
            "Post-tensioned: σ_pe = σ_1, σ_p0 = σ_1 + α_E·σ_pc",
            "Upper tendons in the same way with σ_2",
        ),
        assumptions=("The section is not cracked, and stress grows in a straight line over the height.",),
        limitations=(
            SCOPE,
            "Work out A, I and y_b yourself. Net section: concrete without the ducts, plus the bars times their modulus ratio. Transformed section: also with the tendons.",
            "For the stage right after stressing, take the first losses and creep_loss = 0. For service, take all losses.",
            "The own weight and other loads are not in these stresses.",
        ),
        sources=(
            gb50010("10.1.6", "Stresses of concrete and tendons."),
            gb50010("10.1.7", "Force and eccentricity."),
        ),
        related=(
            "mechanical/R-7007",
            "mechanical/R-7206",
            "mechanical/R-7111",
            "mechanical/R-7005",
        ),
        formula=_formula,
    )
)
