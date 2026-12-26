"""mechanical/J-8104 — deflection of a light timber truss (JGJ/T 265)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import jgj265, missing, scope_error

CALC_ID = "mechanical/J-8104"


_RATIO = {  # Table 4.2.2: roof, floor
    "top_panel": (180.0, 180.0),
    "bottom_panel": (360.0, 360.0),
    "cantilever": (120.0, 120.0),
    "overhang": (120.0, None),
    "bottom_chord_total": (180.0, 180.0),
    "bottom_chord_dead": (360.0, 360.0),
    "plaster_ceiling": (360.0, 360.0),
    "other_ceiling": (240.0, 360.0),
    "no_ceiling": (240.0, 360.0),
}


def _formula(v, ctx):
    ratio = _RATIO[v["place"]][v["use"] == "floor"]
    if ratio is None:
        raise scope_error(CALC_ID, "the table gives no overhang for floor trusses.", "Use cantilever for a floor.")
    moved = v["deflection"]
    if moved is None:
        if not v["members"]:
            raise missing(CALC_ID, "either deflection or members is needed.", "Give all members, or a deflection.")
        moved = abs(
            sum(
                1e6 * row["force"] * row["unit_force"] * row["member_length"] / (row["modulus"] * row["area"])
                for row in v["members"]
            )
        )
    limit = 1000.0 * v["length"] / ratio
    if moved > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The truss bends more than the code allows.")
    return {"utilization": moved / limit, "deflection_used": moved, "limit": limit, "limit_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a light timber truss (JGJ/T 265)",
        version="1.0.0",
        summary="Deflection of a truss joint from the forces and sizes of all members by virtual work, or a given one, against the limits for panels, cantilevers, bottom chords and ceilings.",
        keywords=(
            "truss deflection",
            "virtual work",
            "unit load method",
            "nail plate truss",
            "桁架挠度",
            "虚功法",
            "单位荷载法",
            "变形限值",
            "JGJ/T 265",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "place",
                "What the deflection belongs to. The bottom chord and ceiling places use the span of the truss, the others their own length.",
                kind="choice",
                choices=(
                    "top_panel",
                    "bottom_panel",
                    "cantilever",
                    "overhang",
                    "bottom_chord_total",
                    "bottom_chord_dead",
                    "plaster_ceiling",
                    "other_ceiling",
                    "no_ceiling",
                ),
            ),
            Param(
                "use",
                "Roof or floor truss.",
                kind="choice",
                choices=("roof", "floor"),
                required=False,
                default="roof",
                default_reason="a roof truss",
            ),
            Param(
                "length",
                "Panel length s, cantilever b, overhang a, or span L, by place.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deflection",
                "Deflection from an analysis under the characteristic loads. Leave it out to use the member table.",
                unit="mm",
                symbol="w_g",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "members",
                "All members of the truss, with forces under the characteristic loads that belong to the limit.",
                kind="table",
                fields=(
                    Param("force", "Axial force, tension positive.", unit="kN", symbol="N"),
                    Param("unit_force", "Axial force from a load of 1 at the joint, downwards.", symbol="n_1"),
                    Param(
                        "member_length",
                        "Length of the member.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "area", "Area of the section.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "modulus",
                        "Modulus of elasticity.",
                        unit="MPa",
                        symbol="E",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=60,
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("deflection_used", "Deflection that is checked.", "mm", "w"),
            Output("limit", "Limit of the deflection.", "mm", "w_lim"),
            Output("limit_ratio", "Length over the limit.", "1", "n_l"),
        ),
        formulas=(
            "w = Σ N·n_1·l_i/(E·A)",
            "w ≤ w_lim = l/n_l",
            "n_l = 180 or 360 (panel), 120 (cantilever, overhang), 180 (span), 360 or 240 (span, dead or live load alone)",
        ),
        assumptions=(
            "The member table takes the joints as hinges and leaves out the slip of the nail plates and the bending of the chords.",
            "The unit forces belong to the joint whose deflection is asked for.",
        ),
        limitations=(
            "Follows JGJ/T 265-2012, Table 4.2.2.",
            "For bottom_chord_dead use forces from dead loads alone, for the three ceiling places from live loads alone.",
            "The deflection of a loaded panel comes from bending: enter it as deflection.",
            "The table also limits the sideways movement at the hinged support to 25 mm.",
            "Slip of the nail plates adds to the deflection, see mechanical/J-7104.",
        ),
        sources=(jgj265("4.2.2 and 5.2.1", "Table 4.2.2, limits for deflections."),),
        related=(
            "mechanical/J-7104",
            "mechanical/J-8101",
            "mechanical/J-6104",
        ),
        formula=_formula,
    )
)
