"""mechanical/B-28 — ordinary and bearing-type high-strength bolts to GB 50017."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from .._gb import GB_50017


def _formula(v, ctx):
    d, planes = v["bolt_diameter"], v["shear_planes"]
    a_e = v["effective_area"]
    f_t = v["tension_strength"]
    threads = v["shear_plane"] == "threads"
    high_strength = v["bolt_type"] == "high_strength_bearing"
    missing = []
    if threads and a_e is None:
        missing.append("effective_area (shear_plane is threads)")
    if v["tension_force"] is not None:
        if a_e is None and "effective_area (shear_plane is threads)" not in missing:
            missing.append("effective_area (tension_force is given)")
        if f_t is None:
            missing.append("tension_strength (tension_force is given)")
    if missing:
        raise CalcError(
            "missing_input",
            "These inputs are needed: " + "; ".join(missing) + ".",
            hint="The tension capacity uses the effective (tensile stress) area of the thread, from mechanical/B-01.",
            details={"missing": missing},
        )
    shear_area = a_e if threads else math.pi * d * d / 4.0
    if threads and not high_strength:
        ctx.warn(
            "threads_with_ordinary_bolt",
            "GB 50017 11.4.1 works out the shear capacity of an ordinary bolt on the nominal diameter; the "
            "effective area applies to bearing-type high-strength bolts sheared through the thread. The "
            "effective area was used as asked, which gives a lower capacity than the code value.",
        )
    shear = planes * shear_area * v["shear_strength"]
    bearing = d * v["bearing_thickness"] * v["bearing_strength"]
    out = {"shear_capacity": shear, "bearing_capacity": bearing, "shear_design_capacity": min(shear, bearing)}
    if a_e is not None and f_t is not None:
        out["tension_capacity"] = a_e * f_t
    ratios = []
    n_v, n_t = v["shear_force"], v["tension_force"]
    if n_v is not None:
        out["shear_utilization"] = n_v / shear
        # With tension present, a bearing-type high-strength bolt may use only N_c / 1.2.
        reduce = 1.2 if (high_strength and n_t is not None and n_t > 0.0) else 1.0
        out["bearing_utilization"] = n_v * reduce / bearing
        ratios += [out["shear_utilization"], out["bearing_utilization"]]
    if n_t is not None:
        out["tension_utilization"] = n_t / out["tension_capacity"]
        ratios.append(out["tension_utilization"])
    if n_v is not None and n_t is not None:
        out["combined_utilization"] = math.hypot(out["shear_utilization"], out["tension_utilization"])
        ratios.append(out["combined_utilization"])
    if ratios and max(ratios) > 1.0:
        ctx.warn("capacity_exceeded", f"The bolt does not carry the forces given: largest ratio {max(ratios):.2f}.")
    return out


_STRENGTH = dict(unit="MPa", hard_min=0.0, hard_min_exclusive=True, soft_max=1000.0)

register(
    Calculation(
        id="mechanical/B-28",
        name="Ordinary and bearing-type high-strength bolts (GB 50017)",
        version="1.1.0",
        summary=(
            "Design capacity of one bolt to the Chinese steel design standard GB 50017, for ordinary bolts and "
            "for high-strength bolts in bearing-type connections: shear, bearing on the plates, tension, and "
            "the combined shear and tension check. The design strengths of the bolt and of the plate in bearing "
            "come from the tables of the standard and are inputs. Friction-type high-strength bolts are in "
            "mechanical/B-29."
        ),
        keywords=(
            "GB 50017",
            "钢结构设计标准",
            "普通螺栓",
            "承压型高强度螺栓",
            "受剪承载力",
            "承压承载力",
            "受拉承载力",
            "拉剪联合",
            "ordinary bolt",
            "bearing type high strength bolt",
            "Chinese steel code",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_type",
                "ordinary: ordinary bolt (grades A, B, C). high_strength_bearing: high-strength bolt in a "
                "bearing-type connection. No default.",
                kind="choice",
                choices=("ordinary", "high_strength_bearing"),
            ),
            Param(
                "bolt_diameter",
                "Nominal bolt diameter d.",
                unit="mm",
                symbol="d",
                hard_min=3.0,
                hard_max=100.0,
                metric_thread=True,
            ),
            Param(
                "shear_planes",
                "Number of shear planes n_v.",
                symbol="n_v",
                default=1.0,
                default_reason="Single shear, the lower capacity.",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "bearing_thickness",
                "Smaller total thickness Σt of the plates that bear in one direction.",
                unit="mm",
                symbol="Σt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength of the bolt f_v^b, from the standard.",
                symbol="f_vb",
                **_STRENGTH,
            ),
            Param(
                "bearing_strength",
                "Design bearing strength f_c^b for the plate steel and bolt type, from the standard.",
                symbol="f_cb",
                **_STRENGTH,
            ),
            Param(
                "tension_strength",
                "Design tensile strength of the bolt f_t^b. Needed with tension_force.",
                symbol="f_tb",
                required=False,
                **_STRENGTH,
            ),
            Param(
                "effective_area",
                "Effective (tensile stress) area of the thread A_e. Needed for tension, and "
                "for shear when the threads are in the shear plane.",
                unit="mm**2",
                symbol="A_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_plane",
                "shank: the shear capacity uses the nominal diameter. threads: the shear plane of a bearing-type "
                "high-strength bolt passes through the thread, so the effective area is used.",
                kind="choice",
                choices=("shank", "threads"),
                default="shank",
                default_reason="GB 50017 uses the nominal diameter for the shear capacity; state threads when the "
                "shear plane of a bearing-type high-strength bolt is in the thread.",
            ),
            Param(
                "shear_force",
                "Design shear force on the bolt N_v.",
                unit="N",
                symbol="N_v",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tension_force", "Design tension in the bolt N_t.", unit="N", symbol="N_t", required=False, hard_min=0.0
            ),
        ),  # fmt: skip
        outputs=(
            Output(
                "shear_design_capacity",
                "Lower of the shear and the bearing capacity. With tension on a bearing-type high-strength bolt the "
                "bearing limit is N_c / 1.2; that is applied in bearing_utilization, not here.",
                "N",
            ),
            Output("shear_capacity", "N_v^b.", "N", "N_vb"),
            Output("bearing_capacity", "N_c^b.", "N", "N_cb"),
            Output("tension_capacity", "N_t^b (when the effective area and tensile strength are given).", "N", "N_tb"),
            Output("shear_utilization", "N_v / N_v^b.", "1"),
            Output(
                "bearing_utilization",
                "N_v / N_c^b; N_v / (N_c^b / 1.2) for a bearing-type high-strength bolt that also carries tension.",
                "1",
            ),
            Output("tension_utilization", "N_t / N_t^b.", "1"),
            Output("combined_utilization", "√((N_v/N_v^b)² + (N_t/N_t^b)²).", "1"),
        ),  # fmt: skip
        formulas=(
            "N_vb = n_v · (π · d² / 4) · f_vb   (A_e in place of π·d²/4 when the threads are in the shear plane)",
            "N_cb = d · Σt · f_cb",
            "N_tb = A_e · f_tb",
            "√((N_v / N_vb)² + (N_t / N_tb)²) ≤ 1;   N_v ≤ N_cb (ordinary bolt),   N_v ≤ N_cb / 1.2 (bearing-type high-strength bolt)",
        ),
        assumptions=("The design strengths given already belong to the bolt grade, hole class and plate steel.",),
        limitations=(
            "The tables of design strengths are not built in.",
            "The reduction for long joints (bolt rows longer than 15 hole diameters) is not applied.",
            "Hole spacing, edge distances and the net section are not checked.",
        ),
        sources=(GB_50017,),
        related=("mechanical/B-29", "mechanical/B-19", "mechanical/B-22", "mechanical/B-01"),
        formula=_formula,
    )
)
