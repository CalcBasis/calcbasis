"""mechanical/W-03 — combined stress in a fillet weld group (weld-as-line elastic method)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._group import OWN_GEOMETRY, SEGMENTS, WELD_AS_LINE, line_group

CALC_ID = "mechanical/W-03"


def _reject(calc_id: str, problem: str, hint: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        f"{calc_id} does not apply to these inputs: {problem}. No result is returned.",
        hint=hint,
        details={"violations": [problem]},
    )


def evaluate(v, ctx, throat: float, calc_id: str) -> dict[str, float]:
    """Stress state of the weld group for a given throat (shared with mechanical/W-06)."""
    group = line_group(v["segments"], calc_id, ctx)
    fx, fy, fz = (v[name] or 0.0 for name in ("force_x", "force_y", "force_z"))
    mx, my, mz = ((v[name] or 0.0) * 1000.0 for name in ("moment_x", "moment_y", "moment_z"))  # N·mm
    if not any((fx, fy, fz, mx, my, mz)):
        raise _reject(
            calc_id,
            "all forces and moments are zero or missing",
            "Give at least one of force_x, force_y, force_z, moment_x, moment_y, moment_z.",
        )

    # Point where the forces act. Defaults to the centroid, in the weld plane.
    point = {}
    for name, fallback in (("load_point_x", group.cx), ("load_point_y", group.cy), ("load_point_z", 0.0)):
        if v[name] is None:
            point[name] = fallback
            if fx or fy or fz:
                ctx.default_used(
                    name,
                    fallback,
                    "mm",
                    "forces are taken to act through the centroid of the weld group, in the weld plane, "
                    "because this coordinate of the load point was not given.",
                )
        else:
            point[name] = v[name]
    rx, ry, rz = point["load_point_x"] - group.cx, point["load_point_y"] - group.cy, point["load_point_z"]

    # Moments about the centroid: applied moments plus r × F.
    mx_c = mx + ry * fz - rz * fy
    my_c = my + rz * fx - rx * fz
    mz_c = mz + rx * fy - ry * fx

    area = throat * group.length
    inertia_x, inertia_y, inertia_xy = throat * group.ix, throat * group.iy, throat * group.ixy
    polar = inertia_x + inertia_y

    if group.collinear:
        # One straight weld line: it can only resist the bending moment that varies stress along the line.
        x1, y1 = group.points[0]
        x2, y2 = group.points[1]
        ux, uy = (x2 - x1) / math.hypot(x2 - x1, y2 - y1), (y2 - y1) / math.hypot(x2 - x1, y2 - y1)
        extent = max(math.hypot(x - group.cx, y - group.cy) for x, y in group.points)
        scale = (abs(fx) + abs(fy) + abs(fz)) * extent + abs(mx_c) + abs(my_c) + abs(mz_c)
        along = mx_c * ux + my_c * uy
        if abs(along) > 1e-9 * max(scale, 1e-12):
            raise _reject(
                calc_id,
                "all welds lie on one straight line and the loading produces a bending moment about that line "
                f"({along / 1000.0:g} N·m), which a line weld cannot resist in this method",
                "Add welds off that line (for example a weld on the other side or returns), or move the load so "
                "that it does not bend the joint about the weld line.",
            )
        gradient = -(-mx_c * uy + my_c * ux) / polar

        def normal(x: float, y: float) -> float:
            return fz / area + gradient * (x * ux + y * uy)
    else:
        det = inertia_x * inertia_y - inertia_xy**2
        grad_x = -(my_c * inertia_x + mx_c * inertia_xy) / det
        grad_y = (mx_c * inertia_y + my_c * inertia_xy) / det

        def normal(x: float, y: float) -> float:
            return fz / area + grad_x * x + grad_y * y

    best = None
    lowest_normal = math.inf
    for px, py in group.points:
        x, y = px - group.cx, py - group.cy
        tau_x = fx / area - mz_c * y / polar
        tau_y = fy / area + mz_c * x / polar
        sigma = normal(x, y)
        lowest_normal = min(lowest_normal, sigma)
        resultant = math.sqrt(tau_x**2 + tau_y**2 + sigma**2)
        if best is None or resultant > best[0] * (1.0 + 1e-12):
            best = (resultant, px, py, tau_x, tau_y, sigma)
    resultant, px, py, tau_x, tau_y, sigma = best

    if lowest_normal < 0.0:
        ctx.warn(
            "compression_carried_by_weld",
            "Part of the weld group is in compression normal to the joint plane. This method lets the weld carry "
            "it. In a real joint the parts usually bear on each other there, which shifts the neutral axis; "
            "the result is then conservative for the tension side only if the parts are in firm contact.",
        )
    out = {
        "max_stress": resultant,
        "max_force_per_length": resultant * throat,
        "location_x": px,
        "location_y": py,
        "shear_stress_x": tau_x,
        "shear_stress_y": tau_y,
        "normal_stress_z": sigma,
        "weld_area": area,
        "centroid_x": group.cx,
        "centroid_y": group.cy,
        "moment_x_at_centroid": mx_c / 1000.0,
        "moment_y_at_centroid": my_c / 1000.0,
        "moment_z_at_centroid": mz_c / 1000.0,
        "inertia_x": inertia_x,
        "inertia_y": inertia_y,
        "product_of_inertia": inertia_xy,
        "polar_inertia": polar,
        "total_length": group.length,
    }
    return out


def _formula(v, ctx):
    out = evaluate(v, ctx, v["throat_thickness"], CALC_ID)
    out.pop("total_length")
    resultant = out["max_stress"]
    if v["allowable_stress"] is not None:
        out["utilization"] = resultant / v["allowable_stress"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "allowable_exceeded",
                f"The largest weld stress is {out['utilization']:.2f} times the allowable stress given.",
            )
    return out


def load_params() -> tuple[Param, ...]:
    """Force, moment and load-point inputs (shared with mechanical/W-06)."""
    return (
        _force("force_x", "x", "shear in the joint plane"),
        _force("force_y", "y", "shear in the joint plane"),
        _force("force_z", "z", "normal to the joint plane, positive pulling the attached part away (tension)"),
        _moment("moment_x", "x", "bending"),
        _moment("moment_y", "y", "bending"),
        _moment("moment_z", "z", "torsion in the joint plane"),
        _load_point("load_point_x", "x", "the centroid of the weld group"),
        _load_point("load_point_y", "y", "the centroid of the weld group"),
        _load_point("load_point_z", "z (distance from the weld plane)", "0, the weld plane"),
    )


def _force(name: str, axis: str, meaning: str) -> Param:
    return Param(
        name,
        f"Force on the joint in {axis}: {meaning}. Optional: omit if zero.",
        unit="N",
        symbol=f"F_{axis}",
        required=False,
        hard_min=-1.0e9,
        hard_max=1.0e9,
    )


def _moment(name: str, axis: str, meaning: str) -> Param:
    return Param(
        name,
        f"Moment applied to the joint about the {axis} axis, in addition to the moment of the forces about the "
        f"centroid: {meaning}. Right-hand rule. Optional: omit if zero.",
        unit="N*m",
        symbol=f"M_{axis}",
        required=False,
        hard_min=-1.0e9,
        hard_max=1.0e9,
    )


def _load_point(name: str, axis: str, fallback: str) -> Param:
    return Param(
        name,
        f"{axis} coordinate of the point where the forces act, in the same coordinate system as the segments. "
        f"Optional: defaults to {fallback}.",
        unit="mm",
        required=False,
        hard_min=-1.0e5,
        hard_max=1.0e5,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Combined stress in a fillet weld group",
        version="1.0.0",
        summary=(
            "Largest stress on the throat of a fillet weld group under any combination of forces and moments: "
            "in-plane shear (F_x, F_y), force normal to the joint plane (F_z), torsion (M_z) and bending (M_x, M_y), "
            "including the moments from a load applied away from the centroid. Elastic weld-as-line method: direct "
            "stresses, torsion and bending are superposed and combined vectorially at each weld end point, and the "
            "largest resultant is returned with its location. The result is compared with an allowable weld "
            "stress chosen by the engineer; no code resistance check is made."
        ),
        keywords=(
            "weld stress",
            "weld group",
            "eccentric load",
            "bracket",
            "torsion",
            "bending",
            "fillet weld",
            "combined stress",
            "weld as line",
            "焊缝应力",
            "焊缝组",
            "偏心载荷",
            "组合应力",
        ),
        inputs=(
            SEGMENTS,
            Param(
                "throat_thickness",
                "Effective throat thickness a, the same for all welds (from mechanical/W-01).",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=3.0,
                soft_max=30.0,
                range_reason="Load-carrying fillet welds usually have throats between 3 mm and about 30 mm.",
            ),
            *load_params(),
            Param(
                "allowable_stress",
                "Allowable stress on the weld throat for this resultant. Optional and without default: it depends on "
                "the design code, filler metal and load type. If given, the utilization is returned.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("max_stress", "Largest resultant stress on the throat.", "MPa", "f_max"),
            Output("max_force_per_length", "Largest force per unit weld length, f_max · a.", "N/mm", "q_max"),
            Output("utilization", "max_stress / allowable_stress (only when allowable_stress is given).", "1"),
            Output("location_x", "x of the weld point with the largest stress.", "mm"),
            Output("location_y", "y of the weld point with the largest stress.", "mm"),
            Output("shear_stress_x", "In-plane stress component in x at that point.", "MPa", "τ_x"),
            Output("shear_stress_y", "In-plane stress component in y at that point.", "MPa", "τ_y"),
            Output("normal_stress_z", "Component normal to the joint plane at that point (tension +).", "MPa", "σ_z"),
            Output("weld_area", "Total throat area a · L.", "mm**2", "A"),
            Output("centroid_x", "x of the weld group centroid.", "mm", "x̄", intermediate=True),
            Output("centroid_y", "y of the weld group centroid.", "mm", "ȳ", intermediate=True),
            Output("moment_x_at_centroid", "Total bending moment about x at the centroid.", "N*m", intermediate=True),
            Output("moment_y_at_centroid", "Total bending moment about y at the centroid.", "N*m", intermediate=True),
            Output("moment_z_at_centroid", "Total torsional moment at the centroid.", "N*m", intermediate=True),
            Output("inertia_x", "Second moment of the throat area about the centroidal x axis.", "mm**4", "I_x", True),
            Output("inertia_y", "Second moment of the throat area about the centroidal y axis.", "mm**4", "I_y", True),
            Output("product_of_inertia", "Product of inertia of the throat area.", "mm**4", "I_xy", True),
            Output("polar_inertia", "Polar moment of the throat area, I_x + I_y.", "mm**4", "J", True),
        ),
        formulas=(
            "M_c = M + r × F,  r = load point − centroid   (all moments taken about the centroid of the group)",
            "A = a · L ;  I_x = a · I_x,u ;  I_y = a · I_y,u ;  I_xy = a · I_xy,u ;  J = I_x + I_y",
            "τ_x = F_x / A − M_z,c · y / J ;  τ_y = F_y / A + M_z,c · x / J",
            "σ_z = F_z / A + [ (M_x,c · I_y + M_y,c · I_xy) · y − (M_y,c · I_x + M_x,c · I_xy) · x ] / (I_x · I_y − I_xy²)",
            "f = √(τ_x² + τ_y² + σ_z²), evaluated at every segment end point (x, y measured from the centroid)",
        ),
        assumptions=(
            "The joined parts are rigid compared with the welds and stresses are elastic and linear over the group.",
            "Welds are lines of uniform throat thickness; stress is uniform across the throat.",
            "The stress resultant is treated as acting on the throat regardless of its direction (no distinction "
            "between longitudinal and transverse loading), which is the conservative textbook convention.",
            "The largest stress occurs at a segment end point, which holds because each component varies linearly.",
        ),
        limitations=(
            "Not a code check: no directional method (EN 1993-1-8), no instantaneous-centre method (AISC), "
            "no partial safety factors. Compare with an allowable stress appropriate to your code.",
            "Static strength only: no fatigue, no residual stresses, no base-metal or heat-affected-zone check.",
            "All welds must have the same throat thickness.",
            "A group on one straight line cannot take bending about that line; such requests are refused.",
        ),
        sources=(WELD_AS_LINE, OWN_GEOMETRY),
        related=(
            "mechanical/W-01",
            "mechanical/W-02",
            "mechanical/W-04",
            "mechanical/W-06",
            "mechanical/W-10",
            "mechanical/W-17",
        ),
        formula=_formula,
    )
)
