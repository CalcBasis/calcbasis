"""mechanical/M-4303 — geometry factor I for pitting resistance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._agma import NOTES, SHIGLEY
from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-4303"
HERTZ = Source(
    title="Hertz pressure of two involute teeth that touch at the pitch point",
    license_status="own_derivation",
    note="Radii of curvature at the pitch point r·sin φ and the normal force W_t/cos φ put into the line contact give "
    "1/I = (1/cos φ)·(2/sin φ)·(m_G ± 1)/m_G, which is the equation of the textbook with m_N = 1.",
)


def _formula(v, ctx):
    zp, zg = whole(CALC_ID, v["pinion_teeth"], "pinion_teeth", 5), whole(CALC_ID, v["gear_teeth"], "gear_teeth", 5)
    inner = v["gear_type"] == "internal"
    if zg < zp or (inner and zg == zp):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gear has {zg} teeth and the pinion {zp}.",
            hint="Name the smaller wheel the pinion; an internal gear needs more teeth than its pinion.",
        )
    ratio = zg / zp
    normal, helix = math.radians(v["normal_pressure_angle"]), math.radians(v["helix_angle"])
    across = math.atan(math.tan(normal) / math.cos(helix))
    out = {"gear_ratio": ratio, "transverse_pressure_angle": math.degrees(across)}
    share = v["load_sharing_ratio"]
    if share is None:
        if helix == 0.0:
            share = 1.0
        else:
            if inner:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the load sharing ratio of a helical internal gear is not calculated here.",
                    hint="Give load_sharing_ratio, the normal base pitch over 0.95 times the length of the line of action.",
                )
            # all lengths in normal modules
            a, rp, rg = v["addendum_coefficient"], zp / 2.0 / math.cos(helix), zg / 2.0 / math.cos(helix)
            limit = (rp + rg) * math.sin(across)
            reach = [min(math.sqrt((r + a) ** 2 - (r * math.cos(across)) ** 2), limit) for r in (rp, rg)]
            line, pitch = reach[0] + reach[1] - limit, math.pi * math.cos(normal)
            share = pitch / (0.95 * line)
            out["line_of_action"] = line
    factor = math.cos(across) * math.sin(across) / (2.0 * share) * ratio / (ratio + (-1.0 if inner else 1.0))
    out |= {"load_sharing": share, "geometry_factor": factor}
    if v["tangential_force"] is not None and v["pinion_diameter"] is not None and v["face_width"] is not None:
        out["contact_stress"] = v["elastic_coefficient"] * math.sqrt(
            v["tangential_force"] * 1e3 / (v["pinion_diameter"] * v["face_width"] * factor)
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pitting geometry factor I of a gear pair",
        version="1.0.0",
        summary="Geometry factor I of spur and helical gears for the AGMA contact stress, with the load sharing ratio of helical teeth and "
        "the contact stress before the other load factors.",
        keywords=(
            "geometry factor I",
            "AGMA I factor",
            "pitting resistance geometry factor",
            "surface strength geometry factor",
            "load sharing ratio",
            "Z_I",
            "AGMA 908",
            "点蚀几何系数",
            "接触强度几何系数",
            "几何系数 I",
            "载荷分担比",
        ),
        inputs=(
            positive("pinion_teeth", "Number of teeth of the pinion.", None, "z_P"),
            positive("gear_teeth", "Number of teeth of the gear.", None, "z_G"),
            Param(
                "gear_type",
                "External or internal gear.",
                kind="choice",
                choices=("external", "internal"),
                default="external",
                default_reason="usual gear pair",
            ),
            Param(
                "normal_pressure_angle",
                "Pressure angle in the normal section.",
                unit="deg",
                symbol="φ_n",
                default=20.0,
                default_reason="standard tooth form",
                hard_min=10.0,
                hard_max=35.0,
            ),
            Param(
                "helix_angle",
                "Helix angle at the pitch circle; 0 for spur gears.",
                unit="deg",
                symbol="ψ",
                default=0.0,
                default_reason="spur gears",
                hard_min=0.0,
                hard_max=45.0,
            ),
            positive(
                "addendum_coefficient",
                "Addendum of both gears in normal modules.",
                None,
                "h_a*",
                required=False,
                default=1.0,
                default_reason="full depth teeth",
            ),
            optional("load_sharing_ratio", "Load sharing ratio, if it is known from elsewhere.", None, "m_Ng"),
            optional("tangential_force", "Tangential force at the pitch circle.", "kN", "W_t"),
            optional("pinion_diameter", "Pitch diameter of the pinion.", "mm", "d_P"),
            optional("face_width", "Net face width.", "mm", "F"),
            positive(
                "elastic_coefficient",
                "Elastic coefficient of the pair in √MPa.",
                None,
                "C_p",
                required=False,
                default=191.0,
                default_reason="steel on steel, table 14-8",
            ),
        ),
        outputs=(
            Output("geometry_factor", "Geometry factor for pitting resistance.", "1", "I"),
            Output("load_sharing", "Load sharing ratio.", "1", "m_N"),
            Output(
                "contact_stress",
                "Contact stress before the overload, dynamic, size and distribution factors.",
                "MPa",
                "σ_c",
            ),
            Output("gear_ratio", "Gear ratio.", "1", "m_G"),
            Output("transverse_pressure_angle", "Pressure angle in the transverse section.", "deg", "φ_t"),
            Output("line_of_action", "Length of the line of action in normal modules.", "1", "Z", intermediate=True),
        ),
        formulas=(
            "m_G = z_G/z_P, tan φ_t = tan φ_n/cos ψ",
            "I = cos φ_t·sin φ_t/(2·m_N)·m_G/(m_G + 1); internal gear: m_G − 1",
            "spur: m_N = 1; helical: m_N = p_N/(0.95·Z), p_N = π·cos φ_n (in normal modules)",
            "Z = e_P + e_G − (r_P + r_G)·sin φ_t, e = √[(r + h_a*)² − (r·cos φ_t)²] ≤ (r_P + r_G)·sin φ_t",
            "σ_c = C_p·√[W_t/(d_P·F·I)]",
        ),
        assumptions=("Standard centre distance and no profile shift; the pinion meets the gear at the pitch point.",),
        limitations=(
            "AGMA 908 places the contact of spur gears at the lowest point of single tooth contact and gives other values for them; the "
            "textbook equation stays at the pitch point.",
            "Helical gears whose face is so narrow that less than one axial pitch overlaps need another method.",
        ),
        sources=(SHIGLEY, NOTES, HERTZ),
        related=("mechanical/M-4203", "mechanical/M-4306", "mechanical/M-4309"),
        formula=_formula,
    )
)
