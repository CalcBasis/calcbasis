"""mechanical/L-4410 — wind load on scaffolds with safety nets, JGJ 130-2011 4.2 and GB 51210-2016 5.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register


def _source(title: str, section: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from a public full-text copy (yuanlin8.com).",
    )


CALC_ID = "mechanical/L-4410"

SURFACES = {"net_on_closed_wall": 1.0, "net_on_open_building": 1.3, "single_frame": 1.2}


def _formula(v, ctx):
    surface, solidity = v["surface"], v["solidity"]
    if solidity is None and v["blocked_area"] is not None:
        if v["gross_area"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: blocked_area needs gross_area.", hint="Give both for the same panel of the scaffold.")  # fmt: skip
        solidity = 1.2 * v["blocked_area"] / v["gross_area"]
        if solidity > 1.0:
            ctx.warn("solidity_limited", "The solidity ratio is limited to 1.0.")
            solidity = 1.0
    if surface in ("guard_net", "formwork"):
        shape, solidity = (1.0 if surface == "guard_net" else 1.3), 1.0
    elif surface == "single_frame":
        if solidity is None:
            raise CalcError("missing_input", f"{CALC_ID}: an open frame needs solidity or the areas.", hint="Blocked area of tubes and couplers over the gross area, times 1.2.")  # fmt: skip
        shape = SURFACES[surface] * solidity
    else:
        if solidity is None or solidity < 0.8:
            if solidity is not None:
                ctx.warn(
                    "minimum_solidity",
                    "A scaffold closed with dense safety net counts with at least 0.8 (JGJ 130 4.2.7).",
                )
            solidity = 0.8
        shape = SURFACES[surface] * solidity
        if shape > 1.0:
            ctx.warn("shape_limited", "The shape coefficient is limited to 1.0 (GB 51210 5.1.7).")
            shape = 1.0
    pressure = v["vibration_factor"] * v["height_factor"] * shape * v["basic_wind_pressure"]
    out = {"wind_pressure": pressure, "shape_coefficient": shape, "solidity_used": solidity}
    if v["upright_spacing"] is not None:
        out["upright_load"] = pressure * v["upright_spacing"]
        if v["tie_height"] is not None:
            out["tie_force"] = pressure * v["upright_spacing"] * v["tie_spans"] * v["tie_height"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on scaffolds with safety nets (JGJ 130, GB 51210)",
        version="1.0.0",
        summary="Characteristic wind pressure on a scaffold closed with safety net, a single open frame, a guard net or edge formwork to JGJ 130-2011 and GB 51210-2016, with the load on an upright and on a wall tie.",
        keywords=(
            "JGJ 130",
            "GB 51210",
            "scaffold wind load",
            "safety net",
            "solidity ratio",
            "wall tie force",
            "debris netting",
            "脚手架风荷载",
            "密目式安全网",
            "挡风系数",
            "连墙件风荷载",
            "围挡风荷载",
            "满挂安全网",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure for a return period of 10 years (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "surface",
                "Scaffold closed with net in front of a closed wall, or in front of an open building, frame or wall with openings; one plane of an open frame; guard net or formwork at the working level.",
                kind="choice",
                choices=("net_on_closed_wall", "net_on_open_building", "single_frame", "guard_net", "formwork"),
            ),
            Param(
                "solidity",
                "Solidity ratio; 0.8 is used for a scaffold closed with net if nothing is given.",
                symbol="φ_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "blocked_area",
                "Area of tubes, couplers and net that blocks the wind in a panel.",
                unit="m^2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gross_area",
                "Gross area of the panel.",
                unit="m^2",
                symbol="A_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vibration_factor",
                "Vibration factor; more than 1.0 for very tall, cantilevered or spanning scaffolds.",
                symbol="β_z",
                default=1.0,
                default_reason="Scaffold tied to a building (GB 51210 5.1.8).",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "upright_spacing",
                "Distance between uprights along the building.",
                unit="m",
                symbol="l_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "tie_height",
                "Height of scaffold carried by one wall tie.",
                unit="m",
                symbol="h_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "tie_spans",
                "Number of upright spacings carried by one wall tie.",
                symbol="n_a",
                default=3,
                default_reason="One tie every three bays.",
                whole=True,
                hard_min=1.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("wind_pressure", "Characteristic wind pressure.", "kN/m^2", "w_k"),
            Output("shape_coefficient", "Shape coefficient used.", "1", "μ_s"),
            Output("solidity_used", "Solidity ratio used.", "1", "φ"),
            Output("upright_load", "Characteristic wind load on one upright.", "kN/m", "q_k"),
            Output("tie_force", "Characteristic wind force on one wall tie.", "kN", "N_w"),
        ),
        formulas=(
            "w_k = β_z μ_z μ_s w_0, φ = 1.2 A_n / A_w",
            "Closed with net, φ ≥ 0.8: μ_s = 1.0 φ (closed wall) or 1.3 φ (open building), at most 1.0",
            "Single open frame: μ_s = 1.2 φ; guard net 1.0; formwork 1.3",
            "q_k = w_k l_a, N_w = w_k n_a l_a h_w",
        ),
        assumptions=(
            "The scaffold stands in front of a building that it is tied to.",
            "The net covers the whole face.",
        ),
        limitations=(
            "Partial factors, the fixed extra force on ties and the check of the uprights are not included.",
            "A support scaffold with several frames behind each other needs the factor for shielded trusses of GB 50009.",
            "Other countries use other coefficients, for example EN 12811-1.",
        ),
        sources=(
            _source(
                "JGJ 130-2011, Technical code for safety of steel tubular scaffold with couplers in construction",
                "4.2.5 to 4.2.7",
                "Wind load w = μz μs w0 with the pressure for 10 years, solidity ratio 1.2 An/Aw and at least 0.8 with dense net.",
            ),
            _source(
                "GB 51210-2016, Unified standard for safety of scaffold in construction",
                "5.1.7, 5.1.8, 6.2.15 with commentary",
                "Shape coefficients 1.0 φ and 1.3 φ up to 1.0, 1.2 φ for one open frame, 1.0 for guard nets and 1.3 for formwork.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-9202",
        ),
        formula=_formula,
    )
)
