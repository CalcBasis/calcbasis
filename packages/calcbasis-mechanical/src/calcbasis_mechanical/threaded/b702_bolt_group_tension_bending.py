"""mechanical/B-702 — bolt group in tension and bending, rigid plate turning about the bolt centroid."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._bolt_group import BOLT_GROUP_ELASTIC, BOLTS, OWN_STATICS, bolt_group, reject

CALC_ID = "mechanical/B-702"


def _formula(v, ctx):
    group = bolt_group(v["bolts"], CALC_ID)
    fz = v["force_z"] or 0.0
    mx, my = ((v[name] or 0.0) * 1000.0 for name in ("moment_x", "moment_y"))  # N·mm
    if not any((fz, mx, my)):
        raise reject(
            CALC_ID, "all forces and moments are zero or missing", "Give at least one of force_z, moment_x, moment_y."
        )
    point = {}
    for name, fallback in (("load_point_x", group.cx), ("load_point_y", group.cy)):
        if v[name] is None:
            point[name] = fallback
            if fz:
                ctx.default_used(
                    name,
                    fallback,
                    "mm",
                    "the axial force is taken to act through the centroid of the bolt group because this "
                    "coordinate of its point of application was not given.",
                )
        else:
            point[name] = v[name]
    rx, ry = point["load_point_x"] - group.cx, point["load_point_y"] - group.cy
    mx_c = mx + ry * fz
    my_c = my - rx * fz
    n = group.count

    if group.collinear:
        ux, uy = group.line_direction
        along = mx_c * ux + my_c * uy
        scale = abs(fz) * max(abs(x - group.cx) + abs(y - group.cy) for x, y in group.points) + abs(mx_c) + abs(my_c)
        if abs(along) > 1e-9 * max(scale, 1e-12):
            raise reject(
                CALC_ID,
                "all bolts lie on one straight line and the loading has a moment about that line "
                f"({along / 1000.0:g} N·m), which the bolts alone cannot resist",
                "Add bolts off that line, or account for the contact of the plates (the moment is then carried by "
                "bolt tension and plate compression together).",
            )
        gradient = -(-mx_c * uy + my_c * ux) / group.j

        def force(x: float, y: float) -> float:
            return fz / n + gradient * (x * ux + y * uy)
    else:
        det = group.ix * group.iy - group.ixy**2
        grad_x = -(my_c * group.ix + mx_c * group.ixy) / det
        grad_y = (mx_c * group.iy + my_c * group.ixy) / det

        def force(x: float, y: float) -> float:
            return fz / n + grad_x * x + grad_y * y

    forces = [force(px - group.cx, py - group.cy) for px, py in group.points]
    index = max(range(n), key=lambda i: forces[i])
    low = min(forces)
    out = {
        "max_bolt_tension": forces[index],
        "max_bolt_index": float(index),
        "location_x": group.points[index][0],
        "location_y": group.points[index][1],
        "min_bolt_force": low,
        "direct_tension_per_bolt": fz / n,
        "moment_x_at_centroid": mx_c / 1000.0,
        "moment_y_at_centroid": my_c / 1000.0,
        "centroid_x": group.cx,
        "centroid_y": group.cy,
        "sum_y_squared": group.ix,
        "sum_x_squared": group.iy,
        "sum_xy": group.ixy,
    }
    if forces[index] <= 0.0:
        ctx.warn(
            "no_bolt_in_tension",
            "No bolt is in tension: the loading presses the plate onto its support. The bolts carry no external "
            "tensile load in this case.",
        )
    elif low < 0.0:
        ctx.warn(
            "bolts_in_compression",
            "Some bolts come out with a compressive force. Bolts cannot push; in a real joint the plates bear on "
            "each other on that side and the neutral axis moves towards the compressed edge, which raises the "
            "tension in the other bolts. Use mechanical/B-703 (rotation about an edge) or the hosted "
            "mechanical/B-34 (with a compression zone) when the plates are not held closed by preload.",
        )
    if v["bolt_tension_capacity"] is not None and forces[index] > 0.0:
        out["utilization"] = forces[index] / v["bolt_tension_capacity"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "capacity_exceeded",
                f"The most loaded bolt carries {out['utilization']:.2f} times the bolt tension capacity given.",
            )
    return out


def _moment(name: str, axis: str) -> Param:
    return Param(
        name,
        f"Moment applied to the joint about the {axis} axis (in the plane of the bolts), in addition to the moment "
        "of the axial force. Right-hand rule. Optional: omit if zero.",
        unit="N*m",
        symbol=f"M_{axis}",
        required=False,
        hard_min=-1.0e9,
        hard_max=1.0e9,
    )


def _load_point(name: str, axis: str) -> Param:
    return Param(
        name,
        f"{axis} coordinate of the point where the axial force acts, in the same coordinate system as the bolts. "
        "Optional: defaults to the centroid of the bolt group.",
        unit="mm",
        required=False,
        hard_min=-1.0e5,
        hard_max=1.0e5,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Bolt group in tension and bending (rigid plate, no compression zone)",
        version="1.0.0",
        summary=(
            "Axial force on each bolt of a group of identical bolts under a force along the bolt axes and moments "
            "about axes in the plane of the group, assuming a rigid plate that turns about the centroid of the "
            "bolt group, so that the bolts alone carry the load (no contact pressure between the plates). Works "
            "for any layout, including unsymmetric ones (uses Σxy). Returns the most loaded bolt and the lowest "
            "bolt force, with a warning when bolts would be in compression."
        ),
        keywords=(
            "bolt group tension",
            "bolt group bending",
            "moment on bolt group",
            "bolt tension from moment",
            "flange bolts bending",
            "螺栓组受拉",
            "螺栓组受弯",
            "螺栓群",
            "弯矩",
            "最大螺栓拉力",
        ),
        inputs=(
            BOLTS,
            Param(
                "force_z",
                "Force along the bolt axes, positive pulling the plate off its support (tension in the bolts). "
                "Optional: omit if zero.",
                unit="N",
                symbol="F_z",
                required=False,
                hard_min=-1.0e9,
                hard_max=1.0e9,
            ),
            _moment("moment_x", "x"),
            _moment("moment_y", "y"),
            _load_point("load_point_x", "x"),
            _load_point("load_point_y", "y"),
            Param(
                "bolt_tension_capacity",
                "Tensile force one bolt may carry (allowable or design resistance). Optional and without default.",
                unit="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("max_bolt_tension", "Largest axial force on any bolt from the external load.", "N", "F_max"),
            Output("max_bolt_index", "Row number of the most loaded bolt in the bolts table, counted from 0.", "1"),
            Output("location_x", "x of the most loaded bolt.", "mm"),
            Output("location_y", "y of the most loaded bolt.", "mm"),
            Output("min_bolt_force", "Lowest axial force on any bolt; negative means compression.", "N", "F_min"),
            Output("direct_tension_per_bolt", "F_z / n.", "N", intermediate=True),
            Output("moment_x_at_centroid", "Moment about the centroidal x axis.", "N*m", "M_x,c", intermediate=True),
            Output("moment_y_at_centroid", "Moment about the centroidal y axis.", "N*m", "M_y,c", intermediate=True),
            Output("centroid_x", "x of the centroid of the bolt group.", "mm", "x̄", intermediate=True),
            Output("centroid_y", "y of the centroid of the bolt group.", "mm", "ȳ", intermediate=True),
            Output("sum_y_squared", "Σ (y − ȳ)².", "mm**2", "I_x,u", intermediate=True),
            Output("sum_x_squared", "Σ (x − x̄)².", "mm**2", "I_y,u", intermediate=True),
            Output("sum_xy", "Σ (x − x̄)(y − ȳ).", "mm**2", "I_xy,u", intermediate=True),
            Output("utilization", "max_bolt_tension / bolt_tension_capacity (only when it is given).", "1"),
        ),
        formulas=(
            "M_x,c = M_x + (y_F − ȳ) · F_z ;  M_y,c = M_y − (x_F − x̄) · F_z",
            "F_i = F_z / n + [ (M_x,c · I_y,u + M_y,c · I_xy,u) · (y_i − ȳ) − (M_y,c · I_x,u + M_x,c · I_xy,u) · "
            "(x_i − x̄) ] / (I_x,u · I_y,u − I_xy,u²)",
            "F_max = max F_i ;  F_min = min F_i",
        ),
        assumptions=(
            "All bolts are identical, and the plate is rigid and turns about the centroid of the bolt group, so "
            "each bolt's force varies linearly with its position.",
            "The bolts alone carry the external load: no contact pressure between the plates. This fits a joint "
            "whose interface stays fully closed by preload, where the centroid of the bolts is close to the "
            "centroid of the contact area, or a joint on flexible supports; it does not fit a plate that tips "
            "about its edge.",
            "Preload is not included: the result is the share of the external load. In a preloaded joint only a "
            "fraction of it (the load factor, mechanical/B-04) adds to the bolt force while the joint stays closed.",
        ),
        limitations=(
            "When the plates are in contact on the compressed side, the method underestimates the tension in the "
            "outer bolts; use mechanical/B-703 or the hosted mechanical/B-34.",
            "Loads along the bolt axes and moments only; for shear in the plane of the group use mechanical/B-701.",
            "Gives bolt forces, not a code check.",
        ),
        sources=(BOLT_GROUP_ELASTIC, OWN_STATICS),
        related=("mechanical/B-700", "mechanical/B-701", "mechanical/B-703", "mechanical/B-34", "mechanical/B-04"),
        formula=_formula,
    )
)
