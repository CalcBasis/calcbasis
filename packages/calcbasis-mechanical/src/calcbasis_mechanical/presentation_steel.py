"""Catalog presentation of the structural steel calculations (IDs G-1xxx to G-9xxx).

Kept apart from presentation.py, which merges it in, so that the steel batches do not collide with
edits to the other domains.
"""

STEEL_GROUPS = {
    "steel-sections": {
        "name": "Steel materials and section properties",
        "name_zh": "钢材与截面性质",
        "description": "Material constants of structural steel by design code, the geometric properties of "
        "welded and hollow sections, and the width-to-thickness limits that classify a section.",
    },
    "steel-columns": {
        "name": "Steel members in tension and compression",
        "name_zh": "钢结构轴心受力构件",
        "description": "Tension strength, cross-section compression resistance, effective lengths and the "
        "column buckling checks of AISC 360, EN 1993-1-1 and GB 50017 for axially loaded steel members.",
    },
    "steel-beams": {
        "name": "Steel beams: bending and lateral-torsional buckling",
        "name_zh": "钢结构受弯构件",
        "description": "Flexural strength of steel beams with lateral-torsional buckling, and the moment "
        "gradient factors that go with it.",
    },
}

STEEL_SYMBOLS = {
    "λ̄": r"\bar{\lambda}",
    "h/t_w": r"h/t_w",
    "c/t": r"c/t",
}

