"""mechanical/R-7605 — Prestressed beam: stresses in use and at transfer (IS 1343)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    is1343,
)

CALC_ID = "mechanical/R-7605"


def _formula(v, ctx):
    f, young = v["concrete_strength"], v["release_strength"]
    if not 30.0 * (1.0 - 1e-9) <= f <= 60.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: only for M30 to M60.", hint="The lines of Figures 7 and 8 end there."
        )
    if young < 0.5 * f * (1.0 - 1e-9) or young > f * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: release_strength must be between half and the whole of concrete_strength.",
            hint="The code allows no transfer below half of the strength.",
        )
    way = (f - 30.0) / 30.0
    given = v["transfer_factor"]
    if v["method"] == "pre_tensioned":
        if given is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pre-tensioned work needs transfer_factor from Figure 8B.",
                hint="The figure starts at 0.51 for M40 and falls towards M60.",
            )
        factor = given
    else:
        if given is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: transfer_factor is only for pre-tensioned work.", hint="Leave it out."
            )
        factor = 0.54 + (0.37 - 0.54) * way
    steady = 0.41 * 30.0 + (0.35 * 60.0 - 0.41 * 30.0) * way
    growing = 0.34 * 30.0 + (0.27 * 60.0 - 0.34 * 30.0) * way
    first, last = v["transfer_force"] * 1e3, v["final_force"] * 1e3
    if last > first * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: final_force is above transfer_force.", hint="Losses only lower the force."
        )
    area, top, bottom, e = v["area"], v["top_modulus"], v["bottom_modulus"], v["eccentricity"]

    def edges(force, moment):
        m = moment * 1e6
        return force / area - force * e / top + m / top, force / area + force * e / bottom - m / bottom

    at_top, at_bottom = edges(first, v["transfer_moment"])
    use_top, use_bottom = edges(last, v["service_moment"])
    tension = 0.0 if v["member_type"] == "type_1" else 3.0
    service_tension = tension
    if v["lasting_moment"] is not None:
        if v["lasting_moment"] > v["service_moment"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: lasting_moment is above service_moment.", hint="It is a part of it."
            )
        lasting = min(edges(last, v["lasting_moment"]))
        result = {"lasting_stress": lasting}
        if v["member_type"] == "type_2" and lasting >= 0.0:
            service_tension = 4.5
    else:
        result = {}
    press = {"transfer": factor * young}
    result.update(
        {
            "transfer_top": at_top,
            "transfer_bottom": at_bottom,
            "service_top": use_top,
            "service_bottom": use_bottom,
            "transfer_limit": press["transfer"],
            "steady_limit": steady,
            "growing_limit": growing,
            "tension_limit": service_tension,
        }
    )
    uses = [
        max(at_top, at_bottom) / press["transfer"],
        use_top / growing,
        use_bottom / steady,
        first / area / (0.8 * press["transfer"]),
        last / area / (0.8 * growing),
    ]
    pulls = ((min(at_top, at_bottom), tension), (min(use_top, use_bottom), service_tension))
    passed = True
    for stress, limit in pulls:
        if stress < 0.0:
            if limit > 0.0:
                uses.append(-stress / limit)
            if -stress > limit * (1.0 + 1e-9) + 1e-9:
                passed = False
    result["utilization"] = 100.0 * max(uses)
    if max(uses[:5]) > 1.0 + 1e-9:
        ctx.warn("pressure_too_high", "A pressure in the concrete is above its limit.")
    if not passed:
        ctx.warn(
            "tension_too_high",
            "A tension in the concrete is above the limit of this type of member. Use more prestress, more depth or another type.",
        )
    result["tension_ok"] = 1.0 if passed else 0.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed beam: stresses in use and at transfer (IS 1343)",
        version="1.0.0",
        summary="Stresses at the top and bottom of an uncracked prestressed beam at transfer and in use, against the allowed pressure and tension for type 1 and type 2 members, to IS 1343:2012, 24.2 and 24.3.",
        keywords=(
            "allowable stress",
            "prestressed beam",
            "transfer stress",
            "service stress",
            "type 1",
            "type 2",
            "IS 1343",
            "Indian standard",
            "印度规范",
            "预应力梁应力",
            "允许应力",
            "放张",
        ),
        inputs=(
            Param(
                "method", "How the tendons are stressed.", kind="choice", choices=("post_tensioned", "pre_tensioned")
            ),
            Param(
                "member_type",
                "type_1: no tension at all. type_2: tension, but no cracks that can be seen.",
                kind="choice",
                choices=("type_1", "type_2"),
            ),
            CUBE_STRENGTH,
            positive("release_strength", "Cube strength of the concrete at the transfer.", "MPa", "f_ci"),
            positive(
                "transfer_factor",
                "For pre_tensioned: allowed pressure over f_ci, read from Figure 8B of the code.",
                "1",
                "k_t",
                False,
            ),
            positive("area", "Area of the section.", "mm**2", "A"),
            positive("top_modulus", "Section modulus for the top edge.", "mm**3", "Z_t"),
            positive("bottom_modulus", "Section modulus for the bottom edge.", "mm**3", "Z_b"),
            not_negative("eccentricity", "Distance of the tendons below the centroid.", "mm", "e"),
            positive("transfer_force", "Prestressing force just after the transfer.", "kN", "P_i"),
            positive("final_force", "Prestressing force after all losses.", "kN", "P_e"),
            not_negative("transfer_moment", "Moment at the transfer, as a rule from own weight.", "kN*m", "M_i"),
            not_negative("service_moment", "Moment from all loads in use, without load factors.", "kN*m", "M_s"),
            not_negative(
                "lasting_moment",
                "Part of it from lasting loads. For type 2 it can raise the tension limit.",
                "kN*m",
                "M_g",
                False,
            ),
        ),
        outputs=(
            Output(
                "utilization",
                "Largest stress over its limit. Tension in a type 1 member is not in this number, see tension_ok.",
                "percent",
                "η",
            ),
            Output("tension_ok", "1 if the tension is within its limit, else 0.", "1", "k_o"),
            Output("transfer_top", "Stress at the top at the transfer, pressure positive.", "MPa", "f_1"),
            Output("transfer_bottom", "Stress at the bottom at the transfer.", "MPa", "f_2"),
            Output("service_top", "Stress at the top in use.", "MPa", "f_3"),
            Output("service_bottom", "Stress at the bottom in use.", "MPa", "f_4"),
            Output("transfer_limit", "Largest pressure at the transfer.", "MPa", "f_ct"),
            Output(
                "steady_limit",
                "Largest pressure in use where loads do not raise it (zone I), here at the bottom.",
                "MPa",
                "f_c1",
            ),
            Output(
                "growing_limit",
                "Largest pressure in use where loads raise it (zone II), here at the top.",
                "MPa",
                "f_c2",
            ),
            Output("tension_limit", "Largest tension in use.", "MPa", "f_t"),
            Output("lasting_stress", "Smallest stress under the lasting loads.", "MPa", "f_g"),
        ),
        formulas=(
            "f_top = P/A − P·e/Z_t + M/Z_t, f_bottom = P/A + P·e/Z_b − M/Z_b",
            "Post-tensioned: f_ct = k_t·f_ci, k_t from 0.54 for M30 to 0.37 for M60 on a straight line",
            "f_c1 from 0.41·f_ck for M30 to 0.35·f_ck for M60 on a straight line",
            "f_c2 from 0.34·f_ck for M30 to 0.27·f_ck for M60 on a straight line",
            "Mean pressure: P/A ≤ 0.8 times these limits",
            "f_t = 0 for type 1, 3 MPa for type 2, 4.5 MPa for type 2 if the lasting loads leave no tension",
        ),
        assumptions=(
            "The section is not cracked, and the moments pull the bottom. The tendons lie below the centroid.",
        ),
        limitations=(
            SCOPE_IS,
            "The straight lines for f_c1 and f_c2 are drawn between the stresses in MPa. Lines between the factors would give up to 3 % more between M30 and M60.",
            "The printed text of Figure 8B could only be read in part, so pre-tensioned work needs your own reading.",
            "Joints between precast parts must have no tension at any time.",
            "Type 3 members, which may crack, are not covered.",
            "Check the section at the end of the beam as well, where the moment is small.",
        ),
        sources=(
            is1343("24.2.1", "Tension limits of the types."),
            is1343("24.3.1, 24.3.2, Figures 7 and 8", "Pressure limits."),
        ),
        related=(
            "mechanical/R-7604",
            "mechanical/R-7009",
            "mechanical/R-7203",
            "mechanical/R-7603",
        ),
        formula=_formula,
    )
)
