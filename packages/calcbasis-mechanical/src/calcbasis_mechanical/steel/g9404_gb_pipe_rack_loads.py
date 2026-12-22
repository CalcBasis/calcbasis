"""mechanical/G-9404 — thrust and wind load of pipes on a pipe rack, GB 51006-2014 clauses 5.3.5, 5.3.6, 5.6.4 to
5.6.10 and 7.4.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9404"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
FRICTION = {"concrete": 0.45, "steel": 0.30, "stainless_steel": 0.15, "ptfe": 0.10, "roller": 0.10}  # 5.6.4
VIBRATION, CROSSING = 1.3, 1.5  # 5.3.5, 5.3.6
PIPE_SHAPE, TRAY_SHAPE = 0.7, 1.3  # 7.4.4

GB_51006 = Source(
    title="GB 51006-2014, Load code for design of buildings and special structures in petrochemical industry "
    "(石油化工建(构)筑物结构荷载规范)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.3.5, 5.3.6, 5.6.4 to 5.6.10, 7.4.4",
    note="Friction factors, restraint factor k_j from the share of the main hot pipe, cases without thrust, thrust of a "
    "flexible rack, factor for vibrating pipes and for crossing racks, and the wind area of pipes and cable trays. "
    "Method cited; text not reproduced. Read from a public online copy with the formula images on 2026-12-22.",
)


def restraint_factor(count: int, share: float) -> float:
    """k_j of clause 5.6.10."""
    if count < 3:
        return 1.0
    if count == 3:
        return min(1.0, max(0.5, 0.5 + 0.5 * (share - 0.5) / 0.2))
    if share <= 0.6:
        return max(0.2, (13.0 * share - 1.0) / (21.0 * share + 1.0))
    return min(1.0, 0.5 + 0.5 * (share - 0.6) / 0.2)


def _all_or_none(v, names, what):
    given = [v[n] is not None for n in names]
    if any(given) and not all(given):
        missing = ", ".join(n for n, g in zip(names, given, strict=True) if not g)
        raise CalcError("missing_input", f"{what} also needs {missing}.", hint=f"Enter {missing}, or none of them.")
    return all(given)


def _formula(v, ctx):
    count = int(v["pipe_count"])
    share = v["hot_pipe_load"] / v["pipe_load"]
    if share > 1.0 or (count == 1 and share < 1.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the main hot pipe carries {share:.3g} of the pipe load on {count} pipe(s).",
            hint="pipe_load is the sum over all pipes, the main hot pipe included.",
        )
    flexible = _all_or_none(v, ("rack_stiffness", "pipe_expansion", "rack_height"), "A flexible rack")
    vibrating = v["vibrating_pipes"] == "yes"
    if flexible and vibrating:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the factor for vibrating pipes is given for rigid and fixed racks only. No result is returned.",
            hint="Leave out the stiffness to treat the rack as rigid.",
        )
    dynamic = VIBRATION if vibrating else 1.0
    crossing = CROSSING if v["crossing_rack"] == "yes" else 1.0
    out = {"vertical_load": dynamic * crossing * v["pipe_load"], "hot_pipe_share": share}

    if v["maximum_temperature"] <= 40.0 or (count >= 10 and v["maximum_temperature"] < 130.0) or share < 0.15:
        ctx.warn("thrust_neglected", "By 5.6.6 the thrust of these pipes on a sliding rack may be neglected.")
        out["sliding_thrust"] = 0.0
    else:
        k = restraint_factor(count, share)
        friction = k * FRICTION[v["support_surface"]] * out["vertical_load"]
        out |= {"restraint_factor": k, "friction_thrust": friction, "sliding_thrust": friction}
        if flexible:
            # 3·B_s·k_j·Δ/H³ with B_s in kN·m², Δ in mm and H in m
            bent = 3.0 * v["rack_stiffness"] * k * v["pipe_expansion"] / 1.0e3 / v["rack_height"] ** 3 * crossing
            out |= {"flexible_thrust": bent, "sliding_thrust": min(friction, bent)}

    if v["expansion_joint_force"] is not None:
        out["fixed_rack_thrust"] = crossing * dynamic * v["expansion_joint_force"] + (v["sliding_rack_reaction"] or 0.0)
    elif v["sliding_rack_reaction"] is not None:
        raise CalcError(
            "missing_input",
            "The thrust on a fixed rack also needs expansion_joint_force.",
            hint="Enter 0 kN if there is no expansion loop or joint.",
        )

    if _all_or_none(v, ("wind_pressure", "beam_length", "rack_spacing", "largest_pipe_diameter"), "The wind load"):
        extra = 0.1 * v["beam_length"]
        area = (v["largest_pipe_diameter"] / 1.0e3 + extra) * v["rack_spacing"]
        out |= {"pipe_wind_area": area, "pipe_wind_load": PIPE_SHAPE * area * v["wind_pressure"]}
        if v["tray_height"] is not None:
            tray = (v["tray_height"] / 1.0e3 + extra) * v["rack_spacing"]
            out["tray_wind_load"] = TRAY_SHAPE * tray * v["wind_pressure"]
    elif v["tray_height"] is not None:
        raise CalcError(
            "missing_input",
            "The wind load on a tray also needs the inputs for the wind load on pipes.",
            hint="Enter wind_pressure, beam_length, rack_spacing and largest_pipe_diameter.",
        )
    return out


def _q(name, description, unit, symbol, **extra):
    return Param(name, description, unit=unit, symbol=symbol, **{**_POS, **extra})


def _yes(name, description):
    return Param(name, description, kind="choice", choices=("no", "yes"))


register(
    Calculation(
        id=CALC_ID,
        name="Pipe rack loads: thrust and wind (GB 51006)",
        version="1.0.0",
        summary=(
            "Horizontal thrust of hot pipes on a sliding, flexible or fixed pipe rack, with friction and restraint "
            "factors, and the wind load of pipes and cable trays on one rack frame, by the Chinese petrochemical load "
            "code GB 51006-2014."
        ),
        keywords=(
            "pipe rack loads",
            "pipe friction force on support",
            "pipe rack thermal thrust",
            "pipe rack anchor load",
            "wind load on pipes in a pipe rack",
            "GB 51006 petrochemical structure loads",
            "管架荷载",
            "管架水平推力 牵制系数",
            "管廊 摩擦力",
        ),
        inputs=(
            _q("pipe_load", "Weight of all pipes with contents in operation on the member.", "kN", "G_k"),
            _q("hot_pipe_load", "Part of it from the main hot pipe.", "kN", "G_1"),
            Param("pipe_count", "Number of pipes on the member.", unit="1", symbol="n", whole=True, hard_min=1),
            Param(
                "maximum_temperature",
                "Highest pipe temperature, steam-out included.",
                unit="degC",
                symbol="T",
            ),
            Param(
                "support_surface",
                "Sliding surface under the pipe shoes, or rollers.",
                kind="choice",
                choices=tuple(FRICTION),
            ),
            _yes("vibrating_pipes", "Pipes that vibrate, held by devices that limit it: factor 1.3."),
            _yes("crossing_rack", "Rack at a crossing or next to a step in height: factor 1.5."),
            _q(
                "rack_stiffness", "Longitudinal bending stiffness of a flexible rack.", "kN*m**2", "B_s", required=False
            ),
            _q("pipe_expansion", "Expansion of the main hot pipe at the rack.", "mm", "Δ", required=False),
            _q("rack_height", "Height of the flexible rack.", "m", "H", required=False),
            Param(
                "expansion_joint_force",
                "Force of the expansion loops or joints on a fixed rack.",
                unit="kN",
                symbol="F_c",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "sliding_rack_reaction",
                "Unbalanced reaction of the sliding racks on a fixed rack.",
                unit="kN",
                symbol="F_r",
                hard_min=0.0,
                required=False,
            ),
            _q("wind_pressure", "Wind pressure at the pipe level, height factor included.", "kPa", "w", required=False),
            _q("beam_length", "Length of the rack beam across the pipes.", "m", "L", required=False),
            _q("rack_spacing", "Spacing of the rack frames.", "m", "s", required=False),
            _q("largest_pipe_diameter", "Largest pipe diameter, insulation included.", "mm", "D", required=False),
            _q("tray_height", "Side height of a single layer of cable trays.", "mm", "h_t", required=False),
        ),
        outputs=(
            Output("sliding_thrust", "Characteristic thrust on the sliding rack.", "kN", "F"),
            Output("vertical_load", "Characteristic vertical load with its factors.", "kN", "G"),
            Output("fixed_rack_thrust", "Characteristic thrust on the fixed rack.", "kN", "F_fix"),
            Output("pipe_wind_load", "Wind load of the pipes on one frame.", "kN", "W_p"),
            Output("tray_wind_load", "Wind load of the trays on one frame.", "kN", "W_t"),
            Output("friction_thrust", "Thrust from friction.", "kN", "F_gk", intermediate=True),
            Output("flexible_thrust", "Thrust from bending the rack.", "kN", "F_uk", intermediate=True),
            Output("restraint_factor", "Restraint factor.", "1", "k_j", intermediate=True),
            Output("hot_pipe_share", "Share of the main hot pipe.", "1", "α", intermediate=True),
            Output("pipe_wind_area", "Wind area of the pipes for one frame.", "m**2", "A_w", intermediate=True),
        ),
        formulas=(
            "α = G_1/G_k",
            "k_j = (13·α − 1)/(21·α + 1) ≥ 0.2   (n ≥ 4, α ≤ 0.6)",
            "F_gk = k_j·μ·G",
            "F_uk = 3·B_s·k_j·Δ/H³",
            "F = min(F_gk, F_uk)",
            "W_p = 0.7·(D + 0.1·L)·s·w,  W_t = 1.3·(h_t + 0.1·L)·s·w",
        ),
        assumptions=(
            "Characteristic loads in normal operation; load factors and combinations are applied elsewhere.",
            "For a beam, all pipes on that beam count; for columns and foundations, all pipes on the rack.",
            "The factor for vibrating pipes does not apply to forces that already describe an upset.",
            "The sliding rack reaction is entered with its own factors.",
        ),
        limitations=(
            "Columns with a large gap between pipe levels need a larger restraint factor or a split of the rack.",
            "Wind on the rack frame itself, on vertical pipe bends and on ladder racks for cables is not included.",
            "Hydrotest, maintenance, snow, ice and earthquake loads are not included.",
        ),
        sources=(GB_51006,),
        related=("mechanical/G-9405",),
        formula=_formula,
    )
)