STEEL = {
    "mechanical/G-1107": {
        "group": "steel-sections",
        "slug": "g-1107-steel-physical-constants",
        "guidance": (
            "Use this to pick up the modulus of elasticity, shear modulus, Poisson's ratio, density and thermal "
            "expansion that a design code assumes for structural steel, before a buckling, deflection or "
            "thermal calculation. Choose the code the design follows: AISC 360 works with 29,000 ksi "
            "(about 200 GPa), EN 1993-1-1 with 210 GPa and GB 50017 with 206 GPa. The values are for carbon "
            "and low-alloy structural steel at room temperature, not for stainless steel or fire design."
        ),
        "formulas_latex": [
            r"E,\ G,\ \nu,\ \rho,\ \alpha = \text{values of the chosen code}",
            r"G_{iso} = \frac{E}{2\,(1 + \nu)}",
            r"\gamma = \rho\, g",
        ],
    },
    "mechanical/G-1201": {
        "group": "steel-sections",
        "slug": "g-1201-welded-i-section-properties",
        "guidance": (
            "Use this for a doubly symmetric I or H section made of three plates: a welded plate girder or "
            "column, or a first estimate of a rolled shape. Give the overall depth, flange width and the two "
            "thicknesses. It returns everything a member check needs: area, second moments, elastic and plastic "
            "moduli, radii of gyration, torsion constant and warping constant. Root fillets are not included, "
            "so a rolled section's tabulated values are a few percent higher; for unequal flanges use a "
            "calculation for monosymmetric sections."
        ),
        "formulas_latex": [
            r"h_w = h - 2\,t_f \qquad h_0 = h - t_f",
            r"A = 2\,b\,t_f + h_w\,t_w",
            r"I_x = \frac{b\,h^3 - (b - t_w)\,h_w^3}{12}",
            r"I_y = \frac{2\,t_f\,b^3 + h_w\,t_w^3}{12}",
            r"W_x = \frac{I_x}{h/2} \qquad W_y = \frac{I_y}{b/2}",
            r"W_{pl,x} = b\,t_f\,h_0 + \frac{t_w\,h_w^2}{4}",
            r"W_{pl,y} = \frac{t_f\,b^2}{2} + \frac{h_w\,t_w^2}{4}",
            r"i_x = \sqrt{\frac{I_x}{A}} \qquad i_y = \sqrt{\frac{I_y}{A}}",
            r"I_t = \frac{2\,b\,t_f^3 + h_0\,t_w^3}{3}",
            r"I_w = \frac{t_f\,b^3\,h_0^2}{24}",
        ],
    },
    "mechanical/G-1202": {
        "group": "steel-sections",
        "slug": "g-1202-box-hollow-section-properties",
        "featured_case": "G-1202-P2",
        "guidance": (
            "Use this for a rectangular box. For a box welded from four plates give the flange and web "
            "thickness and leave the corner radius at zero. For a square or rectangular hollow section give "
            "one wall thickness and the corner radii: EN 10210-2 calculates hot-finished sections with 1.5 t "
            "outside and 1.0 t inside, and with those radii the result matches the section tables. The torsion "
            "constant is the closed-section (Bredt) value, which is why a box is so much stiffer in torsion "
            "than an I section of the same size."
        ),
        "formulas_latex": [
            r"A = A_{out} - A_{in}, \qquad A(b, h, r) = b\,h - (4 - \pi)\,r^2",
            r"I_x = I_{out} - I_{in}, \qquad I(b, h, r) = \frac{b\,h^3}{12} - 4\,\left(I_{\square} - I_{\frown}\right)",
            r"W_x = \frac{I_x}{h/2} \qquad W_y = \frac{I_y}{b/2}",
            r"W_{pl,x} = S_{out} - S_{in}, \qquad S(b, h, r) = \frac{b\,h^2}{4} - 4\,\left(r^2\,y_{\square} - \frac{\pi r^2}{4}\,y_{\frown}\right)",
            r"i_x = \sqrt{\frac{I_x}{A}} \qquad i_y = \sqrt{\frac{I_y}{A}}",
            r"r_c = \frac{r_o + r_i}{2} \qquad A_m = (b - t_w)(h - t) - (4 - \pi)\,r_c^2 \qquad p = 2\,\left((b - t_w) + (h - t)\right) - 2\,(4 - \pi)\,r_c",
            r"I_t = \frac{4\,A_m^2}{\oint \mathrm{d}s / t} + \sum \frac{s\,t^3}{3}",
            r"W_t = 2\,A_m\,t_{min}",
        ],
    },
    "mechanical/G-1203": {
        "group": "steel-sections",
        "slug": "g-1203-circular-hollow-section-properties",
        "featured_case": "G-1203-P1",
        "guidance": (
            "Use this for a round tube used as a column, brace or beam. Give the outside diameter and wall "
            "thickness. It returns the area, mass, second moment, elastic and plastic moduli, radius of "
            "gyration and torsion properties, plus the outside surface per metre and D/t for section "
            "classification. The formulas are exact, so it also serves for thick-walled tubes and bars with a "
            "bore. For pressure piping, with schedules and contents, use the pipe section calculation P-105."
        ),
        "formulas_latex": [
            r"d = D - 2\,t",
            r"A = \frac{\pi\,(D^2 - d^2)}{4}",
            r"I = \frac{\pi\,(D^4 - d^4)}{64}",
            r"W = \frac{I}{D/2}",
            r"W_{pl} = \frac{D^3 - d^3}{6}",
            r"i = \sqrt{\frac{I}{A}}",
            r"I_t = 2\,I \qquad W_t = 2\,W",
            r"A_L = \pi\,D",
        ],
    },
    "mechanical/G-1401": {
        "group": "steel-sections",
        "slug": "g-1401-aisc-slender-element-limit",
        "guidance": (
            "Use this before an AISC 360 column check to see whether a flange, web, leg or wall is slender in "
            "compression. Pick the element type, give its width-to-thickness ratio as the table defines it and "
            "the yield stress. If every element is at or below its limit the member has no slender elements "
            "and section E3 applies directly; if any is above, the strength must be reduced by section E7. "
            "For a built-up flange also give h/t_w of the web. Flexure has its own limits and is not covered."
        ),
        "formulas_latex": [
            r"\lambda_r = C\,\sqrt{\frac{E}{F_y}}, \qquad C \text{ by element type}",
            r"\text{built-up flange: } \lambda_r = 0.64\,\sqrt{\frac{k_c E}{F_y}}, \qquad k_c = \frac{4}{\sqrt{h/t_w}},\ 0.35 \le k_c \le 0.76",
            r"\text{round HSS: } \lambda_r = 0.11\,\frac{E}{F_y}",
            r"\text{slender when } \lambda > \lambda_r",
        ],
    },
    "mechanical/G-1403": {
        "group": "steel-sections",
        "slug": "g-1403-en-section-classification",
        "guidance": (
            "Use this to classify a part of a steel cross-section to Eurocode 3. Pick the kind of part, give "
            "c/t (or d/t for a tube) and the yield strength. Run it for the flange and for the web; the section "
            "takes the worse class. Class 1 and 2 sections may use the plastic resistance, class 3 the elastic "
            "resistance, and class 4 needs effective widths. Webs under combined bending and compression and "
            "angles have other limits that this calculation does not cover."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{235}{f_y}}",
            r"\text{internal part, compression: } c/t \le 33\,\varepsilon,\ 38\,\varepsilon,\ 42\,\varepsilon",
            r"\text{internal part, bending: } c/t \le 72\,\varepsilon,\ 83\,\varepsilon,\ 124\,\varepsilon",
            r"\text{outstand flange, compression: } c/t \le 9\,\varepsilon,\ 10\,\varepsilon,\ 14\,\varepsilon",
            r"\text{tube: } d/t \le 50\,\varepsilon^2,\ 70\,\varepsilon^2,\ 90\,\varepsilon^2",
        ],
    },
    "mechanical/G-2002": {
        "group": "steel-columns",
        "slug": "g-2002-en-tension-resistance",
        "guidance": (
            "Use this for a steel tie, hanger or brace in tension to Eurocode 3. Give the gross area and yield "
            "strength; for a bolted member also give the net area at the holes and the ultimate strength. It "
            "returns the yield resistance of the gross section, the fracture resistance of the net section and "
            "the smaller of the two, and warns when the net section governs. An angle connected by one leg "
            "needs the reduced net-section rule of EN 1993-1-8 instead."
        ),
        "formulas_latex": [
            r"N_{pl,Rd} = \frac{A\,f_y}{\gamma_{M0}}",
            r"N_{u,Rd} = \frac{0.9\,A_{net}\,f_u}{\gamma_{M2}}",
            r"N_{t,Rd} = \min\left(N_{pl,Rd},\ N_{u,Rd}\right)",
        ],
    },
    "mechanical/G-2003": {
        "group": "steel-columns",
        "slug": "g-2003-gb-tension-strength",
        "featured_case": "G-2003-V2",
        "guidance": (
            "Use this for a steel member in axial tension to GB 50017-2017. Give the gross area and the design "
            "strength f; for a member with holes also give the net area and the tensile strength f_u. For a "
            "friction-type high-strength bolted joint add the number of bolts on one side and the number in "
            "the first row, and the net-section force is reduced for the load already passed by friction. It "
            "returns the yielding and fracture capacities and the governing one."
        ),
        "formulas_latex": [
            r"\sigma = \frac{N}{A} \le f",
            r"\sigma_n = \frac{N}{A_n} \le 0.7\,f_u",
            r"\sigma_n = \left(1 - 0.5\,\frac{n_1}{n}\right)\frac{N}{A_n} \le 0.7\,f_u",
            r"N_{max} = \min\left(A\,f,\ \frac{0.7\,f_u\,A_n}{1 - 0.5\,n_1/n}\right)",
        ],
    },
    "mechanical/G-2101": {
        "group": "steel-columns",
        "slug": "g-2101-aisc-column-buckling",
        "featured_case": "G-2101-P1",
        "guidance": (
            "Use this for the compressive strength of a steel column or brace to AISC 360 when flexural "
            "buckling governs: W shapes, HSS and other doubly symmetric members without slender elements. "
            "Give the yield stress, the effective length K·L and radius of gyration for the axis checked, the "
            "gross area and whether the loads are LRFD or ASD. Run it for each axis; the larger slenderness "
            "governs. It does not cover torsional or flexural-torsional buckling, single angles or slender "
            "elements, which have their own sections of chapter E."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_c}{r}",
            r"F_e = \frac{\pi^2 E}{\lambda^2}",
            r"F_{cr} = 0.658^{F_y/F_e}\,F_y \quad \text{when } \lambda \le 4.71\sqrt{E/F_y}",
            r"F_{cr} = 0.877\,F_e \quad \text{otherwise}",
            r"P_n = F_{cr}\,A_g",
            r"\text{LRFD: } \phi_c P_n,\ \phi_c = 0.90 \qquad \text{ASD: } P_n/\Omega_c,\ \Omega_c = 1.67",
        ],
    },
    "mechanical/G-2201": {
        "group": "steel-columns",
        "slug": "g-2201-en-compression-resistance",
        "guidance": (
            "Use this for the squash load of a steel cross-section to Eurocode 3: the area times the yield "
            "strength, or the effective area for a class 4 section. It is the upper bound of what a column can "
            "carry and the value used in interaction checks. A member of any real length must also pass the "
            "buckling check (G-2202), which usually gives the smaller resistance."
        ),
        "formulas_latex": [
            r"N_{c,Rd} = \frac{A\,f_y}{\gamma_{M0}} \quad \text{(classes 1, 2 and 3)}",
            r"N_{c,Rd} = \frac{A_{eff}\,f_y}{\gamma_{M0}} \quad \text{(class 4)}",
        ],
    },
    "mechanical/G-2202": {
        "group": "steel-columns",
        "slug": "g-2202-en-flexural-buckling",
        "featured_case": "G-2202-V1",
        "guidance": (
            "Use this for the buckling resistance of a steel column or strut to Eurocode 3. Give the yield "
            "strength, the buckling length and radius of gyration for the plane checked, the area and the "
            "buckling curve, which EN 1993-1-1 table 6.2 assigns by section type, axis, flange thickness and "
            "grade (for example curve b for a rolled H section about the major axis with h/b up to 1.2). Run it "
            "for each axis with its own curve. For a class 4 section also give the effective area. The partial "
            "factor defaults to 1.0; some National Annexes use another value."
        ),
        "formulas_latex": [
            r"\lambda_1 = \pi\sqrt{\frac{E}{f_y}}",
            r"\bar{\lambda} = \frac{L_{cr}/i}{\lambda_1}\sqrt{\frac{A_{eff}}{A}}",
            r"\Phi = 0.5\left(1 + \alpha\,(\bar{\lambda} - 0.2) + \bar{\lambda}^2\right)",
            r"\chi = \frac{1}{\Phi + \sqrt{\Phi^2 - \bar{\lambda}^2}} \le 1",
            r"N_{b,Rd} = \frac{\chi\,A_{eff}\,f_y}{\gamma_{M1}}",
            r"N_{cr} = \frac{\pi^2 E A}{(L_{cr}/i)^2}",
        ],
    },
    "mechanical/G-2302": {
        "group": "steel-columns",
        "slug": "g-2302-gb-axial-stability",
        "featured_case": "G-2302-V1",
        "guidance": (
            "Use this for the overall stability of an axially compressed steel member to GB 50017-2017. Give "
            "the design strength f and the yield strength of the steel, the effective length and radius of "
            "gyration for the axis checked, the area and the section class a, b, c or d from the code's "
            "classification tables. It returns the stability factor φ, the capacity φ·A·f and, with the axial "
            "force, the ratio N/(φ·A·f), which must not exceed 1. Run it for each axis. For singly symmetric "
            "sections the code replaces the slenderness with an equivalent one; enter that through the "
            "effective length."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_0}{i}",
            r"\lambda_n = \frac{\lambda}{\pi}\sqrt{\frac{f_y}{E}}",
            r"\varphi = 1 - \alpha_1\,\lambda_n^2 \quad (\lambda_n \le 0.215)",
            r"\varphi = \frac{(\alpha_2 + \alpha_3\lambda_n + \lambda_n^2) - \sqrt{(\alpha_2 + \alpha_3\lambda_n + \lambda_n^2)^2 - 4\lambda_n^2}}{2\,\lambda_n^2} \quad (\lambda_n > 0.215)",
            r"N_{max} = \varphi\,A\,f",
            r"\frac{N}{\varphi\,A\,f} \le 1",
        ],
    },
    "mechanical/G-2501": {
        "group": "steel-columns",
        "slug": "g-2501-effective-length-factor",
        "featured_case": "G-2501-V2",
        "guidance": (
            "Use this to turn the end restraint of an isolated column into an effective length. Pick one of "
            "the six textbook cases; it returns the theoretical K and the larger value recommended for design, "
            "because a real fixed end is never perfectly rigid. With the length it gives K·L, and with E and I "
            "the Euler load. Feed K·L into the column check of the design code. For a column in a frame, "
            "where the restraint comes from the beams, this table is only a starting point."
        ),
        "formulas_latex": [
            r"K = \text{tabulated value for the end conditions}",
            r"L_e = K\,L",
            r"P_e = \frac{\pi^2 E I}{(K L)^2}",
        ],
    },
    "mechanical/G-3001": {
        "group": "steel-beams",
        "slug": "g-3001-aisc-beam-flexural-strength",
        "featured_case": "G-3001-V1",
        "guidance": (
            "Use this for the bending strength of a rolled W shape or other compact doubly symmetric I beam to "
            "AISC 360. Take Z_x, S_x, r_y, r_ts, J and h_o from the shape tables, give the unbraced length of "
            "the compression flange and whether the loads are LRFD or ASD. It returns L_p, L_r and the strength "
            "for yielding or lateral-torsional buckling. C_b defaults to 1.0, which is safe; get a larger value "
            "from G-3013 when the moment varies along the unbraced length. Check that flange and web are "
            "compact first; channels and noncompact shapes follow other sections."
        ),
        "formulas_latex": [
            r"M_p = F_y\,Z_x",
            r"L_p = 1.76\,r_y\sqrt{\frac{E}{F_y}}",
            r"L_r = 1.95\,r_{ts}\,\frac{E}{0.7 F_y}\sqrt{\frac{J}{S_x h_o} + \sqrt{\left(\frac{J}{S_x h_o}\right)^2 + 6.76\left(\frac{0.7 F_y}{E}\right)^2}}",
            r"L_b \le L_p: \quad M_n = M_p",
            r"L_p < L_b \le L_r: \quad M_n = C_b\left[M_p - (M_p - 0.7 F_y S_x)\,\frac{L_b - L_p}{L_r - L_p}\right] \le M_p",
            r"L_b > L_r: \quad F_{cr} = \frac{C_b\,\pi^2 E}{(L_b/r_{ts})^2}\sqrt{1 + 0.078\,\frac{J}{S_x h_o}\left(\frac{L_b}{r_{ts}}\right)^2}, \quad M_n = F_{cr}\,S_x \le M_p",
            r"\text{LRFD: } \phi_b M_n,\ \phi_b = 0.90 \qquad \text{ASD: } M_n/\Omega_b,\ \Omega_b = 1.67",
        ],
    },
    "mechanical/G-3013": {
        "group": "steel-beams",
        "slug": "g-3013-aisc-cb-factor",
        "featured_case": "G-3013-P1",
        "guidance": (
            "Use this to get C_b for an AISC 360 beam check. Take the unbraced segment between two brace "
            "points, read the bending moment at its quarter point, centre and three-quarter point, and give "
            "those with the largest moment anywhere in the segment. Signs do not matter. The result is 1.0 for "
            "uniform moment, about 1.14 for a uniformly loaded span braced only at its ends, and 1.67 for a "
            "moment at one end only. Feed it into the flexural strength calculation G-3001."
        ),
        "formulas_latex": [
            r"C_b = \frac{12.5\,M_{max}}{2.5\,M_{max} + 3\,M_A + 4\,M_B + 3\,M_C}",
        ],
    },
}
