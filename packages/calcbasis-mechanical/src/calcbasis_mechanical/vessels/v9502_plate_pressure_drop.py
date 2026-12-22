"""mechanical/V-9502 — pressure drop of a chevron plate heat exchanger: channels and ports."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .v9501_plate_heat_transfer import (
    CHANNEL_COUNT,
    CHANNEL_GAP,
    CHEVRON_ANGLE,
    DENSITY,
    ENLARGEMENT,
    MARTIN,
    MASS_FLOW,
    PITCH,
    PLATE_WIDTH,
    VISCOSITY,
    channel_flow,
)

CALC_ID = "mechanical/V-9502"

PORTS = Source(
    title="Port and manifold pressure loss of plate heat exchangers: 1.4 velocity heads per pass (Shah and "
    "Focke, in Heat Transfer Equipment Design, Hemisphere, 1988; quoted by Kakaç and Liu, Heat Exchangers: "
    "Selection, Rating and Thermal Design, and by Shah and Sekulić)",
    license_status="method_cited",
    note="Δp_port = 1.4·N_p·ρ·u_p²/2 with the velocity u_p in the port. None of the books was read; the figure 1.4 "
    "was found on 2026-12-22 in an open-access chapter on plate exchangers (IntechOpen 48647) that cites Shah "
    "and Sekulić. The channel loss is f·(L/d_h)·ρ·u²/2 per pass with Martin's Darcy friction factor and L the "
    "distance between port centres along the plate (the straight length, not the path along the corrugations), "
    "as stated in the ht library documentation.",
)


def _formula(v, ctx):
    flow = channel_flow(v, ctx, CALC_ID)
    passes = v["pass_count"]
    head = v["density"] * flow["velocity"] ** 2 / 2.0
    channel = flow["friction"] * v["port_length"] / flow["hydraulic_diameter"] * head * passes
    out = {
        "channel_pressure_drop": channel / 1e3,
        "friction_factor": flow["friction"],
        "reynolds_number": flow["reynolds"],
        "channel_velocity": flow["velocity"],
        "hydraulic_diameter": flow["hydraulic_diameter"] * 1e3,
    }
    total = channel
    port = v["port_diameter"]
    if port is not None:
        u_port = v["mass_flow"] / (v["density"] * math.pi / 4.0 * (port / 1e3) ** 2)
        loss = 1.4 * passes * v["density"] * u_port**2 / 2.0
        total += loss
        out.update(port_pressure_drop=loss / 1e3, port_velocity=u_port)
        if loss > 0.3 * total:
            ctx.warn(
                "high_port_loss",
                f"The ports take {loss / total:.0%} of the pressure drop; they are small for this flow "
                "and the distribution over the channels suffers.",
            )
    else:
        ctx.warn("ports_not_included", "No port diameter was given: the total is the channel loss alone.")
    out["pressure_drop"] = total / 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plate heat exchanger pressure drop: channels and ports",
        version="1.0.0",
        summary=(
            "Single-phase pressure drop of one stream in a chevron plate heat exchanger: friction in the "
            "channels with Martin's friction factor, and the loss in the ports and manifolds as 1.4 "
            "velocity heads per pass."
        ),
        keywords=(
            "plate heat exchanger pressure drop",
            "chevron plate friction factor",
            "port pressure loss",
            "PHE pressure drop",
            "channel pressure drop",
            "板式换热器压降",
            "板式换热器阻力",
            "角孔压降",
            "流道压降",
            "人字形板摩擦系数",
        ),
        inputs=(
            MASS_FLOW,
            CHANNEL_COUNT,
            PLATE_WIDTH,
            CHANNEL_GAP,
            CHEVRON_ANGLE,
            ENLARGEMENT,
            PITCH,
            DENSITY,
            VISCOSITY,
            Param(
                "port_length",
                "Distance between the centres of the top and bottom ports, along the plate.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pass_count",
                "Number of passes of this stream.",
                unit="1",
                symbol="N_p",
                whole=True,
                default=1,
                default_reason="single pass, the usual arrangement",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "port_diameter",
                "Diameter of the ports (optional; adds the port loss).",
                unit="mm",
                symbol="D_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Total pressure drop of the stream.", "kPa", "Δp"),
            Output("channel_pressure_drop", "Friction loss in the channels.", "kPa", "Δp_c"),
            Output("port_pressure_drop", "Loss in ports and manifolds.", "kPa", "Δp_p"),
            Output("friction_factor", "Darcy friction factor of the channel.", "", "f"),
            Output("reynolds_number", "Reynolds number.", "", "Re"),
            Output("channel_velocity", "Velocity in the channel.", "m/s", "u"),
            Output("port_velocity", "Velocity in the port.", "m/s", "u_p"),
            Output("hydraulic_diameter", "Hydraulic diameter 2·b/Φ.", "mm", "d_h", intermediate=True),
        ),
        formulas=(
            "u = ṁ/(ρ·N_c·b·w);  d_h = 2·b/Φ;  Re = ρ·u·d_h/μ",
            "Δp_c = N_p·f·(L/d_h)·ρ·u²/2",
            "Δp_p = 1.4·N_p·ρ·u_p²/2;  u_p = 4·ṁ/(ρ·π·D_p²)",
            "Δp = Δp_c + Δp_p",
        ),
        assumptions=(
            "Single-phase flow of constant properties, evenly distributed over the channels.",
            "No static head and no viscosity correction at the wall.",
        ),
        limitations=(
            "A generalised friction factor: real plates differ by ±20 % and more; makers' data govern.",
            "The port coefficient 1.4 is a typical value quoted from memory.",
        ),
        sources=(MARTIN, PORTS),
        related=("mechanical/V-9501", "mechanical/V-9103", "mechanical/P-304"),
        formula=_formula,
    )
)
