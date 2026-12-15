"""mechanical/B-701 — bolt group loaded in its plane by an eccentric force (elastic vector method)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bolt_group import BOLT_GROUP_ELASTIC, BOLTS, OWN_STATICS, bolt_group, reject

CALC_ID = "mechanical/B-701"


def _formula(v, ctx):
    group = bolt_group(v["bolts"], CALC_ID)
    fx, fy = v["force_x"] or 0.0, v["force_y"] or 0.0
    mz = (v["moment_z"] or 0.0) * 1000.0  # N·mm
    if not any((fx, fy, mz)):
        raise reject(
            CALC_ID, "all forces and moments are zero or missing", "Give at least one of force_x, force_y, moment_z."
        )
    point = {}
    for name, fallback in (("load_point_x", group.cx), ("load_point_y", group.cy)):
        if v[name] is None:
            point[name] = fallback
            if fx or fy:
                ctx.default_used(
                    name,
                    fallback,
                    "mm",
                    "the force is taken to act through the centroid of the bolt group because this coordinate of "
                    "the load point was not given.",
                )
        else:
            point[name] = v[name]
    rx, ry = point["load_point_x"] - group.cx, point["load_point_y"] - group.cy
    mz_c = mz + rx * fy - ry * fx
    n = group.count
    polar = group.j

    best = None
    for index, (px, py) in enumerate(group.points):
        x, y = px - group.cx, py - group.cy
        vx = fx / n - mz_c * y / polar
        vy = fy / n + mz_c * x / polar
        resultant = math.hypot(vx, vy)
        if best is None or resultant > best[0] * (1.0 + 1e-12):
            best = (resultant, index, px, py, vx, vy)
    resultant, index, px, py, vx, vy = best

    out = {
        "max_bolt_force": resultant,
        "max_bolt_index": float(index),
        "location_x": px,
        "location_y": py,
        "bolt_force_x": vx,
        "bolt_force_y": vy,
        "direct_shear_per_bolt": math.hypot(fx, fy) / n,
        "moment_z_at_centroid": mz_c / 1000.0,
        "torsion_force_at_extreme": abs(mz_c)
        * max(math.hypot(x - group.cx, y - group.cy) for x, y in group.points)
        / polar,
        "centroid_x": group.cx,
        "centroid_y": group.cy,
        "polar_sum": polar,
    }
    if v["bolt_shear_capacity"] is not None:
        out["utilization"] = resultant / v["bolt_shear_capacity"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "capacity_exceeded",
                f"The most loaded bolt carries {out['utilization']:.2f} times the bolt shear capacity given.",
            )
    ctx.warn(
        "elastic_method",
        "The elastic method assumes the plate is rigid and every bolt deforms in proportion to its distance from "
        "the centroid. It is conservative compared with the instantaneous-centre method (mechanical/B-31), "
        "which allows for the non-linear behaviour of the bolts.",
    )
    return out


def _force(name: str, axis: str) -> Param:
    return Param(
        name,
        f"Force on the joint in {axis}, in the plane of the bolt group. Optional: omit if zero.",
        unit="N",
        symbol=f"F_{axis}",
        required=False,
        hard_min=-1.0e9,
        hard_max=1.0e9,
    )


def _load_point(name: str, axis: str) -> Param:
    return Param(
        name,
        f"{axis} coordinate of a point on the line of action of the force, in the same coordinate system as the "
        "bolts. Optional: defaults to the centroid of the bolt group.",
        unit="mm",
        required=False,
        hard_min=-1.0e5,
        hard_max=1.0e5,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Bolt group in eccentric shear, elastic method",
        version="1.0.0",
        summary=(
            "Shear force on each bolt of a group of identical bolts loaded in the plane of the group by a force "
            "that does not pass through its centroid, and by an in-plane moment, by the elastic vector method: "
            "the direct share F/n plus a torsional share proportional to the distance from the centroid. Returns "
            "the most loaded bolt, its force components and position, and its utilization if a bolt shear "
            "capacity is given. Works for any bolt layout."
        ),
        keywords=(
            "bolt group",
            "eccentric shear",
            "eccentric load",
            "elastic method",
            "bolt torsion",
            "most loaded bolt",
            "螺栓组",
            "螺栓群",
            "偏心受剪",
            "扭矩",
            "弹性法",
        ),
        inputs=(
            BOLTS,
            _force("force_x", "x"),
            _force("force_y", "y"),
            Param(
                "moment_z",
                "Moment applied in the plane of the group (about the z axis), in addition to the moment of the "
                "force about the centroid. Right-hand rule. Optional: omit if zero.",
                unit="N*m",
                symbol="M_z",
                required=False,
                hard_min=-1.0e9,
                hard_max=1.0e9,
            ),
            _load_point("load_point_x", "x"),
            _load_point("load_point_y", "y"),
            Param(
                "bolt_shear_capacity",
                "Shear force one bolt may carry (allowable or design resistance, from mechanical/B-12, B-19, "
                "B-22 or B-28). Optional and without default.",
                unit="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("max_bolt_force", "Resultant shear force on the most loaded bolt.", "N", "R_max"),
            Output("max_bolt_index", "Row number of the most loaded bolt in the bolts table, counted from 0.", "1"),
            Output("location_x", "x of the most loaded bolt.", "mm"),
            Output("location_y", "y of the most loaded bolt.", "mm"),
            Output("bolt_force_x", "x component of the force on the most loaded bolt.", "N", "R_x"),
            Output("bolt_force_y", "y component of the force on the most loaded bolt.", "N", "R_y"),
            Output("direct_shear_per_bolt", "Direct share of the force, |F| / n.", "N", "F/n", intermediate=True),
            Output(
                "moment_z_at_centroid",
                "In-plane moment about the centroid of the group, including the moment of the force.",
                "N*m",
                "M_z,c",
            ),
            Output(
                "torsion_force_at_extreme",
                "Torsional share on the bolt farthest from the centroid, |M_z,c| · r_max / Σr².",
                "N",
                intermediate=True,
            ),
            Output("centroid_x", "x of the centroid of the bolt group.", "mm", "x̄", intermediate=True),
            Output("centroid_y", "y of the centroid of the bolt group.", "mm", "ȳ", intermediate=True),
            Output("polar_sum", "Σ r² of the bolts about the centroid.", "mm**2", "J_u", intermediate=True),
            Output("utilization", "max_bolt_force / bolt_shear_capacity (only when it is given).", "1"),
        ),
        formulas=(
            "M_z,c = M_z + (x_F − x̄) · F_y − (y_F − ȳ) · F_x",
            "J_u = Σ [ (x_i − x̄)² + (y_i − ȳ)² ]",
            "R_x,i = F_x / n − M_z,c · (y_i − ȳ) / J_u ;  R_y,i = F_y / n + M_z,c · (x_i − x̄) / J_u",
            "R_i = √(R_x,i² + R_y,i²) ;  R_max = max R_i",
        ),
        assumptions=(
            "All bolts are identical and share the direct force equally.",
            "The connected plate is rigid and turns about the centroid of the bolt group; the force on each bolt "
            "from the moment is proportional to its distance from the centroid and perpendicular to the radius.",
            "Friction between the plates is ignored: the bolts bear on the holes.",
        ),
        limitations=(
            "Loads in the plane of the group only. For tension and bending out of the plane use mechanical/B-702 "
            "or B-703.",
            "Gives bolt forces, not a code check: check the most loaded bolt with mechanical/B-12, B-19, B-22 or B-28.",
            "Conservative for ductile bolts; the instantaneous-centre method (mechanical/B-31) gives higher group "
            "strengths.",
        ),
        sources=(BOLT_GROUP_ELASTIC, OWN_STATICS),
        related=("mechanical/B-700", "mechanical/B-702", "mechanical/B-09", "mechanical/B-31", "mechanical/B-12"),
        formula=_formula,
    )
)
