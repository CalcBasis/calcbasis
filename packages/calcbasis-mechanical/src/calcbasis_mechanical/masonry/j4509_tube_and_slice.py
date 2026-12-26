"""mechanical/J-4509 — mortar strength from crushing in a tube or from slice shear (GB/T 50315)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import gb50315, missing, on_line

CALC_ID = "mechanical/J-4509"


_CURVES = {  # 10.4.3
    "cement": lambda x: 34.58 * x**2.06,
    "fine_sand": lambda x: 21.36 * x**3.07,
    "lime": lambda x: 6.10 * x + 11.0 * x**2,
    "fly_ash": lambda x: 2.52 - 9.40 * x + 32.80 * x**2,
    "stone_dust": lambda x: 2.70 - 13.90 * x + 44.90 * x**2,
}
_WEAK = ((0.15, 0.35), (0.20, 0.75), (0.25, 0.86), (0.30, 1.0))  # Table 11.4.4


def _tube(v, ctx) -> dict:
    shares = []
    for row in v["samples"]:
        kept, whole = row["coarse"] + row["middle"], row["coarse"] + row["middle"] + row["fine"]
        if whole <= 0.0:
            raise CalcError("invalid_value", f"{CALC_ID}: a sample has no mass.", hint="Give the masses on the sieves.")
        shares.append(kept / whole)
        if abs(whole - 500.0) > 2.5:
            ctx.warn(
                "mass_lost", "A sample does not add up to 500 g within 0.5 %. The standard asks to repeat it (10.3.8)."
            )
    ratio = sum(shares) / len(shares)
    strength = _CURVES[v["mortar"]](ratio)
    if not 2.5 <= strength <= 20.0:
        ctx.warn("outside_range", "The method is meant for mortar of 2.5 to 20 MPa (10.1.2).")
    if len(shares) < 3:
        ctx.warn("few_samples", "The standard takes the mean of 3 samples.")
    return {"zone_strength": strength, "ratio": ratio, "points": len(shares)}


def _slice(v, ctx) -> dict:
    shears = [0.95 * row["force"] / row["area"] for row in v["slices"]]
    mean = sum(shears) / len(shears)
    factor = on_line(_WEAK, mean)
    strength = 7.17 * factor * mean
    if not 2.0 <= strength <= 15.0:
        ctx.warn(
            "outside_range",
            "Below 2 MPa or above 15 MPa. The standard says to report only that, without a number (15.0.6).",
        )
    if len(shears) < 5:
        ctx.warn("few_samples", "The standard asks for at least 5 slices in a zone.")
    return {"zone_strength": strength, "mean_shear": mean, "weak_factor": factor, "points": len(shears)}


def _formula(v, ctx):
    table = "samples" if v["method"] == "tube" else "slices"
    if not v[table]:
        raise missing(CALC_ID, f"method {v['method']} needs the table {table}.", f"Give {table}.")
    return _tube(v, ctx) if v["method"] == "tube" else _slice(v, ctx)


register(
    Calculation(
        id=CALC_ID,
        name="Mortar strength from crushing in a tube or from slice shear (GB/T 50315)",
        version="1.0.0",
        summary="Strength of the mortar taken from a brick wall: from the share of coarse grains left after crushing in a steel tube, or from the shear strength of thin slices.",
        keywords=(
            "crushing test",
            "tube compression",
            "mortar slice",
            "shear of mortar slices",
            "mortar strength on site",
            "筒压法",
            "筒压比",
            "砂浆片剪切法",
            "砂浆强度推定",
            "现场检测",
            "masonry",
            "砌体结构",
            "GB/T 50315",
        ),
        inputs=(
            Param(
                "method",
                "tube: crushed grains. slice: shear of mortar slices.",
                kind="choice",
                choices=("tube", "slice"),
            ),
            Param(
                "mortar",
                "Kind of mortar, for tube. cement: cement mortar with medium or fine sand. fine_sand: cement mortar with extra fine sand. lime: cement-lime mortar. fly_ash: with fly ash. stone_dust: with limestone dust in the sand.",
                kind="choice",
                choices=("cement", "fine_sand", "lime", "fly_ash", "stone_dust"),
                required=False,
                default="lime",
                default_reason="common in older walls",
            ),
            Param(
                "samples",
                "Samples of one zone for tube, one row each. The standard asks for 3.",
                kind="table",
                fields=(
                    Param("coarse", "Mass left on the 10 mm (9.5 mm) sieve.", unit="g", symbol="t_2", hard_min=0.0),
                    Param("middle", "Mass left on the 5 mm (4.75 mm) sieve.", unit="g", symbol="t_1", hard_min=0.0),
                    Param("fine", "Mass in the pan.", unit="g", symbol="t_3", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=20,
                required=False,
            ),
            Param(
                "slices",
                "Slices of one zone for slice, one row each. The standard asks for 5.",
                kind="table",
                fields=(
                    Param(
                        "force", "Shear force at failure.", unit="N", symbol="V", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "area",
                        "Area of the sheared section.",
                        unit="mm**2",
                        symbol="A",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
        ),
        outputs=(
            Output("zone_strength", "Mean strength of the mortar in the zone.", "MPa", "f_2"),
            Output("ratio", "Mean share of grains above 5 mm, for tube.", "1", "η"),
            Output("mean_shear", "Mean shear strength of the slices.", "MPa", "τ_m"),
            Output("weak_factor", "Factor for weak mortar, for slice.", "1", "k_τ"),
            Output("points", "Number of samples or slices.", "1", "n_1"),
        ),
        formulas=(
            "η = (t_1 + t_2)/(t_1 + t_2 + t_3)",
            "cement 34.58·η^2.06; extra fine sand 21.36·η^3.07",
            "lime 6.10·η + 11.0·η²; fly ash 2.52 - 9.40·η + 32.80·η²; stone dust 2.70 - 13.90·η + 44.90·η²",
            "slice: τ = 0.95·V/A, f_2 = 7.17·k_τ·τ_m",
        ),
        assumptions=(
            "Grains of 5 to 15 mm, 500 g for each sample, crushed with the force that the standard gives for the kind of mortar (10.3.5).",
            "Straight lines between the values of the table for weak mortar, and 0.35 below 0.15 MPa.",
        ),
        limitations=(
            "Follows GB/T 50315-2011. Look for a later edition before you report a result.",
            "Only for walls of fired bricks, not after fire, heat, long wetting or chemical attack.",
            "For the strength of a whole part of the building put the zones together with mechanical/J-4512.",
        ),
        sources=(
            gb50315("10.1.2, 10.3.8, 10.4.1 to 10.4.3", "Equations 10.4.1 to 10.4.3-5 for the tube test."),
            gb50315("11.4.1 to 11.4.4, 15.0.6", "Equations 11.4.1 to 11.4.3 and the factor for weak mortar."),
        ),
        related=(
            "mechanical/J-4508",
            "mechanical/J-4510",
            "mechanical/J-4511",
            "mechanical/J-4512",
        ),
        formula=_formula,
    )
)
