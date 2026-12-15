"""mechanical/P-340 — pump specific speed and suction specific speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-340"
G = 9.80665
M3S_TO_USGPM = 15850.323141
M_TO_FT = 1.0 / 0.3048

SPECIFIC_SPEED = Source(
    title="Specific speed and suction specific speed of rotodynamic pumps (definitions as used by the Hydraulic "
    "Institute and in pump texts)",
    license_status="method_cited",
    note="N_s = N·sqrt(Q)/H^0.75 and N_ss = N·sqrt(Q)/NPSHr^0.75 at the best efficiency point, with the head per "
    "stage, and for N_ss the flow per impeller eye. Written from general knowledge; the Hydraulic Institute "
    "standards were not read. The impeller-type bands and the 11,000 (US units) guide for suction specific speed "
    "are widely quoted rules of thumb, not limits from a standard.",
)

NSS_GUIDE_US = 11000.0


def _formula(v, ctx):
    speed = v["speed"]
    flow = v["volumetric_flow"] / 3600.0
    head = v["head"] / v["stages"]
    eye_flow = flow / 2.0 if v["suction"] == "double" else flow
    out = {
        "specific_speed_metric": speed * math.sqrt(flow) / head**0.75,
        "specific_speed_us": speed * math.sqrt(flow * M3S_TO_USGPM) / (head * M_TO_FT) ** 0.75,
        "specific_speed_dimensionless": speed * 2.0 * math.pi / 60.0 * math.sqrt(flow) / (G * head) ** 0.75,
        "head_per_stage": head,
    }
    ns = out["specific_speed_us"]
    kind = (
        "radial impeller"
        if ns < 2000
        else "Francis-vane impeller"
        if ns < 4000
        else "mixed-flow impeller"
        if ns < 9000
        else "axial-flow impeller"
    )
    ctx.warn("impeller_type", f"N_s = {ns:.0f} in US units is in the usual range of a {kind} (rough guide only).")
    npsh = v["npsh_required"]
    if npsh is not None:
        out["suction_specific_speed_metric"] = speed * math.sqrt(eye_flow) / npsh**0.75
        nss = speed * math.sqrt(eye_flow * M3S_TO_USGPM) / (npsh * M_TO_FT) ** 0.75
        out["suction_specific_speed_us"] = nss
        if nss > NSS_GUIDE_US:
            ctx.warn(
                "high_suction_specific_speed",
                f"N_ss = {nss:.0f} in US units is above about 11,000. Such pumps tend to have a narrow stable "
                "operating range and suffer suction recirculation at reduced flow; many users set a limit here.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump specific speed and suction specific speed",
        version="1.0.0",
        summary=(
            "Specific speed of a rotodynamic pump at its best efficiency point, in metric, US and dimensionless "
            "forms, and with NPSHr the suction specific speed. Handles multistage pumps (head per stage) and "
            "double-suction impellers (half the flow per eye for the suction value)."
        ),
        keywords=(
            "pump specific speed",
            "suction specific speed",
            "Ns Nss",
            "impeller type",
            "比转速",
            "汽蚀比转速",
            "泵比转数",
        ),
        inputs=(
            Param(
                "speed",
                "Rotational speed of the pump.",
                unit="rpm",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volumetric_flow",
                "Flow at the best efficiency point with the full-diameter impeller.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Total head of the pump at the best efficiency point (all stages).",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stages",
                "Number of stages; the head is divided by it.",
                symbol="z",
                default=1.0,
                default_reason="single-stage pump",
                hard_min=1.0,
            ),
            Param(
                "suction",
                "Impeller suction: single, or double (two eyes share the flow).",
                kind="choice",
                choices=("single", "double"),
                default="single",
                default_reason="most process pumps have a single-suction impeller",
            ),
            Param(
                "npsh_required",
                "NPSH required at the best efficiency point (3 % head drop). Optional; gives the suction "
                "specific speed.",
                unit="m",
                symbol="NPSH_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("specific_speed_us", "Specific speed with rpm, US gal/min and ft.", "1", "N_s"),
            Output("specific_speed_metric", "Specific speed with rpm, m³/s and m.", "1", "n_q"),
            Output(
                "specific_speed_dimensionless",
                "Dimensionless specific speed with rad/s, m³/s and g·H.",
                "1",
                "Ω_s",
            ),
            Output("suction_specific_speed_us", "Suction specific speed with rpm, US gal/min and ft.", "1", "N_ss"),
            Output("suction_specific_speed_metric", "Suction specific speed with rpm, m³/s and m.", "1", "n_ss"),
            Output("head_per_stage", "Head divided by the number of stages.", "m", intermediate=True),
        ),
        formulas=(
            "N_s = N*sqrt(Q)/(H/z)^0.75",
            "Omega_s = omega*sqrt(Q)/(g*H/z)^0.75",
            "N_ss = N*sqrt(Q_eye)/NPSH_r^0.75; Q_eye = Q/2 for double suction",
        ),
        assumptions=(
            "Values are at the best efficiency point of the maximum-diameter impeller.",
            "Specific speed uses the total flow, also for a double-suction impeller; only the suction specific "
            "speed uses the flow per eye.",
        ),
        limitations=(
            "The metric and US values are not dimensionless and depend on the units; state the units when "
            "comparing. Some sources use m³/h or l/s, which give other numbers.",
            "Impeller-type ranges and the suction specific speed guide are rules of thumb.",
        ),
        sources=(SPECIFIC_SPEED,),
        related=("mechanical/P-337", "mechanical/P-338", "mechanical/P-339"),
        formula=_formula,
    )
)
