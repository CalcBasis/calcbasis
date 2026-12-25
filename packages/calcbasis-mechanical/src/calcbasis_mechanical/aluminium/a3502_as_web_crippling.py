"""mechanical/A-3502 — web crippling of aluminium sections pressed between two flanges (AS/NZS 1664.1, Alsanat et al.)."""

from __future__ import annotations

from math import cos, radians, sin, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, choice, load, need, outside, passes, positive

CALC_ID = "mechanical/A-3502"
C_W1, C_W2, C_W3 = 140.0, 33.0, 10.0  # mm, equations 6 and 7
MODIFIED = {"end": (0.31, 238.0, 0.05), "interior": (0.258, 780.0, 0.025)}  # equations 11 and 12
FASTENED = {"end": 0.126, "interior": 0.095}


def _paper(title, publisher, url, section, note):
    return Source(
        title=title,
        publisher=publisher,
        url=url,
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read online on 2026-12-25.",
    )


def _formula(v, ctx):
    wall, radius, bearing, place = v["web_thickness"], v["corner_radius"], v["bearing_length"], v["position"]
    angle, proof, modulus = radians(v["angle"]), v["proof_strength"], v["modulus"]
    stress = 0.46 * proof + 0.02 * sqrt(modulus * proof)
    base = wall**2 * sin(angle) * stress / (C_W3 + radius * (1.0 - cos(angle)))
    end = place == "end"
    code = (1.2 * base * (bearing + C_W2) if end else base * (bearing + C_W1)) / 1.0e3
    out = {"working_stress": stress, "code_strength": code}
    nominal = code
    if v["section"] == "lipped_channel":
        height = need(v, "web_height", "A channel")
        slender = height / wall
        if not 27.0 * (1.0 - EPS) <= slender <= 130.0 * (1.0 + EPS):
            raise outside(CALC_ID, "the channel rule was tested for h/t from 27 to 130.", "Add a web stiffener.")
        if radius > 8.0 * (1.0 + EPS) or bearing > 150.0 * (1.0 + EPS):
            raise outside(
                CALC_ID, "the channel rule was tested up to 8 mm radius and 150 mm bearing length.", "Use a test."
            )
        factor, longer, reduction = MODIFIED[place]
        hold = 1.0
        if v["flanges"] == "fastened":
            hold = max(1.0, 0.6 * (bearing * height / wall**2) ** FASTENED[place])
        fitted = hold * factor * base * (bearing + longer) * (1.0 - reduction * sqrt(slender)) / 1.0e3
        out |= {"fastening_factor": hold, "channel_strength": fitted}
        nominal = min(code, fitted)
    out["design_strength"] = v["resistance_factor"] * nominal
    if v["force"] is not None:
        out["utilization"] = v["force"] / (v["webs"] * out["design_strength"])
        passes(ctx, out["utilization"], "The web")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web crippling of an aluminium section under a concentrated load (AS/NZS 1664.1 and tests)",
        version="1.0.0",
        summary=(
            "Force that crushes the web of an aluminium section over a support or under a load, by the rule that AS/NZS 1664.1 "
            "shares with the US manual, and by a corrected rule for channels, whose webs give way much earlier."
        ),
        keywords=(
            "aluminum web crippling concentrated force",
            "aluminium lipped channel web crippling ETF ITF",
            "AS/NZS 1664.1 web crippling bearing length",
            "铝合金 腹板压屈 集中荷载 美标",
            "铝合金 卷边槽形 腹板压跛",
            "铝型材 支座 腹板 局部压坏",
        ),
        inputs=(
            choice(
                "section",
                "symmetric for I-sections and tubes; lipped_channel for one web with both flanges on the same side.",
                "symmetric",
                "lipped_channel",
            ),
            choice(
                "position",
                "end if the load is at the end of the member, interior if it is away from it. "
                "The force passes through the web from flange to flange.",
                "end",
                "interior",
            ),
            positive("web_thickness", "Web thickness.", "mm", "t"),
            load("corner_radius", "Inside radius between web and flange.", "mm", "r_i"),
            positive("bearing_length", "Length of the load or support along the member.", "mm", "N"),
            positive("web_height", "Channel: height of the flat part of the web.", "mm", "h", required=False),
            choice(
                "flanges",
                "Channel: fastened if the flanges are bolted to the support and the load, otherwise free.",
                "free",
                "fastened",
                default="free",
                default_reason="Not bolted, on the safe side.",
            ),
            positive(
                "angle",
                "Angle between the web and the bearing surface.",
                "degree",
                "θ",
                hard_max=90.0,
                default=90.0,
                default_reason="Upright web.",
            ),
            positive("proof_strength", "0.2 % proof strength in compression.", "MPa", "f_y"),
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Common value for aluminium.",
            ),
            positive(
                "resistance_factor",
                "Resistance factor.",
                "1",
                "φ_w",
                hard_max=1.0,
                default=0.9,
                default_reason="Value found in the study for the corrected rule of AS/NZS 1664.1.",
            ),
            positive(
                "webs", "Webs that share the force.", "1", "n_w", whole=True, default=1, default_reason="One web."
            ),
            load("force", "Design force on all webs together.", "kN", "F", required=False),
        ),
        outputs=(
            Output("design_strength", "Design strength of one web.", "kN", "R_d"),
            Output("code_strength", "Nominal strength of one web by AS/NZS 1664.1.", "kN", "P_n"),
            Output("channel_strength", "Nominal strength of one web by the channel rule.", "kN", "P_c"),
            Output("utilization", "Force over design strength.", "1", "U"),
            Output("fastening_factor", "Gain through bolted flanges.", "1", "k_f", intermediate=True),
            Output("working_stress", "Stress term of the rule.", "MPa", "σ_w", intermediate=True),
        ),
        formulas=(
            "σ_w = 0.46·f_y + 0.02·√(E·f_y)",
            "P_n = 1.2·t²·sin(θ)·σ_w·(N + 33)/(10 + r_i·(1 − cos(θ))) at an end",
            "P_n = t²·sin(θ)·σ_w·(N + 140)/(10 + r_i·(1 − cos(θ))) in the interior",
            "P_c = k_f·0.31·t²·sin(θ)·σ_w·(N + 238)/(10 + r_i·(1 − cos(θ)))·(1 − 0.05·√(h/t)) at an end",
            "P_c = k_f·0.258·t²·sin(θ)·σ_w·(N + 780)/(10 + r_i·(1 − cos(θ)))·(1 − 0.025·√(h/t)) in the interior",
            "k_f = max(1, 0.6·(N·h/t²)^a), a = 0.126 at an end, 0.095 in the interior; 1 for free flanges",
            "R_d = φ_w·P_n, or φ_w·min(P_n, P_c) for a channel",
            "U = F/(n_w·R_d)",
        ),
        assumptions=(
            "Lengths are in mm and stresses in MPa in these formulas.",
            "The paper prints the first coefficient of the interior channel rule as 258. Only 0.258 fits its own tests, so that "
            "value is used here.",
        ),
        limitations=(
            "The clause itself was not read. The rule stands as the two papers quote it from the 1997 text of AS/NZS 1664.1.",
            "The load passes through the web from one flange to the other. For a channel this is the case that was tested.",
            "Check bending together with web crippling, and the overall buckling of a tall web, on their own.",
            "Channels: tested in alloy 5052 with radii from 2 to 8 mm.",
        ),
        sources=(
            _paper(
                "Numerical investigation of web crippling in fastened aluminium lipped channel sections under two-flange loading "
                "conditions (H. Alsanat, S. Gunalan, K. Poologanathan, and others)",
                "Structures 23 (2020), pages 351 to 365, accepted text, White Rose Research Online 153576",
                "https://eprints.whiterose.ac.uk/153576/",
                "Equations 5 to 7, 11 and 12, tables 1, 2 and 6",
                "Code rule, corrected rule and tests.",
            ),
            _paper(
                "Web crippling behaviour and design of aluminium lipped channel sections under two flange loading conditions "
                "(H. Alsanat, S. Gunalan, P. Keerthan, H. Guan, K. D. Tsavdaridis)",
                "Thin-Walled Structures 144, 106265 (2019), City Research Online 27042",
                "https://openaccess.city.ac.uk/id/eprint/27042/",
                "Equations 5 and 6",
                "The same rule for channels with free flanges.",
            ),
        ),
        related=("mechanical/A-3501", "mechanical/A-3504", "mechanical/A-3205"),
        formula=_formula,
    )
)
