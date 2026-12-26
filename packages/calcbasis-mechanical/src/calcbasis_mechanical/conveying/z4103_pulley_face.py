"""mechanical/Z-4103 — face width and crown of a conveyor pulley."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PULLEY_CODE

CALC_ID = "mechanical/Z-4103"


def _formula(v, ctx):
    width, clearance = v["belt_width"], v["edge_clearance"]
    if clearance is None:
        clearance = 50.0 if width <= 650.0 else 75.0 if width <= 1000.0 else 100.0
        if v["belt_speed"] is not None and v["belt_speed"] > 3.0:
            ctx.warn("fast_belt", "Above 3 m/s the code leaves the clearance to an agreement: take more.")
    face = width + 2.0 * clearance
    out = {"clearance": clearance, "face_width": face}
    rate = v["crown_rate"]
    if rate is not None:
        whole = face <= 1150.0 * (1.0 + 1e-12)
        crown = rate / 300.0 * face / (2.0 if whole else 3.0)
        end = v["pulley_diameter"] - 2.0 * crown
        if end <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the crown is larger than the pulley.", hint="Usual: 1 to 2 mm."
            )
        out["crown"] = crown
        out["end_diameter"] = end
        out["straight_part"] = 0.0 if whole else face / 3.0
        out["extra_strain"] = 200.0 * crown / end
        if not 1.0 <= rate <= 2.0:
            ctx.warn("unusual_crown", "The code gives 1 to 2 mm per 300 mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Face width and crown of a conveyor pulley",
        version="1.0.0",
        summary="Face width of a conveyor pulley from the edge clearance for the belt width, and its crown: drop at the ends, the straight middle part, and the extra stretch of the belt centre.",
        keywords=(
            "pulley face width",
            "edge clearance",
            "crowned pulley",
            "pulley crown",
            "belt tracking",
            "滚筒长度",
            "筒长",
            "带边间隙",
            "中凸",
            "滚筒凸度",
        ),
        inputs=(
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "belt_speed",
                "Belt speed.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pulley_diameter",
                "Largest diameter of the pulley.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_clearance",
                "Clearance at each edge; left out, the value of the code.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "crown_rate",
                "Crown per 300 mm of crowned face width, 1 to 2 mm in the code.",
                unit="mm",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("clearance", "Edge clearance used.", "mm", "c_u"),
            Output("face_width", "Face width of the pulley.", "mm", "L"),
            Output("crown", "Drop in radius from the middle to the end.", "mm", "C"),
            Output("end_diameter", "Diameter at the ends.", "mm", "D_e"),
            Output("straight_part", "Straight part in the middle.", "mm", "L_s"),
            Output("extra_strain", "Stretch of the belt centre above that at the pulley ends.", "%", "ε"),
        ),
        formulas=(
            "L = b + 2·c",
            "C = S·L/(2·300) up to L = 1150 mm, C = S·L/(3·300) above",
            "D_e = D − 2·C, ε = 2·C/D_e",
        ),
        assumptions=("Between the belt widths of the code (650 to 800 mm) the larger clearance is used.",),
        limitations=(
            "The code covers up to 3 m/s and leaves special and very short conveyors to an agreement.",
            "A crown does little on lagged pulleys and harms belts with steel cords or high tension: ask the belt maker.",
            "IS 8531 is from 1986; check for a newer edition.",
        ),
        sources=(PULLEY_CODE,),
        related=(
            "mechanical/Z-4111",
            "mechanical/M-6009",
            "mechanical/Z-4210",
        ),
        formula=_formula,
    )
)
