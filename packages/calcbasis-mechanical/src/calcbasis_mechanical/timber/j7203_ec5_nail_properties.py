"""mechanical/J-7203 — nails in timber: embedment, yield moment and rows (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, missing, on_line, scope_error

CALC_ID = "mechanical/J-7203"


def _formula(v, ctx):
    diameter, density, drilled = v["diameter"], v["density"], v["predrilled"] == "yes"
    if v["wire_strength"] < 600.0:
        raise scope_error(CALC_ID, "the formula for the yield moment needs a wire of 600 MPa.", "Use a tested value.")
    least = 0.0
    if v["member"] in ("timber", "plywood"):
        if density is None:
            raise missing(CALC_ID, "timber and plywood need density.", "Give the characteristic density.")
        if v["member"] == "plywood":
            embedment = 0.11 * density * diameter**-0.3
        else:
            least = max(7.0 * diameter, (13.0 * diameter - 30.0) * density / 400.0)
            embedment = 0.082 * density * ((1.0 - 0.01 * diameter) if drilled else diameter**-0.3)
            if not drilled and (density > 500.0 or diameter > 6.0):
                ctx.warn("must_predrill", "Timber above 500 kg/m³ and nails above 6 mm need predrilled holes.")
    else:
        if v["board_thickness"] is None:
            raise missing(CALC_ID, "this board needs board_thickness.", "Give the thickness of the panel.")
        if v["member"] == "hardboard":
            embedment = 30.0 * diameter**-0.3 * v["board_thickness"] ** 0.6
        else:
            embedment = 65.0 * diameter**-0.7 * v["board_thickness"] ** 0.1
    count, exponent = v["nails_in_row"], 1.0
    if count > 1:
        if v["spacing"] is None:
            raise missing(CALC_ID, "a row needs spacing.", "Give the distance between the nails.")
        relative = v["spacing"] / diameter
        if relative < (4.0 if drilled else 7.0) - 1e-9:
            raise scope_error(
                CALC_ID,
                "Table 8.1 starts at 7 diameters, or at 4 with predrilled holes.",
                "Widen the spacing or stagger the nails.",
            )
        exponent = on_line(relative, (4.0, 7.0, 10.0, 14.0), (0.5, 0.7, 0.85, 1.0))
    return {
        "embedment_strength": embedment,
        "yield_moment": (0.3 if v["nail"] == "round" else 0.45) * v["wire_strength"] * diameter**2.6,
        "effective_number": count**exponent,
        "row_exponent": exponent,
        "least_thickness": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Nails in timber: embedment, yield moment and rows (Eurocode 5)",
        version="1.0.0",
        summary="Embedment strength, yield moment, effective number in a row and the thickness that needs predrilled holes for nails.",
        keywords=(
            "nail",
            "embedment strength",
            "yield moment",
            "effective number",
            "predrilling",
            "plywood",
            "OSB",
            "钉",
            "销槽承压强度",
            "屈服弯矩",
            "有效数量",
            "预钻孔",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the nail, or side of a square one.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8.0,
            ),
            Param(
                "wire_strength",
                "Tensile strength of the wire, at least 600 MPa for smooth nails.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nail",
                "round, or square: also grooved.",
                kind="choice",
                choices=("round", "square"),
                required=False,
                default="round",
                default_reason="round nails",
            ),
            Param(
                "member",
                "Material that the nail sits in: timber (also LVL), plywood, hardboard, or particleboard (also OSB).",
                kind="choice",
                choices=("timber", "plywood", "hardboard", "particleboard"),
                required=False,
                default="timber",
                default_reason="sawn timber or glulam",
            ),
            Param(
                "density",
                "Characteristic density. Needed for timber and plywood.",
                unit="kg/m**3",
                symbol="ρ_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "board_thickness",
                "Thickness of the board. Needed for hardboard and particleboard.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "predrilled",
                "yes: the holes in timber are drilled first.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="nails driven into full timber",
            ),
            Param(
                "nails_in_row",
                "Nails in one row along the grain that are not staggered.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one nail",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spacing",
                "Distance of the nails in the row. Needed for more than one nail.",
                unit="mm",
                symbol="a_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("embedment_strength", "Characteristic embedment strength.", "MPa", "f_h"),
            Output("yield_moment", "Characteristic yield moment.", "N*mm", "M_y"),
            Output("effective_number", "Effective number of nails in the row.", "1", "n_ef"),
            Output("row_exponent", "Exponent for the row.", "1", "k_ef"),
            Output(
                "least_thickness",
                "Thickness of timber below which holes must be predrilled, 0 for boards.",
                "mm",
                "t_min",
            ),
        ),
        formulas=(
            "timber: f_h = 0.082·ρ_k·d^-0.3, predrilled 0.082·(1 - 0.01·d)·ρ_k",
            "plywood 0.11·ρ_k·d^-0.3, hardboard 30·d^-0.3·t^0.6, particleboard 65·d^-0.7·t^0.1",
            "M_y = 0.3·f_u·d^2.6 (round), 0.45·f_u·d^2.6 (square)",
            "n_ef = n^k_ef, k_ef = 0.5, 0.7, 0.85, 1 for a_1 = 4·d, 7·d, 10·d, 14·d",
            "t_min = max(7·d, (13·d - 30)·ρ_k/400)",
        ),
        assumptions=("The nail has a head of at least 2 diameters when it holds a board.",),
        limitations=(
            EC5_SCOPE,
            "Nails thicker than 8 mm follow the rules for bolts: mechanical/J-7206.",
            "Species that split easily, such as fir and Douglas fir, need twice the thickness or wider edges before holes can be left out.",
            "At least two nails are needed in a joint.",
        ),
        sources=(en1995("8.3.1", "Equations 8.14 to 8.22 and Table 8.1."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7202",
            "mechanical/J-7204",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
