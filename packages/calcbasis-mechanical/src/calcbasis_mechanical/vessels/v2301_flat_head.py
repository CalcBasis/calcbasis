"""mechanical/V-2301 — thickness of a welded or integral circular flat head, ASME VIII-1 UG-34."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Param, Source, register

from .v2002_cylinder_thickness import (
    ALLOWABLE,
    ALLOWED_PRESSURE,
    CORROSION,
    JOINT_EFFICIENCY,
    NOMINAL_THICKNESS,
    PRESSURE,
    REQUIRED,
    WITH_ALLOWANCE,
    available_thickness,
)

CALC_ID = "mechanical/V-2301"

UG34 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-34 (unstayed flat heads and "
    "covers), equation (1)",
    license_status="method_cited",
    note="UG-34(c)(2): t = d·√(C·P/(S·E)) for a circular flat head without an edge moment from bolting. The factor "
    "C depends on how the head is attached and is read from Figure UG-34 by the user; it is an input here with "
    "no default. On 2026-12-17 the formula was checked against two public sources (a Lawrence Berkeley "
    "Laboratory design note citing UG-34 eq. (1), and a worked example with d = 12 in, P = 150 psi, S = 20,000 "
    "psi, C = 0.30 giving 0.569 in, used as a validation case). With C = 0.30 the formula is the bending "
    "stress of a simply supported plate, 3·(3 + ν)·P·d²/(32·t²), at ν = 0.3. The code text and the table of C "
    "values were not read; the span of C quoted in the input description (about 0.10 to 0.75) is from memory, "
    "except that 0.75 for a screwed head was read in the 1943 edition of the code (paragraph U-39).",
    url="https://industrialmonitordirect.com/blogs/knowledgebase/asme-ug-34-unstayed-flat-head-thickness-calculation",
)

DIAMETER = Param(
    "diameter",
    "Diameter d of the head as defined for its attachment in Figure UG-34: usually the inside diameter of "
    "the shell for a welded head.",
    unit="mm",
    symbol="d",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def _formula(v, ctx):
    p, d, c = v["design_pressure"], v["diameter"], v["attachment_factor"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    required = d * math.sqrt(c * p / se)
    out = {"required_thickness": required, "thickness_with_allowance": required + v["corrosion_allowance"]}
    if not 0.1 - 1e-9 <= c <= 0.75 + 1e-9:
        ctx.warn(
            "unusual_factor",
            f"C = {c:g} is outside 0.10 to 0.75, the span of the factors usually met for flat heads; check the "
            "value against Figure UG-34.",
        )
    t = available_thickness(v, CALC_ID)
    if t is not None:
        out["maximum_allowable_pressure"] = se * (t / d) ** 2 / c
    if required > d / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the thickness would exceed half the diameter, far "
            "outside plate theory. No result is returned.",
            hint="Check the units of the pressure and the allowable stress.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circular flat head thickness, welded or integral (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a circular unstayed flat head or cover without bolting moment by ASME "
            "VIII-1 UG-34, t = d·√(C·P/(S·E)), from the attachment factor C of the code figure; with a "
            "nominal thickness also the pressure the head allows."
        ),
        keywords=(
            "flat head",
            "flat cover",
            "unstayed flat head",
            "UG-34",
            "ASME VIII-1",
            "flat end thickness",
            "attachment factor C",
            "平盖厚度",
            "平封头",
            "圆形平盖",
            "结构系数",
        ),
        inputs=(
            PRESSURE,
            DIAMETER,
            Param(
                "attachment_factor",
                "Factor C for the way the head is attached, from Figure UG-34 of the code. No default: it "
                "ranges from about 0.10 for a head forged in one piece with the shell to 0.75 for a "
                "screwed plug, and many sketches make it depend on the shell thickness.",
                unit="1",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            ALLOWABLE,
            JOINT_EFFICIENCY,
            CORROSION,
            NOMINAL_THICKNESS,
        ),
        outputs=(REQUIRED, WITH_ALLOWANCE, ALLOWED_PRESSURE),
        formulas=(
            "t = d·√(C·P/(S·E))",
            "t_m = t + c",
            "P_max = S·E·(t/d)²/C, t = t_n − c",
        ),
        assumptions=(
            "Circular head, uniform thickness, no edge moment from bolts (for a bolted cover use mechanical/V-2302).",
            "E is the efficiency of a welded joint within the head itself; 1 for a head cut from one plate.",
        ),
        limitations=(
            "The factor C and the weld details that go with each sketch are the user's to take from the code.",
            "Openings in the head need reinforcement by UG-39, which is not part of this calculation.",
        ),
        sources=(UG34,),
        formula=_formula,
    )
)
