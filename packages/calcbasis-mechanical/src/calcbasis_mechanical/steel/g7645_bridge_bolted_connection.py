"""mechanical/G-7645 — high-strength bolts of a bridge connection, after the FHWA superstructure manual 6.6.4.2."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7645"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_HOLE = {"standard": 1.0, "oversize_or_short_slot": 0.85, "long_slot_across": 0.70, "long_slot_along": 0.60}
_SURFACE = {"class_a": 0.33, "class_b": 0.50, "class_c": 0.33}


def _formula(v, ctx):
    d, planes = v["bolt_diameter"], v["shear_planes"]
    count = v["end_bolts"] + v["inner_bolts"]
    if count < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no bolt. No result is returned.",
            hint="Enter end_bolts, inner_bolts or both.",
        )
    area = pi * d**2 / 4.0
    pull = area * v["bolt_strength"]
    nominal = (0.38 if v["threads"] == "included" else 0.48) * pull * planes
    if v["joint_length"] is not None and v["joint_length"] > 1270.0:
        nominal *= 0.8
    fill = 1.0
    if v["filler_ratio"] is not None:
        fill = (1.0 + v["filler_ratio"]) / (1.0 + 2.0 * v["filler_ratio"])
        nominal *= fill
    phi = v["shear_factor"]
    out = {"bolt_shear_resistance": phi * nominal / 1000.0, "filler_factor": fill}
    group = count * out["bolt_shear_resistance"]
    out["shear_resistance"] = group
    # bearing of the connected plate, bolt by bolt
    limits = []
    if v["plate_thickness"] is not None:
        if v["plate_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bearing needs plate_strength. No result is returned.",
                hint="Enter the tensile strength of the plate.",
            )
        sheet = v["plate_thickness"] * v["plate_strength"]
        near, cap = (1.0, 2.0) if v["hole_type"] == "long_slot_across" else (1.2, 2.4)
        total = 0.0
        for number, clear, name in (
            (v["end_bolts"], v["end_clear"], "end_clear"),
            (v["inner_bolts"], v["inner_clear"], "inner_clear"),
        ):
            if number:
                if clear is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: bearing needs {name} for these bolts. No result is returned.",
                        hint="It is the clear distance from the hole to the edge or to the next hole, along the force.",
                    )
                total += number * min(near * clear, cap * d) * sheet
        out["bearing_resistance"] = v["bearing_factor"] * total / 1000.0
        limits.append(out["bearing_resistance"])
    out["resistance"] = min([group, *limits])
    if v["shear"] is not None:
        out["shear_ratio"] = v["shear"] / out["resistance"]
    # tension, reduced when the shear is above a third of the nominal resistance
    part = v["shear"] * 1000.0 / count if v["shear"] is not None else 0.0
    tension = 0.76 * pull
    if part > 0.33 * nominal:
        left = 1.0 - (part / (phi * nominal)) ** 2
        tension *= sqrt(left) if left > 0.0 else 0.0
    out["bolt_tension_resistance"] = v["tension_factor"] * tension / 1000.0
    if v["bolt_tension"] is not None:
        if out["bolt_tension_resistance"] == 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the shear uses up the bolts, so none is left for tension. No result is returned.",
                hint="Use more or larger bolts.",
            )
        out["tension_ratio"] = v["bolt_tension"] / out["bolt_tension_resistance"]
    if v["pretension"] is not None:
        slip = _HOLE[v["hole_type"]] * _SURFACE[v["surface"]] * planes * v["pretension"]
        if v["service_tension"] is not None:
            if v["service_tension"] >= v["pretension"]:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the service tension opens the joint. No result is returned.",
                    hint="Keep the tension of each bolt below its pretension.",
                )
            slip *= 1.0 - v["service_tension"] / v["pretension"]
        out["bolt_slip_resistance"] = slip
        out["slip_resistance"] = count * slip
        if v["service_shear"] is not None:
            out["slip_ratio"] = v["service_shear"] / out["slip_resistance"]
    if max(out.get(n, 0.0) for n in ("shear_ratio", "tension_ratio", "slip_ratio")) > 1.0:
        ctx.warn("overstressed", "The bolts do not carry the load. Use more or larger bolts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="High-strength bolts of a steel bridge connection: shear, bearing, tension and slip (AASHTO LRFD)",
        version="1.0.0",
        summary="Factored shear, bearing, tension and slip resistance of the bolts of a bridge joint, with threads in the shear plane, long joints, undeveloped fillers, slotted holes and combined tension and shear.",
        keywords=(
            "AASHTO LRFD bolt shear resistance bridge",
            "slip-critical bolt resistance Service II bridge class B surface",
            "bridge bolted connection bearing resistance clear distance",
            "undeveloped filler plate reduction factor bolts",
            "combined tension and shear bolt AASHTO",
            "钢桥 高强螺栓 抗剪 承压 AASHTO",
            "桥梁 螺栓 抗滑移 摩擦面 使用极限",
            "填板 螺栓 折减系数 钢桥",
        ),
        inputs=(
            Param("bolt_diameter", "Nominal diameter of the bolts.", unit="mm", symbol="d", **_POS, metric_thread=True),
            Param("bolt_strength", "Tensile strength of the bolts.", unit="MPa", symbol="F_ub", **_POS),
            Param(
                "shear_planes",
                "Number of shear planes, also used as slip planes.",
                unit="1",
                symbol="N_s",
                whole=True,
                hard_min=1,
                hard_max=4,
            ),
            Param(
                "end_bolts",
                "Number of bolts next to the edge, along the force.",
                unit="1",
                symbol="n_e",
                whole=True,
                hard_min=0,
            ),
            Param("inner_bolts", "Number of the other bolts.", unit="1", symbol="n_i", whole=True, hard_min=0),
            Param(
                "threads",
                "Whether threads lie in a shear plane.",
                kind="choice",
                choices=("included", "excluded"),
                default="included",
                default_reason="Safe if the bolt length is not checked.",
            ),
            Param(
                "hole_type",
                "Shape of the holes. Slots lie across or along the force.",
                kind="choice",
                choices=("standard", "oversize_or_short_slot", "long_slot_across", "long_slot_along"),
                default="standard",
                default_reason="Usual hole.",
            ),
            Param(
                "surface",
                "Surface class for slip: A mill scale, B blast-cleaned, C galvanized and roughened.",
                kind="choice",
                choices=("class_a", "class_b", "class_c"),
                default="class_b",
                default_reason="Blast-cleaned steel, as in the manual.",
            ),
            Param(
                "joint_length",
                "Length between the outer bolts along the force, on one side of a splice.",
                unit="mm",
                symbol="L_j",
                required=False,
                **_POS,
            ),
            Param(
                "filler_ratio",
                "Area of undeveloped fillers divided by the smaller of the connected and the splice plate area.",
                unit="1",
                symbol="γ_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "plate_thickness", "Thickness of the connected plate.", unit="mm", symbol="t", required=False, **_POS
            ),
            Param("plate_strength", "Tensile strength of the plate.", unit="MPa", symbol="F_u", required=False, **_POS),
            Param(
                "end_clear",
                "Clear distance from the edge of the hole to the end of the plate.",
                unit="mm",
                symbol="L_ce",
                required=False,
                **_POS,
            ),
            Param(
                "inner_clear",
                "Clear distance between holes along the force.",
                unit="mm",
                symbol="L_ci",
                required=False,
                **_POS,
            ),
            Param("shear", "Factored shear on the whole group.", unit="kN", symbol="P_u", required=False, hard_min=0.0),
            Param(
                "bolt_tension",
                "Factored tension in one bolt, with prying.",
                unit="kN",
                symbol="T_u",
                required=False,
                hard_min=0.0,
            ),
            Param("pretension", "Least pretension of one bolt.", unit="kN", symbol="P_t", required=False, **_POS),
            Param(
                "service_shear",
                "Shear on the group under Service II.",
                unit="kN",
                symbol="P_II",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "service_tension",
                "Tension in one bolt under Service II.",
                unit="kN",
                symbol="T_II",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_factor",
                "Resistance factor for bolts in shear.",
                unit="1",
                symbol="φ_s",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "bearing_factor",
                "Resistance factor for bearing.",
                unit="1",
                symbol="φ_bb",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "tension_factor",
                "Resistance factor for bolts in tension.",
                unit="1",
                symbol="φ_t",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("resistance", "Factored resistance of the group for shear and bearing.", "kN", "R_r"),
            Output("shear_ratio", "Use in shear or bearing.", "1", "η_v"),
            Output("bolt_shear_resistance", "Factored shear resistance of one bolt.", "kN", "R_s1"),
            Output("shear_resistance", "Factored shear resistance of the group.", "kN", "R_s"),
            Output("bearing_resistance", "Factored bearing resistance of the plate.", "kN", "R_b"),
            Output("bolt_tension_resistance", "Factored tension resistance of one bolt, with the shear.", "kN", "T_r"),
            Output("tension_ratio", "Use in tension.", "1", "η_t"),
            Output("bolt_slip_resistance", "Slip resistance of one bolt.", "kN", "R_f1"),
            Output("slip_resistance", "Slip resistance of the group.", "kN", "R_f"),
            Output("slip_ratio", "Use against slip.", "1", "η_f"),
            Output("filler_factor", "Reduction for fillers.", "1", "R_fil", intermediate=True),
        ),
        formulas=(
            "R_n = 0.48·A_b·F_ub·N_s (threads excluded) or 0.38·A_b·F_ub·N_s (included)",
            "Joint above 1,270 mm (50 in): 0.8·R_n",
            "Fillers: R_fil = (1 + γ_f)/(1 + 2·γ_f)",
            "Bearing of one bolt: 1.2·L_c·t·F_u ≤ 2.4·d·t·F_u",
            "Long slot across the force: L_c·t·F_u ≤ 2.0·d·t·F_u",
            "T_n = 0.76·A_b·F_ub if P_u1/R_n ≤ 0.33",
            "otherwise T_n = 0.76·A_b·F_ub·√(1 − (P_u1/(φ_s·R_n))²)",
            "R_f1 = K_h·K_s·N_s·P_t·(1 − T_II/P_t)",
        ),
        assumptions=(
            "The force acts through the centroid and all bolts share the shear.",
            "Slip is checked for Service II with a resistance factor of 1.",
        ),
        limitations=(
            "Bolt spacing, edge distances and the resistance of the plates themselves are separate checks.",
            "The factor for long joints does not apply to web splices, where the shear is even along the joint: leave out joint_length there.",
            "Fillers thinner than 6.35 mm (0.25 in) need no reduction. Slip is not reduced by fillers.",
            "The slip factors are those of the 2014 edition.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.6.4.2.4.2 and 6.6.4.2.5 (pages 6.774 to 6.796), 6.6.5.5.2",
                "The examples give 39.0 kip for slip, 55.4 kip for shear, 1,642 kip for bearing and 22.6 kip for tension with shear.",
            ),
        ),
        related=(
            "mechanical/G-7181",
            "mechanical/G-7182",
        ),
        formula=_formula,
    )
)
