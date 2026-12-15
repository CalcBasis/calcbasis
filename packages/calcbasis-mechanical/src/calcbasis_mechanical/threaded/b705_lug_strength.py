"""mechanical/B-705 — pin-loaded lug under axial load: net section, shear-out and bearing."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._bolt_group import OWN_STATICS, reject
from ._common import MACHINE_DESIGN_TEXTS

CALC_ID = "mechanical/B-705"


def _formula(v, ctx):
    force, width, hole, t, edge = (
        v["force"],
        v["lug_width"],
        v["hole_diameter"],
        v["thickness"],
        v["edge_distance"],
    )
    pin = v["pin_diameter"]
    if pin is None:
        pin = hole
        ctx.default_used("pin_diameter", hole, "mm", "the pin is taken to fill the hole.")
    if pin > hole:
        raise reject(CALC_ID, "pin_diameter is larger than hole_diameter", "The pin must fit in the hole.")
    if width <= hole:
        raise reject(CALC_ID, "lug_width is not larger than hole_diameter", "The lug must be wider than its hole.")
    if edge <= hole / 2.0:
        raise reject(
            CALC_ID,
            "edge_distance is not larger than half the hole diameter",
            "edge_distance is measured from the hole centre to the end of the lug; it must exceed the hole radius.",
        )
    net_area = (width - hole) * t
    shear_area = 2.0 * (edge - hole / 2.0) * t
    bearing_area = pin * t
    out = {
        "net_section_stress": force / net_area,
        "shear_out_stress": force / shear_area,
        "bearing_stress": force / bearing_area,
        "net_area": net_area,
        "shear_out_area": shear_area,
        "bearing_area": bearing_area,
    }
    pairs = (
        ("tensile", "net_section", out["net_section_stress"]),
        ("shear", "shear_out", out["shear_out_stress"]),
        ("bearing", "bearing", out["bearing_stress"]),
    )
    for allow, name, stress in pairs:
        allowable = v[f"allowable_{allow}_stress"]
        if allowable is not None:
            out[f"{name}_utilization"] = stress / allowable
            if out[f"{name}_utilization"] > 1.0:
                ctx.warn(
                    f"{name}_exceeded",
                    f"The {name.replace('_', ' ')} stress is {out[f'{name}_utilization']:.2f} times the allowable "
                    "stress given.",
                )
    if edge - hole / 2.0 < hole / 2.0 or (width - hole) / 2.0 < hole / 2.0:
        ctx.warn(
            "slender_lug",
            "The ligament beside or beyond the hole is narrower than the hole radius. Such lugs fail by dishing "
            "or by out-of-plane bending of the end, which this simple method does not cover, and stress "
            "concentration makes the nominal stresses unconservative. Use a code method (for example "
            "ASME BTH-1 or the aerospace lug method) for the design.",
        )
    if (hole - pin) / hole > 0.1:
        ctx.warn(
            "loose_pin",
            "The pin is more than 10 % smaller than the hole. The contact arc shrinks and the bearing pressure "
            "peaks; the uniform-pressure assumption is unconservative.",
        )
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=1.0e4)


def _allowable(name: str, text: str) -> Param:
    return Param(
        name,
        f"{text} Optional and without default.",
        unit="MPa",
        required=False,
        hard_min=0.0,
        hard_min_exclusive=True,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Lug strength: net section, shear-out and bearing",
        version="1.0.0",
        summary=(
            "Nominal stresses in a flat pin-loaded lug (eye plate, pad eye) pulled along its axis: tension on the "
            "net section through the hole, shear on the two planes from the hole to the end of the lug "
            "(shear-out), and bearing of the pin on the hole. Utilizations if allowable stresses are given; "
            "warnings when the lug is too slender for this simple method."
        ),
        keywords=(
            "lug",
            "pad eye",
            "eye plate",
            "lifting lug",
            "pin-connected plate",
            "shear-out",
            "net section",
            "耳片",
            "吊耳",
            "耳板",
            "净截面",
            "剪出",
            "承压",
        ),
        inputs=(
            Param(
                "force",
                "Force on the lug along its axis, pulling the pin towards the end of the lug.",
                unit="N",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e9,
            ),
            _length("lug_width", "Width w of the lug across the hole, perpendicular to the load.", "w"),
            _length("hole_diameter", "Diameter D of the hole.", "D"),
            Param(
                "pin_diameter",
                "Diameter d of the pin. Optional: defaults to the hole diameter (pin filling the hole).",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e4,
            ),
            _length("thickness", "Thickness t of the lug.", "t"),
            _length(
                "edge_distance",
                "Distance e from the hole centre to the end of the lug, along the line of the load.",
                "e",
            ),
            _allowable("allowable_tensile_stress", "Allowable tensile stress of the lug material."),
            _allowable("allowable_shear_stress", "Allowable shear stress of the lug material."),
            _allowable("allowable_bearing_stress", "Allowable bearing stress of the weaker of lug and pin."),
        ),
        outputs=(
            Output("net_section_stress", "Tension on the net section, P / ((w − D) · t).", "MPa", "σ_net"),
            Output(
                "shear_out_stress",
                "Shear on two planes from the hole to the end, P / (2 · (e − D/2) · t).",
                "MPa",
                "τ_so",
            ),
            Output("bearing_stress", "Bearing of the pin on the hole, P / (d · t).", "MPa", "σ_br"),
            Output("net_area", "(w − D) · t.", "mm**2", intermediate=True),
            Output("shear_out_area", "2 · (e − D/2) · t.", "mm**2", intermediate=True),
            Output("bearing_area", "d · t.", "mm**2", intermediate=True),
            Output("net_section_utilization", "net_section_stress / allowable_tensile_stress.", "1"),
            Output("shear_out_utilization", "shear_out_stress / allowable_shear_stress.", "1"),
            Output("bearing_utilization", "bearing_stress / allowable_bearing_stress.", "1"),
        ),
        formulas=(
            "σ_net = P / ((w − D) · t)",
            "τ_so = P / (2 · (e − D/2) · t)",
            "σ_br = P / (d · t)",
        ),
        assumptions=(
            "Stresses are uniform over each failure section; stress concentration at the hole is not included.",
            "The shear-out planes run parallel to the load from the edge of the hole to the end of the lug; "
            "taking their length as e − D/2 is conservative for a rounded end.",
            "The load acts along the lug axis, in the plane of the lug.",
        ),
        limitations=(
            "Axial load only; transverse and oblique loads need the aerospace lug method.",
            "Not a code check: design codes for lifting devices and pin-connected members (for example ASME "
            "BTH-1, AISC 360 section D5, EN 1993-1-8 section 3.13) add their own effective widths, factors and "
            "proportion limits.",
            "No fatigue, no out-of-plane bending, no dishing of thin lugs.",
        ),
        sources=(MACHINE_DESIGN_TEXTS, OWN_STATICS),
        related=("mechanical/B-704", "mechanical/B-12", "mechanical/B-25"),
        formula=_formula,
    )
)
