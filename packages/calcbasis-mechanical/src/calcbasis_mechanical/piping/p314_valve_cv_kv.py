"""mechanical/P-314 — valve flow coefficients Cv and Kv, resistance coefficient K, and liquid flow through a valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-314"
CV_PER_KV = 1.156  # Cv = 1.156·Kv (Kv = 0.865·Cv)
RHO_REF = 1000.0  # kg/m³, the water density behind Kv
BAR = 1.0e5

DEFINITIONS = Source(
    title="IEC 60534-1, Industrial-process control valves, Part 1: Control valve terminology and general "
    "considerations (definitions of Kv and Cv)",
    license_status="method_cited",
    note="Kv is the flow of water in m³/h at a pressure drop of 1 bar; Cv is the flow of water at 60 °F in US "
    "gallons per minute at 1 psi. Kv = 0.865·Cv. Stated from general knowledge of the definitions, not read "
    "against the standard.",
)
CRANE = Source(
    title="Crane Co., Flow of Fluids Through Valves, Fittings, and Pipe, Technical Paper No. 410",
    license_status="method_cited",
    note="Relation between the flow coefficient and the resistance coefficient, K = 891·d⁴/Cv² with d in "
    "inches. Here the equivalent SI form is derived from the definition of Kv: K = 2·10⁵·(3600·π/4)²·d⁴/"
    "(1000·Kv²) with d in metres, about 1.599e9·d⁴/Kv².",
)

K_FACTOR = 2.0 * BAR * (3600.0 * math.pi / 4.0) ** 2 / RHO_REF  # K = K_FACTOR·d⁴/Kv², d in m


def _formula(v, ctx):
    cv, kv, k, d = v["cv"], v["kv"], v["k"], v["inside_diameter"]
    given = sum(x is not None for x in (cv, kv, k))
    if given != 1:
        raise CalcError(
            "missing_input" if given == 0 else "invalid_value",
            f"{CALC_ID}: give exactly one of cv, kv and k; {given} were given.",
            hint="For example cv 120, or kv 100, or k 5 with inside_diameter.",
        )
    if k is not None:
        if d is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: inside_diameter is needed to turn a resistance coefficient K into Kv and Cv.",
                hint="Add the inside diameter of the pipe K refers to, for example 102.26 mm.",
            )
        kv = (d * 1.0e-3) ** 2 * math.sqrt(K_FACTOR / k)
    elif cv is not None:
        kv = cv / CV_PER_KV
    out = {"kv": kv, "cv": kv * CV_PER_KV}
    if d is not None:
        out["k"] = K_FACTOR * (d * 1.0e-3) ** 4 / kv**2
    q, dp, rho = v["volumetric_flow"], v["pressure_drop"], v["density"]
    if q is not None and dp is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give volumetric_flow to get the pressure drop, or pressure_drop to get the flow, not both.",
            hint="Remove one of the two.",
        )
    if q is not None or dp is not None:
        if rho is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: density is needed to relate flow and pressure drop.",
                hint="Add density, for example 998.2 kg/m**3 for water at 20 °C.",
            )
        if q is not None:
            dp = (q / kv) ** 2 * (rho / RHO_REF) * 100.0  # kPa
        else:
            q = kv * math.sqrt((dp / 100.0) / (rho / RHO_REF))
        out["volumetric_flow"] = q
        out["pressure_drop"] = dp
        ctx.warn(
            "no_choked_flow_check",
            "The flow and pressure drop are for non-flashing, non-cavitating turbulent liquid flow. Choked flow "
            "and the pressure recovery factor are not checked.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Valve Cv, Kv and K conversion and liquid flow through a valve",
        version="1.0.0",
        summary=(
            "Converts between the valve flow coefficients Cv (US) and Kv (metric) and the resistance "
            "coefficient K referred to a pipe bore, and relates liquid flow and pressure drop through a valve "
            "of known coefficient: Q = Kv·√(Δp/bar ÷ ρ/1000). Give one coefficient; add the bore for K, and a "
            "density with either the flow or the pressure drop for the other."
        ),
        keywords=(
            "Cv",
            "Kv",
            "valve flow coefficient",
            "Cv to Kv",
            "Cv to K",
            "valve pressure drop",
            "flow through valve",
            "阀门流量系数",
            "Cv 值",
            "Kv 值",
            "阀门压降",
        ),
        inputs=(
            Param(
                "cv",
                "Flow coefficient Cv (US gpm of water at 1 psi).",
                symbol="C_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "kv",
                "Flow coefficient Kv (m³/h of water at 1 bar).",
                symbol="K_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "k",
                "Resistance coefficient K referred to the velocity in the pipe of inside_diameter.",
                symbol="K",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe that K refers to. Needed to convert to or from K.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volumetric_flow",
                "Liquid flow through the valve, to get the pressure drop.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_drop",
                "Pressure drop across the valve, to get the flow.",
                unit="kPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Liquid density at flowing conditions. Needed with volumetric_flow or pressure_drop.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cv", "Flow coefficient Cv.", "1", "C_v"),
            Output("kv", "Flow coefficient Kv.", "1", "K_v"),
            Output("k", "Resistance coefficient on the pipe velocity (when inside_diameter is given).", "1", "K"),
            Output("volumetric_flow", "Liquid flow (when flow or pressure drop is given).", "m**3/h", "Q"),
            Output("pressure_drop", "Pressure drop (when flow or pressure drop is given).", "kPa", "Δp"),
        ),
        formulas=(
            "C_v = 1.156·K_v",
            "K = 2·10⁵·(3600·π/4)²·d⁴/(1000·K_v²)  (d in m), about 1.599e9·d⁴/K_v²",
            "Q = K_v·√((Δp/1 bar)/(ρ/1000 kg/m³))  (Q in m³/h)",
            "Δp = (Q/K_v)²·(ρ/1000 kg/m³)·1 bar",
        ),
        assumptions=(
            "Turbulent, non-cavitating, non-flashing flow of a Newtonian liquid.",
            "Kv and Cv are numbers in their customary units (m³/h at 1 bar; US gpm at 1 psi).",
            "The valve is line size, so no reducer correction is applied.",
        ),
        limitations=(
            "Not for gases or steam, which need the expansion factor (IEC 60534-2-1).",
            "No choked-flow, cavitation or viscosity correction; control valve sizing is a separate calculation.",
            "For a partly open valve use the coefficient at that opening from the maker's curve.",
        ),
        sources=(DEFINITIONS, CRANE),
        related=("mechanical/P-309", "mechanical/P-320", "mechanical/P-128"),
        formula=_formula,
    )
)
