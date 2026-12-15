"""mechanical/W-19 — fillet weld in a skewed T-joint: throat from the leg and the dihedral angle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._group import OWN_GEOMETRY
from .w11_aisc_fillet_strength import AISC_360


def _formula(v, ctx):
    half = math.radians(v["dihedral_angle"]) / 2.0
    z = v["z_loss"]
    if v["leg"] is not None:
        leg = v["leg"]
    else:
        leg = (v["required_throat"] + z) / math.cos(half)
    throat = leg * math.cos(half) - z
    if throat <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/W-19 does not apply to these inputs: z_loss is not smaller than the geometric throat, so "
            "no effective throat is left. No result is returned.",
            hint="Check the leg, the dihedral angle and z_loss and their units.",
        )
    return {
        "effective_throat": throat,
        "leg": leg,
        "face_width": 2.0 * leg * math.sin(half),
        "cross_section_area": 0.5 * leg * leg * math.sin(2.0 * half),
        "equivalent_right_angle_leg": throat * math.sqrt(2.0),
    }


register(
    Calculation(
        id="mechanical/W-19",
        name="Fillet weld in a skewed T-joint: effective throat",
        version="1.0.0",
        summary=(
            "Effective throat of an equal-leg fillet weld between two plates that meet at an angle other than "
            "90°, or the leg needed for a required throat. On the obtuse side the throat is much smaller than "
            "0.707 times the leg, on the acute side larger, less a loss for the root that cannot be fused in a "
            "narrow angle. Also returns the leg of the 90° fillet with the same throat, the face width and the "
            "weld cross-section."
        ),
        keywords=(
            "skewed T-joint",
            "skewed fillet",
            "dihedral angle",
            "obtuse",
            "acute",
            "Z loss",
            "effective throat",
            "fillet weld",
            "斜交T形接头",
            "斜角角焊缝",
            "有效焊喉",
        ),  # fmt: skip
        inputs=(
            Param(
                "dihedral_angle",
                "Angle between the two fusion faces on the side of this weld (90° for a square T-joint).",
                unit="deg",
                symbol="Ψ",
                hard_min=30.0,
                hard_max=150.0,
                soft_min=60.0,
                soft_max=135.0,
                range_reason="Welding codes treat welds between 60° and 135° as fillet welds; sharper angles "
                "need a Z loss and special procedure qualification, flatter ones are not effective fillets.",
            ),
            Param(
                "leg",
                "Leg size measured along each fusion face from the root. Give either this or required_throat.",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "required_throat",
                "Effective throat the weld must have. Give either this or leg.",
                unit="mm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "z_loss",
                "Loss of throat at the root of an acute joint that the arc cannot reach (Z loss), from the "
                "welding code for the angle, process and position.",
                unit="mm",
                symbol="Z",
                default=0.0,
                default_reason="No loss: dihedral angle of 60° or more.",
                hard_min=0.0,
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "leg_xor_throat",
                "hard",
                'give exactly one of "leg" or "required_throat"; the other one is calculated',
                lambda v: (v.get("leg") is None) != (v.get("required_throat") is None),
                hint='To check a weld pass only "leg". To size it pass only "required_throat".',
            ),
        ),
        outputs=(
            Output("effective_throat", "Shortest distance from the root to the weld face, less the Z loss.", "mm", "a"),
            Output("leg", "Leg size along each fusion face.", "mm", "w"),
            Output("equivalent_right_angle_leg", "Leg of the 90° fillet with the same throat, √2 · a.", "mm"),
            Output("face_width", "Width of the weld face.", "mm", intermediate=True),
            Output("cross_section_area", "Area of the weld triangle, for weld metal volume.", "mm**2", "A"),
        ),
        formulas=(
            "a = w · cos(Ψ / 2) − Z",
            "w = (a_required + Z) / cos(Ψ / 2)",
            "face width = 2 · w · sin(Ψ / 2),   A = w² · sin(Ψ) / 2",
        ),
        assumptions=(
            "Equal legs along both fusion faces, a flat weld face, and no root opening.",
            "The throat is measured from the root, so penetration beyond the root is not counted.",
        ),
        limitations=(
            "The Z loss is an input; the code tables for it are not included.",
            "A root opening reduces the throat further and is not handled.",
            "Gives geometry only: use the throat in mechanical/W-03, W-04, W-10 or W-11 for the strength.",
        ),
        sources=(OWN_GEOMETRY, AISC_360),
        related=("mechanical/W-01", "mechanical/W-11", "mechanical/W-04", "mechanical/W-15"),
        formula=_formula,
    )
)
