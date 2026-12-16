"""mechanical/B-17 — surface pressure under the bolt head or nut."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MACHINE_DESIGN_TEXTS, VDI_2230


def _formula(v, ctx):
    area = math.pi / 4.0 * (v["bearing_outer_diameter"] ** 2 - v["hole_diameter"] ** 2)
    out = {"bearing_area": area, "bearing_pressure": v["bolt_force"] / area}
    if out["bearing_pressure"] > 2000.0:
        ctx.warn(
            "pressure_implausibly_high",
            f"The surface pressure is {out['bearing_pressure']:.0f} MPa, above the strength of any clamped "
            "material. Check bearing_outer_diameter and hole_diameter: the bearing ring is "
            f"{(v['bearing_outer_diameter'] - v['hole_diameter']) / 2.0:g} mm wide.",
        )
    limit = v["permissible_pressure"]
    if limit is not None:
        out["utilization"] = out["bearing_pressure"] / limit
        if out["utilization"] > 1.0:
            ctx.warn(
                "permissible_pressure_exceeded",
                f"The surface pressure is {out['utilization']:.2f} times the permissible pressure: the clamped "
                "surface can creep or indent and preload is lost. Use a washer, a flange head or a harder surface.",
            )
    return out


register(
    Calculation(
        id="mechanical/B-17",
        name="Surface pressure under the bolt head or nut",
        version="1.1.0",
        summary=(
            "Average pressure between the bolt head (or nut, or washer) and the clamped part, from the bolt "
            "force and the ring-shaped bearing area, with a utilization if a permissible pressure is given. "
            "Important for soft clamped materials such as aluminium, where too much pressure makes the surface "
            "creep and the joint lose preload."
        ),
        keywords=(
            "surface pressure",
            "bearing pressure",
            "head bearing",
            "under head",
            "washer",
            "embedment",
            "支承面压强",
            "头下压强",
            "表面压力",
            "垫圈",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_force",
                "Largest force in the bolt: the maximum assembly preload, or the maximum bolt force in service "
                "if that is higher.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_outer_diameter",
                "Outer diameter of the bearing face of the head, nut or washer (the washer-face diameter d_w, "
                "not the width across corners).",
                unit="mm",
                symbol="d_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_diameter",
                "Inner diameter of the bearing ring: the clearance hole diameter, including any chamfer at the "
                "hole edge.",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "permissible_pressure",
                "Permissible surface pressure of the softer of the two surfaces. Optional and without default: "
                "it depends on the material and its condition.",
                unit="MPa",
                symbol="p_G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bearing_pressure", "Average surface pressure.", "MPa", "p"),
            Output("bearing_area", "Ring-shaped bearing area.", "mm**2", "A_p"),
            Output("utilization", "bearing_pressure / permissible_pressure (only when it is given).", "1"),
        ),
        formulas=("A_p = (π / 4) · (d_w² − d_h²)", "p = F / A_p"),
        assumptions=("The pressure is uniform over the bearing ring.", "The whole ring is in contact (flat faces)."),
        limitations=(
            "Permissible pressures are not supplied; they come from material data or tests.",
            "Edge pressure from bending of the head or an inclined surface is not included.",
        ),
        checks=(
            Check(
                "ring_exists",
                "hard",
                "bearing_outer_diameter must be larger than hole_diameter.",
                lambda v: v["bearing_outer_diameter"] > v["hole_diameter"],
                hint="The bearing face must be wider than the hole. Check which diameter is which.",
            ),
        ),
        sources=(VDI_2230, MACHINE_DESIGN_TEXTS),
        related=("mechanical/B-02-long", "mechanical/B-03", "mechanical/B-16"),
        formula=_formula,
    )
)
