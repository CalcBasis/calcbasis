"""mechanical/M-5405 — disc spring with ground contact faces and reduced thickness."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._cone_ring import POISSON, ROTATION, SIZES, ConeRing, flat_check
from ._drive import positive
from ._strength import MODULUS, bisect

CALC_ID = "mechanical/M-5405"
FLATS = Source(
    title="Disc with contact faces and the same force at three quarters of the travel",
    license_status="own_derivation",
    note="As soon as the disc turns, it rests on the inside end of each ground face. The lever gets shorter by both faces, so the disc gets stiffer; a smaller thickness at "
    "the same free height brings the force at 75 % of the cone height back to that of the plain disc.",
)


def _formula(v, ctx):
    plain_t, total, face = v["thickness"], v["free_height"], v["contact_width"]
    h = total - plain_t
    if h <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the free height is not larger than the thickness.",
            hint="free_height is the overall height of the unloaded cone, thickness included.",
        )
    wide = (v["outer_diameter"] - v["inner_diameter"]) / 2.0
    plain = ConeRing(CALC_ID, v, plain_t, h / wide if wide > 0.0 else 0.0)
    lever = wide - 2.0 * face
    if lever < wide / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the contact faces take more than half of the width of the disc.",
            hint="contact_width is the radial width of one ground face, mostly about 1/150 of the outer diameter.",
        )

    def disc(t: float) -> ConeRing:
        return ConeRing(CALC_ID, v, t, (total - t) / lever)

    def force(ring: ConeRing, s: float) -> float:
        return ring.moment(s / lever) / lever

    def plain_force(s: float) -> float:
        return plain.moment(s / wide) / wide

    mark = 0.75 * h
    if v["reduced_thickness"] is None:
        # the force at the mark falls steadily with the thickness near the plain one
        t = bisect(lambda x: force(disc(x), mark) - plain_force(mark), 0.5 * plain_t, plain_t)
        if abs(force(disc(t), mark) / plain_force(mark) - 1.0) > 1e-6:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no reduced thickness between half and all of the thickness gives the force of the plain disc.",
                hint="The disc is too narrow or the contact faces are too wide for this rule. Give reduced_thickness.",
            )
    else:
        t = v["reduced_thickness"]
        if t >= total:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the reduced thickness is not smaller than the free height.",
                hint="Give the thickness of the ground disc, a little less than thickness.",
            )
    ring = disc(t)
    s = v["deflection"]
    flat_check(CALC_ID, s / lever, ring.beta, "the disc")
    phi = s / lever
    out = {
        "disc_force": force(ring, s),
        "reduced_thickness_result": t,
        "thickness_ratio": t / plain_t,
        "rate": ring.rate(phi) / lever**2,
        "flat_force": force(ring, total - t),
        "travel": total - t,
        "force_ratio": force(ring, mark) / plain_force(mark),
        "lever": lever,
        "stress_1": ring.hoop(phi, ring.inner, 1.0),
        "stress_2": ring.hoop(phi, ring.inner, -1.0),
        "stress_3": ring.hoop(phi, ring.outer, -1.0),
        "stress_4": ring.hoop(phi, ring.outer, 1.0),
        "middle_stress": ring.hoop(phi, ring.centre, 1.0),
    }
    if s <= h:
        out["plain_force"] = plain_force(s)
    if v["force_check"] is not None:
        out["deflection_at_force"] = _reach(ring, lever, v["force_check"], total - t)
    top = ring.summit()
    if top is not None and phi > top * (1.0 + 1e-9):
        ctx.warn("past_maximum", "The force already falls again with more deflection. The disc can snap through.")
    if s > 0.75 * (total - t) * (1.0 + 1e-9):
        ctx.warn(
            "nearly_flat",
            "Beyond 75 % of the travel real discs roll on their faces and get much stiffer than calculated.",
        )
    return out


def _reach(ring: ConeRing, lever: float, force: float, travel: float) -> float:
    top = ring.summit()
    end = ring.beta if top is None else min(top, ring.beta)
    if force > ring.moment(end) / lever * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the disc carries at most {ring.moment(end) / lever:.5g} N before it is flat or snaps through.",
            hint="Use a smaller force_check or a thicker disc.",
        )
    return min(lever * bisect(lambda x: ring.moment(x) / lever - force, 0.0, end), travel)


register(
    Calculation(
        id=CALC_ID,
        name="Disc spring with contact faces and reduced thickness",
        version="1.0.1",
        summary="Reduced thickness, force, rate and edge stresses of a thick disc spring with flat contact faces ground on both edges.",
        keywords=(
            "disc spring with contact flats",
            "disc spring group 3",
            "reduced thickness disc spring",
            "ground disc spring",
            "thick Belleville washer",
            "带支承面碟簧",
            "碟簧减薄厚度",
            "有支承面碟形弹簧",
        ),
        inputs=(
            *SIZES,
            positive(
                "thickness", "Thickness of the plain disc with the same outline, before it is reduced.", "mm", "t"
            ),
            positive("free_height", "Overall height of the unloaded disc.", "mm", "l_0"),
            positive("contact_width", "Radial width of each ground face.", "mm", "b_k"),
            positive("deflection", "Deflection of the disc.", "mm", "s"),
            positive(
                "reduced_thickness",
                "Thickness of the ground disc. Left out, it is found from equal force at 75 % of the cone height.",
                "mm",
                "t'",
                required=False,
            ),
            positive("force_check", "A force for which the deflection is wanted.", "N", "F_x", required=False),
            MODULUS,
            POISSON,
        ),
        outputs=(
            Output("disc_force", "Force at this deflection.", "N", "F"),
            Output("reduced_thickness_result", "Thickness of the ground disc.", "mm", "t_r"),
            Output("thickness_ratio", "Reduced over plain thickness.", "1", "k_t"),
            Output("rate", "Rate at this deflection.", "N/mm", "R"),
            Output("flat_force", "Force that presses the disc flat.", "N", "F_c"),
            Output("travel", "Deflection until the disc is flat.", "mm", "h_r"),
            Output("plain_force", "Force of the plain disc at the same deflection.", "N", "F_p"),
            Output("force_ratio", "Force over that of the plain disc at 75 % of the cone height.", "1", "k_F"),
            Output("lever", "Radial distance between the two contacts.", "mm", "w_r"),
            Output("deflection_at_force", "Deflection at the force to check.", "mm", "s_x"),
            Output("stress_1", "Hoop stress at the inner edge, upper face (I).", "MPa", "σ_I"),
            Output("stress_2", "Hoop stress at the inner edge, lower face (II).", "MPa", "σ_II"),
            Output("stress_3", "Hoop stress at the outer edge, lower face (III).", "MPa", "σ_III"),
            Output("stress_4", "Hoop stress at the outer edge, upper face (IV).", "MPa", "σ_IV"),
            Output("middle_stress", "Hoop stress on the upper face over the turning circle.", "MPa", "σ_OM"),
        ),
        formulas=(
            "w = (D_e − D_i)/2, w_r = w − 2·b_k, h_r = l_0 − t_r, β = h_r/w_r, φ = s/w_r",
            "Λ = ln(D_e/D_i), D_c = 2·w/Λ, A = w·[(D_e + D_i) − 2·D_c]/4, E' = E/(1 − ν²)",
            "F = (π·E'·φ/w_r)·[2·t_r·A·(β − φ/2)·(β − φ) + t_r³·Λ/6]",
            "t_r: F = F_p at s = 0.75·(l_0 − t), F_p with t and w in place of t_r and w_r",
            "σ_I, σ_II = −E'·φ·[(D_c − D_i)·(β − φ/2) ± t_r]/D_i",
            "σ_IV, σ_III = E'·φ·[(D_e − D_c)·(β − φ/2) ∓ t_r]/D_e, σ_OM = −E'·φ·t_r/D_c",
        ),
        assumptions=(
            "The section of the disc turns but does not bend.",
            "The disc rests on the inside end of each ground face during the whole travel.",
            "The free height of the ground disc is that of the plain disc.",
        ),
        limitations=(
            "EN 16983 and EN 16984 were not read. Their rounded values for the reduced thickness can differ a little.",
            "Friction is not contained.",
            "For alternating load compare σ_II and σ_III with the fatigue diagrams of the maker.",
        ),
        sources=(ROTATION, FLATS),
        related=("mechanical/M-5401", "mechanical/M-5404", "mechanical/M-5009"),
        formula=_formula,
    )
)
