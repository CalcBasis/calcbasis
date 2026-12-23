"""mechanical/A-2207 — simplified torsional buckling slenderness of aluminium struts (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, PROOF, TORSIONAL, YOUNG, choice, en1999, load, need, outside, positive, reduction

CALC_ID = "mechanical/A-2207"
ROOT = {"equal_angle": 5.0, "unequal_angle": 5.0, "double_angle": 5.0, "cruciform": 3.5, "tee": 3.5}  # largest rho


def _formula(v, ctx):
    kind, width, thickness = v["section"], v["flange_width"], v["thickness"]
    bending, root = v["flexural_slenderness"], v["root_ratio"]
    height = width if kind in ("equal_angle", "cruciform") else need(v, "height", "This section")
    tall, slim = height / width, width / thickness

    def within(value, low, high, what):
        if not low * (1.0 - EPS) <= value <= high * (1.0 + EPS):
            raise outside(
                CALC_ID, f"table I.8 needs {what} from {low:g} to {high:g}, not {value:.3g}.", "Use A-2204 instead."
            )

    channel = kind.startswith("channel")
    if not channel and root > ROOT[kind] * (1.0 + EPS):
        raise outside(CALC_ID, f"the root is too heavy: ρ at most {ROOT[kind]:g}.", "Use A-2204 instead.")
    out, share = {}, 1.0
    if kind == "equal_angle":
        basic = 5.0 * slim - 0.6 * root**1.5 * sqrt(slim)
        mix = 0.6
    elif kind == "unequal_angle":
        within(1.0 / tall, 0.5, 1.0, "b/h")
        less = (1.0 - 1.0 / tall) ** 2
        slim = height / thickness
        basic = slim * (4.2 + 0.8 / tall**2) - 0.6 * root**1.5 * sqrt(slim)
        share, mix = 1.0 + 6.0 * less, 0.6 - 0.4 * less
    elif kind == "cruciform":
        basic = 5.1 * slim - root**1.5 * sqrt(slim)
        mix = 1.0
    elif kind == "double_angle":
        within(tall, 0.5, 2.0, "h/b")
        basic = (4.4 + 1.1 / tall**2) * slim - 0.7 * root**1.5 * sqrt(slim)
        mix = 1.1 - 0.3 * tall
    elif kind == "tee":
        within(tall, 0.5, 2.0, "h/b")
        slim = height / thickness
        basic = (1.4 + 1.5 / tall + 1.1 * tall) * slim - root**1.5 * sqrt(slim)
        mix = 1.3 - 0.8 * tall + 0.2 * tall**2
    else:
        within(tall, 1.0, 3.0, "h/b")
        mix = 0.38 * tall - 0.04 * tall**2
        if kind == "channel":
            ratio = thickness / (v["web_thickness"] or thickness)
            within(ratio, 1.0, 2.0, "t_2/t_1")
            basic = slim * (7.0 + 1.5 * tall * ratio)
            warp = 0.14 - 0.02 * tall - 0.02 * ratio
        else:
            lip = need(v, "lip_depth", "A lipped channel") / width
            within(lip, 1.0e-9, 0.4, "c/b")
            basic = slim * (7.0 + 1.5 * tall + 5.0 * lip)
            if kind == "channel_lips_in":
                mix -= 0.25 * lip
                warp = 0.12 - 0.02 * tall + 0.6 * lip**2 / (tall - 0.5)
            else:
                warp = 0.12 - 0.02 * tall - 0.05 * lip / (tall - 0.5)
        out["warping_factor"] = warp
    twist = basic / sqrt(1.0 + out["warping_factor"] * (basic / bending) ** 2) if channel else basic
    ratio = share * bending / twist
    mixed = mix * ratio**2
    factor = sqrt(2.0 * mixed / (1.0 + ratio**2 - sqrt((1.0 + ratio**2) ** 2 - 4.0 * mixed)))
    if kind == "cruciform":
        factor = 1.0  # twisting and bending do not mix
    relative = factor * twist / pi * sqrt(v["area_ratio"] * v["proof_strength"] / YOUNG)
    chi = reduction(relative, *TORSIONAL["general" if channel else "radiating"])
    return {
        "relative_slenderness": relative,
        "reduction_factor": chi,
        "interaction_factor": factor,
        "twist_slenderness": twist,
        "basic_slenderness": basic,
        "slenderness_ratio": ratio,
        "mixing_factor": mix,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Torsional buckling slenderness of aluminium angles, tees and channels (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Slenderness and reduction factor for torsional-flexural buckling of struts from the sizes of "
            "the section alone, by the simplified table of annex I of Eurocode 9."
        ),
        keywords=(
            "angle strut aluminium torsional-flexural buckling simplified",
            "lambda0 X s table I.8 aluminum",
            "torsional slenderness tee cruciform channel aluminium",
            "角铝 T 形 十字形 弯扭屈曲 简化",
            "EN 1999 附录 I 扭转长细比",
        ),
        inputs=(
            choice(
                "section",
                "Shape. double_angle: two angles back to back with a gap of at most 2·t.",
                "equal_angle",
                "unequal_angle",
                "cruciform",
                "double_angle",
                "tee",
                "channel",
                "channel_lips_in",
                "channel_lips_out",
            ),
            positive(
                "flange_width",
                (
                    "Width: leg of an equal angle, shorter leg of an unequal one, outstand of a cruciform, flange "
                    "of a tee or channel, outstanding leg of a double angle."
                ),
                "mm",
                "b",
            ),
            positive(
                "height",
                "Height: longer leg, depth of a tee or channel, touching leg of a double angle.",
                "mm",
                "h",
                required=False,
            ),
            positive("thickness", "Thickness; of the flanges in a channel.", "mm", "t"),
            positive(
                "web_thickness", "Web thickness of a channel without lips, if thinner.", "mm", "t_1", required=False
            ),
            positive("lip_depth", "Depth of the lips.", "mm", "c", required=False),
            load(
                "root_ratio",
                (
                    "Root of angles, tees and crosses: fillet radius over thickness, or 1.6 times the leg of a 45° "
                    "fillet over thickness."
                ),
                "1",
                "ρ",
                default=0.0,
                default_reason="No fillet, on the safe side.",
            ),
            positive(
                "flexural_slenderness",
                ("Buckling length over radius of gyration: weak axis u of angles, axis of symmetry otherwise."),
                "1",
                "λ_b",
            ),
            positive(
                "area_ratio",
                "Effective over gross area.",
                "1",
                "A_eff/A",
                hard_max=1.0,
                default=1.0,
                default_reason="No soft zones; radiating sections do not need the local buckling share.",
            ),
            PROOF,
        ),
        outputs=(
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_T,rel"),
            Output("reduction_factor", "Reduction factor of the torsional curve.", "1", "χ"),
            Output("interaction_factor", "Factor for twisting together with bending.", "1", "k"),
            Output("twist_slenderness", "Slenderness for pure twisting.", "1", "λ_t"),
            Output("basic_slenderness", "Slenderness without warping.", "1", "λ_0", intermediate=True),
            Output("slenderness_ratio", "Slenderness ratio s of the table.", "1", "s", intermediate=True),
            Output("mixing_factor", "Factor X of the table.", "1", "X", intermediate=True),
            Output("warping_factor", "Factor Y of channels.", "1", "Y", intermediate=True),
        ),
        formulas=(
            "angle: λ_0 = 5·b/t − 0.6·ρ^1.5·√(b/t), X = 0.6, s = λ_b/λ_0",
            "unequal: λ_0 = h/t·(4.2 + 0.8·(b/h)²) − 0.6·ρ^1.5·√(h/t), X = 0.6 − 0.4·(1 − b/h)²",
            "unequal: s = (1 + 6·(1 − b/h)²)·λ_b/λ_0; cruciform: λ_0 = 5.1·b/t − ρ^1.5·√(b/t), k = 1",
            "two angles: λ_0 = (4.4 + 1.1·(b/h)²)·b/t − 0.7·ρ^1.5·√(b/t), X = 1.1 − 0.3·h/b",
            "tee: λ_0 = (1.4 + 1.5·b/h + 1.1·h/b)·h/t − ρ^1.5·√(h/t), X = 1.3 − 0.8·h/b + 0.2·(h/b)²",
            "channel: λ_0 = b/t·(7 + 1.5·(h/b)·t/t_1), lips: λ_0 = b/t·(7 + 1.5·h/b + 5·c/b)",
            "channel: X = 0.38·h/b − 0.04·(h/b)², lips in: less 0.25·c/b",
            "channel: Y = 0.14 − 0.02·h/b − 0.02·t/t_1",
            "lips: Y = 0.12 − 0.02·h/b + 0.6·(c/b)²/(h/b − 0.5) (in), − 0.05·(c/b)/(h/b − 0.5) (out)",
            "λ_t = λ_0/√(1 + Y·λ_0²/λ_b²) for channels, λ_0 for the others",
            "k = √(2·X·s²/(1 + s² − √((1 + s²)² − 4·X·s²)))",
            "λ_T,rel = k·λ_t/π·√(A_eff/A·f_o/E), χ from the torsional curve (A-2204)",
        ),
        assumptions=(
            "The section has one thickness, except channels without lips.",
            "The buckling length is the same for bending and twisting.",
        ),
        limitations=(
            EN_NOTE,
            "Also check buckling by bending about the other axis (A-2202) and local buckling.",
            "For sizes outside the table, or sections with bulbs, use A-2204.",
        ),
        sources=(en1999("annex I.4 and table I.8", "Slenderness for torsional and torsional-flexural buckling."),),
        related=(
            "mechanical/A-2204",
            "mechanical/A-2202",
            "mechanical/A-2201",
        ),
        formula=_formula,
    )
)
