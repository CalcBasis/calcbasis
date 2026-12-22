"""mechanical/F-9116 — force of a pneumatic muscle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._common import exactly_one
from ._oil import positive

CALC_ID = "mechanical/F-9116"

CHOU_HANNAFORD = Source(
    title="Report ADA299458 on the static and dynamic characteristics of McKibben pneumatic artificial muscles",
    publisher="Defense Technical Information Center",
    license_status="method_cited",
    section="Equation 8b and the geometry of the braid",
    url="https://apps.dtic.mil/sti/pdfs/ADA299458.pdf",
    note="Read for F = π·D0²·p/4·(3·cos²θ − 1), with D0 the diameter at a braid angle of 90°, and for the shortest length "
    "at 54.7°. The equation with the wall thickness was not readable there and was derived again from the same volume "
    "V = π·(D − 2·t)²·L/4.",
)


def _force(p, top, wall, angle):
    """Force in N from −p·dV/dL; p in MPa, lengths in mm."""
    inner = top * math.sin(angle) - 2.0 * wall
    return p * math.pi / 4.0 * inner * (2.0 * top * math.cos(angle) ** 2 / math.sin(angle) - inner)


def _formula(v, ctx):
    p, start, wall = v["pressure"] / 10.0, math.radians(v["braid_angle"]), v["wall_thickness"]
    d0, l0 = v["diameter"], v["length"]
    top, thread = d0 / math.sin(start), l0 / math.cos(start)
    low, high = start, math.radians(89.9)
    if _force(p, top, wall, start) > 0.0:
        for _ in range(200):
            mid = 0.5 * (low + high)
            if _force(p, top, wall, mid) > 0.0:
                low = mid
            else:
                high = mid
    end = 0.5 * (low + high) if low > start else start
    blocked = _force(p, top, wall, start)
    most = 1.0 - thread * math.cos(end) / l0
    given = exactly_one(
        CALC_ID, v, ("contraction", "load"), "Give the contraction to find the force, or the load to find it."
    )
    if given == "contraction":
        cosine = l0 * (1.0 - v["contraction"]) / thread
        if cosine >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the braid cannot be stretched that far. No result is returned.",
                hint="Check the sign of the contraction; it is positive when the muscle gets shorter.",
            )
        angle = math.acos(cosine)
        if angle > end * (1.0 + 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the muscle cannot shorten by more than {100.0 * most:.3g} %. No result is returned.",
                hint="Beyond the lock angle of the braid the muscle would push. Take a longer muscle.",
            )
    else:
        wanted = 1000.0 * v["load"]
        if wanted > blocked:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the muscle pulls at most {blocked / 1000.0:.4g} kN at its full length. No result is returned.",
                hint="Take a higher pressure, a thicker muscle or several side by side.",
            )
        low, high = start, end
        for _ in range(200):
            mid = 0.5 * (low + high)
            if _force(p, top, wall, mid) > wanted:
                low = mid
            else:
                high = mid
        angle = 0.5 * (low + high)
    now = thread * math.cos(angle)
    outer = top * math.sin(angle)
    return {
        "force": max(0.0, _force(p, top, wall, angle)) / 1000.0,
        "contraction_result": 1.0 - now / l0,
        "stroke": l0 - now,
        "braid_angle_result": math.degrees(angle),
        "outer_diameter": outer,
        "force_at_full_length": blocked / 1000.0,
        "largest_contraction": most,
        "force_over_cylinder": max(0.0, _force(p, top, wall, angle)) / (p * math.pi * d0**2 / 4.0),
        "air_volume": math.pi * (outer - 2.0 * wall) ** 2 * now / 4.0e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic muscle (McKibben): force, contraction and stroke",
        version="1.0.0",
        summary=(
            "Pulling force of a pneumatic muscle, a rubber tube in a braided sleeve, over its contraction, from "
            "the diameter, the braid angle and the pressure, with the force at full length, the largest "
            "contraction and the comparison with a cylinder of the same size."
        ),
        keywords=(
            "pneumatic muscle force",
            "McKibben muscle",
            "fluidic muscle contraction",
            "artificial muscle braid angle",
            "air muscle stroke",
            "气动肌腱",
            "气动人工肌肉",
            "McKibben 人工肌肉",
            "肌腱 收缩率",
            "编织角 气动肌肉",
        ),
        inputs=(
            positive("pressure", "Pressure in the muscle.", "bar", "p", hard_max=200.0),
            positive("diameter", "Outer diameter at the full length.", "mm", "d_0"),
            positive("length", "Full length between the fittings.", "mm", "L_0"),
            Param(
                "braid_angle",
                "Angle between the threads and the axis at the full length.",
                unit="deg",
                symbol="θ_0",
                hard_min=1.0,
                hard_max=54.0,
            ),
            Param(
                "contraction",
                "Shortening over the full length; negative when stretched.",
                symbol="ε",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "load",
                "Instead of the contraction: load that hangs on the muscle.",
                unit="kN",
                symbol="F_L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wall_thickness",
                "Thickness of the tube and the sleeve together.",
                unit="mm",
                symbol="t_w",
                required=False,
                default=0.0,
                default_reason="thin wall",
                hard_min=0.0,
            ),
        ),
        checks=(
            Check(
                "wall_fits",
                "hard",
                "The wall must leave room for the air.",
                lambda v: 2.0 * v["wall_thickness"] < v["diameter"],
                hint="Check the unit of the wall thickness.",
            ),
        ),
        outputs=(
            Output("force", "Pulling force.", "kN", "F"),
            Output("contraction_result", "Contraction.", "1", "ε_1"),
            Output("stroke", "Shortening from the full length.", "mm", "s"),
            Output("braid_angle_result", "Angle of the threads there.", "deg", "θ"),
            Output("outer_diameter", "Outer diameter there.", "mm", "D"),
            Output("force_at_full_length", "Force at the full length.", "kN", "F_0"),
            Output("largest_contraction", "Contraction at which the force is gone.", "1", "ε_max"),
            Output("force_over_cylinder", "Force over that of a piston with the diameter d_0.", "1", "x_F"),
            Output("air_volume", "Volume of the muscle there.", "L", "V"),
        ),
        formulas=(
            "D_90 = d_0/sin θ_0, b = L_0/cos θ_0",
            "L = b·cos θ, D = D_90·sin θ, ε_1 = 1 − L/L_0, s = L_0 − L",
            "V = π·(D − 2·t_w)²·L/4",
            "F = −p·dV/dL = (π·p/4)·(D − 2·t_w)·[2·D_90·cos²θ/sin θ − (D − 2·t_w)]",
            "t_w = 0: F = (π·D_90²·p/4)·(3·cos²θ − 1)",
            "F_0 = F(θ_0), F(ε_max) = 0",
            "x_F = 4·F/(π·d_0²·p)",
        ),
        assumptions=(
            ("The threads do not stretch and the muscle keeps the shape of a cylinder up to its ends."),
            ("The wall keeps its thickness; the tube itself does not resist."),
        ),
        limitations=(
            (
                "Real muscles pull less: the rubber takes some tenths of a bar to widen, the ends stay narrow, "
                "and the threads rub, so that the force differs between shortening and lengthening. Take the "
                "curve of the maker for the final choice."
            ),
            ("The life falls with the contraction; makers allow less than the largest contraction."),
        ),
        sources=(CHOU_HANNAFORD,),
        related=(
            "mechanical/F-9101",
            "mechanical/F-9103",
            "mechanical/F-9117",
        ),
        formula=_formula,
    )
)
