"""mechanical/F-4006 — flow area of a spool valve opening."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-4006"

MATHWORKS_SPOOL = Source(
    title="Spool Orifice (IL) block, reference page",
    publisher="MathWorks",
    license_status="method_cited",
    url="https://www.mathworks.com/help/hydro/ref/spoolorificeil.html",
    note="Read for the areas of round holes and rectangular slots over the spool travel. The leakage area through the "
    "clearance, which the block adds, is left out here.",
)
RING = Source(
    title="CalcBasis geometry of a ring opening",
    license_status="own_derivation",
    note="A land that opens around the whole spool frees the strip π·D·x.",
)
NEEDS = {
    "full_ring": ("spool_diameter",),
    "rectangular_slots": ("slot_width", "count"),
    "round_holes": ("hole_diameter", "count"),
}


def _formula(v, ctx):
    shape = v["port_shape"]
    missing = [n for n in NEEDS[shape] if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {shape} needs {' and '.join(missing)}.",
            hint="full_ring needs the spool diameter, the other shapes the size of one port and their number.",
        )
    x = v["spool_travel"] - v["overlap"]
    out = {"opening": max(x, 0.0)}
    if x <= 0.0:
        ctx.warn("port_closed", "The spool has not left the overlap yet: the port is closed but for its leakage.")
        out.update({"flow_area": 0.0, "equivalent_diameter": 0.0})
        return out
    if shape == "round_holes":
        d, n = v["hole_diameter"], v["count"]
        x_eff = min(x, d)
        angle = 2.0 * math.acos(1.0 - 2.0 * x_eff / d)
        area = n * d**2 / 8.0 * (angle - math.sin(angle))
        gradient = 2.0 * n * math.sqrt(max(x_eff * (d - x_eff), 0.0))
        out["open_share"] = area / (n * math.pi * d**2 / 4.0)
        width = n * d
    else:
        width = math.pi * v["spool_diameter"] if shape == "full_ring" else v["count"] * v["slot_width"]
        area, gradient = width * x, width
    if shape != "full_ring" and v["spool_diameter"] is not None and width >= math.pi * v["spool_diameter"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the ports together are wider than the circumference of the spool. No result is returned.",
            hint="Check the number and the size of the ports.",
        )
    out.update({"flow_area": area, "area_gradient": gradient, "equivalent_diameter": math.sqrt(4.0 * area / math.pi)})
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spool valve opening area (full ring, slots or round holes)",
        version="1.0.0",
        summary=(
            "Free flow area of a spool valve over its travel, for a port that runs around the whole spool, for "
            "rectangular slots and for round holes, with the overlap, the area gain per millimetre of travel and the "
            "diameter of an orifice of the same area."
        ),
        keywords=(
            "spool valve",
            "opening area",
            "metering edge",
            "area gradient",
            "spool overlap",
            "round holes",
            "metering notch",
            "滑阀",
            "阀口面积",
            "过流面积",
            "阀芯行程",
            "面积梯度",
            "遮盖量",
        ),
        inputs=(
            Param(
                "port_shape",
                "full_ring: the port runs around the whole spool. rectangular_slots: slots with an edge across the "
                "travel. round_holes: drilled holes in one row.",
                kind="choice",
                choices=tuple(NEEDS),
            ),
            Param("spool_travel", "Travel of the spool from its middle position.", unit="mm", symbol="y", hard_min=0.0),
            Param(
                "overlap",
                "Travel before the port starts to open; negative when it is open in the middle position.",
                unit="mm",
                symbol="x_0",
                required=False,
                default=0.0,
                default_reason="edge exactly at the port",
            ),
            positive("spool_diameter", "Diameter of the spool.", "mm", "D", required=False),
            positive("slot_width", "Width of one slot, across the travel.", "mm", "b", required=False),
            positive("hole_diameter", "Diameter of one hole.", "mm", "d", required=False),
            Param("count", "Number of slots or holes.", symbol="n", required=False, hard_min=1.0, whole=True),
        ),
        outputs=(
            Output("flow_area", "Free flow area.", "mm**2", "A"),
            Output("area_gradient", "Area gained per millimetre of travel at this position.", "mm", "w"),
            Output("equivalent_diameter", "Diameter of a round orifice of the same area.", "mm", "d_e"),
            Output("open_share", "Share of the round holes that is open.", "1", "x_A"),
            Output("opening", "Opening of the port along the travel.", "mm", "x", intermediate=True),
        ),
        formulas=(
            "x = y − x_0",
            "full_ring: A = π·D·x, w = π·D",
            "rectangular_slots: A = n·b·x, w = n·b",
            "round_holes: θ = 2·arccos(1 − 2·x/d)",
            "round_holes: A = n·d²/8·(θ − sin θ), w = 2·n·√(x·(d − x))",
            "d_e = √(4·A/π)",
        ),
        assumptions=("Sharp edges; the clearance between spool and housing is left out.",),
        limitations=(
            "Close to the closed position the clearance and rounded edges let more oil through than this area says.",
            "The channels in the valve body can throttle more than a wide-open port.",
        ),
        sources=(MATHWORKS_SPOOL, RING),
        related=("mechanical/F-1401", "mechanical/F-1412", "mechanical/F-4402"),
        formula=_formula,
    )
)
