"""mechanical/R-7205 — Deflection and camber of a prestressed beam (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BOTTOM_FLANGE,
    CONCRETE_GRADE,
    modulus_of_concrete,
)
from ._prestress import (
    CONCRETE,
    SCOPE,
    gb50010,
    need_together,
    signed,
)

CALC_ID = "mechanical/R-7205"
# factor γ_m of Table 7.2.4
SHAPE = {
    "rectangle": 1.55,
    "top_flange": 1.50,
    "i_thick": 1.45,
    "i_thin": 1.35,
    "bottom_flange_thick": 1.50,
    "bottom_flange_thin": 1.40,
}


def _formula(v, ctx):
    if v["quasi_moment"] > v["moment"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the quasi-permanent moment is above the characteristic one.",
            hint="Check the two moments.",
        )
    grade = v["concrete"]
    modulus = modulus_of_concrete(grade)
    plastic = (0.7 + 120.0 / min(max(v["height"], 400.0), 1600.0)) * SHAPE[v["shape"]]
    crack = (v["prestress"] + plastic * CONCRETE[grade][2]) * v["section_modulus"] / 1e6
    gross = modulus * v["inertia"]
    result = {"cracking_moment": crack, "plastic_factor": plastic}
    short = 0.85 * gross
    if v["cracks_allowed"] == "yes":
        names = ("tendon_area", "width", "effective_depth")
        missing = [k for k in names if v[k] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a beam that may crack also needs {', '.join(missing)}.",
                hint="They give the steel ratio.",
            )
        if not need_together(
            CALC_ID,
            "Give both sizes of the flange or none.",
            tension_flange_width=v["tension_flange_width"],
            tension_flange_height=v["tension_flange_height"],
        ):
            part = 0.0
        else:
            part = (
                (v["tension_flange_width"] - v["width"])
                * v["tension_flange_height"]
                / (v["width"] * v["effective_depth"])
            )
            if part < 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the flange is narrower than the web.",
                    hint="Enter the whole width of the flange.",
                )
        counted = (0.3 if v["unbonded"] == "yes" else 1.0) * v["tendon_area"] + v["bar_area"]
        ratio = counted / (v["width"] * v["effective_depth"])
        share = min(crack / v["moment"], 1.0)
        bend = (1.0 + 0.21 / (v["steel_modulus"] / modulus * ratio)) * (1.0 + 0.45 * part) - 0.7
        short /= share + (1.0 - share) * bend
        result.update({"steel_ratio": 100.0 * ratio, "crack_share": share, "crack_factor": bend})
    elif v["moment"] > crack * (1.0 + 1e-9):
        ctx.warn("beam_cracks", "The moment is above the cracking moment. Set cracks_allowed to yes.")
    if v["top_cracked"] == "yes":
        short *= 0.9
    long = short * v["moment"] / (v["quasi_moment"] + v["moment"])
    down = v["load_factor"] * v["moment"] * 1e6 * (v["span"] * 1e3) ** 2 / long
    result.update({"short_stiffness": short / 1e12, "long_stiffness": long / 1e12, "deflection": down})
    if need_together(
        CALC_ID,
        "Both belong to the prestress.",
        tendon_force=v["tendon_force"],
        middle_eccentricity=v["middle_eccentricity"],
    ):
        end = v["end_eccentricity"]
        up = (
            v["tendon_force"]
            * 1e3
            * (v["span"] * 1e3) ** 2
            / gross
            * (5.0 / 48.0 * (v["middle_eccentricity"] - end) + end / 8.0)
        )
        result.update({"short_camber": up, "camber": 2.0 * up, "net_deflection": down - 2.0 * up})
        if 2.0 * up > down:
            ctx.warn(
                "beam_stays_up",
                "The camber is larger than the deflection, so the beam stays bent up. Check that this does no harm (7.2.7).",
            )
    if v["allowed_deflection"] is not None:
        rest = result.get("net_deflection", down)
        result["utilization"] = 100.0 * max(rest, 0.0) / v["allowed_deflection"]
        if rest > v["allowed_deflection"] * (1.0 + 1e-9):
            ctx.warn(
                "deflection_too_large",
                "The deflection is above the limit. Use a precamber, more prestress or a higher beam.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Deflection and camber of a prestressed beam (GB/T 50010)",
        version="1.0.0",
        summary="Cracking moment, short-term and long-term stiffness, deflection and camber of a prestressed beam to GB/T 50010, 7.2.2 to 7.2.6.",
        keywords=(
            "prestressed beam",
            "deflection",
            "camber",
            "short-term stiffness",
            "long-term stiffness",
            "cracking moment",
            "GB/T 50010",
            "预应力混凝土梁",
            "挠度",
            "反拱",
            "短期刚度",
            "开裂弯矩",
        ),
        inputs=(
            positive("moment", "Largest moment in the span under the characteristic load.", "kN*m", "M_k"),
            not_negative("quasi_moment", "The same under the quasi-permanent load.", "kN*m", "M_q"),
            positive("span", "Span of the beam.", "m", "l"),
            Param(
                "load_factor",
                "Factor S of the deflection S·M·l²/B. 5/48 for an even load on a simple beam, 1/12 for a point load at midspan.",
                unit="1",
                symbol="S",
                default=0.10416666666666667,
                default_reason="even load on a simple beam",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONCRETE_GRADE,
            positive("inertia", "Second moment of area of the transformed section.", "mm**4", "I_0"),
            positive(
                "section_modulus", "Section modulus of the transformed section for the pulled edge.", "mm**3", "W_0"
            ),
            positive("height", "Height of the section.", "mm", "h"),
            positive(
                "prestress",
                "Compression at the pulled edge from the prestress after all losses (mechanical/R-7201).",
                "MPa",
                "σ_pc",
            ),
            Param(
                "shape",
                "top_flange: T-section with its flange in compression. i_: I-section or box with equal flanges. bottom_flange_: flange in tension. thick: b_f/b up to 2. thin: b_f/b above 2 and h_f/h below 0.2.",
                kind="choice",
                choices=("rectangle", "top_flange", "i_thick", "i_thin", "bottom_flange_thick", "bottom_flange_thin"),
                default="rectangle",
                default_reason="the simplest section",
            ),
            Param(
                "cracks_allowed",
                "Whether the beam may crack under the characteristic load (class three).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="classes one and two",
            ),
            positive(
                "tendon_area",
                "Area of the tendons in the tension zone, for a beam that may crack.",
                "mm**2",
                "A_p",
                False,
            ),
            zero("bar_area", "Area of the plain bars in the tension zone.", "mm**2", "A_s", "no plain bars counted"),
            Param(
                "unbonded",
                "Whether the tendons are unbonded.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="bonded tendons",
            ),
            positive("width", "Width of the section or of its web, for a beam that may crack.", "mm", "b", False),
            positive(
                "effective_depth",
                "Distance from the pressed edge to the centre of the bottom steel.",
                "mm",
                "h_0",
                False,
            ),
            *BOTTOM_FLANGE,
            Param(
                "steel_modulus",
                "Elastic modulus of the steel.",
                unit="MPa",
                symbol="E_s",
                default=195000.0,
                default_reason="strands",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_cracked",
                "Whether the top cracked while the beam was stressed. The stiffness is then 10 % smaller.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no cracks during construction",
            ),
            positive("tendon_force", "Force of the tendons after all losses, to get the camber.", "kN", "N_p", False),
            Param(
                "middle_eccentricity",
                "Distance of the tendons below the centroid at midspan.",
                unit="mm",
                symbol="e_m",
                required=False,
            ),
            signed(
                "end_eccentricity",
                "The same at the ends, for a parabola between. For a straight tendon enter the value of midspan.",
                "mm",
                "e_a",
                0.0,
                "a parabola that ends at the centroid",
            ),
            positive("allowed_deflection", "Limit of the deflection (Table 3.4.3).", "mm", "f_lim", False),
        ),
        outputs=(
            Output("deflection", "Long-term deflection from the loads.", "mm", "f_l"),
            Output("camber", "Long-term camber from the prestress.", "mm", "f_p"),
            Output("net_deflection", "Deflection less camber. Below zero the beam is bent up.", "mm", "f_n"),
            Output("short_camber", "Camber right after stressing, with the force you entered.", "mm", "f_p1"),
            Output("cracking_moment", "Cracking moment.", "kN*m", "M_cr"),
            Output("short_stiffness", "Short-term stiffness.", "MN*m**2", "B_s"),
            Output("long_stiffness", "Long-term stiffness.", "MN*m**2", "B"),
            Output("plastic_factor", "Factor for the plastic strain of concrete in tension.", "1", "γ"),
            Output("steel_ratio", "Steel ratio that counts.", "percent", "ρ"),
            Output("crack_share", "Cracking moment over the moment, at most 1.", "1", "κ_cr"),
            Output("crack_factor", "Factor for the cracked part.", "1", "ω"),
            Output("utilization", "Net deflection over the limit.", "percent", "η"),
        ),
        formulas=(
            "No cracks: B_s = 0.85·E_c·I_0",
            "Cracks allowed: B_s = 0.85·E_c·I_0/[κ_cr + (1 − κ_cr)·ω], κ_cr = M_cr/M_k ≤ 1",
            "ω = [1 + 0.21/(α_E·ρ)]·(1 + 0.45·γ_f) − 0.7, α_E = E_s/E_c, γ_f = (b_f − b)·h_f/(b·h_0)",
            "ρ = (α_1·A_p + A_s)/(b·h_0), α_1 = 1, or 0.3 for unbonded tendons",
            "M_cr = (σ_pc + γ·f_tk)·W_0, γ = (0.7 + 120/h)·γ_m, 400 mm ≤ h ≤ 1600 mm",
            "γ_m = 1.55, 1.50, 1.45, 1.35, 1.50, 1.40 in the order of the shapes",
            "B = M_k·B_s/[M_q·(θ − 1) + M_k], θ = 2",
            "f_l = S·M_k·l²/B",
            "f_p1 = N_p·l²/(E_c·I_0)·[5·(e_m − e_a)/48 + e_a/8], f_p = 2·f_p1",
            "f_n = f_l − f_p, η = f_n/f_lim",
            "Top cracked during construction: 0.9·B_s",
        ),
        assumptions=(
            "The stiffness is the same over the whole span (7.2.1).",
            "The tendon is straight or a parabola, and its force is the same over the span.",
        ),
        limitations=(
            SCOPE,
            "The factor 2 for the camber is a rough rule. Real camber depends much on when the beam gets its loads. For important beams use a creep calculation (7.2.6).",
            "For continuous beams use the factor S of your loads, and take the camber from the equivalent loads.",
            "In a T- or I-section between two shapes of the table you can also interpolate γ_m. The calculation does not do this.",
        ),
        sources=(
            gb50010("7.2.2, 7.2.3, 7.2.4, 7.2.5", "Stiffness and cracking moment."),
            gb50010("7.2.6", "Camber."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7202",
            "mechanical/R-7013",
            "mechanical/R-2402",
        ),
        formula=_formula,
    )
)
