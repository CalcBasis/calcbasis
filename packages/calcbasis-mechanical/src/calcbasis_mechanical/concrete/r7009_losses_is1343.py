"""mechanical/R-7009 — Losses of prestress (IS 1343)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    is1343,
)
from ._prestress import interpolate

CALC_ID = "mechanical/R-7009"

_DRYING = {50.0: ((25.0, 535.0), (50.0, 420.0), (75.0, 330.0)), 80.0: ((25.0, 300.0), (50.0, 240.0), (75.0, 190.0))}
_OWN = ((30.0, 35.0), (35.0, 45.0), (45.0, 65.0), (50.0, 75.0), (60.0, 95.0))
_SIZE = ((100.0, 1.0), (200.0, 0.85), (300.0, 0.75), (500.0, 0.70))
_RELAX = {
    "normal": ((0.5, 0.0), (0.6, 3.0), (0.7, 5.0), (0.8, 8.0)),
    "low": ((0.5, 0.0), (0.6, 1.0), (0.7, 2.5), (0.8, 4.5)),
}


def _formula(v, ctx):
    f, young, before = v["concrete_strength"], v["release_strength"], v["method"] == "pre_tensioned"
    if not 30.0 * (1.0 - 1e-9) <= f <= 60.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only for M30 to M60.",
            hint="Stronger grades need values from tests or the literature.",
        )
    if young > f * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: release_strength is above concrete_strength.",
            hint="It is the cube strength on the day of the prestress.",
        )
    jack, strong, steel = v["jack_stress"], v["tendon_strength"], v["tendon_modulus"]
    area, inertia, e, tendons = v["area"], v["inertia"], v["eccentricity"], v["tendon_area"]
    friction = 0.0
    if v["friction_length"] > 0.0 or v["friction_angle"] > 0.0:
        if before:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: friction in a duct belongs to post_tensioned.",
                hint="Leave friction_length and friction_angle out.",
            )
        if v["friction_curve"] is None or v["friction_wave"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: friction needs friction_curve and friction_wave.",
                hint="The code gives 0.25 and 0.0046 per metre for strand in bright metal ducts.",
            )
        friction = jack * (
            1.0
            - math.exp(
                -(v["friction_curve"] * math.radians(v["friction_angle"]) + v["friction_wave"] * v["friction_length"])
            )
        )
    slip = 0.0
    if v["slip"] > 0.0:
        if v["slip_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: slip needs slip_length.",
                hint="Without friction it is the length of the tendon.",
            )
        slip = v["slip"] / (v["slip_length"] * 1e3) * steel
    start = jack - friction - slip
    if start <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: friction and slip use up the whole prestress.",
            hint="Check jack_stress, slip and slip_length.",
        )
    flex = 1.0 / area + e**2 / inertia
    own, later = v["release_moment"] * 1e6 * e / inertia, v["lasting_moment"] * 1e6 * e / inertia
    ratio = steel / (5000.0 * math.sqrt(young))
    if before:
        elastic = max(ratio * (start * tendons * flex - own) / (1.0 + ratio * tendons * flex), 0.0)
    else:
        elastic = 0.0 if v["tendons"] == 1 else max(0.5 * ratio * (start * tendons * flex - own), 0.0)
    transfer = start - elastic
    pressure = transfer * tendons * flex - later
    creep = max(steel / (5000.0 * math.sqrt(f)) * v["creep_coefficient"] * pressure, 0.0)
    if v["shrinkage_strain"] is None:
        damp, size = v["humidity"], v["notional_size"]
        if size is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the shrinkage needs notional_size.",
                hint="Two times the area over the perimeter that can dry. Or give shrinkage_strain.",
            )
        dry, wet = interpolate(_DRYING[50.0], f), interpolate(_DRYING[80.0], f)
        strain = interpolate(_OWN, f) + interpolate(_SIZE, size) * (dry + (wet - dry) * (damp - 50.0) / 30.0)
    else:
        strain = v["shrinkage_strain"]
    shrinkage = strain * 1e-6 * steel
    level = transfer / strong
    if level > 0.8 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tendon stress is above 0.8·f_pu, the end of Table 6.",
            hint="Lower jack_stress.",
        )
    relaxation = 3.0 * interpolate(_RELAX[v["relaxation_class"]], level) / 100.0 * transfer
    whole = friction + slip + elastic + creep + shrinkage + relaxation
    if whole >= jack:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the losses use up the whole prestress.",
            hint="Check the section, the forces and the creep coefficient.",
        )
    if jack > 0.76 * strong * (1.0 + 1e-9):
        ctx.warn("jack_stress_too_high", "The stress at the jack is above 76 % of the strength of the tendon.")
    if pressure > f / 3.0 * (1.0 + 1e-9):
        ctx.warn(
            "creep_not_linear",
            "The concrete stress at the tendon is above a third of its strength, so creep grows faster than the stress.",
        )
    return {
        "friction_loss": friction,
        "slip_loss": slip,
        "elastic_loss": elastic,
        "creep_loss": creep,
        "shrinkage_loss": shrinkage,
        "relaxation_loss": relaxation,
        "total_loss": whole,
        "loss_share": 100.0 * whole / jack,
        "transfer_stress": transfer,
        "effective_stress": jack - whole,
        "effective_force": (jack - whole) * tendons / 1e3,
        "concrete_stress": pressure,
        "shrinkage_used": strain,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Losses of prestress (IS 1343)",
        version="1.0.0",
        summary="Losses from friction, slip at the anchorage, elastic shortening, creep, shrinkage and relaxation for pre-tensioned and post-tensioned members, to IS 1343:2012, clause 19.5.",
        keywords=(
            "loss of prestress",
            "friction loss",
            "anchorage slip",
            "elastic shortening",
            "creep loss",
            "shrinkage loss",
            "relaxation loss",
            "IS 1343",
            "Indian standard",
            "印度规范",
            "预应力损失",
            "松弛损失",
        ),
        inputs=(
            Param(
                "method",
                "pre_tensioned: stressed before the concrete is cast. post_tensioned: stressed against the hard concrete.",
                kind="choice",
                choices=("pre_tensioned", "post_tensioned"),
            ),
            positive("jack_stress", "Tendon stress at the jack.", "MPa", "f_pj"),
            positive("tendon_strength", "Characteristic strength of the tendons.", "MPa", "f_pu"),
            positive("tendon_modulus", "Elastic modulus of the tendons, from the maker.", "MPa", "E_p"),
            positive("tendon_area", "Area of all tendons.", "mm**2", "A_p"),
            Param("relaxation_class", "Relaxation of the steel.", kind="choice", choices=("low", "normal")),
            positive("area", "Area of the section.", "mm**2", "A"),
            positive("inertia", "Second moment of area of the section.", "mm**4", "I"),
            not_negative("eccentricity", "Distance from the centroid to the tendons.", "mm", "e"),
            zero(
                "release_moment",
                "Moment that acts when the prestress is transferred, as a rule from own weight.",
                "kN*m",
                "M_o",
                "no moment helps, on the safe side",
            ),
            zero(
                "lasting_moment", "Moment from all lasting loads.", "kN*m", "M_g", "no moment helps, on the safe side"
            ),
            CUBE_STRENGTH,
            positive("release_strength", "Cube strength of the concrete when it is prestressed.", "MPa", "f_ci"),
            Param(
                "tendons",
                "Number of tendons that are stressed one after the other, for post_tensioned.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="more than one tendon",
            ),
            zero("friction_length", "Length of the duct from the jack to the section.", "m", "x", "no friction"),
            zero(
                "friction_angle",
                "Sum of all angles that the tendon turns up to there.",
                "deg",
                "α",
                "a straight tendon",
            ),
            positive("friction_curve", "Friction coefficient in curves.", "1", "μ", False),
            positive("friction_wave", "Coefficient for unwanted waves of the duct.", "1/m", "k", False),
            zero("slip", "Slip at the anchorage.", "mm", "Δ_s", "no slip"),
            positive("slip_length", "Length over which the slip spreads.", "m", "l_s", False),
            positive(
                "creep_coefficient", "Final creep coefficient for the age at loading, from 6.2.5 of the code.", "1", "φ"
            ),
            positive(
                "shrinkage_strain",
                "Shrinkage in millionths, if it is known. Left out: from 6.2.4 of the code.",
                "1",
                "ε_s",
                False,
            ),
            Param(
                "humidity",
                "Mean humidity of the air, for the shrinkage.",
                unit="percent",
                symbol="RH",
                default=50.0,
                default_reason="dry air, on the safe side",
                hard_min=50.0,
                hard_max=80.0,
            ),
            positive(
                "notional_size",
                "Two times the area over the perimeter that can dry, for the shrinkage.",
                "mm",
                "h_o",
                False,
            ),
        ),
        outputs=(
            Output("total_loss", "All losses.", "MPa", "Δf"),
            Output("loss_share", "All losses over the jack stress.", "percent", "p_l"),
            Output("effective_stress", "Tendon stress after all losses.", "MPa", "f_pe"),
            Output("effective_force", "Force of all tendons after all losses.", "kN", "P_e"),
            Output("friction_loss", "Friction in the duct.", "MPa", "Δf_1"),
            Output("slip_loss", "Slip at the anchorage.", "MPa", "Δf_2"),
            Output("elastic_loss", "Elastic shortening of the concrete.", "MPa", "Δf_3"),
            Output("creep_loss", "Creep.", "MPa", "Δf_4"),
            Output("shrinkage_loss", "Shrinkage.", "MPa", "Δf_5"),
            Output("relaxation_loss", "Relaxation of the steel over a long time.", "MPa", "Δf_6"),
            Output("transfer_stress", "Tendon stress just after the transfer.", "MPa", "f_pi"),
            Output("concrete_stress", "Lasting concrete stress at the tendons.", "MPa", "f_c"),
            Output("shrinkage_used", "Shrinkage that was used, in millionths.", "1", "ε"),
        ),
        formulas=(
            "Δf_1 = f_pj·[1 − exp(−(μ·α + k·x))]",
            "Δf_2 = Δ_s·E_p/l_s, f_0 = f_pj − Δf_1 − Δf_2",
            "g = 1/A + e²/I, m = E_p/(5000·√f_ci)",
            "Pre-tensioned: Δf_3 = m·(f_0·A_p·g − M_o·e/I)/(1 + m·A_p·g); more than one post-tensioned tendon: Δf_3 = m·(f_0·A_p·g − M_o·e/I)/2",
            "f_pi = f_0 − Δf_3, f_c = f_pi·A_p·g − M_g·e/I, Δf_4 = φ·f_c·E_p/(5000·√f_ck)",
            "Δf_5 = ε·E_p, ε = ε_ca + k_h·ε_cd from 6.2.4",
            "Δf_6 = 3·r·f_pi, r from Table 6 for f_pi/f_pu",
        ),
        assumptions=(
            "Creep comes from the concrete stress just after the transfer. This is a little more than the mean stress of the code, so it is on the safe side.",
            "Friction, slip and the force of the tendons are taken at one section. The tendons count as one at their centroid.",
            "All of the autogenous shrinkage is counted, also the part before the transfer.",
        ),
        limitations=(
            SCOPE_IS,
            "The code prints k per metre for x. For M40 it prints no autogenous shrinkage, and the straight line between M35 and M45 is used.",
            "Slip over a tendon with friction spreads over a shorter length than the tendon. Work out this length first.",
            "For unbonded tendons the creep comes from the mean stress over the whole length.",
            "Losses in heated beds and from loads on the sides are not included.",
        ),
        sources=(
            is1343("19.5.1, 19.5.2 and Table 6", "Largest stress and losses."),
            is1343("6.2.3 to 6.2.5", "Elastic modulus, shrinkage and creep."),
        ),
        related=(
            "mechanical/R-7604",
            "mechanical/R-7605",
            "mechanical/R-7008",
            "mechanical/R-7001",
        ),
        formula=_formula,
    )
)
