"""mechanical/H-7201 — heat transfer coefficient of a window to GB 50176."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, gb50176, temperature
from ._windows import part_table

CALC_ID = "mechanical/H-7201"


GB_WINDOW = gb50176(
    "Clause C.5.1; table C.5.3-1 for the verification cases",
    "Read for the heat transfer coefficient of windows and curtain walls from the areas and edges of their parts.",
)


def _formula(v, ctx):
    loss, area = {"edge": 0.0}, {}
    for name in ("glass", "frames", "panels"):
        rows = v[name] or []
        area[name] = sum(r["area"] for r in rows)
        loss[name] = sum(r["area"] * r["transmittance"] for r in rows)
        if name != "frames":
            loss["edge"] += sum(r["edge_length"] * r["edge_transmittance"] for r in rows)
    whole, total = sum(area.values()), sum(loss.values())
    if not area["frames"]:
        ctx.warn("no_frame", "No frame is given: the result holds for the panes alone.")
    k = total / whole
    out = {
        "transmittance": k,
        "window_area": whole,
        "frame_share": area["frames"] / whole,
        "glass_loss_share": loss["glass"] / total,
        "frame_loss_share": loss["frames"] / total,
        "panel_loss_share": loss["panels"] / total,
        "edge_loss_share": loss["edge"] / total,
    }
    inside, outside = v["indoor_temperature"], v["outdoor_temperature"]
    if (inside is None) != (outside is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the heat loss needs both temperatures.", hint="Give both or none."
        )
    if inside is not None:
        out["heat_loss"] = k * whole * (inside - outside)
    if v["largest_transmittance"] is not None and k > v["largest_transmittance"] * (1.0 + 1e-9):
        ctx.warn("limit_exceeded", "The window loses more than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat transfer coefficient K of a window or curtain wall (GB 50176)",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient of a whole window, door or curtain wall unit from its glass, its frame, "
            "its opaque panels and the edges of the glass, and the share of each in the loss."
        ),
        keywords=(
            "window U-value",
            "window heat transfer coefficient",
            "curtain wall U-value",
            "frame U-value",
            "linear thermal transmittance glass edge",
            "whole window K",
            "整窗传热系数",
            "门窗传热系数",
            "幕墙传热系数",
            "窗框传热系数",
            "玻璃边缘线传热系数",
            "GB 50176 门窗",
        ),
        inputs=(
            part_table(
                "glass",
                "Glass panes.",
                coefficient("transmittance", "Heat transfer coefficient of the middle of the pane.", "K_i"),
                Param(
                    "edge_length",
                    "Length of the edge of the pane.",
                    unit="m",
                    symbol="l_i",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="no edge effect",
                ),
                Param(
                    "edge_transmittance",
                    "Linear heat transfer coefficient of the edge.",
                    unit="W/(m*K)",
                    symbol="ψ_i",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="no edge effect",
                ),
                min_rows=1,
            ),
            part_table(
                "frames",
                "Frame members.",
                coefficient("transmittance", "Heat transfer coefficient of the frame.", "K_i"),
            ),
            part_table(
                "panels",
                "Opaque panels.",
                coefficient("transmittance", "Heat transfer coefficient of the middle of the panel.", "K_i"),
                Param(
                    "edge_length",
                    "Length of the edge of the panel.",
                    unit="m",
                    symbol="l_i",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="no edge effect",
                ),
                Param(
                    "edge_transmittance",
                    "Linear heat transfer coefficient of the edge.",
                    unit="W/(m*K)",
                    symbol="ψ_i",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="no edge effect",
                ),
            ),
            coefficient("largest_transmittance", "Largest K that is allowed, to compare.", "K_max", required=False),
            temperature("indoor_temperature", "Indoor temperature, for the heat loss.", "t_i", required=False),
            temperature("outdoor_temperature", "Outdoor temperature, for the heat loss.", "t_e", required=False),
        ),
        outputs=(
            Output("transmittance", "Heat transfer coefficient of the whole window.", "W/(m**2*K)", "K"),
            Output("window_area", "Area of the window.", "m**2", "A_w"),
            Output("frame_share", "Share of the frame in the area.", "1", "f"),
            Output("glass_loss_share", "Share of the glass in the loss.", "1", "x_g"),
            Output("frame_loss_share", "Share of the frame in the loss.", "1", "x_f"),
            Output("panel_loss_share", "Share of the panels in the loss.", "1", "x_p"),
            Output("edge_loss_share", "Share of the edges in the loss.", "1", "x_e"),
            Output("heat_loss", "Heat loss.", "W", "Q"),
        ),
        formulas=(
            "K = (Σ K_i·A_i (glass, panels, frame) + Σ ψ_i·l_i)/A_w (C.5.1)",
            "A_w = Σ A_i, f = A_f/A_w",
            "Q = K·A_w·(t_i − t_e)",
        ),
        assumptions=("The coefficients of glass and frame hold for the winter conditions of the place.",),
        limitations=(
            (
                "The coefficients of glass, frame and edges have to come from a test or from JGJ/T 151; the edge "
                "matters most with metal spacers."
            ),
            "Leakage of air through the joints is not included.",
        ),
        sources=(GB_WINDOW,),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7202",
            "mechanical/H-7203",
            "mechanical/H-7301",
        ),
        formula=_formula,
    )
)
