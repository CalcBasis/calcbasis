"""Catalog presentation of the concrete structure calculations (IDs R-1xxx to R-9xxx).

Kept apart from presentation.py, which merges it in, so that the concrete batches do not collide
with edits to the other domains.
"""

CONCRETE_GROUPS = {
    "concrete-material": {
        "name": "Strength, creep and shrinkage of concrete",
        "name_zh": "混凝土强度、徐变与收缩",
        "description": (
            "What a concrete class stands for: strength, stiffness and stress curves, how they grow with age, "
            "and how much concrete creeps and shrinks."
        ),
    },
    "concrete-analysis": {
        "name": "Analysis of concrete beams and frames",
        "name_zh": "混凝土梁与框架分析",
        "description": (
            "What a beam or frame has to carry and which part of the slab helps it: flange widths, spans, "
            "moments and stiffness."
        ),
    },
    "concrete-bending": {
        "name": "Concrete beams in bending",
        "name_zh": "混凝土梁受弯",
        "description": (
            "Bars of rectangular, T- and I-sections, strength of a given section, limit depth of the "
            "compressed zone, and the number and place of the bars."
        ),
    },
    "concrete-shear": {
        "name": "Concrete beams in shear",
        "name_zh": "混凝土梁受剪",
        "description": (
            "Least section, stirrups, their spacing and diameter, and the steel that hangs up a load from another beam."
        ),
    },
    "concrete-torsion": {
        "name": "Concrete beams in torsion",
        "name_zh": "混凝土梁受扭",
        "description": (
            "Torsion modulus and section limits, and closed stirrups and bars for torsion alone and together "
            "with shear and bending."
        ),
    },
    "concrete-cracks": {
        "name": "Cracks and deflection of concrete beams",
        "name_zh": "混凝土梁裂缝与挠度",
        "description": ("Crack width, stiffness of the cracked beam, and the deflection after some years of load."),
    },
    "concrete-seismic": {
        "name": "Concrete frames in earthquakes",
        "name_zh": "抗震混凝土框架",
        "description": (
            "Beams and columns of frames: design moments and shear forces, shear strength, axial force ratio, and the "
            "bars and dense ties at the ends."
        ),
    },
    "concrete-slabs": {
        "name": "Concrete slabs",
        "name_zh": "混凝土板",
        "description": (
            "Thickness, one-way and two-way slabs, bars and their spacing, yield lines, and the load that a "
            "slab hands to its beams."
        ),
    },
    "concrete-punching": {
        "name": "Punching of concrete slabs",
        "name_zh": "混凝土板冲切",
        "description": (
            "Flat slabs on columns: column heads, punching without and with shear steel, openings, edge and "
            "corner columns, and moments at the column."
        ),
    },
    "concrete-columns": {
        "name": "Concrete columns",
        "name_zh": "混凝土柱",
        "description": (
            "Columns under a central or eccentric force, spirals, effective length, second-order moments, "
            "strength curves, ties in tension, shear, and rules for bars and ties."
        ),
    },
    "concrete-walls": {
        "name": "Concrete walls and coupling beams",
        "name_zh": "混凝土剪力墙与连梁",
        "description": (
            "Shear walls under force, moment and shear, sliding, buckling, confined ends and spread bars, the "
            "beams between walls, and how frames and walls share a load."
        ),
    },
    "concrete-joints": {
        "name": "Concrete joints, corbels and bars",
        "name_zh": "混凝土节点、牛腿与钢筋",
        "description": (
            "Shear and ties in the joints of concrete frames, bars that end in joints, corbels on columns, "
            "anchorage and laps in earthquakes, bar areas and other bars in place of planned ones."
        ),
    },
    "concrete-prestress": {
        "name": "Prestressed concrete",
        "name_zh": "预应力混凝土",
        "description": (
            "Losses, elongation, tendon profiles and stresses of prestressed members, with their strength in "
            "bending and shear, their anchors, cracks, deflection and camber."
        ),
    },
    "concrete-tall": {
        "name": "Tall concrete buildings",
        "name_zh": "高层混凝土结构",
        "description": (
            "Checks of the whole building: storey drift, stiffness against weight, soft and weak storeys, "
            "twisting, and the pressure below the base."
        ),
    },
    "concrete-precast": {
        "name": "Precast and topped concrete",
        "name_zh": "装配式与叠合混凝土",
        "description": (
            "Precast members from the mould to the finished floor: lifting loads and points, stresses while "
            "handling, and beams and slabs with a cast topping."
        ),
    },
    "concrete-mix": {
        "name": "Concrete mix, durability and strength tests",
        "name_zh": "混凝土配合比、耐久性与强度评定",
        "description": (
            "The first trial mix of a normal concrete, the rules to accept or refuse a batch by its cube results, "
            "and how long the concrete protects its bars."
        ),
    },
    "concrete-strengthening": {
        "name": "Strengthening of concrete members",
        "name_zh": "混凝土构件加固",
        "description": ("Old beams and columns made stronger with new concrete, glued steel plates or carbon fibre."),
    },
    "concrete-tanks": {
        "name": "Concrete tank walls",
        "name_zh": "混凝土水池池壁",
        "description": (
            "Hoop pull and bending moments in the walls of round and rectangular tanks for water and other liquids."
        ),
    },
    "concrete-formwork": {
        "name": "Formwork and shoring",
        "name_zh": "模板与支架",
        "description": ("Panels, joists, walers and ties of formwork, and the posts of the shoring towers below it."),
    },
    "concrete-fire": {
        "name": "Concrete in a fire",
        "name_zh": "混凝土抗火",
        "description": (
            "Columns, beams and slabs in a fire: strength of hot concrete and bars, heat data and fire resistance."
        ),
    },
    "concrete-shells": {
        "name": "Concrete shells and silos",
        "name_zh": "混凝土薄壳与筒仓",
        "description": (
            "Thin concrete domes with their ring beams, and round silos with the pressure of the goods, the "
            "wall and the hopper."
        ),
    },
}

CONCRETES = {
    "mechanical/R-1414": {
        "group": "concrete-analysis",
        "slug": "r-1414-plane-frame-forces",
        "guidance": (
            "Use this for the moments, shear, axial forces and drifts of a regular concrete frame of several "
            "bays and storeys, with cracked stiffness, rigid zones and live load patterns. For one storey by "
            "hand use mechanical/R-1411, for a small frame of any shape mechanical/G-4314, and for the beam "
            "design mechanical/R-2908. It is part of the hosted service."
        ),
    },
    "mechanical/R-2404": {
        "group": "concrete-bending",
        "slug": "r-2404-beam-height-choice",
        "guidance": (
            "Use this to choose the height of a beam when the deflection or the cracks may govern. Enter the "
            "moments of the analysis. For a beam with a known size use mechanical/R-2001, mechanical/R-2401 "
            "and mechanical/R-2403. For a whole continuous beam use mechanical/R-2908. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/R-2908": {
        "group": "concrete-bending",
        "slug": "r-2908-continuous-beam-design-gb50010",
        "guidance": (
            "Use this to design a whole continuous beam in one step: moments with live load on every set of "
            "spans, bars, stirrups, cracks and deflection. For one section only use mechanical/R-2001 and "
            "mechanical/R-2401. For the same work to Eurocode 2 use mechanical/R-2909, and to IS 456 "
            "mechanical/R-2910. It is part of the hosted service."
        ),
    },
    "mechanical/R-2909": {
        "group": "concrete-bending",
        "slug": "r-2909-continuous-beam-design-en1992",
        "guidance": (
            "Use this to design a whole continuous beam to Eurocode 2 in one step: moments with live load on "
            "every set of spans, bars, links, cracks and deflection. For one section only use "
            "mechanical/R-2501. For the same work to GB/T 50010 use mechanical/R-2908, and to IS 456 "
            "mechanical/R-2910. It is part of the hosted service."
        ),
    },
    "mechanical/R-2910": {
        "group": "concrete-bending",
        "slug": "r-2910-continuous-beam-design-is456",
        "guidance": (
            "Use this to design a whole continuous beam to IS 456 in one step: moments with live load on "
            "every set of spans, bars, stirrups, cracks and deflection. For one section only use "
            "mechanical/R-2701. For the same work to GB/T 50010 use mechanical/R-2908, and to Eurocode 2 "
            "mechanical/R-2909. It is part of the hosted service."
        ),
    },
    "mechanical/R-2911": {
        "group": "concrete-bending",
        "slug": "r-2911-beam-by-code",
        "guidance": (
            "Use this to see how much steel four codes ask for in the same beam. It is for understanding, "
            "not for design: for a design use one code, with mechanical/R-2001 (GB/T 50010), "
            "mechanical/R-2501 (EN 1992) or mechanical/R-2701 (IS 456). It is part of the hosted service."
        ),
    },
    "mechanical/R-3009": {
        "group": "concrete-slabs",
        "slug": "r-3009-one-way-slab-choice",
        "guidance": (
            "Use this to find the thickness and the bars of a one-way slab with one to five equal spans. For "
            "a slab whose thickness and bars are known use mechanical/R-3002 for the strength and "
            "mechanical/R-2401 for the cracks. If the long side is less than three times the short side use "
            "mechanical/R-3110. It is part of the hosted service."
        ),
    },
    "mechanical/R-3110": {
        "group": "concrete-slabs",
        "slug": "r-3110-two-way-slab-design",
        "guidance": (
            "Use this to design a rectangular slab that carries its load both ways: moments, spacing of all "
            "bars, cracks and deflection. For the moments alone use mechanical/R-3101. For a slab at least "
            "three times as long as wide use mechanical/R-3009. It is part of the hosted service."
        ),
    },
    "mechanical/R-3111": {
        "group": "concrete-slabs",
        "slug": "r-3111-slab-with-openings",
        "guidance": (
            "Use this for a slab with large openings, cut-out corners, inner walls or columns, where tables "
            "do not help. For a full rectangle on its four edges use mechanical/R-3101, for a whole slab "
            "design mechanical/R-3110, and then mechanical/R-2001 for the bars. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/R-3312": {
        "group": "concrete-slabs",
        "slug": "r-3312-punching-design",
        "guidance": (
            "Use this to find out what a flat slab needs at a column: nothing, stirrups, headed studs or a "
            "drop panel, with their sizes. For a check of a known detail use mechanical/R-3301, "
            "mechanical/R-3302 or mechanical/R-3310, and mechanical/R-3303 for the moment alone. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/R-4310": {
        "group": "concrete-seismic",
        "slug": "r-4310-seismic-column-design-gb50010",
        "guidance": (
            "Use this to choose the bars and ties of a rectangular frame column for earthquakes from the "
            "forces of all load combinations. For a single check use mechanical/R-4301 for the design "
            "moments, mechanical/R-4303 for the shear force and mechanical/R-4306 for the ties. For columns "
            "without earthquakes use mechanical/R-4101. It is part of the hosted service."
        ),
    },
    "mechanical/R-4510": {
        "group": "concrete-columns",
        "slug": "r-4510-column-design-en1992",
        "guidance": (
            "Use this to choose the bars and ties of a rectangular column to Eurocode 2 from the forces of "
            "all load combinations. For the effective length use mechanical/R-4501. For a section with known "
            "bars use mechanical/R-4506 for one axis and mechanical/R-4505 for both. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/R-5109": {
        "group": "concrete-walls",
        "slug": "r-5109-shear-wall-design-jgj3",
        "guidance": (
            "Use this to choose the bars at the ends and in the web of a straight shear wall for earthquakes "
            "from the forces of all load combinations. For the bending strength alone use mechanical/R-5001, "
            "and for the axial force ratio mechanical/R-5102. For walls that meet in an L, a U or a core use "
            "mechanical/R-5010. It is part of the hosted service."
        ),
    },
    "mechanical/R-6304": {
        "group": "concrete-joints",
        "slug": "r-6304-deep-beam-opening",
        "guidance": (
            "Use this for a deep beam or a wall that carries a column, with an opening in the way of the "
            "strut to the support. Without an opening, or if the strut keeps clear of it, use "
            "mechanical/R-6303. It is part of the hosted service."
        ),
    },
    "mechanical/R-7209": {
        "group": "concrete-prestress",
        "slug": "r-7209-continuous-beam-design",
        "guidance": (
            "Use this for a first full design of a post-tensioned continuous beam with bonded strands: it "
            "finds the strands and bars and checks losses, cracks, shear, deflection and the time of "
            "stressing. For a quick number of strands use mechanical/R-7208, and for a beam without "
            "prestress mechanical/R-2908. It is part of the hosted service."
        ),
    },
    "mechanical/R-8408": {
        "group": "concrete-fire",
        "slug": "r-8408-slender-column-fire",
        "guidance": (
            "Use this for a slender rectangular column with fire on four sides, when second order effects "
            "matter or the tables do not fit. For a quick check with tables use mechanical/R-8401, and for "
            "the temperatures alone mechanical/R-8411. It is part of the hosted service."
        ),
    },
    "mechanical/R-8411": {
        "group": "concrete-fire",
        "slug": "r-8411-section-temperatures",
        "guidance": (
            "Use this to get temperatures of bars, isotherm depths or zone temperatures of a rectangular "
            "concrete section, when the charts of EN 1992-1-2 do not have the size. Then use "
            "mechanical/R-8406 (isotherm method), mechanical/R-8407 (zone method) or mechanical/R-8408 "
            "(slender column). It is part of the hosted service."
        ),
    },
    "mechanical/R-8611": {
        "group": "concrete-strengthening",
        "slug": "r-8611-strengthening-options",
        "guidance": (
            "Use this at the start of a repair job to see which ways of strengthening one beam or column are "
            "enough and how much each needs. Then check the chosen way in full, for example with "
            "mechanical/R-8501, mechanical/R-8503, mechanical/R-8601 or mechanical/R-8606. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/R-9108": {
        "group": "concrete-tanks",
        "slug": "r-9108-rectangular-tank-design",
        "guidance": (
            "Use this to design an open rectangular tank in or above the ground: bars of the walls and the "
            "base, cracks, floating and soil pressure. For the moments of one wall use mechanical/R-9102, "
            "and for temperature mechanical/R-9103. For a round tank use mechanical/R-9109. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/R-9109": {
        "group": "concrete-tanks",
        "slug": "r-9109-round-tank-design",
        "guidance": (
            "Use this to design an open round tank without prestress: ring bars, upright bars and the base, "
            "cracks, floating and soil pressure. For the forces of the wall alone use mechanical/R-9101, and "
            "for ring prestress mechanical/R-9104. For a rectangular tank use mechanical/R-9108. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/R-9509": {
        "group": "concrete-tall",
        "slug": "r-9509-building-check-list",
        "guidance": (
            "Use this when the analysis of a tall concrete building is done and you have its table of "
            "storeys: it checks all storeys and the whole structure at once. For one storey or one check use "
            "mechanical/R-9501 to mechanical/R-9506. It is part of the hosted service."
        ),
    },
    "mechanical/R-9604": {
        "group": "concrete-seismic",
        "slug": "r-9604-frame-pushover",
        "guidance": (
            "Use this to push a regular concrete frame sideways until hinges form, and to find its target "
            "displacement for an EN 1998-1 spectrum. If you have a capacity curve from another program, use "
            "mechanical/L-7114. Compare the plastic turns with the limits of mechanical/R-9603. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/R-1201": {
        "group": "concrete-mix",
        "slug": "r-1201-durability-carbonation-frost-gb50476",
        "guidance": (
            "Use this to choose the concrete and the cover of a member for a service life of 30, 50 or 100 "
            "years, away from salt or in frost. For sea water and de-icing salt use mechanical/R-1202. For "
            "the basic rules of GB/T 50010 use mechanical/C-1416. It is part of the hosted service."
        ),
    },
    "mechanical/R-1202": {
        "group": "concrete-mix",
        "slug": "r-1202-durability-chloride-gb50476",
        "guidance": (
            "Use this to choose the concrete and the cover of piers, quays, bridge decks and other members "
            "in sea water, salt mist or de-icing salt. For the time until chloride reaches the bars use "
            "mechanical/R-1205. If the wet concrete also freezes, check mechanical/R-1201 as well. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/R-3105": {
        "group": "concrete-slabs",
        "slug": "r-3105-two-way-slab-is456",
        "guidance": (
            "Use this for a rectangular slab on beams or walls at all four edges, designed to IS 456. It "
            "gives the moments, the bars and the steel in the corners. For other codes or an elastic plate "
            "use mechanical/R-3101. It is part of the hosted service."
        ),
    },
    "mechanical/R-4111": {
        "group": "concrete-columns",
        "slug": "r-4111-any-section-biaxial-gb50010",
        "guidance": (
            "Use this for the strength of a concrete section with any outline, with or without a hole, under "
            "a force and moments about two axes. For a rectangle with bending about one axis "
            "mechanical/R-4109 is enough. For L-, T- and cross-shaped columns use mechanical/R-4401, and for "
            "groups of walls mechanical/R-5010. It is part of the hosted service."
        ),
    },
    "mechanical/R-4401": {
        "group": "concrete-columns",
        "slug": "r-4401-shaped-column-biaxial-jgj149",
        "guidance": (
            "Use this to check an L-, T- or cross-shaped column under a force and moments about two axes. It "
            "adds the eccentricity and the bending of the column itself, so enter the moments of the frame "
            "analysis. For the axial force ratio use mechanical/R-4404. It is part of the hosted service."
        ),
    },
    "mechanical/R-4802": {
        "group": "concrete-seismic",
        "slug": "r-4802-factory-bent-seismic-gb50011",
        "guidance": (
            "Use this after you have analysed the bent of a one-storey factory as a flat frame. It gives the "
            "period to use and the factors for the action in space, the step between bays and the crane. The "
            "forces in the bent come from mechanical/R-4801, and those along the building from "
            "mechanical/R-4805. It is part of the hosted service."
        ),
    },
    "mechanical/R-4805": {
        "group": "concrete-seismic",
        "slug": "r-4805-factory-lengthwise-seismic-gb50011",
        "guidance": (
            "Use this for the earthquake along a one-storey factory with concrete columns and braces. It "
            "shares the force between the rows of columns with their corrected stiffness. For the direction "
            "across the building use mechanical/R-4802. It is part of the hosted service."
        ),
    },
    "mechanical/R-5010": {
        "group": "concrete-walls",
        "slug": "r-5010-wall-group-biaxial-gb50010",
        "guidance": (
            "Use this for walls that meet and act together, such as an L, a U or a core, under a force and "
            "moments about two axes. For one straight wall to the simpler rules of the code use "
            "mechanical/R-5001. It is part of the hosted service."
        ),
    },
    "mechanical/R-8402": {
        "group": "concrete-fire",
        "slug": "r-8402-fire-table-beam-en1992",
        "guidance": (
            "Use this for a quick check of a concrete beam in fire to Eurocode 2 with the tables, from 30 to "
            "240 minutes. If the beam does not pass, calculate its strength in fire with mechanical/R-8406. "
            "For slabs, walls and ties use mechanical/R-8403. It is part of the hosted service."
        ),
    },
    "mechanical/R-8403": {
        "group": "concrete-fire",
        "slug": "r-8403-fire-table-slab-wall",
        "guidance": (
            "Use this for a quick check of slabs, flat slabs, ribbed slabs, walls, partitions and ties in "
            "fire to Eurocode 2 with the tables. For beams use mechanical/R-8402, and for columns "
            "mechanical/R-8401. It is part of the hosted service."
        ),
    },
    "mechanical/R-8412": {
        "group": "concrete-fire",
        "slug": "r-8412-fire-table-is456",
        "guidance": (
            "Use this for the least size and cover of concrete members in a building in India, for a fire "
            "resistance of half an hour to four hours. For Eurocode 2 use mechanical/R-8402 and "
            "mechanical/R-8403. It is part of the hosted service."
        ),
    },
    "mechanical/R-9009": {
        "group": "concrete-shells",
        "slug": "r-9009-silo-opening-gb50077",
        "guidance": (
            "Use this for a square or oblong opening in the wall of a round concrete silo. It gives the "
            "stress in the middle of the edges and near the corners, and the least extra bars. The hoop "
            "tension comes from mechanical/R-9001. It is part of the hosted service."
        ),
    },
    "mechanical/R-9506": {
        "group": "concrete-tall",
        "slug": "r-9506-height-limits-jgj3",
        "guidance": (
            "Use this at the start of a tall building in China. It tells whether the height is in class A or "
            "class B or above both, and checks height over width. Other checks of the whole building are in "
            "mechanical/R-9501 to mechanical/R-9505. It is part of the hosted service."
        ),
    },
    "mechanical/R-9602": {
        "group": "concrete-analysis",
        "slug": "r-9602-moment-curvature-ductility",
        "guidance": (
            "Use this for the yield point, the largest moment and the ductility of a section, for example to "
            "set up a plastic hinge. For the curve of the concrete alone use mechanical/R-1002, and for the "
            "design strength of a section mechanical/R-4109. It is part of the hosted service."
        ),
    },
    "mechanical/R-9708": {
        "group": "concrete-material",
        "slug": "r-9708-cryogenic-concrete-gb51081",
        "guidance": (
            "Use this for the strength, stiffness and thermal properties of concrete in tanks for liquid "
            "natural gas and other very cold structures. For normal temperature use mechanical/R-1002. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/R-9801": {
        "group": "concrete-mix",
        "slug": "r-9801-rebound-strength-jgj23",
        "guidance": (
            "Use this to estimate the strength of the concrete in a finished building from readings of a "
            "rebound hammer. If you have cores, mechanical/R-9802 gives a better value for a batch. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/R-1001": {
        "group": "concrete-material",
        "slug": "r-1001-concrete-stress-curve",
        "featured_case": "R-1001-V2",
        "guidance": (
            "Use this for the material curve of a step-by-step analysis. Enter mean strengths to follow a "
            "test, or design strengths for a check. The damage value tells how far the slope back to zero has "
            "fallen."
        ),
        "formulas_latex": [
            r"\sigma = (1 - d_c) E_c \varepsilon, \quad x = \frac{\varepsilon}{\varepsilon_{cr}}",
            r"x \le 1: \; d_c = 1 - \frac{\rho_c n}{n - 1 + x^n}, \quad x > 1: \; d_c = 1 - \frac{\rho_c}{\alpha_c (x - 1)^2 + x}",
            r"\rho_c = \frac{f_{cr}}{E_c \varepsilon_{cr}}, \quad n = \frac{1}{1 - \rho_c}",
            r"\varepsilon_{cr} = (700 + 172 \sqrt{f_{cr}}) \cdot 10^{-6}, \quad \alpha_c = 0.157 f_{cr}^{0.785} - 0.905",
            r"\frac{\varepsilon_{cu}}{\varepsilon_{cr}} = \frac{1 + 2 \alpha_c + \sqrt{1 + 4 \alpha_c}}{2 \alpha_c}",
            r"\sigma_t = (1 - d_t) E_c \varepsilon_t, \quad x = \frac{\varepsilon_t}{\varepsilon_{tr}}",
            r"x \le 1: \; d_t = 1 - \rho_t (1.2 - 0.2 x^5), \quad x > 1: \; d_t = 1 - \frac{\rho_t}{\alpha_t (x - 1)^{1.7} + x}",
            r"\rho_t = \frac{f_{tr}}{E_c \varepsilon_{tr}}, \quad \varepsilon_{tr} = 65 \cdot 10^{-6} f_{tr}^{0.54}, \quad \alpha_t = 0.312 f_{tr}^2",
        ],
    },
    "mechanical/R-1002": {
        "group": "concrete-analysis",
        "slug": "r-1002-stress-strain-curve",
        "featured_case": "R-1002-V1",
        "guidance": (
            "Use this when you work out a section by hand or with your own program, and want the curve of the "
            "code rather than the simple block. The last lines compare both: the block gives nearly the same "
            "force and the same lever arm as the curve. Leave the strains out to get only the values of the "
            "grade."
        ),
        "formulas_latex": [
            r"\sigma_c = f_c \left( 1 - \left( 1 - \frac{\varepsilon_c}{\varepsilon_0} \right)^n \right) \text{ for } \varepsilon_c \le \varepsilon_0, \quad \sigma_c = f_c \text{ up to } \varepsilon_{cu}",
            r"n = 2 - \frac{f_{cu,k} - 50}{60} \le 2, \quad \varepsilon_0 = 0.002 + 0.5 (f_{cu,k} - 50) \cdot 10^{-5} \ge 0.002",
            r"\varepsilon_{cu} = 0.0033 - (f_{cu,k} - 50) \cdot 10^{-5} \le 0.0033",
            r"k_1 = 1 - \frac{r}{n + 1}, \quad r = \frac{\varepsilon_0}{\varepsilon_{cu}}",
            r"k_2 = 1 - \frac{1}{k_1} \left( \frac{1}{2} - \frac{r^2}{(n + 1)(n + 2)} \right)",
            r"\Delta = \frac{\alpha_1 \beta_1}{k_1} - 1; \quad \alpha_1 = 1.0, \; \beta_1 = 0.8 \text{ up to C50}, \quad 0.94, \; 0.74 \text{ for C80, linear between}",
            r"\sigma_s = E_s \varepsilon_s \le f_y, \quad \varepsilon_y = \frac{f_y}{E_s}",
        ],
    },
    "mechanical/R-1003": {
        "group": "concrete-analysis",
        "slug": "r-1003-bar-stress-strain-curve",
        "featured_case": "R-1003-V1",
        "guidance": (
            "Use this to get the stress of a bar for an analysis beyond the elastic range, also when the load "
            "changes its direction. The design of sections uses a simpler curve."
        ),
        "formulas_latex": [
            r"\sigma_s = E_s \varepsilon_s \text{ for } \varepsilon_s \le \varepsilon_y = \frac{f_{y,r}}{E_s}",
            r"\sigma_s = f_{y,r} \text{ for } \varepsilon_y < \varepsilon_s \le \varepsilon_{uy}",
            r"\sigma_s = f_{y,r} + k(\varepsilon_s - \varepsilon_{uy}) \text{ for } \varepsilon_{uy} < \varepsilon_s \le \varepsilon_u",
            r"k = \frac{f_{st,r} - f_{y,r}}{\varepsilon_u - \varepsilon_{uy}}, \quad \varepsilon_{uy} = \varepsilon_y \text{ without a plateau}",
            r"\sigma_s = E_s(\varepsilon_s - \varepsilon_a) - \left(\frac{\varepsilon_s - \varepsilon_a}{\varepsilon_b - \varepsilon_a}\right)^p \left[E_s(\varepsilon_b - \varepsilon_a) - \sigma_b\right]",
            r"p = \frac{(E_s - k)(\varepsilon_b - \varepsilon_a)}{E_s(\varepsilon_b - \varepsilon_a) - \sigma_b}",
            r"\varepsilon_b = \max(\varepsilon_y,\; \varepsilon_m), \quad \sigma_b \text{ from the first curve}",
        ],
    },
    "mechanical/R-1004": {
        "group": "concrete-analysis",
        "slug": "r-1004-bond-stress-slip",
        "featured_case": "R-1004-V1",
        "guidance": (
            "Use this for bond elements in an analysis of cracks or of the pull-out of a bar. It gives the "
            "bond stress for a slip, and the points of the curve."
        ),
        "formulas_latex": [
            r"\tau_{cr} = 2.5 f_{t,r}, \quad s_{cr} = 0.025 d",
            r"\tau_u = 3 f_{t,r}, \quad s_u = 0.04 d",
            r"\tau_r = f_{t,r}, \quad s_r = 0.55 d",
            r"\text{straight lines between these points with the slopes } k_1,\; k_2,\; k_3",
            r"\tau = \tau_{un} + k_1(s - s_{un}) \text{ while the bar unloads}",
            r"q_b = \pi d \tau",
        ],
    },
    "mechanical/R-1005": {
        "group": "concrete-analysis",
        "slug": "r-1005-concrete-multiaxial-strength",
        "featured_case": "R-1005-V1",
        "guidance": (
            "Use this to check principal stresses from a finite element analysis of a concrete part. "
            "Compression is positive."
        ),
        "formulas_latex": [
            r"\sqrt{f_1^2 + f_2^2 - f_1 f_2} - \alpha_s(f_1 + f_2) = (1 - \alpha_s) f_{c,r} \text{ for push and push}",
            r"\alpha_s = \frac{r - 1}{2r - 1}",
            r"f_1^2 + f_2^2 - 2\nu f_1 f_2 = f_{t,r}^2 \text{ for pull and pull}",
            r"\frac{f_1}{f_{c,r}} + \frac{|f_3|}{f_{t,r}} = 1 \text{ for push and pull}",
            r"|f_3| = 0.9 f_{t,r} \text{ for pull in three directions}",
            r"k_3 = 1.2 + 33\left(\frac{\sigma_3}{\sigma_1}\right)^{1.8} \le 3, \quad f_1 = k_3 f_{c,r} \text{ for push in three directions}",
            r"\lambda = \frac{f}{\sigma}, \quad \eta = \frac{1}{\lambda}",
        ],
    },
    "mechanical/R-1007": {
        "group": "concrete-material",
        "slug": "r-1007-concrete-class-properties",
        "featured_case": "R-1007-V1",
        "guidance": (
            "Use this to turn the name of a concrete class into the values that other calculations ask for. "
            "The mean strength is for stiffness and deflection, and the low tensile strength is for safety "
            "checks. The modulus depends on the stone in the concrete, so choose the stone if you know it."
        ),
        "formulas_latex": [
            r"f_{cm} = f_{ck} + 8 \text{ MPa}",
            r"f_{ck} \le 50 \text{ MPa: } f_{ctm} = 0.30 f_{ck}^{2/3}, \quad \text{above: } f_{ctm} = 2.12 \ln \left( 1 + \frac{f_{cm}}{10} \right)",
            r"f_{ctk1} = 0.7 f_{ctm}, \quad f_{ctk2} = 1.3 f_{ctm}",
            r"f_{fl} = \max \left( 1.6 - \frac{h}{1000}, \; 1 \right) f_{ctm}",
            r"E_{cm} = 22 \alpha_E \left( \frac{f_{cm}}{10} \right)^{0.3} \text{ GPa}, \quad E_c = 1.05 E_{cm}",
            r"\alpha_E = 1.0 \text{ (quartzite)}, \; 0.9 \text{ (limestone)}, \; 0.7 \text{ (sandstone)}, \; 1.2 \text{ (basalt)}",
            r"\varepsilon_{c1} = \min \left( 0.7 f_{cm}^{0.31}, \; 2.8 \right)",
            r"f_{ck} \le 50 \text{ MPa: } \varepsilon_{cu1} = 3.5, \quad \text{above: } \varepsilon_{cu1} = 2.8 + 27 \left( \frac{98 - f_{cm}}{100} \right)^4",
            r"f_{ck} \le 50 \text{ MPa: } \varepsilon_{c2} = 2.0, \quad \text{above: } \varepsilon_{c2} = 2.0 + 0.085 (f_{ck} - 50)^{0.53}",
            r"f_{ck} \le 50 \text{ MPa: } \varepsilon_{cu2} = 3.5, \quad \text{above: } \varepsilon_{cu2} = 2.6 + 35 \left( \frac{90 - f_{ck}}{100} \right)^4",
            r"f_{ck} \le 50 \text{ MPa: } n = 2.0, \quad \text{above: } n = 1.4 + 23.4 \left( \frac{90 - f_{ck}}{100} \right)^4",
            r"f_{ck} \le 50 \text{ MPa: } \varepsilon_{c3} = 1.75, \quad \text{above: } \varepsilon_{c3} = 1.75 + 0.55 \frac{f_{ck} - 50}{40}",
        ],
    },
    "mechanical/R-1008": {
        "group": "concrete-material",
        "slug": "r-1008-design-stress-curves",
        "featured_case": "R-1008-V1",
        "guidance": (
            "Use this when you check a section by hand or with your own program. It gives the stress at a "
            "strain for the three curves that the code allows. The shares of force and the centres show how "
            "little the choice matters for a rectangular zone."
        ),
        "formulas_latex": [
            r"f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"\varepsilon_c \le \varepsilon_{c2}: \; \sigma_p = f_{cd} \left[ 1 - \left( 1 - \frac{\varepsilon_c}{\varepsilon_{c2}} \right)^n \right], \quad \text{above: } \sigma_p = f_{cd}",
            r"\sigma_l = f_{cd} \min \left( \frac{\varepsilon_c}{\varepsilon_{c3}}, \; 1 \right)",
            r"\sigma_b = \eta f_{cd}",
            r"f_{ck} \le 50 \text{ MPa: } \lambda = 0.8, \; \eta = 1.0, \quad \text{above: } \lambda = 0.8 - \frac{f_{ck} - 50}{400}, \; \eta = 1.0 - \frac{f_{ck} - 50}{200}",
            r"k_p = 1 - \frac{\varepsilon_{c2}}{\varepsilon_{cu2} (n + 1)}",
            r"c_p = 1 - \frac{1}{k_p} \left[ 0.5 - \frac{(\varepsilon_{c2} / \varepsilon_{cu2})^2}{(n + 1)(n + 2)} \right]",
            r"k_l = 1 - \frac{r}{2}, \quad c_l = 1 - \frac{1}{k_l} \left( 0.5 - \frac{r^2}{6} \right), \quad r = \frac{\varepsilon_{c3}}{\varepsilon_{cu2}}",
            r"k_b = \eta \lambda, \quad c_b = \frac{\lambda}{2}",
        ],
    },
    "mechanical/R-1009": {
        "group": "concrete-material",
        "slug": "r-1009-confined-concrete-en1992",
        "featured_case": "R-1009-V2",
        "guidance": (
            "Use this for the core of a round column with hoops or a spiral. The pressure grows with more "
            "steel and a smaller spacing. The gain in strain is much larger than the gain in strength."
        ),
        "formulas_latex": [
            r"\sigma_2 \le 0.05 f_{ck}: \; f_{ckc} = f_{ck} \left( 1 + 5 \frac{\sigma_2}{f_{ck}} \right)",
            r"\sigma_2 > 0.05 f_{ck}: \; f_{ckc} = f_{ck} \left( 1.125 + 2.5 \frac{\sigma_2}{f_{ck}} \right)",
            r"f_{cdc} = \alpha_{cc} \frac{f_{ckc}}{1.5}",
            r"\varepsilon_{c2c} = \varepsilon_{c2} \left( \frac{f_{ckc}}{f_{ck}} \right)^2",
            r"\varepsilon_{cu2c} = \varepsilon_{cu2} + 0.2 \frac{\sigma_2}{f_{ck}}",
            r"\text{Round hoops: } \sigma_2 = k_e \frac{2 \sigma_s}{D_c s} \cdot \frac{\pi \varphi^2}{4}",
            r"\text{Hoops: } k_e = \left( 1 - \frac{s}{2 D_c} \right)^2, \quad \text{spiral: } k_e = 1 - \frac{s}{2 D_c}, \quad \text{full: } k_e = 1",
        ],
    },
    "mechanical/R-1010": {
        "group": "concrete-material",
        "slug": "r-1010-strength-with-age",
        "featured_case": "R-1010-V1",
        "guidance": (
            "Use this to decide when you can take away the formwork, load a slab or stress a tendon. Enter "
            "the strength that you need, and you get the age for it. The formula is for concrete that cures "
            "near 20 °C. In cold weather the strength comes later, so test cubes or cylinders kept beside the "
            "structure."
        ),
        "formulas_latex": [
            r"p = \beta_{cc} = \exp \left[ s \left( 1 - \sqrt{\frac{28}{t}} \right) \right]",
            r"s = 0.38 \text{ (slow)}, \; 0.25 \text{ (normal)}, \; 0.20 \text{ (rapid)}",
            r"f_{cmt} = \beta_{cc} (f_{ck} + 8)",
            r"3 < t < 28: \; f_{ckt} = f_{cmt} - 8 \text{ MPa}, \quad t \ge 28: \; f_{ckt} = f_{ck}",
            r"f_{ctmt} = \beta_{cc}^{\alpha} f_{ctm}, \quad t < 28: \; \alpha = 1, \quad t \ge 28: \; \alpha = \frac{2}{3}",
            r"E_{cmt} = 22 \beta_{cc}^{0.3} \left( \frac{f_{ck} + 8}{10} \right)^{0.3} \text{ GPa}",
            r"t_w = \frac{28}{\left[ 1 - \frac{1}{s} \ln \frac{f_w}{f_{ck} + 8} \right]^2}",
        ],
    },
    "mechanical/R-1011": {
        "group": "concrete-material",
        "slug": "r-1011-lightweight-concrete-values",
        "featured_case": "R-1011-V1",
        "guidance": (
            "Use this to turn the class and the density of lightweight concrete into the values that a design "
            "to EN 1992 needs. With a section it also gives the shear strength without links."
        ),
        "formulas_latex": [
            r"\eta_1 = 0.40 + 0.60\,\frac{\rho}{2200}",
            r"\eta_E = \left(\frac{\rho_d}{2200}\right)^2",
            r"f_{lctm} = \eta_1 f_{ctm}, \quad f_{lctd} = \frac{0.7\,\alpha_{lct} f_{lctm}}{\gamma_c}, \quad f_{lcd} = \frac{\alpha_{lcc} f_{lck}}{\gamma_c}",
            r"E_{lcm} = \eta_E \cdot 22\left(\frac{f_{lck} + 8}{10}\right)^{0.3} \text{ GPa}",
            r"\varepsilon_{lc1} = \frac{k f_{lcm}}{E_{lcm}}, \quad k = 1.1 \text{ with sand}, \; 1.0 \text{ without}",
            r"\varepsilon_{lcu2} = 3.5\,\eta_1 \text{ up to LC50, less above}",
            r"k_{cr} = \eta_E \eta_2, \quad \eta_2 = 1.3, \; \eta_3 = 1.5 \text{ up to LC16, then } 1.0 \text{ and } 1.2",
            r"V_{lRd,c} = \frac{0.15}{\gamma_c}\,\eta_1 k\,(100 \rho_l f_{lck})^{1/3} b_w d \ge \eta_1 \cdot 0.028\, k^{1.5}\sqrt{f_{lck}}\; b_w d",
            r"k = 1 + \sqrt{\frac{200}{d}} \le 2, \quad \rho_l = \frac{A_{sl}}{b_w d} \le 0.02",
            r"V_{l,max} = 0.5\, b_w d\, \nu_1 f_{lcd}, \quad \nu_1 = 0.5\left(1 - \frac{f_{lck}}{250}\right)",
        ],
    },
    "mechanical/R-1012": {
        "group": "concrete-material",
        "slug": "r-1012-steel-fibre-strength",
        "featured_case": "R-1012-V1",
        "guidance": (
            "Use this when steel fibres shall make concrete stronger in tension, for example in a floor or a "
            "pavement. Enter the size and the share of the fibres. Factors from your own tests are better "
            "than the table."
        ),
        "formulas_latex": [
            r"\lambda_f = \rho_f r_f, \quad r_f = \frac{l_f}{d_f}",
            r"f_{ftk} = f_{tk} k_t, \quad k_t = 1 + a_t \lambda_f",
            r"f_{ftm} = f_{tm} k_m, \quad k_m = 1 + a_m \lambda_f",
            r"f_{fts} = \frac{f_{ftk}}{0.85}",
            r"a_t = \alpha_t, \quad a_m = \alpha_{tm}, \quad \text{or the values of Appendix E}",
        ],
    },
    "mechanical/R-1101": {
        "group": "concrete-material",
        "slug": "r-1101-creep-coefficient",
        "featured_case": "R-1101-V1",
        "guidance": (
            "Use this for the deflection of beams and slabs, for slender columns and for losses of prestress. "
            "Dry air, thin members and early loading make creep larger. Leave the age out to get the value "
            "after 70 years. Real creep can differ from this value by about a fifth, so do not trust the last "
            "digits."
        ),
        "formulas_latex": [
            r"\varphi_t = \varphi_{RH} \beta_f \beta_{t0} \beta_c, \quad \varphi = k_n \varphi_t, \quad \varphi_0 = k_n \varphi_{RH} \beta_f \beta_{t0}",
            r"\varphi_{RH} = \left[ 1 + \frac{1 - RH / 100}{0.1 h_0^{1/3}} \alpha_1 \right] \alpha_2",
            r"h_0 = \frac{2 A_c}{u}",
            r"f_{cm} > 35 \text{ MPa: } \alpha_1 = \left( \frac{35}{f_{cm}} \right)^{0.7}, \; \alpha_2 = \left( \frac{35}{f_{cm}} \right)^{0.2}, \; \alpha_3 = \left( \frac{35}{f_{cm}} \right)^{0.5}, \quad \text{else } 1",
            r"\beta_f = \frac{16.8}{\sqrt{f_{cm}}}, \quad f_{cm} = f_{ck} + 8",
            r"\beta_{t0} = \frac{1}{0.1 + t_{0c}^{0.2}}",
            r"t_{0c} = \max \left[ t_T \left( \frac{9}{2 + t_T^{1.2}} + 1 \right)^{\alpha}, \; 0.5 \right], \quad \alpha = -1 \text{ (slow)}, \; 0 \text{ (normal)}, \; 1 \text{ (rapid)}",
            r"t_T = t_0 \exp \left[ - \left( \frac{4000}{273 + T} - 13.65 \right) \right]",
            r"\beta_c = \left( \frac{t - t_0}{\beta_H + t - t_0} \right)^{0.3}",
            r"\beta_H = \min \left\{ 1.5 \left[ 1 + (0.012 RH)^{18} \right] h_0 + 250 \alpha_3, \; 1500 \alpha_3 \right\}",
            r"k_\sigma > 0.45: \; k_n = \exp \left[ 1.5 (k_\sigma - 0.45) \right]",
            r"E_{eff} = \frac{E_{cm}}{1 + \varphi}",
        ],
    },
    "mechanical/R-1102": {
        "group": "concrete-material",
        "slug": "r-1102-shrinkage-strain",
        "featured_case": "R-1102-V1",
        "guidance": (
            "Use this to find how much a floor, wall or beam wants to shorten as it dries. Enter the length "
            "to get the movement for a joint. If something holds the concrete back, it cracks instead of "
            "getting shorter. Thick members dry slowly, so most of their shrinkage comes after some years."
        ),
        "formulas_latex": [
            r"\varepsilon_{cs} = \varepsilon_{cd} + \varepsilon_{ca}",
            r"\varepsilon_{cd} = \beta_{ds} k_h \varepsilon_{cd0}",
            r"\varepsilon_{cd0} = 0.85 (220 + 110 \alpha_1) \exp \left( - \alpha_2 \frac{f_{cm}}{10} \right) \beta_{RH} \cdot 10^{-3}, \quad f_{cm} = f_{ck} + 8",
            r"\alpha_1 = 3, 4, 6, \quad \alpha_2 = 0.13, 0.12, 0.11 \quad \text{(slow, normal, rapid)}",
            r"\beta_{RH} = 1.55 \left[ 1 - \left( \frac{RH}{100} \right)^3 \right]",
            r"k_h = 1.0, \; 0.85, \; 0.75, \; 0.70 \text{ for } h_0 = 100, \; 200, \; 300, \; \ge 500 \text{ mm}, \quad h_0 = \frac{2 A_c}{u}",
            r"\beta_{ds} = \frac{t - t_s}{(t - t_s) + 0.04 \sqrt{h_0^3}}",
            r"\varepsilon_{ca} = 2.5 \beta_{as} (f_{ck} - 10) \cdot 10^{-3}, \quad \beta_{as} = 1 - \exp(-0.2 \sqrt{t})",
            r"\varepsilon_{inf} = k_h \varepsilon_{cd0} + 2.5 (f_{ck} - 10) \cdot 10^{-3}",
            r"\Delta L = \varepsilon_{cs} L",
        ],
    },
    "mechanical/R-1104": {
        "group": "concrete-material",
        "slug": "r-1104-creep-shrinkage-is456",
        "featured_case": "R-1104-V1",
        "guidance": (
            "Use this for the long-term shortening of columns and for the modulus in long-term deflections to "
            "the Indian standard. The older the concrete is when the load comes on, the less it creeps."
        ),
        "formulas_latex": [
            r"\theta = 2.2, \; 1.6, \; 1.1 \quad \text{at } t = 7 \text{ days}, \; 28 \text{ days}, \; 1 \text{ year}",
            r"E_c = 5000 \sqrt{f_{ck}}",
            r"E_{ce} = \frac{E_c}{1 + \theta}",
            r"\varepsilon_{el} = \frac{\sigma_c}{E_c}, \quad \varepsilon_{cc} = \theta \, \varepsilon_{el}",
            r"\varepsilon = \varepsilon_{el} + \varepsilon_{cc} + \varepsilon_{cs}",
            r"\Delta L = \varepsilon L",
        ],
    },
    "mechanical/R-1105": {
        "group": "concrete-material",
        "slug": "r-1105-age-adjusted-modulus",
        "featured_case": "R-1105-V1",
        "guidance": (
            "Use the effective modulus for loads that come on once and stay. Use the age-adjusted modulus for "
            "a stress that grows slowly, for example from shrinkage. Take the creep coefficient from the code "
            "that you design to."
        ),
        "formulas_latex": [
            r"E_{eff} = \frac{E_c}{1 + \varphi}",
            r"E_{adj} = \frac{E_c}{1 + \chi \varphi}",
            r"\varepsilon = \frac{\sigma_0}{E_{eff}} + \frac{\Delta\sigma}{E_{adj}} + \varepsilon_{cs}",
            r"\sigma_r = \sigma_0 \left( 1 - \frac{\varphi}{1 + \chi \varphi} \right)",
        ],
    },
    "mechanical/R-1106": {
        "group": "concrete-material",
        "slug": "r-1106-restrained-shrinkage",
        "featured_case": "R-1106-V1",
        "guidance": (
            "Use this to see whether shrinkage alone cracks a topping, a wall or a member with many bars. "
            "Creep takes away a large part of the stress. If the concrete cracks, choose the bars so that the "
            "cracks stay narrow."
        ),
        "formulas_latex": [
            r"E_{adj} = \frac{E_c}{1 + \chi \varphi}",
            r"R = \frac{1}{1 + \dfrac{E_{adj} A_c}{E_h A_h}}",
            r"\sigma_{ct} = R \, \varepsilon_{cs} E_{adj}",
            r"\varepsilon_{crit} = \frac{f_t}{R \, E_{adj}}",
            r"N = \sigma_{ct} A_c, \quad \sigma_h = \frac{N}{A_h}",
            r"\varepsilon_l = (1 - R) \varepsilon_{cs}",
            r"\eta = \frac{\sigma_{ct}}{f_t}",
        ],
    },
    "mechanical/R-1203": {
        "group": "concrete-mix",
        "slug": "r-1203-life-of-100-years",
        "featured_case": "R-1203-V1",
        "guidance": (
            "Use this at the start of the design of a building that shall last 100 years in dry rooms. Grade "
            "and cover are the two values that change the drawings. The limits for chloride and alkali go to "
            "the concrete supplier."
        ),
        "formulas_latex": [
            r"C_{min} = 30 \text{ reinforced}, \quad 40 \text{ prestressed}",
            r"c_{min} = \max (1.4 \, c_{50}, \; d)",
            r"c_{50} = 15 \text{ mm for slabs and walls}, \; 20 \text{ mm for beams and columns}, \; 5 \text{ mm more up to C25}",
            r"w_{Clmax} = 0.06 \, \%, \quad w_{amax} = 3.0 \text{ kg/m}^3",
        ],
    },
    "mechanical/R-1205": {
        "group": "concrete-mix",
        "slug": "r-1205-chloride-diffusion",
        "featured_case": "R-1205-V1",
        "guidance": (
            "Use this for concrete in sea water or under de-icing salt. Take the diffusion coefficient from "
            "tests of your mix. Try a second value for each uncertain input, because the time changes a lot "
            "with small changes."
        ),
        "formulas_latex": [
            r"C = C_0 + (C_s - C_0) \, \text{erfc} \left( \frac{c}{2 \sqrt{D_a t}} \right)",
            r"D_a = D_0 \left( \frac{t_0}{t} \right)^m",
            r"x_{cr} = 2 z \sqrt{D_a t}, \quad \text{erfc}(z) = \frac{C_{cr} - C_0}{C_s - C_0}",
            r"t_{cr} = \left[ \frac{(c / 2 z)^2}{D_0 \, t_0^m} \right]^{\frac{1}{1 - m}}",
            r"\eta = \frac{C}{C_{cr}}",
        ],
    },
    "mechanical/R-1301": {
        "group": "concrete-mix",
        "slug": "r-1301-concrete-mix-design",
        "featured_case": "R-1301-V1",
        "guidance": (
            "Use this for the first trial mix of a normal concrete. Read the water, the sand ratio and the "
            "factors for fly ash and slag from the tables of JGJ 55 and enter them. Then make trial batches "
            "and adjust the mix."
        ),
        "formulas_latex": [
            r"f_{cu,0} = f_{cu,k} + 1.645 \sigma",
            r"W_s = \frac{\alpha_a f_b}{f_{cu,0} + \alpha_a \alpha_b f_b}, \quad \frac{W}{B} = \min (W_s, \; W_m)",
            r"f_b = \gamma_f \gamma_s f_{ce}, \quad f_{ce} = \gamma_c f_{ce,g}",
            r"m_{w0} = \left( m_{w1} + 5 \, \frac{S - 90}{20} \right) (1 - \beta)",
            r"m_{b0} = \frac{m_{w0}}{W / B}, \quad m_{f0} = \beta_f m_{b0}, \quad m_g = \beta_g m_{b0}, \quad m_{c0} = m_{b0} - m_{f0} - m_g",
            r"m_{a0} = \beta_a m_{b0}",
            r"\beta_s = \beta_{s0} + \frac{S - 60}{20} \; (\%)",
        ],
    },
    "mechanical/R-1302": {
        "group": "concrete-mix",
        "slug": "r-1302-mix-sand-stone",
        "featured_case": "R-1302-V2",
        "guidance": (
            "Use this after the water and the binder of a mix are known. The mass method is quick and good "
            "enough for most mixes. The volume method is better for unusual aggregate, but it needs measured "
            "densities."
        ),
        "formulas_latex": [
            r"\text{Mass: } m_a = m_{cp} - m_{w0} - m_{c0} - m_{f0}",
            r"\text{Volume: } \frac{m_{c0}}{\rho_c} + \frac{m_{f0}}{\rho_f} + \frac{m_{g0}}{\rho_g} + \frac{m_{s0}}{\rho_s} + \frac{m_{w0}}{1000} + 0.01 \alpha = 1",
            r"m_{s0} = \beta_s m_a, \quad m_{g0} = m_a - m_{s0}",
            r"m_t = m_{w0} + m_{c0} + m_{f0} + m_a",
            r"r_s = \frac{m_{s0}}{m_{c0} + m_{f0}}, \quad r_g = \frac{m_{g0}}{m_{c0} + m_{f0}}, \quad r_w = \frac{m_{w0}}{m_{c0} + m_{f0}}",
        ],
    },
    "mechanical/R-1303": {
        "group": "concrete-mix",
        "slug": "r-1303-strength-acceptance-statistical",
        "featured_case": "R-1303-V1",
        "guidance": (
            "Use this when a batch has 10 results or more, or 3 results from a plant with long and steady "
            "production. A batch with fewer results needs the other method. Both the mean and the lowest "
            "result must pass."
        ),
        "formulas_latex": [
            r"\text{Known } \sigma: \; m_n = f_{cu,k} + 0.7 \sigma",
            r"\text{Known } \sigma: \; f_n = \max (f_{cu,k} - 0.7 \sigma, \; k f_{cu,k}), \quad k = 0.85 \text{ up to C20, else } 0.90",
            r"\text{Unknown } \sigma: \; m_n = f_{cu,k} + \lambda_1 \sigma, \quad f_n = \lambda_2 f_{cu,k}",
            r"\lambda_1 = 1.15, \; 1.05, \; 0.95, \quad \lambda_2 = 0.90, \; 0.85, \; 0.85",
            r"\sigma = \max (S_f, \; 2.5 \text{ MPa})",
            r"\eta = \max \left( \frac{m_n}{m_f}, \; \frac{f_n}{f_{min}} \right)",
        ],
    },
    "mechanical/R-1304": {
        "group": "concrete-mix",
        "slug": "r-1304-strength-acceptance-few",
        "featured_case": "R-1304-V1",
        "guidance": (
            "Use this for small jobs with fewer than 10 groups of cubes. With so few results the mean must "
            "lie well above the grade."
        ),
        "formulas_latex": [
            r"m_n = \lambda_3 f_{cu,k}, \quad \lambda_3 = 1.15 \text{ below C60, else } 1.10",
            r"f_n = 0.95 f_{cu,k}",
            r"\eta = \max \left( \frac{m_n}{m_f}, \; \frac{f_n}{f_{min}} \right)",
        ],
    },
    "mechanical/R-1305": {
        "group": "concrete-mix",
        "slug": "r-1305-self-compacting-mix",
        "featured_case": "R-1305-V1",
        "guidance": (
            "Use this for a first mix of concrete that flows into the mould without vibration. Test the mix "
            "afterwards: the flow and the strength decide."
        ),
        "formulas_latex": [
            r"m_g = v_g \rho_g, \quad V_m = 1 - v_g",
            r"V_s = V_m \Phi_s, \quad m_s = V_s \rho_s, \quad V_p = V_m - V_s",
            r"\rho_b = \frac{1}{\beta / \rho_m + (1 - \beta) / \rho_c}",
            r"k_w = \frac{0.42 f_{ce} (1 - \beta + \beta \gamma)}{f_{cu0} + 1.2} \le w_{max}",
            r"\gamma = 0.4 \text{ (fly ash)}, \quad 0.9 \text{ (slag)}",
            r"m_b = \frac{V_p - V_a}{1 / \rho_b + k_w / \rho_w}",
            r"m_w = m_b k_w, \quad m_m = m_b \beta, \quad m_c = m_b - m_m, \quad m_{ca} = m_b \alpha",
            r"f_{cu0} = f_{cuk} + 1.645 \sigma_m \text{ below C60}, \quad \text{else } 1.15 f_{cuk}",
            r"m_t = m_g + m_s + m_b + m_w",
        ],
    },
    "mechanical/R-1306": {
        "group": "concrete-mix",
        "slug": "r-1306-high-strength-mix",
        "featured_case": "R-1306-V1",
        "guidance": (
            "Use this for a first mix of C60 to C100. Without your own values the middle of each range of the "
            "code is taken. Make trial mixes before you build with it."
        ),
        "formulas_latex": [
            r"f_{cu0} = 1.15 f_{cuk}",
            r"\text{C60 to below C80: } w_1 = 0.28, \; w_2 = 0.34, \; m_1 = 480 \text{ kg}, \; m_2 = 560 \text{ kg}",
            r"\text{C80 to below C100: } 0.26, \; 0.28, \; 520 \text{ kg}, \; 580 \text{ kg}; \quad \text{C100: } 0.24, \; 0.26, \; 550 \text{ kg}, \; 600 \text{ kg}",
            r"m_w = w_b m_b, \quad m_c = m_b (1 - \beta_f - \beta_g - \beta_s)",
            r"m_f = \beta_f m_b, \quad m_{gs} = \beta_g m_b, \quad m_{sf} = \beta_s m_b",
            r"m_s = S_p (\rho_0 - m_w - m_b), \quad m_g = (1 - S_p) (\rho_0 - m_w - m_b)",
            r"A_t = m_c a_c + \frac{m_f a_f}{6} + \frac{m_{gs} a_g}{2} + \frac{m_{sf} a_s}{2} + A_o \le 3.0 \text{ kg}",
        ],
    },
    "mechanical/R-1307": {
        "group": "concrete-mix",
        "slug": "r-1307-fibre-concrete-mix",
        "featured_case": "R-1307-V1",
        "guidance": (
            "Use this to turn a share of fibres into kilograms for one cubic metre, and to see whether the "
            "share and the binder suit the use. For the strength with fibres see R-1012."
        ),
        "formulas_latex": [
            r"m_f = \rho_f \gamma_f \cdot 1 \text{ m}^3, \quad m_{f1} = \rho_1 \gamma_f \cdot 1 \text{ m}^3",
            r"f_{cu0} = f_{cuk} + 1.645 \sigma_m \text{ below C60}, \quad \text{else } 1.15 f_{cuk}",
            r"\sigma_m = 4 \text{ MPa to C20}, \quad 5 \text{ MPa for C25 to C45}, \quad 6 \text{ MPa for C50, C55}",
            r"\text{Steel: } m_{b1} = 340 \text{ kg} \; (k_w = 0.55), \quad 360 \text{ kg} \; (k_w \le 0.50), \quad 380 \text{ kg (sprayed)}",
            r"\text{Synthetic: } m_{b1} = 280, 300, 320, 340 \text{ kg} \; (k_w = 0.60, 0.55, 0.50, 0.45)",
            r"m_{w1} = k_w m_{b1}",
        ],
    },
    "mechanical/R-1403": {
        "group": "concrete-analysis",
        "slug": "r-1403-moment-redistribution",
        "featured_case": "R-1403-V1",
        "guidance": (
            "Use this when the bars over the supports of a continuous beam get too crowded. The code lets you "
            "take a part of the elastic support moment off, because the bars there yield and turn. The span "
            "has to carry more in return, and the result gives that moment. Do not use it for crane beams or "
            "where cracks matter."
        ),
        "formulas_latex": [
            r"M_{1d} = (1 - \beta) M_1, \quad M_{2d} = (1 - \beta_2) M_2",
            r"V_1 = \frac{q l_0}{2} + \frac{M_{1d} - M_{2d}}{l_0}, \quad V_2 = q l_0 - V_1",
            r"x_m = \frac{V_1}{q}, \quad M_m = \frac{V_1^2}{2 q} - M_{1d}",
            r"\xi = 1 - \sqrt{1 - \frac{2 (1 - k_c) M}{\alpha_1 f_c b h_0^2}}, \quad M = \max(M_{1d}, M_{2d}), \quad 0.10 \le \xi \le 0.35",
            r"\beta_{lim} = 25 \, \% \text{ for beams}, \quad 20 \, \% \text{ for slabs}",
        ],
    },
    "mechanical/R-1404": {
        "group": "concrete-analysis",
        "slug": "r-1404-moment-redistribution",
        "featured_case": "R-1404-V1",
        "guidance": (
            "Use this when you want to lower the moments over the supports of a continuous beam, to fit fewer "
            "bars there. The moments in the span grow, so work them out again from balance. A shallow neutral "
            "axis allows more. For the check of a hinge, read the basic rotation from Figure 5.6N of the "
            "code."
        ),
        "formulas_latex": [
            r"\delta_{min} = \max(k_1 + k_2 \xi, \; k_5) \le 1",
            r"f_{ck} \le 50 \text{ MPa: } k_1 = 0.44, \quad \text{above: } k_1 = 0.54",
            r"k_2 = 1.25 \left( 0.6 + \frac{0.0014}{\varepsilon_{cu2}} \right)",
            r"k_5 = 0.7 \text{ (class B, C)}, \quad 0.8 \text{ (class A)}",
            r"r = 1 - \delta_{min}, \quad M_{min} = \delta_{min} M_{el}",
            r"\delta = \frac{M_{Ed}}{M_{el}}, \quad \xi_{max} = \frac{\delta - k_1}{k_2}",
            r"\theta_R = k_\lambda \theta_{pl}, \quad k_\lambda = \sqrt{\frac{\lambda_s}{3}}, \quad \eta = \frac{\theta_s}{\theta_R}",
        ],
    },
    "mechanical/R-1405": {
        "group": "concrete-analysis",
        "slug": "r-1405-aci-frame-coefficients",
        "featured_case": "R-1405-V1",
        "guidance": (
            "Use this for quick moments of a beam or slab over several supports, without a frame analysis. "
            "The spans must be nearly equal and the load even. This is the 1995 edition: use it to check old "
            "calculations."
        ),
        "formulas_latex": [
            r"w_u = \gamma_D w_D + \gamma_L w_L",
            r"M_p = \frac{w_u l_n^2}{k_p}, \quad k_p = 11 \text{ or } 14 \text{ in an end span}, \; 16 \text{ in an inner span}",
            r"M_n = \frac{w_u l_m^2}{k_n}, \quad k_n = 9 \text{ (two spans)}, \; 10 \text{ (more spans)}, \; 11 \text{ (inner span)}",
            r"k_n = 12 \text{ for slabs with spans up to 10 ft and for beams between stiff columns}",
            r"M_o = \frac{w_u l_n^2}{24} \text{ (edge beam)}, \quad \frac{w_u l_n^2}{16} \text{ (column)}",
            r"V_u = \frac{1.15 w_u l_n}{2} \text{ (end span)}, \quad \frac{w_u l_n}{2} \text{ (inner span)}",
            r"l_m = \frac{l_n + l_{n2}}{2}",
        ],
    },
    "mechanical/R-1406": {
        "group": "concrete-analysis",
        "slug": "r-1406-aci-moment-redistribution",
        "featured_case": "R-1406-V1",
        "guidance": (
            "Use this when you want fewer bars over a support. The support moment goes down and the span "
            "moment goes up. Do this for each load case. This is the 1995 edition: use it to check old "
            "calculations."
        ),
        "formulas_latex": [
            r"q_{max} = 20 \left( 1 - \frac{\rho_n}{\rho_b} \right), \quad 0 \text{ for } \rho_n > 0.5 \rho_b",
            r"\rho = \frac{A_s}{b d}, \quad \rho_n = \frac{A_s - A_{s2}}{b d}",
            r"\rho_b = \frac{0.85 \beta_1 f_{ck}}{f_{yk}} \cdot \frac{87000}{87000 + f_{yk}}, \quad f_{yk} \text{ in psi}",
            r"\beta_1 = 0.85 - 0.05 \frac{f_{ck} - 4000}{1000}, \quad 0.65 \le \beta_1 \le 0.85, \quad f_{ck} \text{ in psi}",
            r"M_r = M_e \left( 1 - \frac{q}{100} \right), \quad M_i = M_e \left( 1 + \frac{q}{100} \right)",
            r"M_m = M_0 - M_r",
        ],
    },
    "mechanical/R-1407": {
        "group": "concrete-analysis",
        "slug": "r-1407-continuous-beam-coefficients",
        "featured_case": "R-1407-V1",
        "guidance": (
            "Use this for beams and one-way slabs with an even load and at least three spans that are nearly "
            "equal. Enter the loads with their safety factors. If you have the moments of an elastic analysis "
            "instead, you can cut them here, and you get the largest depth of the neutral axis that goes with "
            "the cut."
        ),
        "formulas_latex": [
            r"M_1 = \left( \frac{g}{12} + \frac{q}{10} \right) l^2",
            r"M_B = - \left( \frac{g}{10} + \frac{q}{9} \right) l^2",
            r"M_2 = \left( \frac{g}{16} + \frac{q}{12} \right) l^2",
            r"M_C = - \left( \frac{g}{12} + \frac{q}{9} \right) l^2",
            r"V_A = (0.4 g + 0.45 q) l",
            r"V_{B1} = 0.6 (g + q) l",
            r"V_{B2} = (0.55 g + 0.6 q) l",
            r"V_C = (0.5 g + 0.6 q) l",
            r"\text{Masonry at the end: } M_A = - \frac{(g + q) l^2}{24}, \quad V_A = (0.45 g + 0.5 q) l",
            r"M_r = (1 - \delta) M_e, \quad k_x = 0.6 - \delta",
            r"\delta \le 30 \, \%, \quad \text{or } 10 \, \% \text{ for a frame above four storeys that holds the building}",
        ],
    },
    "mechanical/R-1409": {
        "group": "concrete-analysis",
        "slug": "r-1409-tee-flange-width",
        "featured_case": "R-1409-V1",
        "guidance": (
            "Use this first for a beam that is cast with its slab. Only a strip of the slab works with the "
            "beam, because the stress fades with the distance from the web. The code gives up to three limits "
            "and the smallest counts. For beams set apart from each other the slab thickness often decides."
        ),
        "formulas_latex": [
            r"b'_f = \min(b_1, b_2, b_3, b_a)",
            r"b_1 = \frac{l_0}{3}; \quad \text{inverted L: } b_1 = \frac{l_0}{6}",
            r"b_2 = b + s_n; \quad \text{inverted L: } b_2 = b + \frac{s_n}{2}; \quad \text{not for a separate beam}",
            r"r_f = \frac{h'_f}{h_0}",
            r"\text{ribbed floor, } r_f < 0.1: \; b_3 = b + 12 h'_f; \quad \text{inverted L: } b_3 = b + 5 h'_f",
            r"\text{separate beam: } b_3 = b + 12 h'_f \text{ for } r_f \ge 0.1, \quad b + 6 h'_f \text{ for } r_f \ge 0.05, \quad \text{else } b",
            r"b_o = \frac{b'_f - b}{2}; \quad \text{inverted L: } b_o = b'_f - b",
        ],
    },
    "mechanical/R-1410": {
        "group": "concrete-analysis",
        "slug": "r-1410-effective-flange-width",
        "featured_case": "R-1410-V1",
        "guidance": (
            "Use this first for every beam that is cast with its slab. The width differs along the beam: it "
            "is large in the span and small over the supports. Run it once for each zone. Use the width of "
            "the span for the stiffness of the whole beam. The ACI values come from an old edition and are "
            "only for reference."
        ),
        "formulas_latex": [
            r"b_{eff} = b_w + b_1 + b_2",
            r"\text{EN: } b_i = \min(0.2 c_i + 0.1 l_0, \; 0.2 l_0, \; c_i), \quad c_i = \frac{a_i}{2}",
            r"\text{EN: } l_0 = l, \; 0.85 l, \; 0.7 l, \; 0.15 (l + l_2), \; 0.15 l_2 + l \quad \text{(simple, end, inner, support, cantilever)}",
            r"\text{IS, both sides: } b_{eff} = \min \left( \frac{l_0}{6} + b_w + 6 h_f, \; b \right), \quad \text{one side: } \min \left( \frac{l_0}{12} + b_w + 3 h_f, \; b \right)",
            r"\text{IS, isolated: } b_{eff} = \min \left( \frac{k l_0}{l_0 / b + 4} + b_w, \; b \right), \quad k = 1 \text{ (T)}, \; 0.5 \text{ (L)}",
            r"\text{IS: } l_0 = l \text{ (simple)}, \quad 0.7 l \text{ (continuous)}",
            r"\text{ACI, both sides: } b_i = \min(8 h_f, \; c_i), \quad b_{eff} \le \frac{l}{4}",
            r"\text{ACI, one side: } b_i = \min \left( \frac{l}{12}, \; 6 h_f, \; c_i \right)",
            r"\text{ACI, isolated: } b_{eff} \le 4 b_w",
            r"b = b_w + c_1 + c_2, \quad p = \frac{b_{eff}}{b}",
        ],
    },
    "mechanical/R-1411": {
        "group": "concrete-analysis",
        "slug": "r-1411-storey-frame-moments",
        "featured_case": "R-1411-V1",
        "guidance": (
            "Use this for the moments of one floor of a regular frame under its own floor load. Take each "
            "floor by itself, then add the column moments of the floors above and below."
        ),
        "formulas_latex": [
            r"k_b = \frac{I_b}{l}, \quad S = \frac{4 I_c}{h_1} + \frac{4 k_u I_c}{h_2}",
            r"S \phi + \sum (4 k_b \phi + 2 k_b \phi_n) = \left( \frac{q l^2}{12} \right)_{right} - \left( \frac{q l^2}{12} \right)_{left}",
            r"M_l = \frac{q l^2}{12} - k_b (4 \phi_l + 2 \phi_r), \quad M_r = \frac{q l^2}{12} + k_b (2 \phi_l + 4 \phi_r)",
            r"M_s = R x - \frac{q x^2}{2} - M_l, \quad R = \frac{q l}{2} + \frac{M_l - M_r}{l}, \quad x = \frac{R}{q}",
            r"M_{e1} = \frac{4 I_c}{h_1} \phi_A, \quad M_{e2} = \frac{4 k_u I_c}{h_2} \phi_A",
        ],
    },
    "mechanical/R-1413": {
        "group": "concrete-analysis",
        "slug": "r-1413-frame-drift-parts",
        "featured_case": "R-1413-V1",
        "guidance": (
            "Use this to estimate how far the top of a frame moves in the wind, and why. In low frames the "
            "bending of beams and columns decides. In slim, tall frames the edge columns also get longer and "
            "shorter."
        ),
        "formulas_latex": [
            r"V_0 = q H + P \;\; \text{or} \;\; \frac{q H}{2} + P \text{ (triangle)}",
            r"M_0 = \frac{q H^2}{2} + P H \;\; \text{or} \;\; \frac{q H^2}{3} + P H",
            r"u_M = \frac{q H^2 / 2 + P H}{D h} \;\; \text{or} \;\; \frac{q H^2 / 3 + P H}{D h}",
            r"E I = \frac{E_c A_c B^2}{2}",
            r"u_N = \frac{1}{E I} \left( \frac{q H^4}{8} + \frac{P H^3}{3} \right) \;\; \text{or} \;\; \frac{1}{E I} \left( \frac{11 q H^4}{120} + \frac{P H^3}{3} \right)",
            r"u = u_M + u_N, \quad N_c = \frac{M_0}{B}, \quad \delta_1 = \frac{V_0}{D}",
        ],
    },
    "mechanical/R-1416": {
        "group": "concrete-analysis",
        "slug": "r-1416-floor-temperature",
        "featured_case": "R-1416-V1",
        "guidance": (
            "Use this for a first look at a long building without a joint. The end columns get the largest "
            "moments and the floor in the middle gets the largest pull. If the forces are too high, use a "
            "joint, a strip that is cast later, or more slender end columns."
        ),
        "formulas_latex": [
            r"\varepsilon = \alpha_T \Delta T + \varepsilon_{cs}",
            r"\Delta = \varepsilon \frac{n L}{2}",
            r"\text{Fixed foot: } k = \frac{12 \beta E_c I}{H^3}, \quad \text{pinned foot: } k = \frac{3 \beta E_c I}{H^3}, \quad I = \frac{b_c h_c^3}{12}",
            r"V = k \Delta",
            r"\text{Fixed foot: } M = \frac{V H}{2}, \quad \text{pinned foot: } M = V H",
            r"N = \sum k \, \varepsilon \, x_i",
            r"\sigma_f = \frac{N}{A_f}",
        ],
    },
    "mechanical/R-1501": {
        "group": "concrete-analysis",
        "slug": "r-1501-lost-column-beam",
        "featured_case": "R-1501-V1",
        "guidance": (
            "Use this to see if a frame can bridge a column that was destroyed. Start with the beam check. If "
            "it fails, look at the continuous bars as a cable, and see that the rest of the frame can hold "
            "the pull."
        ),
        "formulas_latex": [
            r"M_t, \; M_b = A f_{stk} \left( h_0 - \frac{x}{2} \right), \quad x = \frac{A f_{stk}}{\alpha_1 f_{ck} b}",
            r"\eta_b = \frac{M_0}{M_t + M_b}, \quad M_0 = \eta_d \max_x M(x) \text{ of a simple beam of span } l_1 + l_2",
            r"\eta_k = \frac{M_k}{M_t}, \quad M_k = \eta_d \left( \frac{q l_1^2}{2} + P l_1 \right)",
            r"H = \frac{\eta_d M_x}{\Delta}, \quad M_x = \frac{q l_1 l_2}{2} + \frac{P l_1 l_2}{l_1 + l_2}",
            r"T = \sqrt{H^2 + V^2}, \quad A_n = \frac{T}{f_{stk}}",
            r"\varepsilon = \frac{\sqrt{l_1^2 + \Delta^2} + \sqrt{l_2^2 + \Delta^2}}{l_1 + l_2} - 1",
        ],
    },
    "mechanical/R-1502": {
        "group": "concrete-analysis",
        "slug": "r-1502-member-removal-check",
        "featured_case": "R-1502-V1",
        "guidance": (
            "Use this for tall buildings when one column or wall was taken out of the model. Enter the forces "
            "of the structure that is left. If a beam fails, design the removed member for a side load of 80 "
            "kPa instead."
        ),
        "formulas_latex": [
            r"R_d \ge \beta S_d, \quad S_d = \eta_d (S_G + \psi_q S_Q) + 0.2 S_w",
            r"\eta_d = 2 \text{ next to the removed member, otherwise } 1; \quad \beta = 0.67 \text{ for inner beams, otherwise } 1",
            r"M_R = 1.25 f_{yk} A_s \left( h_0 - \frac{x}{2} \right), \quad x = \frac{1.25 f_{yk} A_s}{\alpha_1 f_{ck} b}",
            r"V_R = 0.7 f_{tk} b h_0 + f_{yvk} \frac{A_{sv}}{s} h_0",
            r"q_A = 80 \text{ kPa} \cdot b_c, \quad M_A = \frac{q_A H_c^2}{8}, \quad V_A = \frac{q_A H_c}{2}",
        ],
    },
    "mechanical/R-1503": {
        "group": "concrete-analysis",
        "slug": "r-1503-structural-ties",
        "featured_case": "R-1503-V1",
        "guidance": (
            "Use this for every concrete building, also for low ones. Ties keep the floors together if a "
            "column or wall is lost. Bars that are there for bending can also serve as ties, if they run "
            "through and are lapped properly. Your country may ask for other forces, so look into its "
            "National Annex."
        ),
        "formulas_latex": [
            r"F_{per} = \max(10 \text{ kN/m} \cdot l_i, \; 70 \text{ kN})",
            r"f_{int} = 20 \text{ kN/m}, \quad f_{fac} = 20 \text{ kN/m}",
            r"F_{line} = \max \left( 20 \text{ kN/m} \cdot \frac{l_1 + l_2}{2}, \; 70 \text{ kN} \right)",
            r"F_{col} = \min(20 \text{ kN/m} \cdot l_f, \; 150 \text{ kN})",
            r"F_v = p A_f",
            r"A = \frac{F}{f_{yk}}, \quad \text{for example } A_{per} = \frac{F_{per}}{f_{yk}}",
        ],
    },
    "mechanical/R-2001": {
        "group": "concrete-bending",
        "slug": "r-2001-tee-section-bending",
        "featured_case": "R-2001-V1",
        "guidance": (
            "Use this to find the bars of a floor beam at midspan, where the slab is compressed. Most such "
            "beams keep the compressed zone inside the slab and then act like a wide rectangle. When the "
            "moment is too large, the result adds compression steel, but a deeper beam is mostly the better "
            "answer."
        ),
        "formulas_latex": [
            r"h_0 = h - a_s, \quad M_f = \alpha_1 f_c b'_f h'_f \left( h_0 - \frac{h'_f}{2} \right)",
            r"M \le M_f: \; x = h_0 \left( 1 - \sqrt{1 - \frac{2 M}{\alpha_1 f_c b'_f h_0^2}} \right), \quad A_M = \frac{\alpha_1 f_c b'_f x}{f_y}",
            r"M > M_f: \; M_w = M - \alpha_1 f_c (b'_f - b) h'_f \left( h_0 - \frac{h'_f}{2} \right)",
            r"x = h_0 \left( 1 - \sqrt{1 - \frac{2 M_w}{\alpha_1 f_c b h_0^2}} \right), \quad A_M = \frac{\alpha_1 f_c (b x + (b'_f - b) h'_f)}{f_y}",
            r"x > \xi_b h_0: \; x = \xi_b h_0, \quad A'_s = \frac{M - M_1}{f_y (h_0 - a'_s)}, \text{ added to } A_M",
            r"A_{min} = \rho_{min} (b h + (b_f - b) h_f), \quad \rho_{min} = \max \left( 0.20 \, \%, \; 45 \frac{f_t}{f_y} \, \% \right)",
            r"A_s = \max(A_M, A_{min})",
        ],
    },
    "mechanical/R-2002": {
        "group": "concrete-bending",
        "slug": "r-2002-beam-bending-capacity",
        "featured_case": "R-2002-V1",
        "guidance": (
            "Use this to check a beam that exists or whose bars are already chosen. It works for rectangles, "
            "T-beams and I-sections, with or without bars on the compressed side. A warning tells you when "
            "the beam has so much steel that the concrete would crush before the bars yield."
        ),
        "formulas_latex": [
            r"h_0 = h - a_s",
            r"\alpha_1 f_c A_c = f_y (A_s - A'_s), \quad A_c = \text{compressed area of depth } x, \quad x \le \xi_b h_0",
            r"x \le h'_f: \; A_c = b'_f x; \quad x > h'_f: \; A_c = b x + (b'_f - b) h'_f",
            r"M_u = \alpha_1 f_c A_c z_c + f_y A'_s (h_0 - a'_s), \quad z_c = \text{lever arm of } A_c \text{ to the tension bars}",
            r"x < 2 a'_s: \; M_u = f_y A_s (h - a_s - a'_s), \text{ or without } A'_s \text{ if this gives more}",
            r"\eta = \frac{M}{M_u}",
            r"A_{min} = \rho_{min} (b h + (b_f - b) h_f)",
        ],
    },
    "mechanical/R-2003": {
        "group": "concrete-bending",
        "slug": "r-2003-limit-depth-stress",
        "featured_case": "R-2003-V1",
        "guidance": (
            "Use this for the line between a ductile and a brittle section. Below the limit depth the bars "
            "yield first and the beam gives a warning before it fails. The second part gives the stress in "
            "any layer of bars, which columns with a small eccentricity and beams with several layers need."
        ),
        "formulas_latex": [
            r"\varepsilon_{cu} = 0.0033 - (f_{cu,k} - 50) \cdot 10^{-5} \le 0.0033",
            r"\xi_b = \frac{\beta_1}{1 + \dfrac{\varepsilon_r}{\varepsilon_{cu}} + \dfrac{f_y - \sigma_{p0}}{E_s \varepsilon_{cu}}}, \quad \varepsilon_r = 0 \text{ with a yield point, else } 0.002",
            r"x_b = \xi_b h_{0i}, \quad x_n = \frac{x}{\beta_1}",
            r"\sigma_s = E_s \varepsilon_{cu} \left( \frac{\beta_1 h_{0i}}{x} - 1 \right) + \sigma_{p0}, \quad -f_y \le \sigma_s \le f_y",
            r"\sigma_l = \frac{f_y - \sigma_{p0}}{\xi_b - \beta_1} \left( \frac{x}{h_{0i}} - \beta_1 \right) + \sigma_{p0}, \text{ same limits}",
            r"\rho_{max} = \xi_b \frac{\alpha_1 f_c}{f_y}",
            r"\text{tendon: lower limit } \sigma_{p0} - f'_{py}",
        ],
    },
    "mechanical/R-2004": {
        "group": "concrete-bending",
        "slug": "r-2004-beam-bar-spacing",
        "featured_case": "R-2004-V1",
        "guidance": (
            "Use this after the steel area is known, to turn it into bars that fit. The concrete has to flow "
            "between the bars, so the gaps have a smallest size, and it is larger at the top where the "
            "concrete is poured in. When the bars do not fit, use two layers or thicker bars."
        ),
        "formulas_latex": [
            r"A_s = n m \frac{\pi d^2}{4}",
            r"A_{min} = \max \left( 0.20 \, \%, \; 45 \frac{f_t}{f_y} \, \% \right) (b h + (b_f - b) h_f)",
            r"A_{max} = \frac{\xi_b \alpha_1 f_c b h_0}{f_y}, \quad h_0 = h - a_s",
            r"s_c = \frac{b_f - 2 c_1 - n d}{n - 1}, \quad b_f = b \text{ without a flange}",
            r"s_{min} = \max(25 \text{ mm}, d) \text{ at the bottom}, \quad \max(30 \text{ mm}, 1.5 d) \text{ at the top}",
            r"n_{max} = \left\lfloor \frac{b_f - 2 c_1 + s_{min}}{d + s_{min}} \right\rfloor",
            r"d_h = 8 \text{ mm for } l_0 < 4 \text{ m}, \quad 10 \text{ mm up to } 6 \text{ m}, \quad 12 \text{ mm above}",
            r"A_t = \frac{A_s}{4}, \quad l_t = \frac{l_0}{5}",
        ],
    },
    "mechanical/R-2005": {
        "group": "concrete-bending",
        "slug": "r-2005-ring-section-bending",
        "featured_case": "R-2005-V1",
        "guidance": (
            "Use this for poles, pipes and hollow piles in pure bending. Spread at least six bars evenly "
            "around the ring. With an axial force use the calculation for columns with a ring section."
        ),
        "formulas_latex": [
            r"\alpha \alpha_1 f_c A + (\alpha - \alpha_t) f_y A_s = 0, \quad \alpha_t = 1 - 1.5 \alpha",
            r"M_u = \alpha_1 f_c A (r_1 + r_2) \frac{\sin \pi \alpha}{2 \pi} + f_y A_s r_s \frac{\sin \pi \alpha + \sin \pi \alpha_t}{\pi}",
            r"\alpha < \frac{1}{\pi} \arccos \frac{2 r_1}{r_1 + r_2}: \; \alpha \alpha_1 f_c A_2 \left( 1 - \frac{\sin 2 \pi \alpha}{2 \pi \alpha} \right) + (\alpha - \alpha_t) f_y A_s = 0, \quad \alpha_t = 1.25 - 2 \alpha",
            r"M_u = \frac{2}{3} \alpha_1 f_c A_2 r_2 \frac{\sin^3 \pi \alpha}{\pi} + f_y A_s r_s \frac{\sin \pi \alpha + \sin \pi \alpha_t}{\pi}, \quad A_2 = \pi r_2^2",
            r"\eta = \frac{M}{M_u}",
        ],
    },
    "mechanical/R-2007": {
        "group": "concrete-bending",
        "slug": "r-2007-beam-side-bars",
        "featured_case": "R-2007-V1",
        "guidance": (
            "Use this for beams with a web of 450 mm or more. Without bars on the sides, shrinkage opens wide "
            "cracks halfway up the web, between the well reinforced bottom and the slab. The result gives the "
            "number of bars on each side. With a cover above 50 mm it also sizes the wire mesh in the cover."
        ),
        "formulas_latex": [
            r"h_w = h_0 - h'_f; \quad \text{with a tension flange } h_w = h - h'_f - h_f",
            r"h_w \ge 450 \text{ mm}: \; A_w = 0.1 \, \% \cdot b h_w",
            r"n_A = \left\lceil \frac{A_w}{\pi d^2 / 4} \right\rceil",
            r"n_s = \left\lceil \frac{h_w}{200 \text{ mm}} \right\rceil - 1",
            r"n = \max(n_A, n_s), \quad s = \frac{h_w}{n + 1}, \quad A_c = n \frac{\pi d^2}{4}",
            r"c > 50 \text{ mm}: \; a_m = 1 \, \% \cdot c, \quad s_m = \frac{\pi d_m^2}{4 a_m} \le 150 \text{ mm}, \quad h_m = \frac{2 h}{3}",
        ],
    },
    "mechanical/R-2008": {
        "group": "concrete-bending",
        "slug": "r-2008-cantilever-top-bars",
        "featured_case": "R-2008-V1",
        "guidance": (
            "Use this for balconies and beams that stick out. The moment falls quickly away from the support, "
            "so a part of the top bars can bend down there. Never cut the top bars of a cantilever off in the "
            "span."
        ),
        "formulas_latex": [
            r"M = \frac{q L^2}{2} + P L",
            r"M_u = \alpha_1 f_c b x \left( h_0 - \frac{x}{2} \right), \quad x = \frac{f_y n \pi d^2 / 4}{\alpha_1 f_c b} \le \xi_b h_0",
            r"M_1: \; \text{the same with } n - n_b \text{ bars}",
            r"\frac{q (L - x_c)^2}{2} + P (L - x_c) = M_1",
            r"x_1 = \max \left( \frac{h_0}{2}, \; x_c - \frac{h_0 - h / 2}{\tan \alpha} \right)",
            r"x_2 = x_1 + \frac{2 h_0 - h}{\tan \alpha}",
            r"l_h = 12 d, \quad l_f = 10 d",
            r"\eta = \frac{M}{M_u}",
        ],
    },
    "mechanical/R-2101": {
        "group": "concrete-shear",
        "slug": "r-2101-shear-section-limit",
        "featured_case": "R-2101-V1",
        "guidance": (
            "Use this before you size any stirrups. The concrete of the web is squeezed between the sloping "
            "cracks, and no amount of stirrups helps when it crushes. The least width tells you at once how "
            "much wider the beam has to be. Thin webs of I-beams get a lower limit."
        ),
        "formulas_latex": [
            r"V_{max} = k_s \beta_c f_c b h_0, \quad \eta = \frac{V}{V_{max}}",
            r"r_w = \frac{h_w}{b}, \quad h_w = h_0 - h'_f; \quad \text{with a tension flange } h_w = h - h'_f - h_f",
            r"k_s = 0.25 \text{ for } r_w \le 4, \quad 0.20 \text{ for } r_w \ge 6, \text{ linear between}; \quad 0.30 \text{ in place of } 0.25 \text{ where note 1 holds}",
            r"\beta_c = 1.0 \text{ up to C50}, \quad 0.8 \text{ for C80, linear between}",
            r"V_{max}(b_{min}) = V",
        ],
    },
    "mechanical/R-2102": {
        "group": "concrete-shear",
        "slug": "r-2102-beam-shear-stirrups",
        "featured_case": "R-2102-V1",
        "guidance": (
            "Use this for the stirrups of a beam near its supports. Leave the spacing out to get the largest "
            "one that is allowed, or enter your own to see how much shear the beam carries. For a beam apart "
            "from a slab with a heavy point load choose the concentrated load, because such a load close to "
            "the support is harder on the concrete."
        ),
        "formulas_latex": [
            r"V_c = \alpha_{cv} f_t b h_0; \quad \alpha_{cv} = 0.7, \text{ for concentrated loads } \frac{1.75}{\lambda + 1}",
            r"\lambda = \frac{a}{h_0}, \quad 1.5 \le \lambda \le 3",
            r"V_s = f_{yv} \frac{A_{sv}}{s} h_0, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"V_u = \min(V_c + V_s, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"V_{max} = k_s \beta_c f_c b h_0, \quad k_s = 0.25 \text{ for } \frac{h_w}{b} \le 4, \quad 0.20 \text{ for } \frac{h_w}{b} \ge 6",
            r"a_n = \max \left( \frac{V - V_c}{f_{yv} h_0}, \rho_{svm} b \right)",
            r"\rho_{svm} = 0.24 \frac{f_t}{f_{yv}} \text{ for } V > 0.7 f_t b h_0, \text{ else } 0",
            r"s_{max} = \min \left( \frac{A_{sv}}{a_n}, s_t \right), \; s_t \text{ from Table 9.2.9}; \quad a_v = \frac{A_{sv}}{s}, \quad \rho_{sv} = \frac{A_{sv}}{b s}",
        ],
    },
    "mechanical/R-2103": {
        "group": "concrete-shear",
        "slug": "r-2103-bent-up-bars",
        "featured_case": "R-2103-V1",
        "guidance": (
            "Use this where bars from the middle of the span bend up near the support. Check each row of "
            "bends with its own shear force. In most new beams stirrups alone are easier to build."
        ),
        "formulas_latex": [
            r"V_c = \alpha_{cv} f_t b h_0, \quad \alpha_{cv} = 0.7 \text{ or } \frac{1.75}{\lambda + 1}, \quad \lambda = \frac{a}{h_0}",
            r"V_{sv} = f_{yv} \frac{n \pi d_v^2}{4 s} h_0",
            r"V_{sb} = 0.8 f_y A_{sb} \sin \alpha_s",
            r"V_u = \min (V_c + V_{sv} + V_{sb}, \; V_{max})",
            r"A_{sbn} = \frac{V - V_c - V_{sv}}{0.8 f_y \sin \alpha_s}",
            r"V_{max} = k \beta_c f_c b h_0, \quad k = 0.25 \text{ to } 0.20",
            r"\eta = \frac{V}{V_u}",
        ],
    },
    "mechanical/R-2104": {
        "group": "concrete-shear",
        "slug": "r-2104-haunched-beam-shear",
        "featured_case": "R-2104-V1",
        "guidance": (
            "Use this for a cantilever or a beam with a haunch where the tension side slopes and the beam "
            "gets deeper towards the larger moment. Check the place where the depth changes with "
            "level_capacity."
        ),
        "formulas_latex": [
            r"V \le V_u = V_c + V_s + V_{sp} \le V_{max}",
            r"V_c = \alpha_{cv} f_t b h_0, \quad \alpha_{cv} = 0.7 \text{ or } \frac{1.75}{\lambda + 1} \text{ for point loads}",
            r"V_s = f_{yv}\,\frac{A_{sv}}{s}\,h_0, \quad A_{sv} = \frac{n \pi d_v^2}{4}",
            r"V_{sp} = \frac{M - 0.8 V_s\, c/2}{z + c\tan\beta}\,\tan\beta \le f_y A_s \sin\beta",
            r"z = 0.9 h_0, \quad c = h_0",
            r"V_{max} = 0.25 \beta_c f_c b h_0 \text{ up to } \frac{h_0}{b} = 4, \; 0.20 \text{ from } 6 \text{ on}",
        ],
    },
    "mechanical/R-2105": {
        "group": "concrete-shear",
        "slug": "r-2105-top-bar-cut-off",
        "featured_case": "R-2105-V2",
        "guidance": (
            "Use this for the extra top bars over the supports of continuous beams. Take the two sections "
            "from the moment envelope. Check the result with the longer lengths if the bar would still end in "
            "the zone with tension at the top."
        ),
        "formulas_latex": [
            r"V_1 = 0.7 f_t b h_0",
            r"V \le V_1: \; l_1 = 20 d, \quad l_2 = 1.2 l_a",
            r"V > V_1: \; l_1 = \max (h_0, \; 20 d), \quad l_2 = 1.2 l_a + h_0",
            r"\text{Still in the tension zone: } l_1 = \max (1.3 h_0, \; 20 d), \quad l_2 = 1.2 l_a + 1.7 h_0",
            r"l_d = \max (l_2, \; a + l_1)",
            r"l_b = \frac{h_0}{2}",
        ],
    },
    "mechanical/R-2106": {
        "group": "concrete-shear",
        "slug": "r-2106-stirrup-detailing-rules",
        "featured_case": "R-2106-V1",
        "guidance": (
            "Use this for the parts of a beam where the strength asks for few stirrups or none. The spacing "
            "must stay small enough that every sloping crack meets a stirrup. Compression bars need closer "
            "stirrups, or they buckle out of the beam. Enter your stirrups to have them compared with the "
            "rules."
        ),
        "formulas_latex": [
            r"r_v = \frac{V}{f_t b h_0}",
            r"r_v > 0.7: \; s_{max} = 150, 200, 250, 300 \text{ mm for } h \le 300, 500, 800 \text{ mm and above}",
            r"r_v \le 0.7: \; s_{max} = 200, 300, 350, 400 \text{ mm}",
            r"\text{compression bars: } s_{max} \le 15 d_1 \text{ and } 400 \text{ mm}; \quad \text{more than 5 bars above 18 mm: } 10 d_1",
            r"d_{min} = 6 \text{ mm}, \quad 8 \text{ mm for } h > 800 \text{ mm}, \quad \frac{d_2}{4} \text{ with compression bars}",
            r"\rho_{svm} = 0.24 \frac{f_t}{f_{yv}} \text{ for } r_v > 0.7, \text{ else } 0",
            r"\rho_{sv} = \frac{n \pi d_v^2}{4 b s}, \quad l_e = \frac{l_0}{4}",
        ],
    },
    "mechanical/R-2107": {
        "group": "concrete-shear",
        "slug": "r-2107-hanger-steel",
        "featured_case": "R-2107-V1",
        "guidance": (
            "Use this where a secondary beam sits in the side of a main beam. Its load enters near the bottom "
            "and would tear the lower part off, so extra steel has to lift it to the top. Extra stirrups are "
            "the first choice. Add bent hanger bars when the stirrups no longer fit into the short zone "
            "beside the beam."
        ),
        "formulas_latex": [
            r"A_{sv} = \frac{F}{f_{yv}}, \quad F_1 = n \frac{\pi d_v^2}{4} f_{yv}",
            r"\text{without hanger bars: } n_t = 2 \left\lceil \frac{F}{2 F_1} \right\rceil",
            r"\text{with hanger bars: } n_t = n_v",
            r"F_v = \min(n_t F_1, F), \quad F_b = F - F_v",
            r"A_{sb} = \frac{F_b}{f_{yv} \sin \alpha}, \quad n_s = \left\lceil \frac{A_{sb}}{2 \pi d_s^2 / 4} \right\rceil",
            r"s = 2 h_1 + 3 b, \quad s_1 = h_1 + b, \quad s_v = \frac{s_1}{n_t / 2}",
        ],
    },
    "mechanical/R-2108": {
        "group": "concrete-shear",
        "slug": "r-2108-kinked-beam",
        "featured_case": "R-2108-V1",
        "guidance": (
            "Use this for roof beams with a ridge, for stairs and for ramps where the inner corner is in "
            "tension. At a sharp corner let the bars cross and anchor each of them in the pressed zone."
        ),
        "formulas_latex": [
            r"N_{s1} = 2 f_y A_{s1} \cos \frac{\alpha}{2}",
            r"N_{s2} = 0.7 f_y A_s \cos \frac{\alpha}{2}",
            r"N_s = \max (N_{s1}, \; N_{s2})",
            r"A_{sv} = \frac{N_s}{f_{yv}}",
            r"s = h \tan \frac{3 \alpha}{8}",
            r"n_v = \frac{4 A_{sv}}{n \pi d_v^2}, \quad s_1 = \frac{s}{n_v - 1}",
        ],
    },
    "mechanical/R-2201": {
        "group": "concrete-torsion",
        "slug": "r-2201-torsion-modulus-limits",
        "featured_case": "R-2201-V1",
        "guidance": (
            "Use this first when a beam is twisted, as an edge beam with a slab on one side. It answers three "
            "questions: is the section large enough, does the torsion need reinforcement by calculation, and "
            "is it so small that you may leave it out. Then go on with mechanical/R-2205."
        ),
        "formulas_latex": [
            r"\text{rectangle: } W_t = \frac{b^2}{6} (3 h - b), \; b \text{ the short side}",
            r"\text{T and I: } W_t = W_{tw} + W'_{tf} + W_{tf}, \quad W'_{tf} = \frac{h'^2_f}{2} (b'_f - b), \quad W_{tf} = \frac{h_f^2}{2} (b_f - b)",
            r"\text{box: } W_t = \frac{b^2}{6} (3 h - b) - \frac{(b - 2 t_w)^2}{6} (3 h_w - (b - 2 t_w))",
            r"\eta_1 = \frac{1}{\tau_1} \left( \frac{V}{b_w h_0} + \frac{T}{0.8 W_t} \right), \quad \tau_1 = k_s \beta_c f_c",
            r"k_s = 0.25 \text{ for } r_w \le 4, \quad 0.20 \text{ for } r_w = 6, \text{ linear between}",
            r"\tau = \frac{V}{b_w h_0} + \frac{T}{W_t}, \quad \eta_2 = \frac{\tau}{\tau_2}, \quad \tau_2 = 0.7 f_t + 0.07 \frac{N}{b_w h_0}, \quad N \le 0.3 f_c A",
            r"b_w = b, \text{ box: } 2 t_w; \quad r_w = \frac{h_w}{b}, \text{ box: } \frac{h_w}{t_w}",
            r"T_0 = 0.175 \alpha_h f_t W_t, \quad \alpha_h = \frac{2.5 t_w}{b} \le 1",
        ],
    },
    "mechanical/R-2202": {
        "group": "concrete-torsion",
        "slug": "r-2202-torsion-reinforcement",
        "featured_case": "R-2202-V1",
        "guidance": (
            "Use this for a member that is only twisted. That is rare in buildings, but the result shows how "
            "torsion steel works: closed stirrups and bars around the whole edge, both of them needed. For a "
            "beam that also carries loads use mechanical/R-2205, which adds bending and shear."
        ),
        "formulas_latex": [
            r"W_t = \sum W_{ti}, \quad T_i = T \frac{W_{ti}}{W_t}, \quad T_c = 0.35 f_t W_t",
            r"a_i = \frac{T_i - 0.35 f_t W_{ti}}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}",
            r"A_{li} = \frac{\zeta f_{yv} a_i u_{cor}}{f_y}",
            r"A_{cor} = b_{cor} h_{cor}, \quad u_{cor} = 2 (b_{cor} + h_{cor}), \text{ inside the stirrup of each rectangle}",
            r"a_i \ge 0.28 \frac{f_t}{f_{yv}} \cdot \frac{b_i}{2}",
            r"A_{li} \ge 0.6 \sqrt{2} \frac{f_t}{f_y} b_i h_i, \text{ and } \zeta \ge 0.6 \text{ with the bars that are chosen}",
            r"s_i = \frac{\pi d_v^2 / 4}{a_i}, \text{ not above Table 9.2.9}",
            r"T_{max} = 0.8 W_t k_s \beta_c f_c, \quad \eta = \frac{T}{T_{max}}",
        ],
    },
    "mechanical/R-2203": {
        "group": "concrete-torsion",
        "slug": "r-2203-box-shear-torsion",
        "featured_case": "R-2203-V2",
        "guidance": (
            "Use this for a hollow beam that twists and carries shear. The result is one outer leg for both. "
            "Add the torsion bars to the bars for bending."
        ),
        "formulas_latex": [
            r"W_t = \frac{b_h^2}{6} (3 h_h - b_h) - \frac{(b_h - 2 t_w)^2}{6} \left[ 3 h_w - (b_h - 2 t_w) \right], \quad h_w = h_h - 2 t_f",
            r"\alpha_h = \frac{2.5 t_w}{b_h} \le 1",
            r"\beta_t = \frac{1.5}{1 + 0.5 \dfrac{V \alpha_h W_t}{T b h_0}}, \quad 0.5 \le \beta_t \le 1, \quad b = 2 t_w",
            r"V_c = \alpha_{cv} (1.5 - \beta_t) f_t b h_0",
            r"T_c = 0.35 \alpha_h \beta_t f_t W_t",
            r"a_V = \frac{V - V_c}{f_{yv} h_0}, \quad a_T = \frac{T - T_c}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}",
            r"a = \max \left( \frac{a_V}{2} + a_T, \; a_{min} \right), \quad a_{min} = 0.14 \frac{f_t}{f_{yv}} b_h",
            r"A_{stl} = \frac{\zeta f_{yv} a_T u_{cor}}{f_y} \ge A_{min}, \quad A_{min} = 0.6 \sqrt{\frac{T}{V b_h}} \frac{f_t}{f_y} b_h h_h",
            r"\eta = \frac{1}{k_s \beta_c f_c} \left( \frac{V}{b h_0} + \frac{T}{0.8 W_t} \right)",
        ],
    },
    "mechanical/R-2204": {
        "group": "concrete-torsion",
        "slug": "r-2204-shear-torsion-stirrups",
        "featured_case": "R-2204-V1",
        "guidance": (
            "Use this for a rectangular beam with shear and torsion. Both use the same concrete, so the code "
            "lowers the part that the concrete takes from each. On one side of the beam the two stresses add "
            "up, and the outer stirrup leg has to carry both. Inner legs help against shear alone."
        ),
        "formulas_latex": [
            r"\beta_t = \frac{1.5}{1 + 0.5 \dfrac{V W_t}{T b h_0}}, \text{ concentrated loads: } 0.2 (\lambda + 1) \text{ in place of } 0.5; \quad 0.5 \le \beta_t \le 1",
            r"V_c = (1.5 - \beta_t) \alpha_{cv} f_t b h_0, \quad \alpha_{cv} = 0.7 \text{ or } \frac{1.75}{\lambda + 1}",
            r"T_c = \beta_t \cdot 0.35 f_t W_t",
            r"a_v = \frac{V - V_c}{f_{yv} h_0}, \quad a_t = \frac{T - T_c}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}",
            r"a_o = \max \left( \frac{a_v}{n} + a_t, a_m \right), \quad a_m = 0.28 \frac{f_t}{f_{yv}} \cdot \frac{b}{2}, \quad s = \frac{\pi d_v^2 / 4}{a_o}, \text{ not above Table 9.2.9}",
            r"A_{stl} = \max \left( \frac{\zeta f_{yv} a_t u_{cor}}{f_y}, A_m \right), \quad A_m = 0.6 \sqrt{\frac{T}{V b}} \cdot \frac{f_t}{f_y} b h, \quad \frac{T}{V b} \le 2",
            r"\eta = \frac{1}{k_s \beta_c f_c} \left( \frac{V}{b h_0} + \frac{T}{0.8 W_t} \right)",
        ],
    },
    "mechanical/R-2205": {
        "group": "concrete-torsion",
        "slug": "r-2205-bending-shear-torsion",
        "featured_case": "R-2205-V1",
        "guidance": (
            "Use this for an edge beam or a beam that carries a balcony slab: it gives all bars of the "
            "section in one go. The torsion bars stand around the whole edge, and the part at the bottom is "
            "added to the bars for bending. Small torsion or small shear is left out where the code allows "
            "it, and a warning says so."
        ),
        "formulas_latex": [
            r"T \le 0.175 f_t W_t: \text{ bending and shear alone}; \quad V \le 0.35 f_t b h_0 \left( \text{concentrated loads } \frac{0.875}{\lambda + 1} \right): \text{ bending and torsion alone}",
            r"A_s \text{ from } M \text{ as in R-2001}, \quad A_s \ge \rho_{min} (b h + (b_f - b) h_f)",
            r"T_w = T \frac{W_{tw}}{W_t}, \quad \beta_t \text{ with } T_w \text{ and } W_{tw} \text{ as in R-2204}",
            r"a_v = \frac{V - (1.5 - \beta_t) \alpha_{cv} f_t b h_0}{f_{yv} h_0}",
            r"a_t = \frac{T_w - \beta_t \cdot 0.35 f_t W_{tw}}{1.2 \sqrt{\zeta} f_{yv} A_{cor}}, \quad A_{stl} = \frac{\zeta f_{yv} a_t u_{cor}}{f_y} \ge 0.6 \sqrt{\frac{T}{V b}} \cdot \frac{f_t}{f_y} b h",
            r"a_o = \frac{a_v}{n} + a_t \ge 0.28 \frac{f_t}{f_{yv}} \cdot \frac{b}{2}, \quad s = \frac{\pi d_v^2 / 4}{a_o}, \text{ not above Table 9.2.9}",
            r"A_b = A_s + k_e A_{stl}, \quad A_t = A'_s + k_e A_{stl}, \quad k_e = \frac{b_{cor} + h_{cor} / (m - 1)}{u_{cor}}",
            r"A_m = \frac{2 h_{cor}}{(m - 1) u_{cor}} A_{stl}, \text{ levels at most } 200 \text{ mm and } b \text{ apart}",
            r"\text{flanges: torsion alone as in R-2202}",
        ],
    },
    "mechanical/R-2206": {
        "group": "concrete-torsion",
        "slug": "r-2206-column-shear-torsion",
        "featured_case": "R-2206-V1",
        "guidance": (
            "Use this for a frame column that is twisted while it carries an axial force and shear, for "
            "example an edge column that holds a beam beside its axis. It gives ties and extra bars."
        ),
        "formulas_latex": [
            r"\beta_t = \frac{1.5}{1 + 0.2(\lambda + 1)\dfrac{V W_t}{T b h_0}}, \quad 0.5 \le \beta_t \le 1",
            r"V_c = (1.5 - \beta_t)\left(\frac{1.75}{\lambda + 1} f_t b h_0 + 0.07 N\right) \text{ in compression}",
            r"T_c = \beta_t\left(0.35 f_t + 0.07\,\frac{N}{A}\right) W_t, \quad N \le 0.3 f_c A",
            r"-0.2 N \text{ in place of } 0.07 N \text{ in tension}, \quad V_c \ge 0, \; T_c \ge 0",
            r"a_{sv} = \frac{V - V_c}{f_{yv} h_0}, \quad a_{sv} \ge 0.36\,\frac{f_t b}{f_{yv}} \text{ in tension}",
            r"a_{st1} = \frac{T - T_c}{1.2\sqrt{\zeta}\, f_{yv} A_{cor}}, \quad A_{stl} = \frac{\zeta f_{yv} a_{st1} u_{cor}}{f_y}",
            r"a_1 = \frac{a_{sv}}{n} + a_{st1}, \quad s = \frac{\pi d_v^2}{4 a_1}",
            r"T_0 = \left(0.175 f_t + 0.035\,\frac{N}{A}\right) W_t, \quad \left(0.175 f_t - 0.1\,\frac{N}{A}\right) W_t \text{ in tension}",
            r"T \le T_0: \text{ torsion left out, } V_c \text{ without } (1.5 - \beta_t)",
            r"W_t = \frac{b^2}{6}(3h - b), \quad \eta = \frac{V/(b h_0) + T/(0.8 W_t)}{0.25 \beta_c f_c}",
        ],
    },
    "mechanical/R-2301": {
        "group": "concrete-bending",
        "slug": "r-2301-deep-beam-bending",
        "featured_case": "R-2301-V1",
        "guidance": (
            "Use this for a wall that spans between two columns or for a stocky transfer beam. Such a beam "
            "works more like an arch with a tie than like a beam, so the lever arm is shorter than the usual "
            "formula says. Above a span of five times the height go back to mechanical/R-2002."
        ),
        "formulas_latex": [
            r"M_u = f_y A_s z, \quad \eta = \frac{M}{M_u}",
            r"z = \alpha_d \left( h_0 - \frac{x}{2} \right), \quad \alpha_d = 0.80 + 0.04 r_l; \quad l_0 < h: \; z = 0.6 l_0",
            r"x = \frac{f_y A_s}{\alpha_1 f_c b}, \quad 0.2 h_0 \le x \le \xi_b h_0",
            r"h_0 = h - a_s; \quad r_l \le 2: \; a_s = 0.1 h \text{ at midspan}, \quad 0.2 h \text{ at a support}",
            r"r_l = \frac{l_0}{h}, \quad \text{deep beam: } r_l < 2, \text{ over several supports } r_l < 2.5",
            r"A_{min} = \rho_{min} b h; \quad \text{deep: } 0.20 \, \%, \text{ with HPB300 } 0.25 \, \%; \quad \text{short: } \max \left( 0.20 \, \%, \; 45 \frac{f_t}{f_y} \, \% \right)",
            r"A_n = \max(A_M, A_{min}), \quad M_u(A_M) = M",
        ],
    },
    "mechanical/R-2302": {
        "group": "concrete-shear",
        "slug": "r-2302-deep-beam-shear",
        "featured_case": "R-2302-V1",
        "guidance": (
            "Use this after mechanical/R-2301 for the same beam. The shorter the beam, the more of the load "
            "runs straight to the support through the concrete, and the less the upright bars help. Below a "
            "span of twice the height only the level bars count. The last value tells whether sloping cracks "
            "are likely in daily use."
        ),
        "formulas_latex": [
            r"V_u = \min(V_c + V_v + V_h, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"\text{even load: } V_c = 0.7 \frac{8 - r}{3} f_t b h_0; \quad \text{point load: } V_c = \frac{1.75}{\lambda + 1} f_t b h_0",
            r"V_v = \frac{r - 2}{3} f_{yv} \frac{A_{sv}}{s_h} h_0",
            r"V_h = \frac{5 - r}{6} f_{yv} \frac{A_{sh}}{s_v} h_0",
            r"V_{max} = \frac{10 + r}{60} \beta_c f_c b h_0 \text{ for } \frac{h_w}{b} \le 4, \quad \frac{7 + r}{60} \beta_c f_c b h_0 \text{ for } \frac{h_w}{b} \ge 6, \text{ linear between}",
            r"r = \max(r_l, 2), \quad r_l = \frac{l_0}{h}",
            r"\lambda = 0.25 \text{ for } r \le 2, \quad \text{else } \frac{a}{h_0} \text{ between } 0.42 r - 0.58 \text{ and } 0.92 r - 1.58",
            r"V_k = 0.5 f_{tk} b h_0",
            r"\rho_{sv} = \frac{A_{sv}}{b s_h}, \quad \rho_{sh} = \frac{A_{sh}}{b s_v}, \quad A_{sv} = n \frac{\pi d_v^2}{4}, \quad A_{sh} = n \frac{\pi d_h^2}{4}",
        ],
    },
    "mechanical/R-2303": {
        "group": "concrete-shear",
        "slug": "r-2303-deep-beam-cracks",
        "featured_case": "R-2303-V1",
        "guidance": (
            "Use this first for a deep beam. If the shear force in service stays below the limit, no check of "
            "the shear strength is needed. Else make the beam wider or go on with the shear strength."
        ),
        "formulas_latex": [
            r"V_{cr} = 0.5 f_{tk} b h_0",
            r"\eta = \frac{V_k}{V_{cr}}",
            r"r_l = \frac{l_0}{h}",
            r"r_l \ge 1: \; \lambda_b = \frac{h}{b}, \quad b_{min} = \max \left( 140 \text{ mm}, \; \frac{h}{25} \right)",
            r"r_l < 1: \; \lambda_b = \frac{l_0}{b}, \quad b_{min} = \max \left( 140 \text{ mm}, \; \frac{l_0}{25} \right)",
            r"b_{req} = \max \left( \frac{V_k}{0.5 f_{tk} h_0}, \; b_{min} \right)",
        ],
    },
    "mechanical/R-2304": {
        "group": "concrete-shear",
        "slug": "r-2304-deep-beam-least-bars",
        "featured_case": "R-2304-V1",
        "guidance": (
            "Use this for the mesh of a deep beam after the strength checks. In many deep beams these "
            "smallest values govern. Choose one spacing for both directions if it makes the work easier."
        ),
        "formulas_latex": [
            r"A_{min} = \rho_{min} b h, \quad \rho_{min} = 0.25 \, \% \text{ for HPB300, else } 0.20 \, \%",
            r"\rho_{sh} = 0.25 \, \% \text{ for HPB300}, \; 0.20 \, \% \text{ for HRB400}, \; 0.15 \, \% \text{ for HRB500}",
            r"\rho_{sv} = 0.20 \, \% \text{ for HPB300, else } 0.15 \, \%, \quad + 0.05 \, \% \text{ for point loads at the top of a continuous beam with } \frac{l_0}{h} > 1.5",
            r"a_{sh} = \rho_{sh} b, \quad a_{sv} = \rho_{sv} b",
            r"s_v = \frac{2 \pi d_m^2 / 4}{\rho_{sh} b} \le 200 \text{ mm}",
            r"s_h = \frac{2 \pi d_m^2 / 4}{\rho_{sv} b} \le 200 \text{ mm}",
            r"h_z = 0.2 h",
            r"\eta = \frac{A_{min}}{A_s}",
        ],
    },
    "mechanical/R-2305": {
        "group": "concrete-shear",
        "slug": "r-2305-deep-beam-hangers",
        "featured_case": "R-2305-V1",
        "guidance": (
            "Use this where a floor or a beam hangs at the lower part of a deep beam or a wall. The hangers "
            "bring the load up to the struts. Without them the lower part can tear off."
        ),
        "formulas_latex": [
            r"\sigma_h = 0.8 f_{yv}, \quad f_{yv} \le 360 \text{ MPa}",
            r"\text{Point: } A_{sv} = \frac{F}{\sigma_h \sin \alpha}, \quad \alpha = 90° \text{ upright}, \; 60° \text{ inclined}",
            r"h_1 \le \frac{h_b}{2}: \; s = b_b + h_b",
            r"h_1 > \frac{h_b}{2}: \; s = b_b + 2 h_1",
            r"n_h = \frac{A_{sv}}{n \pi d^2 / 4} \text{, rounded up}",
            r"s_1 = \frac{(s - b_b) / 2}{n_h / 2}, \quad \frac{n_h}{2} \text{ rounded up}",
            r"\text{Line: } a_s = \frac{q}{\sigma_h}, \quad s_q = \frac{n \pi d^2 / 4}{a_s} \le 200 \text{ mm}",
        ],
    },
    "mechanical/R-2401": {
        "group": "concrete-cracks",
        "slug": "r-2401-tee-crack-width",
        "featured_case": "R-2401-V1",
        "guidance": (
            "Use this for beams with bars of several sizes, for T- and I-sections, and for crane beams. Take "
            "the moment of the quasi-permanent loads. Many thin bars give finer cracks than a few thick ones "
            "with the same area, so change the bars first when the crack is too wide."
        ),
        "formulas_latex": [
            r"w_{max} = k_r \cdot 1.9 \psi \frac{\sigma_{sq}}{E_s} \left( 1.9 c_s + 0.08 \frac{d_{eq}}{\rho_{te}} \right)",
            r"\sigma_{sq} = \frac{M_q}{0.87 h_0 A_s}, \quad A_s = \sum n_i \frac{\pi d_i^2}{4}",
            r"\psi = 1.1 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1, \quad \psi = 1 \text{ for repeated load}",
            r"\rho_{te} = \frac{A_s}{A_{te}} \ge 0.01, \quad A_{te} = 0.5 b h + (b_f - b) h_f",
            r"d_{eq} = \frac{\sum n_i d_i^2}{\nu \sum n_i d_i}, \quad \nu = 1.0 \text{ ribbed}, \; 0.7 \text{ plain}, \; 0.8 \text{ epoxy}",
            r"E_s = 200\,000 \text{ MPa}, \; 210\,000 \text{ MPa for plain bars (HPB300)}",
            r"k_r = 0.85 \text{ for a crane beam}, \; 0.7 \text{ with a mesh}, \text{ the product for both, else } 1; \quad \eta = \frac{w_{max}}{w_{lim}}",
        ],
    },
    "mechanical/R-2402": {
        "group": "concrete-cracks",
        "slug": "r-2402-cracked-beam-stiffness",
        "featured_case": "R-2402-V1",
        "guidance": (
            "Use this for the stiffness of a beam that has cracked. It is often only a third to a half of the "
            "stiffness of the plain concrete section, and the share in the result shows it. The slab of a "
            "T-beam helps a little, more steel helps more. Go on with mechanical/R-2403 for the deflection."
        ),
        "formulas_latex": [
            r"B_s = \frac{E_s A_s h_0^2}{1.15 \psi + 0.2 + \dfrac{6 \alpha_E \rho}{1 + 3.5 \gamma'_f}}",
            r"\sigma_{sq} = \frac{M_q}{0.87 h_0 A_s}",
            r"\psi = 1.1 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1",
            r"\rho_{te} = \frac{A_s}{A_{te}} \ge 0.01, \quad A_{te} = 0.5 b h + (b_f - b) h_f",
            r"\alpha_E = \frac{E_s}{E_c}, \quad \rho = \frac{A_s}{b h_0}",
            r"\gamma'_f = \frac{(b'_f - b) h'_f}{b h_0}, \quad h'_f \le 0.2 h_0",
            r"B_0 = E_c I \text{ of the concrete alone}, \quad k_B = \frac{B_s}{B_0}",
        ],
    },
    "mechanical/R-2403": {
        "group": "concrete-cracks",
        "slug": "r-2403-long-term-deflection",
        "featured_case": "R-2403-V1",
        "guidance": (
            "Use this for the sag that people will see after some years. Concrete creeps under a load that "
            "stays, so the deflection about doubles; bars on the compressed side slow it down. If the limit "
            "is not met, a deeper beam helps far more than more steel. A camber takes off the part you can "
            "foresee."
        ),
        "formulas_latex": [
            r"\theta = 2.0 - 0.4 r_s, \quad r_s \le 1; \quad \text{inverted T: } 1.2 \theta",
            r"B = \frac{B_s}{\theta}, \quad f = S_u \frac{M_q L^2}{B}",
            r"S_u = \frac{5}{48} \text{ even load}, \; \frac{1}{12} \text{ load at midspan}, \; \frac{1}{4} \text{ cantilever with even load}, \; \frac{1}{3} \text{ with a load at its end}",
            r"f_{lim} = \frac{l_0}{k_l}, \quad l_0 = L, \text{ cantilever: } 2 L",
            r"k_l = 200 \text{ for } l_0 < 7 \text{ m}, \; 250 \text{ up to } 9 \text{ m}, \; 300 \text{ above}; \text{ strict } 250, 300, 400; \text{ cranes } 500 \text{ by hand}, 600 \text{ electric}",
            r"f_n = f - f_0, \quad \eta = \frac{f_n}{f_{lim}}, \quad f_s = \frac{f}{\theta}",
            r"B_n = \frac{S_u M_q L^2 \theta}{f_{lim} + f_0}",
        ],
    },
    "mechanical/R-2406": {
        "group": "concrete-cracks",
        "slug": "r-2406-floor-frequency",
        "featured_case": "R-2406-V1",
        "guidance": (
            "Use this for long and slender floors, where people feel the swing of the floor when others walk. "
            "A higher frequency means less swing. More depth raises the stiffness far more than the mass, so "
            "it helps most. If the floor strip rests on long beams, enter their frequency as well."
        ),
        "formulas_latex": [
            r"f_1 = \frac{\lambda_1}{2 \pi} \sqrt{\frac{B}{m L^4}}",
            r"\lambda_1 = \pi^2 \text{ on two supports}, \; 22.37 \text{ with both ends held}, \; 15.42 \text{ with one end held}, \; 3.516 \text{ for a cantilever}",
            r"\frac{1}{f^2} = \frac{1}{f_1^2} + \frac{1}{f_b^2}",
            r"f_{lim} = 5 \text{ Hz for homes}, \; 4 \text{ Hz for offices and hotels}, \; 3 \text{ Hz for public buildings with a long span}",
            r"\eta = \frac{f_{lim}}{f}, \quad B_n = \frac{B}{f_1^2 \left( \dfrac{1}{f_{lim}^2} - \dfrac{1}{f_b^2} \right)}",
        ],
    },
    "mechanical/R-2501": {
        "group": "concrete-bending",
        "slug": "r-2501-tee-bending-eurocode",
        "featured_case": "R-2501-V2",
        "guidance": (
            "Use this for the span of a beam that is cast with its slab, where the slab is pressed. Take the "
            "effective width of the flange, not the whole slab. If the moment is below that of the flange, "
            "the beam works like a wide rectangle. Over the supports the slab is pulled, and only the web "
            "counts."
        ),
        "formulas_latex": [
            r"y = \lambda x, \quad \sigma_c = \eta f_{cd}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"d = h - a_s, \quad t = \min(y, h_f)",
            r"M_{Ed} = \sigma_c \left[ b_w y \left( d - \frac{y}{2} \right) + (b_f - b_w) t \left( d - \frac{t}{2} \right) \right]",
            r"A_{sM} = \frac{\sigma_c \left[ b_w y + (b_f - b_w) t \right]}{f_{yd}}",
            r"f_{ck} \le 50 \text{ MPa: } \lambda = 0.8, \; \eta = 1.0, \quad \text{above: } \lambda = 0.8 - \frac{f_{ck} - 50}{400}, \; \eta = 1.0 - \frac{f_{ck} - 50}{200}",
            r"x_{lim} = 0.448 d \quad (f_{ck} \le 50 \text{ MPa})",
            r"A_{s2} = \frac{M_{Ed} - M_{lim}}{(\sigma_{s2} - \sigma_c)(d - d_2)}, \quad \sigma_{s2} = \min \left( E_s \varepsilon_{cu3} \frac{x_{lim} - d_2}{x_{lim}}, \; f_{yd} \right)",
            r"A_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, \; 0.0013 \right) b_w d",
            r"A_{max} = 0.04 A_c",
        ],
    },
    "mechanical/R-2502": {
        "group": "concrete-shear",
        "slug": "r-2502-shear-links-eurocode",
        "featured_case": "R-2502-V2",
        "guidance": (
            "Use this for the links of a beam near its supports. Leave the slope of the struts open to get "
            "the fewest links. If you get close to 45 degrees, the web is nearly full, and a wider web is "
            "better than more links. Give the area and spacing of your links to check them."
        ),
        "formulas_latex": [
            r"a_V = \frac{V_{Ed}}{z f_{ywd} (c + \cot \alpha) \sin \alpha}, \quad f_{ywd} = \frac{f_{ywk}}{1.15}",
            r"V_{max} = \alpha_{cw} b_w z \nu f_{cd} \frac{c + \cot \alpha}{1 + c^2}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"\nu = 0.6 \left( 1 - \frac{f_{ck}}{250} \right)",
            r"c = \cot \theta, \quad 1.0 \le c \le 2.5",
            r"V_{45} = V_{max}(c = 1), \quad \eta_c = \frac{V_{Ed}}{V_{max}}",
            r"\alpha_{cw} = 1 + \frac{\sigma_{cp}}{f_{cd}} \; (\le 0.25 f_{cd}), \quad 1.25 \; (\le 0.5 f_{cd}), \quad 2.5 \left( 1 - \frac{\sigma_{cp}}{f_{cd}} \right) \text{ above}",
            r"a_{min} = 0.08 \frac{\sqrt{f_{ck}}}{f_{ywk}} b_w \sin \alpha, \quad a_{sw} = \max(a_V, a_{min})",
            r"s_{max} = 0.75 d (1 + \cot \alpha)",
            r"\Delta F_{td} = 0.5 V_{Ed} (c - \cot \alpha)",
            r"V_{Rd} = \min \left[ \frac{A_{sw}}{s} z f_{ywd} (c + \cot \alpha) \sin \alpha, \; V_{max} \right], \quad \eta = \frac{V_{Ed}}{V_{Rd}}",
        ],
    },
    "mechanical/R-2503": {
        "group": "concrete-shear",
        "slug": "r-2503-near-support-shear",
        "featured_case": "R-2503-V1",
        "guidance": (
            "Use this when a heavy load stands close to the end of a beam. Part of this load goes straight to "
            "the support, so fewer links are needed. Put the links in the middle of the gap between load and "
            "support."
        ),
        "formulas_latex": [
            r"\beta = \frac{\max (a_v, \; 0.5 d)}{2 d}, \quad a_v \le 2 d",
            r"V_{Ed} = V_F + V_o, \quad V_{red} = \beta V_F + V_o",
            r"V_{Ed} \le V_{lim} = 0.5 b_w d \nu f_{cd}, \quad \nu = 0.6 \left( 1 - \frac{f_{ck}}{250} \right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"V_{Rdc} = \max \left[ 0.12 k (100 \rho_l f_{ck})^{1/3}, \; 0.035 k^{1.5} \sqrt{f_{ck}} \right] b_w d, \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"V_{red} > V_{Rdc}: \; A_{req} = \frac{V_{red}}{f_{ywd} \sin \alpha}, \quad f_{ywd} = \frac{f_{ywk}}{1.15}",
            r"l_w = 0.75 a_v, \quad V_s = A_{sw} f_{ywd} \sin \alpha",
        ],
    },
    "mechanical/R-2504": {
        "group": "concrete-shear",
        "slug": "r-2504-flange-shear",
        "featured_case": "R-2504-V2",
        "guidance": (
            "Use this for beams with a slab as their flange. The force of the flange has to pass through the "
            "joint beside the web. Often the bars of the slab are enough, and the result tells you when they "
            "are not. Check the length next to the point of zero moment first, because the force changes most "
            "there."
        ),
        "formulas_latex": [
            r"v_{Ed} = \frac{\Delta F_d}{h_f \Delta x}, \quad \Delta F_d = \kappa \frac{\Delta M}{z}",
            r"a_{sf} = \frac{v_{Ed} h_f}{f_{yd} c}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"c = \cot \theta_f, \quad \text{compression: } 1.0 \le c \le 2.0, \quad \text{tension: } 1.0 \le c \le 1.25",
            r"\eta_c = \frac{v_{Ed} (1 + c^2)}{c \, \nu f_{cd}}, \quad \nu = 0.6 \left( 1 - \frac{f_{ck}}{250} \right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"v_0 = 0.4 f_{ctd}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{\gamma_c}",
            r"v_{Ed} > v_0: \quad a_{st} = \max \left( a_{sf}, \; \frac{a_{sf}}{2} + a_b \right)",
            r"v_{Ed} \le v_0: \quad a_{st} = a_b",
        ],
    },
    "mechanical/R-2505": {
        "group": "concrete-torsion",
        "slug": "r-2505-torsion-shear-eurocode",
        "featured_case": "R-2505-V1",
        "guidance": (
            "Use this for edge beams, beams that carry a one-sided slab, and other beams that are twisted. "
            "Shear and torsion share the same struts, so enter both from the same load case. Add the long "
            "bars to the bending steel and spread them around the section. The links must be closed."
        ),
        "formulas_latex": [
            r"t_{ef} = \max \left( \frac{b h}{u}, \; 2 a_s \right), \quad u = 2 (b + h)",
            r"A_k = (b - t_{ef})(h - t_{ef}), \quad u_k = 2 (b + h - 2 t_{ef})",
            r"a_T = \frac{T_{Ed}}{2 A_k f_{yd} c}, \quad a_V = \frac{V_{Ed}}{z f_{yd} c}, \quad z = 0.9 (h - a_s), \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"A_T = \frac{T_{Ed} u_k c}{2 A_k f_{yd}}",
            r"\eta_c = \frac{T_{Ed}}{T_{max}} + \frac{V_{Ed}}{V_{max}} \le 1",
            r"T_{max} = 2 \nu f_{cd} A_k t_{ef} \frac{c}{1 + c^2}, \quad V_{max} = b z \nu f_{cd} \frac{c}{1 + c^2}",
            r"\nu = 0.6 \left( 1 - \frac{f_{ck}}{250} \right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"c = \cot \theta, \quad 1.0 \le c \le 2.5",
            r"a_1 = \max \left( a_T + \frac{a_V}{2}, \; \frac{a_{min}}{2} \right), \quad a_{min} = 0.08 \frac{\sqrt{f_{ck}}}{f_{yk}} b",
            r"T_{Rdc} = 2 A_k t_{ef} f_{ctd}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{\gamma_c}",
            r"\eta_0 = \frac{T_{Ed}}{T_{Rdc}} + \frac{V_{Ed}}{V_{Rdc}}",
            r"s_{max} = \min \left[ \frac{u}{8}, \; 0.75 (h - a_s), \; b, \; h \right]",
        ],
    },
    "mechanical/R-2506": {
        "group": "concrete-bending",
        "slug": "r-2506-beam-detailing-eurocode",
        "featured_case": "R-2506-V1",
        "guidance": (
            "Use this to check the bars of a beam after the design for strength. It gives the smallest and "
            "largest amounts and the largest spacings in one place. Beams of 1 m or more also get bars on "
            "their sides. The fields for bars that you leave empty are not checked."
        ),
        "formulas_latex": [
            r"A_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, \; 0.0013 \right) b_w d",
            r"A_{max} = 0.04 A_c",
            r"\rho_w = 0.08 \frac{\sqrt{f_{ck}}}{f_{ywk}}, \quad a_{min} = \rho_w b_w \sin \alpha",
            r"s_l = 0.75 d (1 + \cot \alpha)",
            r"s_t = \min(0.75 d, \; 600 \text{ mm})",
            r"s_b = 0.6 d (1 + \cot \alpha)",
            r"A_{sup} = 0.25 A_s",
            r"s_2 = 15 \varphi_2",
            r"h \ge 1000 \text{ mm: } A_{skin} = k_c k \frac{f_{ctm} A_{ct}}{f_{yk}}, \quad k_c = 0.4, \; k = 0.5, \; A_{ct} = \frac{b_w h}{2}",
        ],
    },
    "mechanical/R-2507": {
        "group": "concrete-bending",
        "slug": "r-2507-tension-shift",
        "featured_case": "R-2507-V2",
        "guidance": (
            "Use this to find where bars of a beam may end, and how much force the bars must hold at an end "
            "support. Use the same slope of the struts as in the design of the links. At an end support set "
            "the moment to zero. Then the whole force comes from shear."
        ),
        "formulas_latex": [
            r"F_s = \min \left( \frac{M_{Ed}}{z} + \Delta F_{td}, \; \frac{M_{max}}{z} \right) + N_{Ed}",
            r"\Delta F_{td} = V_{Ed} \frac{a_l}{z}, \quad F_M = \frac{M_{Ed}}{z}",
            r"\text{with links: } a_l = \frac{z (\cot \theta - \cot \alpha)}{2}",
            r"\text{without links: } a_l = d",
            r"A_s = \frac{F_s}{f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"A_{sup} = \max(A_s, \; 0.25 A_{span})",
        ],
    },
    "mechanical/R-2508": {
        "group": "concrete-shear",
        "slug": "r-2508-indirect-support-links",
        "featured_case": "R-2508-V1",
        "guidance": (
            "Use this where one beam ends at the side of another beam. The force arrives near the bottom, so "
            "links must lift it to the top of the beam that carries it. Place them around the crossing."
        ),
        "formulas_latex": [
            r"A_{req} = \frac{F_{Ed}}{f_{ywd}}, \quad f_{ywd} = \frac{f_{ywk}}{1.15}",
            r"m = \left\lceil \frac{4 A_{req}}{n \pi \phi_w^2} \right\rceil",
            r"e_1 = \min \left( \frac{h_1}{3}, \; \frac{h_1 - b_2}{2} \right), \quad l_1 = b_2 + 2 e_1",
            r"e_2 = \min \left( \frac{h_2}{3}, \; \frac{h_2 - b_1}{2} \right)",
        ],
    },
    "mechanical/R-2509": {
        "group": "concrete-cracks",
        "slug": "r-2509-crack-width-eurocode",
        "featured_case": "R-2509-V1",
        "guidance": (
            "Use this when the crack width of a beam or a tie must stay below a limit. Take the moment from "
            "the lasting part of the load. If the cracks are too wide, thinner bars at a smaller distance "
            "help more than a little extra steel. Water-tight tanks need other limits."
        ),
        "formulas_latex": [
            r"w_k = s_r \Delta\varepsilon, \quad \eta = \frac{w_k}{w_{max}}",
            r"\Delta\varepsilon = \frac{1}{E_s} \max \left\{ \sigma_s - \frac{k_t f_{ct}}{\rho_p} \left( 1 + \frac{E_s}{E_{cm}} \rho_p \right), \; 0.6 \sigma_s \right\}, \quad k_t = 0.4 \text{ or } 0.6",
            r"s_r = 3.4 c + \frac{0.425 k_1 k_2 \varphi}{\rho_p}, \quad k_1 = 0.8 \text{ or } 1.6, \quad k_2 = 0.5 \text{ or } 1.0",
            r"s > 5 \left( c + \frac{\varphi}{2} \right): \quad s_r \ge 1.3 (h - x)",
            r"\text{bending: } \rho_p = \frac{A_s}{b_w h_{ef}}, \quad h_{ef} = \min \left[ 2.5 (h - d), \; \frac{h - x}{3}, \; \frac{h}{2} \right]",
            r"\text{tension: } \rho_p = \frac{0.5 A_s}{b_w h_{ef}}, \quad h_{ef} = \min \left[ 2.5 (h - d), \; \frac{h}{2} \right]",
            r"\text{bending: } \sigma_s = \alpha_e \frac{M (d - x)}{I}, \quad \alpha_e = \frac{E_s (1 + \varphi_c)}{E_{cm}}",
            r"\text{tension: } \sigma_s = \frac{N}{A_s}",
            r"E_{cm} = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3}, \quad E_s = 200000 \text{ MPa}",
        ],
    },
    "mechanical/R-2510": {
        "group": "concrete-cracks",
        "slug": "r-2510-crack-control-eurocode",
        "featured_case": "R-2510-V1",
        "guidance": (
            "Use this when cracks must stay fine but you do not want to calculate their width. Choose a steel "
            "stress first. A lower stress needs more steel but allows thicker bars. For walls that cannot "
            "shorten, pick tension and count the steel of both faces together."
        ),
        "formulas_latex": [
            r"A_{min} = \frac{k_c k f_{ct} A_{ct}}{\sigma_s}, \quad A_{ct} = b h_{cr}",
            r"k = 1.0 \; (\le 300 \text{ mm}), \quad 0.65 \; (\ge 800 \text{ mm})",
            r"\text{tension: } k_c = 1.0, \quad h_{cr} = h",
            r"\text{bending: } k_c = 0.4 \left[ 1 - \frac{\sigma_c}{k_1 \frac{h}{h^*} f_{ct}} \right], \quad 0 \le k_c \le 1, \quad h^* = \min(h, 1000 \text{ mm})",
            r"\text{compression: } k_1 = 1.5, \quad \text{tension: } k_1 = \frac{2 h^*}{3 h}",
            r"\text{bending: } h_{cr} = \frac{h f_{ct}}{2 (f_{ct} + \sigma_c)} \le h",
            r"\text{bending: } \varphi_{max} = \varphi_t \frac{f_{ct}}{2.9} \cdot \frac{k_c h_{cr}}{2 a_s}",
            r"\text{tension: } \varphi_{max} = \varphi_t \frac{f_{ct}}{2.9} \cdot \frac{h_{cr}}{8 a_s}",
            r"\varphi_t, \; s_{max} \text{ from Tables 7.2N and 7.3N}",
        ],
    },
    "mechanical/R-2511": {
        "group": "concrete-cracks",
        "slug": "r-2511-service-stress-eurocode",
        "featured_case": "R-2511-V2",
        "guidance": (
            "Use this to see how hard the concrete and the bars work under the loads of daily use. Run it "
            "once without creep for the concrete and once with creep for the bars. High stresses mean wide "
            "cracks and more sag over the years. The strength of the beam is another check."
        ),
        "formulas_latex": [
            r"\alpha_e = \frac{E_s (1 + \varphi_c)}{E_{cm}}, \quad E_{cm} = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3}, \quad E_s = 200000 \text{ MPa}",
            r"\frac{b_f x^2}{2} - \frac{(b_f - b_w) t^2}{2} + (\alpha_e - 1) A_{s2} (x - d_2) = \alpha_e A_s (d - x), \quad t = \max(x - h_f, 0)",
            r"I = \frac{b_f x^3}{3} - \frac{(b_f - b_w) t^3}{3} + (\alpha_e - 1) A_{s2} (x - d_2)^2 + \alpha_e A_s (d - x)^2",
            r"\sigma_c = \frac{M_k x}{I}, \quad \sigma_{qp} = \frac{M_{qp} x}{I}",
            r"\sigma_s = \alpha_e \frac{M_k (d - x)}{I}, \quad \sigma_{s2} = \alpha_e \frac{M_k (x - d_2)}{I}",
            r"\sigma_{c1} = 0.6 f_{ck}, \quad \sigma_{c2} = 0.45 f_{ck}, \quad \eta_c = \frac{\sigma_c}{\sigma_{c1}}",
            r"\sigma_{s1} = 0.8 f_{yk} \; (\text{loads}), \quad 1.0 f_{yk} \; (\text{imposed movements}), \quad \eta_s = \frac{\sigma_s}{\sigma_{s1}}",
        ],
    },
    "mechanical/R-2512": {
        "group": "concrete-cracks",
        "slug": "r-2512-span-depth-ratio",
        "featured_case": "R-2512-V1",
        "guidance": (
            "Use this early in a design to choose the depth of a beam or slab. If the span over the depth "
            "stays below the limit, you need no calculation of the deflection. The steel ratio is the one "
            "that the moment needs, so check again after the design for strength. If the limit is just "
            "missed, calculate the deflection."
        ),
        "formulas_latex": [
            r"\lambda_{lim} = K \lambda_0 k_s k_f k_l, \quad d_{min} = \frac{l}{\lambda_{lim}}",
            r"\rho \le \rho_0: \quad \lambda_0 = 11 + 1.5 \sqrt{f_{ck}} \frac{\rho_0}{\rho} + 3.2 \sqrt{f_{ck}} \left( \frac{\rho_0}{\rho} - 1 \right)^{1.5}",
            r"\rho > \rho_0: \quad \lambda_0 = 11 + 1.5 \sqrt{f_{ck}} \frac{\rho_0}{\rho - \rho'} + \frac{1}{12} \sqrt{f_{ck}} \sqrt{\frac{\rho'}{\rho_0}}",
            r"\rho_0 = 0.001 \sqrt{f_{ck}}",
            r"K = 1.0 \text{ (simple)}, \; 1.3 \text{ (end span)}, \; 1.5 \text{ (interior)}, \; 1.2 \text{ (flat slab)}, \; 0.4 \text{ (cantilever)}",
            r"k_s = \frac{500 \text{ MPa}}{f_{yk}} \psi",
            r"k_f = 0.8 \text{ for wide flanges, else } 1",
            r"\text{partitions: } k_l = \min \left( \frac{7 \text{ m}}{l}, 1 \right), \quad \text{flat slab: } \min \left( \frac{8.5 \text{ m}}{l}, 1 \right)",
            r"\lambda = \frac{l}{d}, \quad \eta = \frac{\lambda}{\lambda_{lim}}",
        ],
    },
    "mechanical/R-2513": {
        "group": "concrete-cracks",
        "slug": "r-2513-deflection-eurocode",
        "featured_case": "R-2513-V2",
        "guidance": (
            "Use this when a beam is more slender than the simple limit, or when you need the deflection "
            "itself. Creep and shrinkage often make it two or three times as large as right after loading, so "
            "enter both for a lasting load. If a heavier load cracked the beam before, the real sag is larger "
            "than for a beam without cracks."
        ),
        "formulas_latex": [
            r"\delta = \delta_M + \delta_{cs}, \quad \delta_M = k l^2 \kappa_M, \quad \delta_{cs} = k_0 l^2 \kappa_{cs}, \quad \kappa = \kappa_M + \kappa_{cs}",
            r"\kappa_M = \zeta \frac{M}{E_{ef} I_2} + (1 - \zeta) \frac{M}{E_{ef} I_1}",
            r"\kappa_{cs} = \varepsilon_{cs} \alpha_e \left[ \zeta \frac{S_2}{I_2} + (1 - \zeta) \frac{S_1}{I_1} \right], \quad S = A_s (d - x) - A_{s2} (x - d_2)",
            r"\zeta = 1 - \beta \left( \frac{M_{cr}}{M} \right)^2 \; (M > M_{cr}), \quad \beta = 0.5 \text{ (long)}, \; 1.0 \text{ (short)}",
            r"M_{cr} = \frac{f_{ct} I_1}{h - x_1}",
            r"E_{ef} = \frac{E_{cm}}{1 + \varphi_c}, \quad E_{cm} = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3}, \quad \alpha_e = \frac{E_s}{E_{ef}}",
            r"\text{simple span: } k = \frac{5}{48} \text{ (even load)}, \; \frac{1}{12} \text{ (point load)}, \quad k_0 = \frac{1}{8}",
            r"\text{cantilever: } k = \frac{1}{4} \text{ (even load)}, \; \frac{1}{3} \text{ (point load)}, \quad k_0 = \frac{1}{2}",
            r"\delta_{lim} = \frac{l}{n}, \quad \eta = \frac{\delta}{\delta_{lim}}",
        ],
    },
    "mechanical/R-2514": {
        "group": "concrete-bending",
        "slug": "r-2514-lateral-instability",
        "featured_case": "R-2514-V2",
        "guidance": (
            "Use this for long precast girders while you lift, move or set them up, and for beams without a "
            "floor beside them. If a limit is broken, make the top flange wider or hold the beam at more "
            "points."
        ),
        "formulas_latex": [
            r"\lambda_b = \frac{l_{0t}}{b}, \quad k_h = \frac{h}{b}",
            r"\text{persistent: } \lambda_{lim} = \frac{50}{(h/b)^{1/3}}, \quad k_{lim} = 2.5",
            r"\text{transient: } \lambda_{lim} = \frac{70}{(h/b)^{1/3}}, \quad k_{lim} = 3.5",
            r"l_{max} = \lambda_{lim} b",
            r"b_{min} = \max\left[\left(\frac{l_{0t} h^{1/3}}{K}\right)^{3/4}, \frac{h}{k_{lim}}\right], \quad K = 50 \text{ or } 70",
            r"e_i = \frac{l}{300}",
            r"T_e = \frac{q l}{2} \cdot \frac{2}{3} e_i",
        ],
    },
    "mechanical/R-2601": {
        "group": "concrete-bending",
        "slug": "r-2601-aci-tee-beam-bending",
        "featured_case": "R-2601-V1",
        "guidance": (
            "Use this to check the bending strength of a T-beam or a rectangular beam. Enter the flange width "
            "that the code allows. This is the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"a = \frac{A_s f_{yk}}{0.85 f_{ck} b_f}, \quad a \le h_f",
            r"\text{else } a = \frac{A_s f_{yk} / (0.85 f_{ck}) - (b_f - b_w) h_f}{b_w}",
            r"\varphi M_n = 0.90 \cdot 0.85 f_{ck} \left[ b_w a \left( d - \frac{a}{2} \right) + (b_f - b_w) h_f \left( d - \frac{h_f}{2} \right) \right], \quad a > h_f",
            r"\varphi M_n = 0.90 \cdot 0.85 f_{ck} b_f a \left( d - \frac{a}{2} \right), \quad a \le h_f",
            r"c = \frac{a}{\beta_1}, \quad \beta_1 = 0.85 - 0.05 \frac{f_{ck} - 4000}{1000}, \quad 0.65 \le \beta_1 \le 0.85, \quad f_{ck} \text{ in psi}",
            r"A_{max} = 0.75 A_b, \quad A_b \text{ at } c = \frac{87000}{87000 + f_{yk}} d, \quad f_{yk} \text{ in psi}",
            r"A_{min} = \frac{3 \sqrt{f_{ck}}}{f_{yk}} b_w d \ge \frac{200 b_w d}{f_{yk}}, \quad \text{in psi}",
            r"\text{Flange in tension, determinate: } A_{min} = \frac{6 \sqrt{f_{ck}}}{f_{yk}} b_w d, \quad \text{or the line above with } b_f",
        ],
    },
    "mechanical/R-2602": {
        "group": "concrete-shear",
        "slug": "r-2602-aci-stirrup-shear",
        "featured_case": "R-2602-V1",
        "guidance": (
            "Use this to check the stirrups of a beam near its support. The simple formula is enough for most "
            "beams. The detailed one needs the moment and the bending bars. This is the 1995 edition: use it "
            "to check old calculations."
        ),
        "formulas_latex": [
            r"\varphi V_n = \varphi V_c + \varphi V_s, \quad \varphi V_c = 0.85 v_c b_w d",
            r"\text{Simple: } v_c = 2 \sqrt{f_{ck}} \left( 1 + \frac{N_u}{2000 A_g} \right) \text{ in psi}, \quad 0 \text{ with axial tension}",
            r"\text{Detailed: } v_c = 1.9 \sqrt{f_{ck}} + 2500 \frac{A_s}{b_w d} \frac{V_u d}{M_u} \le 3.5 \sqrt{f_{ck}}, \quad \frac{V_u d}{M_u} \le 1",
            r"\text{With compression: } M_u - \frac{N_u (4 h - d)}{8} \text{ replaces } M_u, \; \text{the cap grows by } \sqrt{1 + \frac{N_u}{500 A_g}}",
            r"\text{Detailed with tension: } v_c = 2 \sqrt{f_{ck}} \left( 1 + \frac{N_u}{500 A_g} \right) \ge 0",
            r"\varphi V_s = \frac{0.85 A_v f_{yv} (\sin \alpha + \cos \alpha) d}{s} \le 0.85 \cdot 8 \sqrt{f_{ck}} b_w d",
            r"s_{max} = \frac{d}{2} (1 + \cot \alpha) \le 24 \text{ in}, \quad \text{half of it for } V_s > 4 \sqrt{f_{ck}} b_w d",
            r"a_{min} = \frac{50 b_w}{f_{yv}} \text{ in psi}, \quad \text{needed for } V_u > \frac{\varphi V_c}{2}",
            r"a_v = \frac{V_u / 0.85 - V_c}{f_{yv} d}",
            r"V_{max} = \varphi V_c + 0.85 \cdot 8 \sqrt{f_{ck}} b_w d",
        ],
    },
    "mechanical/R-2603": {
        "group": "concrete-torsion",
        "slug": "r-2603-aci-torsion",
        "featured_case": "R-2603-V1",
        "guidance": (
            "Use this for a beam that is twisted, such as an edge beam with a slab on one side. It gives "
            "closed stirrups and long bars for torsion and shear together. This is the 1995 edition: use it "
            "to check old calculations."
        ),
        "formulas_latex": [
            r"T_0 = \frac{0.85 \sqrt{f_{ck}} (b h)^2}{2 (b + h)}, \quad \text{in psi}",
            r"T_d = T_u, \quad \text{at most } 4 T_0 \text{ for compatibility}",
            r"A_h = (b - 2 c_t)(h - 2 c_t), \quad p_h = 2 (b + h - 4 c_t)",
            r"v_u = \frac{V_u}{b d}, \quad v_t = \frac{T_d p_h}{1.7 A_h^2}",
            r"\sqrt{v_u^2 + v_t^2} \le 0.85 (2 \sqrt{f_{ck}} + 8 \sqrt{f_{ck}})",
            r"a_t = \frac{T_d}{0.85 \cdot 2 \cdot 0.85 A_h f_{yv} \cot \theta}",
            r"a_{vt} = \frac{V_u / 0.85 - 2 \sqrt{f_{ck}} b d}{f_{yv} d} + 2 a_t \ge \frac{50 b}{f_{yv}}, \quad \text{in psi}",
            r"A_l = a_t p_h \frac{f_{yv}}{f_{yk}} \cot^2 \theta \ge A_{lm}",
            r"A_{lm} = \frac{5 \sqrt{f_{ck}} b h}{f_{yk}} - a_t p_h \frac{f_{yv}}{f_{yk}}, \quad a_t \ge \frac{25 b}{f_{yv}}, \quad \text{in psi}",
            r"A_c = \frac{M_u}{0.9 d f_{yk}}",
            r"s_{max} = \frac{p_h}{8} \le 12 \text{ in}, \quad d_b = \frac{s}{24} \ge \frac{3}{8} \text{ in}",
        ],
    },
    "mechanical/R-2604": {
        "group": "concrete-shear",
        "slug": "r-2604-aci-deep-beam-shear",
        "featured_case": "R-2604-V1",
        "guidance": (
            "Use this for a short, high beam that is loaded on its top and pressed from below at its "
            "supports. The clear span must be less than five times the effective depth. This is the 1995 "
            "edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"x = 0.15 l_n \text{ (even load)}, \quad 0.5 a \text{ (point loads)}, \quad x \le d",
            r"V_u = w_u \left( \frac{l_n}{2} - x \right) \text{ or } P_u",
            r"M_u = \frac{w_u x (l_n - x)}{2} \text{ or } P_u x",
            r"\varphi V_n = \varphi V_c + \varphi V_s \le V_{max}, \quad \lambda = \frac{l_n}{d}",
            r"\text{Simple: } \varphi V_c = 0.85 \cdot 2 \sqrt{f_{ck}} b_w d, \quad \text{in psi}",
            r"\text{Detailed: } \varphi V_c = 0.85 k \left( 1.9 \sqrt{f_{ck}} + 2500 \frac{A_s}{b_w d} \frac{V_u d}{M_u} \right) b_w d \le 0.85 \cdot 6 \sqrt{f_{ck}} b_w d",
            r"k = 3.5 - 2.5 \frac{M_u}{V_u d}, \quad 1 \le k \le 2.5",
            r"\varphi V_s = 0.85 \left( \frac{A_v}{s} \frac{1 + \lambda}{12} + \frac{A_{vh}}{s_2} \frac{11 - \lambda}{12} \right) f_{yv} d",
            r"V_{max} = 0.85 \cdot 8 \sqrt{f_{ck}} b_w d \text{ for } \lambda < 2, \quad \text{else } 0.85 \cdot \frac{2}{3} (10 + \lambda) \sqrt{f_{ck}} b_w d",
            r"a_v = 0.0015 b_w, \quad s_{max} = \frac{d}{5} \le 18 \text{ in}",
            r"a_h = 0.0025 b_w, \quad s_{2m} = \frac{d}{3} \le 18 \text{ in}",
        ],
    },
    "mechanical/R-2605": {
        "group": "concrete-cracks",
        "slug": "r-2605-aci-crack-control",
        "featured_case": "R-2605-V1",
        "guidance": (
            "Use this to see whether the bars at the bottom of a beam are spread well enough to keep the "
            "cracks fine. More and thinner bars help. This is the 1995 edition: use it to check old "
            "calculations."
        ),
        "formulas_latex": [
            r"z = f_s \sqrt[3]{d_c A}",
            r"A = \frac{2 (h - d) b}{n}",
            r"f_s = \frac{M}{A_s j d}, \quad \text{or } 0.6 f_{yk}",
            r"z_{max} = 175 \text{ kips/in inside}, \quad 145 \text{ kips/in outside}",
            r"n_r = d_c \cdot 2 (h - d) b \left( \frac{f_s}{z_{max}} \right)^3, \quad \text{rounded up}",
            r"A_{sk} = 0.012 (d - 30) \text{ in in}^2 \text{/ft}, \quad d \text{ in inches}",
            r"s_k = \frac{d}{6} \le 12 \text{ in}",
        ],
    },
    "mechanical/R-2606": {
        "group": "concrete-cracks",
        "slug": "r-2606-aci-beam-deflection",
        "featured_case": "R-2606-V1",
        "guidance": (
            "Use this to find how far a beam sinks at once and over the years. Enter the moments without load "
            "factors. This is the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"I_e = \left( \frac{M_{cr}}{M} \right)^3 I_g + \left[ 1 - \left( \frac{M_{cr}}{M} \right)^3 \right] I_{cr} \le I_g",
            r"M_{cr} = \frac{f_r I_g}{y_t}, \quad f_r = 7.5 \sqrt{f_{ck}} \text{ in psi}",
            r"a (M) = \frac{k M l^2}{E_c I_e}, \quad E_c = 57000 \sqrt{f_{ck}} \text{ in psi}",
            r"a_D = a (M_D), \quad a_L = a (M_D + M_L) - a_D",
            r"a_t = \lambda \, a (M_D + \psi M_L), \quad \lambda = \frac{\xi}{1 + 50 \rho_2}",
            r"\rho_2 = \frac{A_{s2}}{b_w d}, \quad \xi = 1.0, 1.2, 1.4, 2.0 \text{ for } 3, 6, 12 \text{ months, 5 years}",
            r"a_p = a_t + a_L, \quad a = a_D + a_L + a_t",
            r"a_{max} = \frac{l}{180} \text{ (flat roofs)}, \quad \frac{l}{360} \text{ (floors)}, \quad \frac{l}{480} \text{ or } \frac{l}{240} \text{ (with partitions)}",
            r"r_L = \frac{l}{a_L}, \quad r_p = \frac{l}{a_p}",
        ],
    },
    "mechanical/R-2607": {
        "group": "concrete-bending",
        "slug": "r-2607-aci-bar-cutoff",
        "featured_case": "R-2607-V1",
        "guidance": (
            "Use this to find where bending bars may end and how far they must run on. It covers bottom bars "
            "of a span and top bars over a support. Get the development length first. This is the 1995 "
            "edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"l_e = \max(d,\; 12 d_b), \quad l_c = l_d",
            r"p_{min} = \tfrac{1}{3} \text{ in simple spans}, \; \tfrac{1}{4} \text{ in continuous beams}, \; \tfrac{1}{3} \text{ for top bars}",
            r"l_s = 6 \text{ in}, \quad l_i = \max\left(d,\; 12 d_b,\; \frac{l_n}{16}\right)",
            r"x_c = \frac{l_n}{2}\sqrt{1-p}, \quad l_h = \max(x_c + l_e,\; l_d)",
            r"l_{lim} = \frac{M_n}{V_u} + l_a, \quad 1.3\,\frac{M_n}{V_u} \text{ if the support presses on the bars}",
            r"l_a \le \max(d,\; 12 d_b) \text{ at a point of zero moment}",
            r"\eta_V \le \tfrac{2}{3}, \text{ or } \le \tfrac{3}{4} \text{ for } \eta_M \le \tfrac{1}{2} \text{ and bars up to No. 11}",
            r"a_x = \frac{60 b_w}{f_{yv}} \text{ (psi)}, \quad s_x = \frac{d}{8(1-p)}, \quad l_x = 0.75 d",
        ],
    },
    "mechanical/R-2701": {
        "group": "concrete-bending",
        "slug": "r-2701-tee-beam-bending",
        "featured_case": "R-2701-V1",
        "guidance": (
            "Use this to check a beam or to find its steel. Leave the flange out for a rectangle. The flange "
            "only helps where it is pressed, so use the plain web over the supports. If the moment is above "
            "the limit, enter the cover of the top bars, and you get steel for both faces."
        ),
        "formulas_latex": [
            r"x_u \le h_f: \; C = 0.36 f_{ck} b_f x_u, \quad M_c = C (d - 0.42 x_u)",
            r"x_u > h_f: \; C = 0.36 f_{ck} b_w x_u + 0.45 f_{ck} (b_f - b_w) y_f",
            r"x_u > h_f: \; M_c = 0.36 f_{ck} b_w x_u (d - 0.42 x_u) + 0.45 f_{ck} (b_f - b_w) y_f \left( d - \frac{y_f}{2} \right)",
            r"y_f = \min(0.15 x_u + 0.65 h_f, \; h_f)",
            r"C + A_{sc} f_{sc} = 0.87 f_{yk} A_{st}, \quad x_u \le k_{max} d",
            r"M_R = M_c + A_{sc} f_{sc} (d - d_2), \quad k_u = \frac{x_u}{d}, \quad \eta = \frac{M_u}{M_R}",
            r"f_{sc}: \text{ Figure 23 of the code at the strain } 0.0035 \frac{x_u - d_2}{x_u}",
            r"k_{max} = \frac{0.0035}{0.0055 + 0.87 f_{yk} / E_s}, \quad E_s = 200000 \text{ MPa}",
            r"M_{lim} = M_c \text{ at } x_u = k_{max} d",
            r"M_u > M_{lim}: \; A_2 = \frac{M_u - M_{lim}}{f_{sc} (d - d_2)}, \quad A_1 = \frac{C + A_2 f_{sc}}{0.87 f_{yk}}",
            r"A_{min} = \frac{0.85 b_w d}{f_{yk}}, \quad A_{max} = 0.04 b_w D",
            r"D > 750 \text{ mm: } A_{side} = 0.001 b_w D",
        ],
    },
    "mechanical/R-2702": {
        "group": "concrete-shear",
        "slug": "r-2702-beam-shear-links",
        "featured_case": "R-2702-V1",
        "guidance": (
            "Use this at the section near a support. Count only the tension bars that run on past the section "
            "by at least the effective depth. Leave the links out to see how many you need. If the stress is "
            "above the largest value, only a bigger section or stronger concrete helps."
        ),
        "formulas_latex": [
            r"\tau_v = \frac{V}{b d}, \quad V = V_u - \frac{M_u \tan \beta}{d}",
            r"\tau_c = 0.85 \sqrt{0.8 f_{ck}} \, \frac{\sqrt{1 + 5 \beta_c} - 1}{6 \beta_c}, \quad \beta_c = \max \left( \frac{0.8 f_{ck}}{6.89 p_t}, \; 1 \right), \quad f_{ck} \le 40 \text{ MPa}",
            r"p_t = \frac{100 A_{st}}{b d}, \quad 0.15 \le p_t \le 3 \text{ in } \tau_c",
            r"\delta = \min \left( 1 + \frac{3 P_u}{A_g f_{ck}}, \; 1.5 \right), \quad \tau_c \rightarrow \delta \tau_c",
            r"V_c = \tau_c b d, \quad V_s = \frac{0.87 f_{yv} A_{sv} d (\sin \alpha + \cos \alpha)}{s_v}",
            r"V_b = \min(0.87 f_{yb} A_b \sin \alpha_b, \; V_s)",
            r"V_R = \min(V_c + V_s + V_b, \; \tau_{max} b d), \quad \eta = \frac{V}{V_R}",
            r"a_{req} = \frac{V - V_c - V_b}{0.87 f_{yv} d (\sin \alpha + \cos \alpha)}, \quad \tau_v \ge \frac{\tau_c}{2}: \; a_{req} \ge a_{min}, \quad V_b \le \frac{V - V_c}{2}",
            r"a_{min} = \frac{0.4 b}{0.87 f_{yv}}, \quad f_{yv}, f_{yb} \le 415 \text{ MPa}",
            r"s_{max} = \min(0.75 d, \; 300 \text{ mm}), \quad 45^\circ: \; \min(d, \; 300 \text{ mm})",
        ],
    },
    "mechanical/R-2703": {
        "group": "concrete-torsion",
        "slug": "r-2703-equivalent-shear-moment",
        "featured_case": "R-2703-V1",
        "guidance": (
            "Use this for edge beams and for beams that carry a balcony. The code turns the torsion into more "
            "shear and more bending, so you need no separate torsion bars. Place bars in all four corners, "
            "and use closed links. If the opposite moment is above zero, the other face needs its own bars."
        ),
        "formulas_latex": [
            r"V_e = V_u + 1.6 \frac{T_u}{b}, \quad \tau_{ve} = \frac{V_e}{b d} \le \tau_{max}",
            r"M_t = \frac{T_u (1 + D / b)}{1.7}",
            r"M_{e1} = M_u + M_t",
            r"M_t > M_u: \; M_{e2} = M_t - M_u",
            r"\tau_{ve} > \tau_c: \; a_{req} = \frac{T_u}{b_1 d_1 (0.87 f_{yv})} + \frac{V_u}{2.5 d_1 (0.87 f_{yv})}",
            r"a_{req} \ge \frac{(\tau_{ve} - \tau_c) b}{0.87 f_{yv}}, \quad a_{req} \ge \frac{0.4 b}{0.87 f_{yv}}",
            r"\tau_{ve} \le \tau_c: \; a_{req} = \frac{0.4 b}{0.87 f_{yv}}",
            r"f_{yv} \le 415 \text{ MPa}, \quad \eta = \frac{a_{req} s_v}{A_{sv}}",
            r"s_{max} = \min \left( x_1, \; \frac{x_1 + y_1}{4}, \; 300 \text{ mm} \right), \quad x_1: \text{ short side of the link}",
            r"A_1 = \frac{M_{e1}}{0.87 f_{yk} (d - 0.42 x_u)} \ge \frac{0.85 b d}{f_{yk}}, \quad M_{e1} = 0.36 f_{ck} b x_u (d - 0.42 x_u)",
            r"M_{lim} = 0.36 f_{ck} b k d^2 (1 - 0.42 k), \quad k = \frac{0.0035}{0.0055 + 0.87 f_{yk} / E_s}",
            r"D \text{ or } b > 450 \text{ mm: } A_{side} = 0.001 b D",
            r"\tau_c = 0.85 \sqrt{0.8 f_{ck}} \, \frac{\sqrt{1 + 5 \beta_c} - 1}{6 \beta_c}, \quad \beta_c = \max \left( \frac{0.8 f_{ck}}{6.89 p_t}, \; 1 \right), \quad f_{ck} \le 40 \text{ MPa}, \quad p_t = \frac{100 A_{st}}{b d}",
        ],
    },
    "mechanical/R-2704": {
        "group": "concrete-cracks",
        "slug": "r-2704-span-depth-deflection",
        "featured_case": "R-2704-V1",
        "guidance": (
            "Use the ratio first: it is quick and needs only the size and the steel. If the ratio is too "
            "high, enter the moments at service load and check the deflection itself. Creep and shrinkage "
            "often make more than half of it. A continuous beam needs its own factor for the shape of the "
            "load."
        ),
        "formulas_latex": [
            r"\lambda_{max} = \lambda_0 k_t k_c k_f, \quad l > 10 \text{ m: } \times \frac{10 \text{ m}}{l}, \quad \lambda_0 = 7, \; 20, \; 26",
            r"\lambda = \frac{l}{d}, \quad \eta = \frac{\lambda}{\lambda_{max}}, \quad d_{min} = \frac{l}{\lambda_{max}}",
            r"k_t = \frac{1}{0.225 + 0.00322 f_s + 0.625 \log_{10} p_t} \le 2, \quad f_s = 0.58 f_{yk} \frac{A_{req}}{A_{st}}",
            r"k_c = 1 + \frac{p_c}{3 + p_c} \le 1.5",
            r"k_f = 0.8 \text{ for } \frac{b_w}{b_f} \le 0.3, \text{ then in a line to } 1.0 \text{ for } b_w = b_f",
            r"p_t = \frac{100 A_{st}}{b_f d}, \quad p_c = \frac{100 A_{sc}}{b_f d}",
            r"a = a_s + a_{cs} + a_{cc}, \quad a_{max} = \frac{l}{250}",
            r"a_2 = a - a_p, \quad a_{2max} = \min \left( \frac{l}{350}, \; 20 \text{ mm} \right)",
            r"a_s = \frac{K M l^2}{E_c I_{eff}}, \quad E_c = 5000 \sqrt{f_{ck}}",
            r"I_{eff} = \frac{I_r}{1.2 - \frac{M_r}{M} \cdot \frac{z}{d} \left( 1 - \frac{x}{d} \right) \frac{b_w}{b_f}}, \quad I_r \le I_{eff} \le I_{gr}, \quad z = d - \frac{x}{3}",
            r"M_r = 0.7 \sqrt{f_{ck}} \, \frac{I_{gr}}{y_t}",
            r"a_{cs} = k_3 k_4 \varepsilon_{cs} \frac{l^2}{D}, \quad k_3 = 0.5, \; 0.125, \; 0.086, \; 0.063",
            r"k_4 = 0.72 \frac{p_t - p_c}{\sqrt{p_t}} \; (0.25 \le p_t - p_c < 1), \quad 0.65 \frac{p_t - p_c}{\sqrt{p_t}} \; (p_t - p_c \ge 1), \quad k_4 \le 1",
            r"a_{cc} = a_{pc} - a_p \text{ from } M_p, \quad a_{pc} \text{ with } \frac{E_c}{1 + \theta}",
        ],
    },
    "mechanical/R-2705": {
        "group": "concrete-cracks",
        "slug": "r-2705-is456-crack-width",
        "featured_case": "R-2705-V1",
        "guidance": (
            "Use this when the simple rules for bar spacing are not enough, for example in wet places. Enter "
            "the moment in normal use, not the design moment. Cracks are widest far away from the bars."
        ),
        "formulas_latex": [
            r"w = \frac{3 a_{cr} \varepsilon_m}{1 + \dfrac{2 (a_{cr} - C_{min})}{h - x}}",
            r"\varepsilon_m = \varepsilon_1 - \frac{b (h - x)(a - x)}{3 E_s A_s (d - x)}, \quad \varepsilon_1 = \frac{f_s}{E_s} \cdot \frac{a - x}{d - x}",
            r"\frac{b x^2}{2} = m A_s (d - x), \quad I = \frac{b x^3}{3} + m A_s (d - x)^2, \quad f_s = \frac{m M (d - x)}{I}, \quad m = \frac{E_s}{E_c}",
            r"\text{Bottom and corner: } a = h",
            r"a_b = \sqrt{\left( \frac{s}{2} \right)^2 + (h - d)^2} - \frac{\phi}{2}",
            r"a_c = \sqrt{\left( c_s + \frac{\phi}{2} \right)^2 + (h - d)^2} - \frac{\phi}{2}",
            r"w_{lim} = 0.3, \; 0.2 \text{ or } 0.1 \text{ mm}",
        ],
    },
    "mechanical/R-2706": {
        "group": "concrete-bending",
        "slug": "r-2706-is456-deep-beam",
        "featured_case": "R-2706-V1",
        "guidance": (
            "Use this for walls that span like a beam and for very high transfer beams. Such a beam has a "
            "shorter lever arm than its height suggests. Spread the bars over the zones that the results "
            "give."
        ),
        "formulas_latex": [
            r"l = \min (l_c, \; 1.15 l_n), \quad \lambda = \frac{l}{D}",
            r"\text{Simple: } z = 0.2 (l + 2 D) \text{ for } 1 \le \lambda < 2, \quad z = 0.6 l \text{ for } \lambda < 1",
            r"\text{Continuous: } z = 0.2 (l + 1.5 D) \text{ for } 1 \le \lambda < 2.5, \quad z = 0.5 l \text{ for } \lambda < 1",
            r"A_b = \frac{M_u}{0.87 f_y z}, \quad A_t = \frac{M_s}{0.87 f_y z}, \quad h_b = 0.25 D - 0.05 l",
            r"p_u = 0.5 \left( \frac{l_n}{D} - 0.5 \right), \quad A_u = p_u A_t, \quad h_u = 0.2 D, \quad A_m = A_t - A_u, \quad h_m = 0.6 D",
            r"l_n < D: \; h_s = 0.8 D",
            r"a_h = \frac{w_h}{0.87 f_y}",
            r"a_v = 0.0012 b, \; a_l = 0.0020 b \text{ (thin ribbed bars)}, \quad a_v = 0.0015 b, \; a_l = 0.0025 b \text{ (others)}",
        ],
    },
    "mechanical/R-2707": {
        "group": "concrete-bending",
        "slug": "r-2707-is456-bar-curtailment",
        "featured_case": "R-2707-V1",
        "guidance": (
            "Use this to find where beam bars may end. It also tells how far they must run into the support. "
            "At a simple support and at a point of zero moment, thick bars can be too long to anchor."
        ),
        "formulas_latex": [
            r"L_d = \frac{0.87 f_y \phi}{4 \tau_{bd}}",
            r"\tau_{bd} = 1.2, \; 1.4, \; 1.5, \; 1.7, \; 1.9 \text{ MPa for M20 to M40}, \quad \times 1.6 \text{ for ribbed bars}",
            r"e = \max (d, \; 12 \phi), \quad e_n = \max \left( d, \; 12 \phi, \; \frac{l_n}{16} \right)",
            r"p_s = \frac{1}{3} \text{ (simple)}, \; \frac{1}{4} \text{ (continuous)}, \quad e_s = \frac{L_d}{3}",
            r"L_d \le L_r = \frac{M_1}{V} + L_o, \quad \text{or } \frac{1.3 M_1}{V} + L_o \text{ with pressed ends}",
            r"\text{At a point of zero moment: } L_o \le \max (d, \; 12 \phi)",
            r"s_{max} = \frac{d A_s}{8 A_c}, \quad a_x = \frac{0.4 b}{f_{yv}}",
        ],
    },
    "mechanical/R-2801": {
        "group": "concrete-seismic",
        "slug": "r-2801-seismic-beam-force",
        "featured_case": "R-2801-V1",
        "guidance": (
            "Use this first for a frame beam in a region with earthquakes. A beam that bends takes up a lot "
            "of energy; one that shears off falls down. So the code raises the shear force above the one that "
            "belongs to the bending moments. Then size the stirrups with mechanical/R-2802 and "
            "mechanical/R-2803."
        ),
        "formulas_latex": [
            r"V_b = V_M + V_{Gb}, \quad V_M = \eta_v \frac{M_s}{l_n}",
            r"\eta_v = 1.3, \; 1.2, \; 1.1 \text{ for grades one, two, three}",
            r"M_s = \max(|M_{lt} + M_{rb}|, |M_{lb} + M_{rt}|); \quad \text{grade one with both tops in tension: the smaller moment counts as } 0",
            r"\text{grade one in a frame structure or at intensity 9: } \eta_v = 1.1 \text{ with } M = \frac{f_{yk} A_s (h_0 - a'_s)}{\gamma_{RE}}, \; \gamma_{RE} = 0.75, \text{ for each end}",
            r"\text{grade four: } V_b = V_E",
        ],
    },
    "mechanical/R-2802": {
        "group": "concrete-seismic",
        "slug": "r-2802-seismic-beam-shear",
        "featured_case": "R-2802-V1",
        "guidance": (
            "Use this for the stirrups of a frame beam under a load combination with an earthquake. The "
            "concrete keeps only a part of its share, because cracks open in both directions. Take the shear "
            "force from mechanical/R-2801, and compare the spacing with the rules for the ends in "
            "mechanical/R-2803."
        ),
        "formulas_latex": [
            r"V_u = \min(V_c + V_s, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"V_c = \frac{0.6 \alpha_{cv} f_t b h_0}{\gamma_{RE}}, \quad \alpha_{cv} = 0.7; \quad \text{concentrated loads: } \frac{1.75}{\lambda + 1}, \; \lambda = \frac{a}{h_0}, \; 1.5 \le \lambda \le 3",
            r"V_s = \frac{f_{yv}}{\gamma_{RE}} \frac{A_{sv}}{s} h_0, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"V_{max} = \frac{k_s \beta_c f_c b h_0}{\gamma_{RE}}, \quad k_s = 0.20 \text{ for } r_l > 2.5, \text{ else } 0.15, \quad r_l = \frac{l_n}{h}",
            r"a_n = \frac{\gamma_{RE} V - 0.6 \alpha_{cv} f_t b h_0}{f_{yv} h_0}, \quad s_{max} = \frac{A_{sv}}{a_n}",
            r"\gamma_{RE} = 0.85",
        ],
    },
    "mechanical/R-2803": {
        "group": "concrete-seismic",
        "slug": "r-2803-seismic-beam-ends",
        "featured_case": "R-2803-V1",
        "guidance": (
            "Use this once the bars of a frame beam are chosen. In a strong earthquake the ends of the beam "
            "yield again and again. Dense stirrups hold the concrete together there, and bars at the bottom "
            "keep the compressed zone small. Each rule that is not met gives its own warning."
        ),
        "formulas_latex": [
            r"\xi = \frac{f_y (A_s - A'_s)}{\alpha_1 f_c b h_0}; \quad \xi_{lim} = 0.25 \text{ for grade one}, \; 0.35 \text{ for two and three}",
            r"\rho = \frac{A_s}{b h_0} \le 2.5 \, \%, \quad A_{min} = \max \left( p, k \frac{f_t}{f_y} \right) \% \cdot b h, \quad (p, k) = (0.40, 80), (0.30, 65), (0.25, 55), (0.25, 55)",
            r"r_b = \frac{A'_s}{A_s}, \quad r_{min} = 0.5 \text{ for grade one}, \; 0.3 \text{ for two and three}",
            r"l_d = \max(k_h h, 500 \text{ mm}), \quad k_h = 2 \text{ for grade one, else } 1.5",
            r"s_{max} = \min \left( \frac{h}{4}, k_d d, s_1 \right), \quad k_d = 6 \text{ for grade one, else } 8, \quad s_1 = 100, 100, 150, 150 \text{ mm}",
            r"d_{min} = 10, 8, 8, 6 \text{ mm}; \quad 2 \text{ mm more for } \rho > 2 \, \%",
            r"\rho_{svm} = k_v \frac{f_t}{f_{yv}}, \quad k_v = 0.30, 0.28, 0.26, 0.26; \quad \rho_{sv} = \frac{n \pi d_v^2}{4 b s}",
            r"s_o = \min \left( 2 \min(s, s_{max}), \frac{n \pi d_v^2}{4 \rho_{svm} b} \right)",
            r"s_{bm} = \max(200 \text{ mm}, 20 d_v), \quad 250 \text{ mm for grades two and three}, \quad 300 \text{ mm at most}",
            r"A_t = \max \left( 2 \text{ bars of } 14 \text{ mm}, \frac{\max(A_s, A'_s)}{4} \right) \text{ for grades one and two}, \quad 2 \text{ bars of } 12 \text{ mm for three and four}",
        ],
    },
    "mechanical/R-2804": {
        "group": "concrete-seismic",
        "slug": "r-2804-special-grade-beam",
        "featured_case": "R-2804-V1",
        "guidance": (
            "Use this for frame beams of very tall buildings where JGJ 3 asks for the special seismic grade. "
            "It raises the shear force and the stirrups of grade one."
        ),
        "formulas_latex": [
            r"V_b = \eta_{vb}\,\frac{M_s}{l_n} + V_{Gb}, \quad \eta_{vb} = 1.2 \cdot 1.3 = 1.56",
            r"V_{ua} = 1.1\,\frac{M_{ua}}{l_n} + V_{Gb} \text{ too, if strict; the larger counts}",
            r"\rho_{min} = 1.1 \cdot 0.30\,\frac{f_t}{f_{yv}}",
            r"s_{max} = \min\left(\frac{h}{4},\; 6d,\; 100 \text{ mm},\; \frac{n \pi d_v^2}{4 \rho_{min} b}\right)",
            r"l_d = \max(2h,\; 500 \text{ mm}), \quad d_{min} = 10 \text{ mm}, \; 12 \text{ mm for } \rho > 2\,\%",
        ],
    },
    "mechanical/R-2805": {
        "group": "concrete-seismic",
        "slug": "r-2805-beam-hinge-shear",
        "featured_case": "R-2805-V1",
        "guidance": (
            "Use this for beams of frames that have to survive an earthquake. The shear force comes from the "
            "strength of the beam itself, not from the analysis. So use the bars that you really put in, with "
            "the slab bars. More bending steel than needed also means more shear. A negative value means that "
            "the force changes its direction."
        ),
        "formulas_latex": [
            r"V_g = \frac{w l_{cl}}{2}",
            r"V_{max1} = V_g + \gamma_{Rd} \frac{\rho_1 M_{t1} + \rho_2 M_{b2}}{l_{cl}}",
            r"V_{min1} = V_g - \gamma_{Rd} \frac{\rho_1 M_{b1} + \rho_2 M_{t2}}{l_{cl}}",
            r"V_{max2} = V_g + \gamma_{Rd} \frac{\rho_1 M_{b1} + \rho_2 M_{t2}}{l_{cl}}",
            r"V_{min2} = V_g - \gamma_{Rd} \frac{\rho_1 M_{t1} + \rho_2 M_{b2}}{l_{cl}}",
            r"\rho_1 = \min(1, r_1), \quad \rho_2 = \min(1, r_2), \quad \gamma_{Rd} = 1.0 \text{ (DCM)}, \; 1.2 \text{ (DCH)}",
            r"\zeta_1 = \frac{V_{min1}}{V_{max1}}, \quad \zeta_2 = \frac{V_{min2}}{V_{max2}}",
            r"\text{DCH, } \zeta < -0.5: \; V_s = (2 + \zeta) f_{ctd} b_w d, \quad f_{ctd} = \frac{0.7 f_{ctm}}{1.5}",
            r"V > V_s: \; A_{s1} = \frac{0.5 V}{2 f_{yd} \sin 45^\circ}, \quad V = \max(V_{max}, -V_{min}), \quad f_{yd} = \frac{f_{yk}}{1.15}",
        ],
    },
    "mechanical/R-2806": {
        "group": "concrete-seismic",
        "slug": "r-2806-beam-end-zones",
        "featured_case": "R-2806-V1",
        "guidance": (
            "Use this for the ends of frame beams in an earthquake zone, where plastic hinges form. Too much "
            "steel on the pulled side makes the hinge brittle. If the limit is not kept, add bars on the "
            "pressed side or make the beam deeper. Place the first hoop at most 50 mm from the column."
        ),
        "formulas_latex": [
            r"\rho = \frac{A_s}{b d}, \quad \rho_2 = \frac{A_{s2}}{b d}",
            r"\rho_{max} = \rho_2 + \frac{0.0018}{\mu_\varphi \varepsilon_{syd}} \cdot \frac{f_{cd}}{f_{yd}}, \quad A_{max} = \rho_{max} b d, \quad \eta = \frac{\rho}{\rho_{max}}",
            r"T_1 \ge T_C: \; \mu_\varphi = 2 q_o - 1, \quad T_1 < T_C: \; \mu_\varphi = 1 + 2 (q_o - 1) \frac{T_C}{T_1}, \quad \text{class B: } 1.5 \mu_\varphi",
            r"\varepsilon_{syd} = \frac{f_{yd}}{E_s}, \quad f_{yd} = \frac{f_{yk}}{1.15}, \quad E_s = 200000 \text{ MPa}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"\rho_{min} = 0.5 \frac{f_{ctm}}{f_{yk}}, \quad A_{min} = \rho_{min} b d",
            r"A_{half} = 0.5 A_s + A_n",
            r"l_{cr} = h_w \text{ (DCM)}, \quad 1.5 h_w \text{ (DCH)}",
            r"\text{DCM: } s_{max} = \min \left( \frac{h_w}{4}, 24 d_{bw}, 225 \text{ mm}, 8 d_{bL} \right), \quad \text{DCH: } \min \left( \frac{h_w}{4}, 24 d_{bw}, 175 \text{ mm}, 6 d_{bL} \right)",
        ],
    },
    "mechanical/R-2807": {
        "group": "concrete-seismic",
        "slug": "r-2807-ductile-beam",
        "featured_case": "R-2807-V1",
        "guidance": (
            "Use this for beams of frames that resist earthquakes. Design the beam for bending first, then "
            "enter the moment strengths at both ends here. The shear force comes from these strengths and not "
            "from the analysis, so extra bars at the supports also ask for more links."
        ),
        "formulas_latex": [
            r"V_g = \frac{w L}{2}",
            r"V_1 = \max \left[ \left| V_g + \frac{1.4 (M_{h1} + M_{s2})}{L} \right|, \; \left| V_g - \frac{1.4 (M_{s1} + M_{h2})}{L} \right| \right]",
            r"V_2 = \max \left[ \left| V_g + \frac{1.4 (M_{s1} + M_{h2})}{L} \right|, \; \left| V_g - \frac{1.4 (M_{h1} + M_{s2})}{L} \right| \right]",
            r"V_u = \max(V_1, V_2, V_a), \quad \tau_v = \frac{V_u}{b d}",
            r"a_{req} = \frac{V_u}{0.87 f_{yv} d}, \quad s_V = \frac{0.87 f_{yv} A_{sv} d}{V_u}, \quad f_{yv} \le 415 \text{ MPa}",
            r"s_1 = \min \left( \frac{d}{4}, \; 8 d_b, \; 100 \text{ mm} \right), \quad l_1 = 2 d, \quad s_2 = \frac{d}{2}",
            r"s_e = \min(s_V, s_1)",
            r"A_{min} = 0.24 \frac{\sqrt{f_{ck}}}{f_{yk}} b d, \quad A_{max} = 0.025 b d",
            r"A_{b1} = \max \left( \frac{A_t}{2}, A_{min} \right), \quad A_{b2} = \max \left( \frac{A_t}{4}, A_{min} \right)",
        ],
    },
    "mechanical/R-2808": {
        "group": "concrete-seismic",
        "slug": "r-2808-aci-special-frame-beam",
        "featured_case": "R-2808-V1",
        "guidance": (
            "Use this for a beam of a frame that must bend back and forth in a strong earthquake. The shear "
            "comes from bars that pull with 1.25 times their yield strength at both ends. This is the 1995 "
            "edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"M_{pr} = 1.25 A_s f_{yk}\left(d - \frac{1.25 A_s f_{yk}}{1.7 f_{ck} b_w}\right)",
            r"V_p = \frac{M_{pr1} + M_{pr2}}{l_n}, \quad V_e = V_p + \frac{w_u l_n}{2}",
            r"\varphi V_n = \varphi V_c + \frac{0.85 A_v f_{yv} d}{s}, \quad \varphi V_c = 0.85 \cdot 2\sqrt{f_{ck}}\, b_w d \text{ (psi)}",
            r"\varphi V_c = 0 \text{ for } V_p \ge \frac{V_e}{2} \text{ and } P_u < \frac{b_w h f_{ck}}{20}",
            r"\varphi M_n = 0.90 A_s f_{yk}\left(d - \frac{A_s f_{yk}}{1.7 f_{ck} b_w}\right), \quad \varphi M_{n2} \ge \frac{\varphi M_{n1}}{2}",
            r"A_{min} = \frac{\max(3\sqrt{f_{ck}},\; 200)\, b_w d}{f_{yk}} \text{ (psi)}, \quad A_{max} = 0.025 b_w d",
            r"s_{max} = \min\left(\frac{d}{4},\; 8 d_b,\; 24 d_h,\; 12 \text{ in}\right), \quad l_h = 2h, \quad s_m = \frac{d}{2}",
        ],
    },
    "mechanical/R-2902": {
        "group": "concrete-seismic",
        "slug": "r-2902-wide-flat-beam",
        "featured_case": "R-2902-V1",
        "guidance": (
            "Use this when a low storey height asks for flat beams that are wider than the columns. Most top "
            "bars must pass through the column, because the bars beside it hold less in an earthquake."
        ),
        "formulas_latex": [
            r"b_c = b_{col}, \text{ or } 0.8 b_{col} \text{ for a round column}",
            r"b_{max} = \min (2 b_c, \; b_c + h_b), \quad \eta_b = \frac{b_b}{b_{max}}",
            r"h_{min} = 16 d, \quad \eta_h = \frac{h_{min}}{h_b}",
            r"A_{60} = 0.6 A_s, \quad p_1 = \frac{A_{s1}}{A_s}",
            r"b_j = \frac{b_b + b_c}{2}",
        ],
    },
    "mechanical/R-2903": {
        "group": "concrete-analysis",
        "slug": "r-2903-curved-beam",
        "featured_case": "R-2903-V1",
        "guidance": (
            "Use this for a beam that follows a round facade or a balcony. It twists even when the load sits "
            "right on its axis."
        ),
        "formulas_latex": [
            r"M(\varphi) = M_0 \cos\varphi - q R^2 (1 - \cos\varphi) - \frac{P R}{2} \sin\varphi, \quad \varphi \text{ from the middle}",
            r"T(\varphi) = M_0 \sin\varphi - q R^2 (\varphi - \sin\varphi) - \frac{P R}{2} (1 - \cos\varphi)",
            r"\int_0^{\theta_0 / 2} (M \cos\varphi + \kappa T \sin\varphi)\, d\varphi = 0 \text{ gives } M_0",
            r"\kappa = \frac{E I}{k_t G J} = \frac{2 (1 + \nu) I}{k_t J}, \quad I = \frac{b h^3}{12}",
            r"J = \beta b_1^3 h_1, \quad \beta = \frac{1}{3} \left(1 - \frac{192 b_1}{\pi^5 h_1} \sum_{n = 1, 3, 5 \ldots} \frac{1}{n^5} \tanh\frac{n \pi h_1}{2 b_1}\right), \quad b_1 \text{ the shorter side}",
            r"V = \frac{q l}{2} + \frac{P}{2}, \quad l = R \theta_0",
            r"M_s = -\left(\frac{q l^2}{12} + \frac{P l}{8}\right)",
        ],
    },
    "mechanical/R-2904": {
        "group": "concrete-torsion",
        "slug": "r-2904-canopy-beam",
        "featured_case": "R-2904-V1",
        "guidance": (
            "Use this for the beam over a door or a window that carries a canopy. The canopy twists the beam. "
            "Check the canopy with the load at the edge too, and check that the wall above holds it."
        ),
        "formulas_latex": [
            r"V = \frac{(g + q l + p) l_n}{2}, \quad M = \frac{(g + q l + p) l_n^2}{8}",
            r"T = \left[ \frac{q l (l + b)}{2} + p \left( l + \frac{b}{2} \right) \right] \frac{l_n}{2}",
            r"m_s = \frac{q l^2}{2} + p l",
            r"\eta = \frac{1}{k_s \beta_c f_c} \left( \frac{V}{b h_0} + \frac{T}{0.8 W_t} \right), \quad W_t = \frac{b^2}{6} (3 h - b)",
            r"V_0 = 0.35 f_t b h_0, \quad T_0 = 0.175 f_t W_t",
            r"M_{ov} = B \left[ q l \left( \frac{l}{2} + x_0 \right) + p (l + x_0) \right]",
            r"M_r = G_r (a_r - x_0), \quad \eta_r = \frac{M_{ov}}{M_r}",
        ],
    },
    "mechanical/R-2905": {
        "group": "concrete-bending",
        "slug": "r-2905-crane-girder",
        "featured_case": "R-2905-V1",
        "guidance": (
            "Use this for the forces in a simply supported concrete crane girder. Take the wheel load and the "
            "wheel distances from the data sheet of the crane."
        ),
        "formulas_latex": [
            r"P = \gamma_Q \psi \mu P_k, \quad H = \gamma_Q \psi H_k, \quad g = \gamma_G g_k",
            r"x_m = \frac{l}{2} - \frac{n P e_n}{2 n P + g l}",
            r"M_c = n P (l - x_m - e_n) \frac{x_m}{l} - P \Sigma a_i",
            r"M = M_c + \frac{g x_m (l - x_m)}{2}",
            r"\Sigma y = \Sigma \left(1 - \frac{s_i}{l}\right)",
            r"V = P \Sigma y + \frac{g l}{2}, \quad V_y = H \Sigma y",
            r"M_y = \frac{M_c H}{P}",
            r"T = (P e + H h_r) \Sigma y",
            r"R_k = \psi P_k \Sigma y",
        ],
    },
    "mechanical/R-2906": {
        "group": "concrete-bending",
        "slug": "r-2906-tee-beam-fatigue",
        "featured_case": "R-2906-V1",
        "guidance": (
            "Use this for crane beams and other beams whose load comes and goes many times. Steel and "
            "concrete then fail at a lower stress than under a steady load. Enter the largest and the "
            "smallest moment of the same section."
        ),
        "formulas_latex": [
            r"\alpha_E = \frac{E_s}{E_{cf}}",
            r"\frac{b'_f x_0^2}{2} - \frac{(b'_f - b)(x_0 - h'_f)^2}{2} + \alpha_E A'_s (x_0 - a'_s) = \alpha_E A_s (h_0 - x_0)",
            r"I_0 = \frac{b'_f x_0^3}{3} - \frac{(b'_f - b)(x_0 - h'_f)^3}{3} + \alpha_E A'_s (x_0 - a'_s)^2 + \alpha_E A_s (h_0 - x_0)^2",
            r"\sigma_{cc} = \frac{M_{max} x_0}{I_0} \le f_{cf}",
            r"\Delta \sigma_s = \frac{\alpha_E (M_{max} - M_{min})(h_{0i} - x_0)}{I_0} \le \Delta f_y",
            r"z_0 = \frac{I_0}{\alpha_E A_s (h_0 - x_0)}, \quad \tau = \frac{V_{max}}{b z_0}",
            r"\tau > 0.6 f_{tf}: \; \Delta \sigma_{sv} = \frac{(\Delta V - 0.1 \eta_V f_{tf} b h_0) s}{A_{sv} z_0}, \quad \Delta V = V_{max} - V_{min}, \quad \eta_V = \frac{\Delta V}{V_{max}}",
        ],
    },
    "mechanical/R-2907": {
        "group": "concrete-bending",
        "slug": "r-2907-eurocode-fatigue",
        "featured_case": "R-2907-V1",
        "guidance": (
            "Use this for crane beams, bridges and machine bases. Many load cycles can break a bar at a "
            "stress far below its strength. Welds and couplers make the bars much weaker against this."
        ),
        "formulas_latex": [
            r"\Delta \sigma_{Rsk} = \Delta \sigma_N \zeta \left( \frac{N_k}{N} \right)^{1/k}",
            r"\text{Straight, bent: } \Delta \sigma_N = 162.5 \text{ MPa}, \; N_k = 10^6, \; k = 5 \; (N \le N_k), \; 9 \; (N > N_k)",
            r"\text{Welded: } 58.5 \text{ MPa}, \; \text{couplers: } 35 \text{ MPa}, \quad N_k = 10^7, \; k = 3 \text{ and } 5",
            r"\text{Bent bars: } \zeta = 0.35 + 0.026 D_{\phi} \le 1",
            r"\gamma_{Ff} \Delta \sigma_s \le \Delta \sigma_{lim} = \frac{\min (\Delta \sigma_{Rsk}, \; f_{yk})}{\gamma_{Sf}}",
            r"f_{cdfat} = 0.85 \beta_{cc} f_{cd} \left( 1 - \frac{f_{ck}}{250} \right), \quad \beta_{cc} = \exp \left[ s \left( 1 - \sqrt{\frac{28}{t_0}} \right) \right]",
            r"E_{max} = \frac{\sigma_{cmax}}{f_{cdfat}} \le E_{lim} = 0.5 + \frac{0.45 \sigma_{cmin}}{f_{cdfat}}",
            r"E_{eq} = E_{max} + 0.43 \sqrt{1 - \frac{\sigma_{cmin}}{\sigma_{cmax}}} \le 1",
        ],
    },
    "mechanical/R-3001": {
        "group": "concrete-slabs",
        "slug": "r-3001-slab-thickness",
        "featured_case": "R-3001-V1",
        "guidance": (
            "Use this at the very start, to pick a thickness for a floor. A slab that is held on all four "
            "sides and is not too long carries its load both ways and can be thinner. Then find the moments, "
            "for example with mechanical/R-3102, and the bars with mechanical/R-3002."
        ),
        "formulas_latex": [
            r"h_{min} = \max(h_1, h_2), \quad h_1 = \frac{l_1}{k_l}, \quad r_h = \frac{l_1}{h}",
            r"k_l = 30 \text{ one way}, \; 40 \text{ two ways}, \; 35 \text{ for a flat slab with column heads}, \; 30 \text{ without; a flat slab uses the longer span}",
            r"r_s = \frac{l_2}{l_1}; \quad r_s \le 2: \text{ two ways}, \quad 2 < r_s < 3: \text{ better two ways}, \quad r_s \ge 3: \text{ one way}",
            r"h_2 = 80 \text{ mm floor}, \; 100 \text{ mm roof}, \; 150 \text{ mm flat slab}, \; 200 \text{ mm hollow}; \quad \text{cantilever } 80 \text{ mm up to } 0.5 \text{ m}, \; 100 \text{ mm up to } 1 \text{ m}",
        ],
    },
    "mechanical/R-3002": {
        "group": "concrete-slabs",
        "slug": "r-3002-slab-bars",
        "featured_case": "R-3002-V1",
        "guidance": (
            "Use this to turn the moment of a slab into bars and spacings. Most slabs carry little load, and "
            "then the least steel governs. The thinner bars across spread point loads and hold the main bars "
            "in place. The bars against shrinkage belong on faces that have no other bars."
        ),
        "formulas_latex": [
            r"a_m = \frac{\alpha_1 f_c x}{f_y}, \quad x = h_0 \left( 1 - \sqrt{1 - \frac{2 m}{\alpha_1 f_c h_0^2}} \right) \le \xi_b h_0",
            r"a_{min} = \max \left( 0.20 \, \%, \; 45 \frac{f_t}{f_y} \, \% \right) h, \quad 0.15 \, \% \text{ in place of } 0.20 \, \% \text{ with HRB500 on beams or walls}",
            r"a_n = \max(a_m, a_{min}), \quad a_s = \frac{\pi d^2}{4 s}",
            r"s_{max} = \min \left( \frac{\pi d^2}{4 a_n}, s_1 \right), \quad s_1 = 200 \text{ mm for } h \le 150 \text{ mm, else } \min(1.5 h, 250 \text{ mm})",
            r"a_d = \max(0.15 a_s, 0.15 \, \% \cdot h), \quad s_d = \min \left( \frac{\pi d_c^2}{4 a_d}, 250 \text{ mm} \right), \quad 200 \text{ mm with large point loads}",
            r"a_e = \max \left( \frac{a_s}{3}, \text{ bars of } 8 \text{ mm at } 200 \text{ mm} \right)",
            r"a_t = 0.10 \, \% \cdot h, \quad s_t = \min \left( \frac{\pi d_c^2}{4 a_t}, 200 \text{ mm} \right)",
        ],
    },
    "mechanical/R-3003": {
        "group": "concrete-slabs",
        "slug": "r-3003-slab-edge-top-bars",
        "featured_case": "R-3003-V1",
        "guidance": (
            "Use this for the short top bars along the edges of slabs. The edge beam holds the slab a little, "
            "although the design leaves this out. Without top bars a crack opens along the beam."
        ),
        "formulas_latex": [
            r"a_{st} = \max \left( \frac{a_{sb}}{3}, \; \frac{a_{sm}}{3}, \; 251 \text{ mm}^2/\text{m} \right)",
            r"251 \text{ mm}^2/\text{m} = \text{bars of 8 mm every 200 mm}",
            r"s = \frac{\pi d^2 / 4}{a_{st}} \le 200 \text{ mm}",
            r"l_e = \frac{l_0}{4} \text{ beside concrete}, \quad \frac{l_0}{7} \text{ in a masonry wall}",
            r"a_{sg} = \frac{\pi d^2 / 4}{s_g}, \quad \eta = \frac{a_{st}}{a_{sg}}",
        ],
    },
    "mechanical/R-3004": {
        "group": "concrete-slabs",
        "slug": "r-3004-concentrated-load-width",
        "featured_case": "R-3004-V1",
        "guidance": (
            "Use this for a wheel, a post or a wall end that stands on a solid slab to the Indian code. It "
            "tells you how wide a strip of the slab works, and the bending moment for one metre of this "
            "strip."
        ),
        "formulas_latex": [
            r"b_0 = k x \left( 1 - \frac{x}{l_{ef}} \right) + a, \quad k \text{ from Table 14 for } r = \frac{l_w}{l_{ef}}",
            r"b_0 = 1.2 x + a \quad \text{(cantilever)}",
            r"b_{ef} = \min (b_0, l_w), \quad b_{ef} = \min \left( b_0, \frac{l_w}{3} \right) \text{ (cantilever)}",
            r"b_{ef} \le \frac{b_0}{2} + d_e \quad \text{(near a free edge)}",
            r"M = P x \left( 1 - \frac{x}{l_{ef}} \right) \text{ (simple slab)}, \quad M = P x \text{ (cantilever)}",
            r"m = \frac{M}{b_{ef}}",
        ],
    },
    "mechanical/R-3005": {
        "group": "concrete-slabs",
        "slug": "r-3005-slab-minimum-steel",
        "featured_case": "R-3005-V1",
        "guidance": (
            "Use this after you know the bending steel of a slab. It shows whether the rules ask for more "
            "steel or closer bars than the moment does. In the zones of the largest moments the bars must "
            "stand closer."
        ),
        "formulas_latex": [
            r"a_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, \; 0.0013 \right) d",
            r"a_{max} = 0.04 h",
            r"a_n = \max (a_m, \; a_{min}), \quad a_s = \frac{\pi \varphi^2}{4 s}",
            r"s_{max} = \min (3 h, \; 400 \text{ mm}), \quad \text{in peak zones } \min (2 h, \; 250 \text{ mm})",
            r"s_n = \min \left( \frac{\pi \varphi^2}{4 a_n}, \; s_{max} \right)",
            r"a_c = 0.2 a_s, \quad s_c = \min \left( \frac{\pi \varphi_c^2}{4 a_c}, \; 3.5 h, \; 450 \text{ mm} \right)",
            r"a_{su} = 0.5 a_m",
            r"a_e = \max (0.15 a_m, \; a_{min}), \quad a_i = \max (0.25 a_m, \; a_{min}), \quad l_e = 0.2 l",
        ],
    },
    "mechanical/R-3006": {
        "group": "concrete-slabs",
        "slug": "r-3006-aci-one-way-slab",
        "featured_case": "R-3006-V1",
        "guidance": (
            "Use this for a first thickness of a one-way slab or a beam. If it is at least this thick and "
            "carries no partitions that crack easily, you need no deflection calculation. This is the 1995 "
            "edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"h_{min} = \frac{l}{k} k_s k_w",
            r"\text{Slab: } k = 20, 24, 28, 10; \quad \text{beam: } k = 16, 18.5, 21, 8 \quad \text{(simple, one end, both ends, cantilever)}",
            r"k_s = 0.4 + \frac{f_{yk}}{100000} \text{ in psi}, \quad 1 \text{ for } 60000 \text{ psi}",
            r"k_w = 1.65 - 0.005 w_c \ge 1.09, \quad w_c \text{ in lb/ft}^3",
            r"A_t = \rho_t h, \quad s_t = 5 h \le 18 \text{ in}",
            r"\rho_t = 0.0020 \text{ below } 60000 \text{ psi}, \; 0.0018 \text{ at } 60000 \text{ psi}, \; \frac{0.0018 \cdot 60000}{f_{yk}} \ge 0.0014 \text{ above}",
        ],
    },
    "mechanical/R-3007": {
        "group": "concrete-slabs",
        "slug": "r-3007-welded-mesh-slab",
        "featured_case": "R-3007-V1",
        "guidance": (
            "Use this for a floor slab with sheets of welded mesh. It gives the bending strength, the crack "
            "width under the lasting load, and how far two sheets must overlap."
        ),
        "formulas_latex": [
            r"f_c b x = f_y A_s, \quad x \le \xi_b h_0, \quad b = 1 \text{ m}, \quad h_0 = h - c_s - \frac{d}{2}",
            r"\xi_b = 0.36 \text{ (CRB550, CRB600H)}, \quad 0.52 \text{ (HRB400)}, \quad 0.48 \text{ (HRB500)}",
            r"M_u = f_c b x \left( h_0 - \frac{x}{2} \right)",
            r"A_{smin} = \max \left( 0.15 \%, \; 0.45 \frac{f_t}{f_y} \right) b h",
            r"w = 1.9 \psi \frac{\sigma_{sq}}{E_s} \left( 1.9 c_s + 0.08 \frac{d}{\rho_{te}} \right), \quad c_s \ge 20 \text{ mm}",
            r"\psi = 1.05 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1",
            r"\sigma_{sq} = \frac{M_q}{0.87 A_s h_0}, \quad \rho_{te} = \frac{A_s}{0.5 b h} \ge 0.01",
            r"l_{a1}, \; l_{a2} = \text{multiples of } d \text{ from Table 5.1.3} \ge 200 \text{ mm}",
            r"l_1 = 1.3 l_{a1}, \quad l_2 = 1.3 l_{a2} \ge 300 \text{ mm}, \quad \text{both } 5 d \text{ longer for } d \ge 12 \text{ mm}",
        ],
    },
    "mechanical/R-3101": {
        "group": "concrete-slabs",
        "slug": "r-3101-two-way-elastic",
        "featured_case": "R-3101-V3",
        "guidance": (
            "Use this for a slab on beams or walls along all four edges. Mark an edge as fixed where the slab "
            "runs on into the next panel. Then use the span moments for the bottom bars and the edge moments "
            "for the top bars over the supports."
        ),
        "formulas_latex": [
            r"\frac{\partial^4 w}{\partial x^4} + 2 \frac{\partial^4 w}{\partial x^2 \partial y^2} + \frac{\partial^4 w}{\partial y^4} = \frac{p}{D}, \quad D = \frac{E_c h^3}{12 (1 - \nu^2)}",
            r"m_x = -D \left( \frac{\partial^2 w}{\partial x^2} + \nu \frac{\partial^2 w}{\partial y^2} \right), \quad m_y = -D \left( \frac{\partial^2 w}{\partial y^2} + \nu \frac{\partial^2 w}{\partial x^2} \right)",
            r"\text{Simple edge: } w = 0, \; m = 0, \quad \text{fixed edge: } w = 0, \; \text{no slope}",
            r"\text{Moments at fixed edges: } p = g + q",
            r"\text{Span: } p = g + \frac{q}{2} \text{ with the real edges, plus } \frac{q}{2} \text{ with four simple edges}",
            r"m_a = \max m_x, \quad m_b = \max m_y, \quad n_w = \frac{\min (a, \; b)}{w}",
        ],
    },
    "mechanical/R-3102": {
        "group": "concrete-slabs",
        "slug": "r-3102-slab-yield-lines",
        "featured_case": "R-3102-V2",
        "guidance": (
            "Use this for a floor slab on four sides when cracks are not critical. The slab is taken at the "
            "moment it fails, when the bars along the lines yield. That needs less steel than the elastic "
            "method. Mark each edge as held where the slab runs on into the next bay."
        ),
        "formulas_latex": [
            r"m_1 = \frac{q l_1 \left( \dfrac{l_2}{2} - \dfrac{s}{6} \right)}{A \dfrac{l_2}{l_1} + \alpha B \dfrac{l_1}{s}}, \text{ largest value over } s \le l_2",
            r"A = \left( \sqrt{1 + \beta_1} + \sqrt{1 + \beta_2} \right)^2 \text{ long edges}, \quad B = \left( \sqrt{1 + \beta_3} + \sqrt{1 + \beta_4} \right)^2 \text{ short edges}, \quad \beta_i = \beta \text{ at a held edge, else } 0",
            r"s = r \left( \sqrt{1 + \frac{3 l_2}{r}} - 1 \right), \quad r = \frac{\alpha B l_1^2}{A l_2}",
            r"\text{the pattern turned by } 90^\circ \text{ is tried as well; the larger } m_1 \text{ counts}",
            r"m_2 = \alpha m_1, \quad m_{1e} = \beta m_1, \quad m_{2e} = \beta \alpha m_1",
            r"k = \frac{m_1}{q l_1^2}, \quad l_m = l_2 - s, \quad \alpha = \left( \frac{l_1}{l_2} \right)^2 \text{ if it is left out}",
        ],
    },
    "mechanical/R-3103": {
        "group": "concrete-slabs",
        "slug": "r-3103-yield-line-cases",
        "featured_case": "R-3103-V1",
        "guidance": (
            "Use this to find the load at which a slab breaks, if it has one free edge or carries one heavy "
            "single load. Keep a reserve, because yield lines give an upper limit."
        ),
        "formulas_latex": [
            r"F_u = \frac{2 \pi (m + m_s)}{1 - \frac{2 r_p}{3 r_f}}",
            r"q_1 = \min_{0 < c \le b} \frac{4 (m + m_s) \frac{b}{a} + (m + m_b) \frac{a}{c} - \frac{g a}{2}}{\frac{(b - c) a}{2} + \frac{a c}{3}}",
            r"q_2 = \min_{0 < e \le a/2} \frac{2 (m + m_s) \frac{b}{e} + \frac{2 m e + m_b a}{b} - g (a - e)}{\frac{(a - 2 e) b}{2} + \frac{2 e b}{3}}",
            r"q_u = \min (q_1, \; q_2)",
        ],
    },
    "mechanical/R-3104": {
        "group": "concrete-slabs",
        "slug": "r-3104-strip-method",
        "featured_case": "R-3104-V1",
        "guidance": (
            "Use this to choose the bars of a rectangular slab by hand. You decide which way each part of the "
            "slab carries its load. The result is safe if the slab can deform enough."
        ),
        "formulas_latex": [
            r"c = \frac{l_x}{4}, \quad b_x = l_y - 2 c, \quad b_y = l_x - 2 c",
            r"p = q, \quad c_l = \frac{l_x}{2} \quad \text{(short direction, middle)}",
            r"p = \frac{q}{2}, \quad c_l = c \quad \text{(edge strips)}",
            r"p = q, \quad c_l = c \quad \text{(long direction, middle)}",
            r"m = \frac{p c_l^2}{2} \text{ (simple)}, \quad m = \frac{p c_l^2}{2 (1 + i)} \text{ (two fixed ends)}",
            r"m = \frac{R^2}{2 p}, \quad R = p c_l - \frac{i m}{l} \quad \text{(one fixed end)}",
            r"m_s = i m",
        ],
    },
    "mechanical/R-3107": {
        "group": "concrete-slabs",
        "slug": "r-3107-slab-beam-load",
        "featured_case": "R-3107-V1",
        "guidance": (
            "Use this to get the load on the beams below a two-way slab. The load is a triangle on the short "
            "beam and a trapezoid on the long one. Most tables and programs want an even load, so the result "
            "gives the even loads with the same moment, once for held ends and once for a beam on two "
            "supports."
        ),
        "formulas_latex": [
            r"p = \frac{n q l_1}{2}, \quad a = \frac{l_1}{2 l_2}",
            r"F_1 = \frac{p l_1}{2}, \quad F_2 = p l_2 (1 - a)",
            r"p_{1e} = \frac{5}{8} p, \quad p_{2e} = (1 - 2 a^2 + a^3) p",
            r"p_{1m} = \frac{2}{3} p, \quad p_{2m} = \left( 1 - \frac{4}{3} a^2 \right) p",
            r"M_1 = \frac{p l_1^2}{12}, \quad M_2 = \frac{p l_2^2}{8} \left( 1 - \frac{4}{3} a^2 \right)",
        ],
    },
    "mechanical/R-3109": {
        "group": "concrete-slabs",
        "slug": "r-3109-two-way-slab-service",
        "featured_case": "R-3109-V1",
        "guidance": (
            "Use this after the bars of a two-way slab are chosen, to see if it stays stiff enough and if its "
            "cracks stay thin. Thin bars at a small spacing help most against wide cracks."
        ),
        "formulas_latex": [
            r"w_0 \frac{q}{D}, \; m_a, \; m_b, \; m_e \text{ from plate theory with } \nu = 0.2",
            r"\sigma = \frac{m}{0.87 h_0 A_s}",
            r"w = 1.9 \psi \frac{\sigma}{E_s} \left( 1.9 c + 0.08 \frac{d_{eq}}{\rho_{te}} \right), \quad \rho_{te} = \frac{A_s}{0.5 b h} \ge 0.01",
            r"\psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma}, \quad 0.2 \le \psi \le 1",
            r"B_s = \frac{E_s A_s h_0^2}{1.15 \psi + 0.2 + 6 \alpha_E \rho} \le \frac{E_c h^3}{12}",
            r"B = \frac{B_s}{2}, \quad D = B",
            r"f \le f_{lim} = \frac{l_0}{200}, \; \frac{l_0}{250} \text{ or } \frac{l_0}{300}",
        ],
    },
    "mechanical/R-3201": {
        "group": "concrete-slabs",
        "slug": "r-3201-flat-slab-coefficients",
        "featured_case": "R-3201-V1",
        "guidance": (
            "Use this for the first sizes of a regular floor on columns without beams. Check the rules for "
            "spans and loads first, and run it once for each direction. For other floors use the frame of "
            "R-3202."
        ),
        "formulas_latex": [
            r"q = \gamma_G g_k + \gamma_Q q_k",
            r"M = \frac{q b l_n^2}{8}",
            r"l_n = l - \frac{b_{ce}}{3} \; \text{(direction x)}, \quad l_n = l - \frac{2 b_{ce}}{3} \; \text{(direction y)}",
            r"M_1 = 0.50 M, \quad M_2 = 0.17 M, \quad M_3 = 0.18 M, \quad M_4 = 0.15 M",
            r"M_5 = 0.26 M, \quad M_6 = 0.22 M, \quad M_7 = 0.33 M, \quad M_8 = 0.04 M",
            r"\text{Shift: } 0.1 M_1 \to M_2, \quad 0.1 M_7 \to M_8",
        ],
    },
    "mechanical/R-3202": {
        "group": "concrete-slabs",
        "slug": "r-3202-flat-slab-frame",
        "featured_case": "R-3202-V1",
        "guidance": (
            "Use this for a floor on columns when the simple coefficients do not fit, for example with only "
            "two spans. Enter the stiffness share of the column from R-7301 if you want to count the twist of "
            "the slab."
        ),
        "formulas_latex": [
            r"I_s = \frac{l_2 h^3}{12}, \quad I_c = r_c \frac{c_2 c_1^3}{12}, \quad \text{columns fixed at their far ends}",
            r"\gamma_G g_k l_2 \text{ on all spans}, \quad \gamma_Q q_k l_2 \text{ in the worst places}",
            r"M_f = M - \frac{V b_r}{2} + \frac{w b_r^2}{8}",
            r"\text{Column strip: } 75 \% \text{ inner support}, \; 90 \% \text{ edge support}, \; 55 \% \text{ span}",
            r"\text{With the shift: } 67.5 \% \text{ and } 81 \% \text{ at the supports}",
            r"r_k = \frac{\sum 4 I_c / h_i}{4 I_s / l_1}",
        ],
    },
    "mechanical/R-3203": {
        "group": "concrete-slabs",
        "slug": "r-3203-flat-slab-strips",
        "featured_case": "R-3203-V1",
        "guidance": (
            "Use this after a frame analysis of a flat slab. The slab is stiffest along the columns, so the "
            "strips there take most of the moment. Put half of the top steel close to the column, where the "
            "moment is largest."
        ),
        "formulas_latex": [
            r"b_c = \frac{\min (l_1, \; l_2)}{2} \text{, or } b_d \text{ if } b_d > \frac{\min (l_1, \; l_2)}{3}, \quad b_m = l_2 - b_c",
            r"m_{cn} = \frac{p_n M_n}{b_c}, \quad m_{cp} = \frac{p_p M_p}{b_c}",
            r"m_{mn} = \frac{(1 - p_n) M_n}{b_m}, \quad m_{mp} = \frac{(1 - p_p) M_p}{b_m}",
            r"\text{Inner column: } b_0 = 0.25 l_2, \quad m_0 = \frac{0.5 M_n}{b_0}",
            r"\text{Edge column: } b_e = c_z + y, \quad \text{corner column: } b_e = z + \frac{y}{2}",
            r"M_{tm} = 0.17 b_e d^2 f_{ck}, \quad \eta = \frac{M_n}{M_{tm}}",
        ],
    },
    "mechanical/R-3204": {
        "group": "concrete-slabs",
        "slug": "r-3204-flat-slab-moments",
        "featured_case": "R-3204-V1",
        "guidance": (
            "Use this for a flat slab with at least three spans in each direction that differ little, and "
            "with an even load. Do it once for each direction. The moments are for the full width of the "
            "panel, so divide the ones of a strip by its width to choose the bars."
        ),
        "formulas_latex": [
            r"M_o = \frac{(w_d + w_l) l_2 l_n^2}{8}, \quad l_n = \max(l_1 - c, \; 0.65 l_1)",
            r"\text{Inner panel: } M_{neg} = -0.65 M_o, \quad M_{pos} = 0.35 \beta_s M_o",
            r"\text{End panel: } M_{neg} = -(0.75 - 0.10 k) M_o, \; M_{pos} = \beta_s (0.63 - 0.28 k) M_o, \; M_{ext} = -0.65 k M_o, \; k = \frac{1}{1 + 1 / \alpha_c}",
            r"M_{c1} = 0.75 M_{neg}, \quad M_{m1} = 0.25 M_{neg}, \quad M_{c2} = 0.60 M_{pos}, \quad M_{m2} = 0.40 M_{pos}",
            r"\text{The column strip takes all of } M_{ext}",
            r"\beta_s = 1 + \frac{2 - r}{4 + r} \left( 1 - \frac{\alpha_c}{\alpha_{min}} \right) \text{ for } w_l > 0.5 w_d, \; \alpha_c < \alpha_{min}, \quad r = \frac{w_d}{w_l}",
            r"M_{col} = 0.08 \frac{(w_d + 0.5 w_l) l_2 l_a^2 - w_d l_2 l_b^2}{1 + 1 / \alpha_c}",
            r"l_a, \; l_b: \text{ clear spans of the longer and the shorter of } l_1 \text{ and } l_{n2}",
            r"b_c = 0.5 \min(l_1, l_2), \quad b_m = l_2 - b_c",
        ],
    },
    "mechanical/R-3205": {
        "group": "concrete-slabs",
        "slug": "r-3205-is456-equivalent-frame",
        "featured_case": "R-3205-V1",
        "guidance": (
            "Use this for a flat slab to Indian practice where the direct method does not fit, for example "
            "with a heavy live load. It gives the moments at the faces of the columns and in the spans, split "
            "into strips."
        ),
        "formulas_latex": [
            r"I_s = \frac{l_2 D^3}{12}, \quad I_c = \frac{c_2 c_1^3}{12}",
            r"w = (w_d + w_l) l_2",
            r"w_l > 0.75 w_d: \; w = (w_d + 0.75 w_l) l_2 \text{ in patterns}",
            r"M_f = M - V a + \frac{w a^2}{2}, \quad a = \min \left( \frac{c_1}{2}, \; 0.175 l_1 \right)",
            r"M_{2c} = 0.6 M_2, \quad M_{3c} = 0.75 M_3, \quad M_{1c} = M_1 \text{ or } M_1 \frac{b_c}{l_2} \text{ if } c_2 \ge 0.75 l_2",
            r"b_c = 0.5 \min (l_1, \; l_2), \quad b_m = l_2 - b_c",
            r"M_0 = \frac{(w_d + w_l) l_2 (l_1 - 2 a)^2}{8}",
        ],
    },
    "mechanical/R-3206": {
        "group": "concrete-slabs",
        "slug": "r-3206-aci-direct-design-slab",
        "featured_case": "R-3206-V1",
        "guidance": (
            "Use this for a floor with columns in regular rows, with or without beams. It splits the moment "
            "of a panel between supports and span, and between the column strip and the middle strip. This is "
            "the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"M_o = \frac{q_u l_2 l_n^2}{8}, \quad q_u = \gamma_D q_D + \gamma_L q_L",
            r"l_n = l_1 - c_1 \ge 0.65 l_1",
            r"\text{Inner span: } M_n = 0.65 M_o, \quad M_p = 0.35 M_o",
            r"\text{End span: } M_e, M_p, M_n \text{ from the table in 13.6.3.3}",
            r"M_{nc} = k_n M_n, \quad M_{pc} = k_p M_p, \quad M_{ec} = k_e M_e",
            r"M_{nm} = M_n - M_{nc}, \quad M_{pm} = M_p - M_{pc}, \quad M_{em} = M_e - M_{ec}",
            r"\text{Without beams: } k_n = 75 \%, \; k_p = 60 \%, \; k_e = 100 \% \; (\beta_t = 0), \; 75 \% \; (\beta_t \ge 2.5)",
            r"\frac{\alpha_1 l_2}{l_1} \ge 1: \; 90, 75, 45 \% \text{ at } \frac{l_2}{l_1} = 0.5, 1, 2, \; \text{straight lines between}",
            r"k_b = 85 \% \text{ for } \frac{\alpha_1 l_2}{l_1} \ge 1, \quad \text{in line to } 0 \text{ without beams}",
            r"M_c = 0.07 \cdot 0.5 \gamma_L q_L l_2 l_n^2",
            r"M_t = 0.3 M_o, \quad b_c = 0.5 \min (l_1, l_2)",
        ],
    },
    "mechanical/R-3207": {
        "group": "concrete-slabs",
        "slug": "r-3207-aci-equivalent-frame",
        "featured_case": "R-3207-V1",
        "guidance": (
            "Use this for a flat plate over equal spans when the direct design method does not fit, for "
            "example with only two spans or a large live load. Split the moments to the strips afterwards. "
            "This is the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"\frac{1}{K_{ec}} = \frac{1}{K_c} + \frac{1}{K_t}, \quad K_t = \frac{2 \cdot 9\, C_t}{l_2\left(1 - c_2/l_2\right)^3}",
            r"C_t = \left(1 - 0.63\,\frac{x}{y}\right)\frac{x^3 y}{3}, \quad x = \min(h, c_1), \; y = \max(h, c_1)",
            r"I_s = \frac{l_2 h^3}{12}, \quad \frac{I_s}{\left(1 - c_2/l_2\right)^2} \text{ over the columns}",
            r"I = \frac{c_2 c_1^3}{12} \text{ for the columns, rigid within the slab, fixed at the far ends}",
            r"K_s,\; K_c,\; k_o \text{ from the integrals of } \frac{1}{I} \text{ along the members}",
            r"\text{frame solved by slope deflection with } K_{ec} \text{ at each joint}",
            r"\text{moments at the face of the column, at most } 0.175\, l_1 \text{ from its middle}",
            r"q_L > 0.75 q_D: \; \gamma_D q_D \text{ everywhere and } 0.75 \gamma_L q_L \text{ on the worst spans}",
            r"M_o = \frac{q_u l_2 l_n^2}{8}, \quad l_n = l_1 - c_1 \ge 0.65\, l_1, \quad q_u = \gamma_D q_D + \gamma_L q_L",
        ],
    },
    "mechanical/R-3209": {
        "group": "concrete-punching",
        "slug": "r-3209-column-head-size",
        "featured_case": "R-3209-V1",
        "guidance": (
            "Use this when a flat slab is too thin for punching and the column gets a head or a thicker plate "
            "on top. The size must be large enough that the punching cone stays inside. Afterwards check the "
            "punching at the column and again at the edge of the head with mechanical/R-3301."
        ),
        "formulas_latex": [
            r"\text{column head: } h_n = h; \quad \text{drop panel: } h_n = \frac{h}{4}",
            r"a_{1n} = b_1 + \max(4 h, 2 h_a), \quad a_{2n} = b_2 + \max(4 h, 2 h_a)",
            r"b_o = b_1 + 2 (h + h_a)",
        ],
    },
    "mechanical/R-3210": {
        "group": "concrete-slabs",
        "slug": "r-3210-crossing-strips",
        "featured_case": "R-3210-V1",
        "guidance": (
            "Use this to estimate the sag of a flat slab or a two-way panel by hand. Take the moment shares "
            "from the frame analysis."
        ),
        "formulas_latex": [
            r"b_c = 0.5 \min(l_x, l_y), \quad b_m = l_{across} - b_c",
            r"M_0 = \frac{q l_{across} l^2}{8}",
            r"M_s = s m_s M_0, \quad M_f = s (1 - m_s) M_0 \text{ for each strip}",
            r"E = \frac{E_c}{1 + \varphi}, \quad I = \frac{k b h^3}{12}",
            r"\delta_{strip} = \frac{l^2 [5 (M_f + M_s) - 6 M_s]}{48 E I}",
            r"\delta = \frac{(\delta_{cx} + \delta_{my}) + (\delta_{cy} + \delta_{mx})}{2}",
        ],
    },
    "mechanical/R-3301": {
        "group": "concrete-punching",
        "slug": "r-3301-slab-punching",
        "featured_case": "R-3301-V1",
        "guidance": (
            "Use this for every column under a flat slab. The column tries to push a cone out of the slab, "
            "and this failure comes without a warning. Edge and corner columns have less slab around them and "
            "are often the worst. An opening beside the column takes away a part of the perimeter."
        ),
        "formulas_latex": [
            r"F_u = (0.7 \beta_h f_t + 0.25 \sigma_{pc}) \eta u_m h_0, \quad \eta_u = \frac{F_l}{F_u}",
            r"\eta = \min(\eta_1, \eta_2), \quad \eta_1 = 0.4 + \frac{1.2}{\beta_s}, \quad \eta_2 = 0.5 + \frac{\alpha_s h_0}{4 u_m}",
            r"\beta_s = \frac{\text{long side}}{\text{short side}}, \; 2 \le \beta_s \le 4, \; 2 \text{ for a circle}; \quad \alpha_s = 40 \text{ inside}, \; 30 \text{ at an edge}, \; 20 \text{ at a corner}",
            r"\text{inside: } u_m = 2 (b_c + h_c) + 4 h_0 - u_c; \quad \text{circle: } \pi (b_c + h_0) - u_c",
            r"\text{edge: } u_m = b_c + 2 h_c + 2 h_0 - u_c; \quad \text{corner: } u_m = b_c + h_c + h_0 - u_c",
            r"u_c = l_t \frac{c + h_0}{c + 2 d_o} \text{ for } d_o \le 6 h_0, \quad l_t = l_2, \text{ or } \sqrt{l_1 l_2} \text{ if } l_1 > l_2; \quad c = b_c \text{ or } h_c, \text{ the larger } u_c",
            r"\beta_h = 1.0 \text{ for } h \le 800 \text{ mm}, \quad 0.9 \text{ for } h \ge 2000 \text{ mm, linear between}",
            r"\tau = \frac{F_l}{u_m h_0}",
        ],
    },
    "mechanical/R-3302": {
        "group": "concrete-punching",
        "slug": "r-3302-punching-steel",
        "featured_case": "R-3302-V1",
        "guidance": (
            "Use this when the slab alone is not strong enough and cannot be made thicker. Stirrups around "
            "the column catch the cone. They only help up to a limit, and the slab must also hold just "
            "outside the zone with stirrups. Leave the stirrup area out to get the needed one."
        ),
        "formulas_latex": [
            r"F_u = \min(F_c + F_s, F_{max}), \quad \eta_u = \frac{F_l}{F_u}",
            r"F_c = (0.5 f_t + 0.25 \sigma_{pc}) \eta u_m h_0, \quad F_{max} = 1.2 f_t \eta u_m h_0",
            r"F_s = 0.8 f_{yv} A_{sv} + 0.8 f_y A_{sb} \sin \alpha",
            r"A_n = \frac{F_l - F_c - 0.8 f_y A_{sb} \sin \alpha}{0.8 f_{yv}}",
            r"F_o = (0.7 \beta_h f_t + 0.25 \sigma_{pc}) \eta_{o1} u_o h_0, \quad \eta_o = \frac{F_l}{F_o}; \quad \eta, u_m, \beta_h \text{ as in R-3301}, \; \eta_{o1} \text{ with } u_o",
            r"\text{inside: } u_o = 2 (b_c + h_c) + 8 \left( l_z + \frac{h_0}{2} \right); \quad \text{edge: } b_c + 2 h_c + 4 \left( l_z + \frac{h_0}{2} \right); \quad \text{corner: } b_c + h_c + 2 \left( l_z + \frac{h_0}{2} \right)",
            r"s_{max} = \min \left( \frac{h_0}{3}, 100 \text{ mm} \right), \quad l_n = 1.5 h_0",
        ],
    },
    "mechanical/R-3303": {
        "group": "concrete-punching",
        "slug": "r-3303-punching-with-moment",
        "featured_case": "R-3303-V1",
        "guidance": (
            "Use this when a moment passes between slab and column, as at every edge column and in every "
            "frame with wind or an earthquake. The moment presses harder on one side of the column. The "
            "result is one larger force that stands for both. At an edge the force alone already acts off the "
            "centre."
        ),
        "formulas_latex": [
            r"F_{eq} = F_l + \tau_{max} u_m h_0, \quad \eta_u = \frac{F_{eq}}{F_u}",
            r"\tau_{max} = \max \left( \frac{\alpha_0 (M - F_l e_g) a_1}{I_c}, \frac{\alpha_0 (F_l e_g - M) a_2}{I_c} \right) \text{ plus the same along the column width}",
            r"\alpha_0 = 1 - \frac{1}{1 + \dfrac{2}{3} \sqrt{\dfrac{a_t}{a_m}}}",
            r"a_t = h_c + h_0, \text{ at a free edge behind the column } h_c + \frac{h_0}{2}; \quad a_m = b_c + h_0, \text{ at a free edge beside it } b_c + \frac{h_0}{2}",
            r"\text{inside: } I_c = \frac{h_0 a_t^3}{6} + 2 h_0 a_m \left( \frac{a_t}{2} \right)^2, \quad a_1 = a_2 = \frac{a_t}{2}, \quad e_g = 0",
            r"\text{edge: } I_c = \frac{h_0 a_t^3}{6} + h_0 a_m a_1^2 + 2 h_0 a_t \left( \frac{a_t}{2} - a_1 \right)^2, \quad a_1 = \frac{a_t^2}{a_m + 2 a_t}, \quad a_2 = a_t - a_1, \quad e_g = a_2 - \frac{h_c}{2}",
            r"\text{edge, along the edge: } I_c = \frac{h_0 a_t^3}{12} + 2 h_0 a_m \left( \frac{a_t}{2} \right)^2, \quad a_1 = a_2 = \frac{a_t}{2}, \quad e_g = 0",
            r"\text{corner: } I_c = \frac{h_0 a_t^3}{12} + h_0 a_m a_1^2 + h_0 a_t \left( \frac{a_t}{2} - a_1 \right)^2, \quad a_1 = \frac{a_t^2}{2 (a_m + a_t)}, \quad a_2 = a_t - a_1, \quad e_g = a_2 - \frac{h_c}{2}",
            r"F_u = 0.7 \beta_h f_t \eta u_m h_0 \text{ as in R-3301}",
        ],
    },
    "mechanical/R-3304": {
        "group": "concrete-punching",
        "slug": "r-3304-flat-slab-punching",
        "featured_case": "R-3304-V1",
        "guidance": (
            "Use this for each kind of column of a flat slab, because punching often sets the slab thickness. "
            "If the stress at the control perimeter is too high, you can add shear steel. If the stress at "
            "the column face is too high, only a thicker slab or a larger column helps."
        ),
        "formulas_latex": [
            r"v_{Ed} = \frac{\beta V_{Ed}}{u_1 d} \le v_{Rdc}, \quad v_0 = \frac{\beta V_{Ed}}{u_0 d} \le v_{max}",
            r"\text{Inner: } u_1 = 2 (c_1 + c_2) + 4 \pi d - u_o, \; u_0 = 2 (c_1 + c_2), \quad \text{round: } u_0 = \pi c_1, \; u_1 = u_0 + 4 \pi d - u_o",
            r"\text{Edge: } u_1 = c_2 + 2 (c_1 + g) + 2 \pi d - u_o, \quad u_0 = c_2 + \min (3 d, \; 2 c_1)",
            r"\text{Corner: } u_1 = c_1 + c_2 + 2 g + \pi d - u_o, \quad u_0 = \min (3 d, \; c_1 + c_2)",
            r"u_1 \text{ is never longer than that of an inner column}",
            r"v_{Rdc} = \max \left[ \frac{0.18}{\gamma_c} k (100 \rho_l f_{ck})^{1/3}, \; 0.035 k^{1.5} \sqrt{f_{ck}} \right] + 0.1 \sigma_{cp}",
            r"k = 1 + \sqrt{\frac{200}{d}} \le 2, \quad \rho_l = \sqrt{\rho_{ly} \rho_{lz}} \le 2 \%",
            r"v_{max} = 0.4 \cdot 0.6 \left( 1 - \frac{f_{ck}}{250} \right) \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"V_{Rdc} = \frac{v_{Rdc} u_1 d}{\beta}, \quad \beta_u = \beta \text{ or } 1.15, \; 1.4, \; 1.5",
        ],
    },
    "mechanical/R-3305": {
        "group": "concrete-punching",
        "slug": "r-3305-punching-shear-steel",
        "featured_case": "R-3305-V1",
        "guidance": (
            "Use this when mechanical/R-3304 asks for shear steel. Choose the legs of one ring and the "
            "distance between the rings, and compare the strength. Then place rings until the last one lies "
            "close enough to the outer perimeter."
        ),
        "formulas_latex": [
            r"v_{Ed}, \; v_{Rdc}, \; u_1, \; \eta_0 \text{ as for the slab without shear steel}",
            r"v_{Rcs} = \min \left( 0.75 v_{Rdc} + 1.5 \frac{d}{s_r} \frac{A_{sw} f_{ef}}{u_1 d}, \; 1.5 v_{Rdc} \right), \quad A_{sw} = n \frac{\pi \varphi_w^2}{4}",
            r"f_{ef} = \min \left( 250 + 0.25 d, \; \frac{f_{ywk}}{1.15} \right)",
            r"A_{req} = \frac{(v_{Ed} - 0.75 v_{Rdc}) u_1 s_r}{1.5 f_{ef}}",
            r"A_{min} = 0.08 \frac{\sqrt{f_{ck}}}{f_{ywk}} \frac{s_r s_t}{1.5}",
            r"u_{out} = \frac{\beta V_{Ed}}{v_{Rdc} d}, \quad r_{out} \text{ from the shape of } u_{out}",
            r"r_l = r_{out} - 1.5 d, \quad n_r = \frac{r_l - s_1}{s_r} + 1 \text{ rounded up, at least 2}",
            r"s_{rm} = 0.75 d, \quad s_{tm} = 1.5 d",
            r"\eta = \max \left( \frac{v_{Ed}}{v_{Rcs}}, \; \eta_0 \right)",
        ],
    },
    "mechanical/R-3306": {
        "group": "concrete-punching",
        "slug": "r-3306-column-head-punching",
        "featured_case": "R-3306-V1",
        "guidance": (
            "Use this for flat slabs on columns with a wider head. A long head needs two checks: one in the "
            "slab outside the head and one through the head. A short head needs only the first."
        ),
        "formulas_latex": [
            r"\text{Circle: } r_{ext} = 2 d + l_H + 0.5 c_1, \quad u_{ext} = 2 \pi r_{ext}",
            r"l_H < 2 h_H: \; r_{ext} = 2 d + \min \left( 0.56 \sqrt{l_1 l_2}, \; 0.69 l_1 \right), \quad l_1 = c_1 + 2 l_H, \; l_2 = c_2 + 2 l_H",
            r"l_H \ge 2 h_H: \; u_{ext} = 2 (l_1 + l_2) + 4 \pi d \text{ (rectangle)}",
            r"v_{ext} = \frac{\beta V_{Ed}}{u_{ext} d} \le v_{Rdc} = \max \left[ \frac{0.18}{\gamma_c} k (100 \rho_l f_{ck})^{1/3}, \; 0.035 k^{1.5} \sqrt{f_{ck}} \right]",
            r"l_H \ge 2 h_H: \; a_{int} = 2 (d + h_H), \quad u_{int} = u_0 + 2 \pi a_{int}, \quad v_{int} = \frac{\beta V_{Ed}}{u_{int} d_H} \le v_{RdcH}",
            r"\text{Flat head: } d_H = d + h_H, \quad \text{sloped head: } d_H = d + h_H \left( 1 - \frac{a_{int}}{l_H} \right), \quad a_{int} > l_H: \; d_H = d",
            r"v_0 = \frac{\beta V_{Ed}}{u_0 (d + h_H)} \le v_{max} = 0.24 \left( 1 - \frac{f_{ck}}{250} \right) f_{cd}",
        ],
    },
    "mechanical/R-3307": {
        "group": "concrete-punching",
        "slug": "r-3307-aci-slab-punching",
        "featured_case": "R-3307-V1",
        "guidance": (
            "Use this where a slab rests on a column and could be punched through. A moment between slab and "
            "column makes one side of the column work harder. This is the 1995 edition: use it to check old "
            "calculations."
        ),
        "formulas_latex": [
            r"v_u = \frac{V_u}{b_o d} + \frac{\gamma_v M_u c_{AB}}{J_c}, \quad \gamma_v = 1 - \gamma_f",
            r"\gamma_f = \frac{1}{1 + \frac{2}{3} \sqrt{b_1 / b_2}}, \quad b_1, b_2 \text{: sides of the critical section}",
            r"\varphi v_c = 0.85 k \sqrt{f_{ck}} \text{ in psi}",
            r"k = \min \left( 2 + \frac{4 \min (c_1, c_2)}{\max (c_1, c_2)}, \; \frac{\alpha_s d}{b_o} + 2, \; 4 \right), \quad \alpha_s = 40, 30, 20 \text{ (inside, edge, corner)}",
            r"\text{With prestress: } \varphi v_c = 0.85 \left( k \sqrt{f_{ck}} + 0.3 f_{pc} + \frac{V_p}{b_o d} \right), \; k = \min \left( 3.5, \frac{40 d}{b_o} + 1.5 \right), \; f_{ck} \le 5000 \text{ psi}",
            r"\text{With stirrups: } \varphi v_n = 0.85 \left( 2 \sqrt{f_{ck}} + \frac{A_v f_{yv}}{b_o s} \right) \le 0.85 \cdot 6 \sqrt{f_{ck}}",
            r"b_x = \frac{V_u}{0.85 \cdot 2 \sqrt{f_{ck}} d}",
            r"M_f = \gamma_f M_u, \quad b_f = c_2 + 3 h, \quad \text{at a corner } c_2 + 1.5 h",
        ],
    },
    "mechanical/R-3308": {
        "group": "concrete-punching",
        "slug": "r-3308-punching-with-moment",
        "featured_case": "R-3308-V1",
        "guidance": (
            "Use this for a flat slab on a column that also takes a moment from the slab. Edge and corner "
            "columns nearly always do. Enter the moment about the middle of the critical section. If the "
            "stress is too high, a drop panel or a wider column helps more than steel."
        ),
        "formulas_latex": [
            r"\text{Interior: } a_1 = c_1 + d, \; a_2 = c_2 + d, \; b_o = 2 (a_1 + a_2)",
            r"\text{Edge: } a_1 = c_1 + \frac{d}{2} + u_1, \; a_2 = c_2 + d, \; b_o = 2 a_1 + a_2",
            r"\text{Corner: } a_1 = c_1 + \frac{d}{2} + u_1, \; a_2 = c_2 + \frac{d}{2} + u_2, \; b_o = a_1 + a_2",
            r"\tau_V = \frac{V}{b_o d}",
            r"\tau_v = \max \left( \tau_V + \frac{\gamma_1 M_1 y_1}{J_1} + \frac{\gamma_2 M_2 y_2}{J_2} \right) \text{ along the section}",
            r"\gamma_1 = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{a_1 / a_2}}, \quad \gamma_2 = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{a_2 / a_1}}",
            r"J_1 = \sum \left[ \frac{l_i^3 d}{12} + l_i d (e_i - e_0)^2 \right], \quad \text{first part only for sides along } c_1",
            r"\text{Interior: } x_1 = \frac{a_1}{2}, \quad \text{edge: } x_1 = \frac{a_1^2}{b_o}",
            r"\tau_1 = k_s \tau_c, \quad k_s = \min \left( 0.5 + \frac{c_{min}}{c_{max}}, \; 1 \right), \quad \tau_c = 0.25 \sqrt{f_{ck}}, \quad \eta = \frac{\tau_v}{\tau_1}",
            r"\tau_2 = 1.5 \tau_c, \quad a_v = \frac{(\tau_v - 0.5 \tau_c) b_o}{0.87 f_{yv}}",
        ],
    },
    "mechanical/R-3310": {
        "group": "concrete-punching",
        "slug": "r-3310-punching-studs-shearhead",
        "featured_case": "R-3310-V1",
        "guidance": (
            "Use this when a flat slab is too weak in punching at a column and you do not want to make it "
            "thicker. Choose headed studs or a steel shearhead. A moment at the column needs the raised force "
            "of R-3305 first."
        ),
        "formulas_latex": [
            r"F_1 = (0.7 f_t + 0.25 \sigma_{pcm}) \eta_u u_m h_0",
            r"\eta_u = \min \left( 0.4 + \frac{1.2}{\beta_s}, \; 0.5 + \frac{\alpha_s h_0}{4 u_m} \right), \quad 2 \le \beta_s \le 4",
            r"F_{max} = 1.2 f_t \eta_u u_m h_0",
            r"F_u = \min \left[ (0.5 f_t + 0.25 \sigma_{pcm}) \eta_u u_m h_0 + F_s, \; F_{max}, \; F_o \right], \quad F_s = 0.8 \frac{h_0}{s} f_{yv} A_{sv}",
            r"F_o = (0.7 f_t + 0.25 \sigma_{pcm}) \eta_u u_o h_0",
            r"A_h = 10 \frac{\pi d^2}{4}, \quad 50 \text{ mm} \le s_0 \le 0.35 h_0, \quad s \le 0.5 h_0",
            r"\text{Shearhead: } F_u = F_{max}, \quad u_{de} = \max \left( \frac{F_l}{0.6 f_t \eta_u h_0}, \; u_m \right)",
            r"l_a = \frac{u_{de}}{3 \sqrt{2}} - \frac{b_c}{6} \ge \frac{b_c}{2}",
            r"M_{de} = \frac{F_l}{2 n} \left[ h_a + \alpha_a \left( l_a - \frac{h_c}{2} \right) \right] \le W f, \quad n = 4",
            r"t_w = \frac{h_a}{70}",
        ],
    },
    "mechanical/R-3311": {
        "group": "concrete-punching",
        "slug": "r-3311-bars-through-column",
        "featured_case": "R-3311-V1",
        "guidance": (
            "Use this for every column of a slab without beams. If the slab punches through, the top bars "
            "tear out of the concrete, but bottom bars through the column still hold the slab. Without them "
            "one failed column can bring down the floors below."
        ),
        "formulas_latex": [
            r"N_u = f_y A_s + N_p \ge N_G",
            r"A_s = (k_x n_x + k_y n_y) \frac{\pi d^2}{4}, \quad N_p = f_{py} (k_x A_{px} + k_y A_{py})",
            r"\text{Inner: } k_x = k_y = 1, \quad \text{edge: } k_x = 0.5, \; k_y = 1, \quad \text{corner: } k_x = k_y = 0.5",
            r"A_n = \frac{N_G - N_p}{f_y}",
            r"m_x = \frac{A_n}{2 k_x \pi d^2 / 4}, \quad m_y = \frac{A_n}{2 k_y \pi d^2 / 4} \text{, rounded up}",
            r"\eta = \frac{N_G}{N_u}, \quad l_s = \max (l_{aE}, \; 2 h)",
        ],
    },
    "mechanical/R-3401": {
        "group": "concrete-slabs",
        "slug": "r-3401-hollow-slab-section",
        "featured_case": "R-3401-V1",
        "guidance": (
            "Use this first for any cast-in-place hollow floor. It gives the section values for one void with "
            "its rib, and the elastic values of a solid slab that you can put into a common slab program."
        ),
        "formulas_latex": [
            r"A_a = b h - \frac{\pi D^2}{4}, \quad I_a = \frac{b h^3}{12} - \frac{\pi D^4}{64}, \quad b = D + b_w \quad \text{(tubes)}",
            r"A_p = b (1.06 h - D), \quad I_p = k I_a, \quad k \text{ from Table 4.2.2}",
            r"b = b_x + b_w, \quad \text{I-, T- or plain section with } h_t, \; h_l, \; b_w \quad \text{(boxes)}",
            r"E_x = \frac{I_a}{I_0} E_c, \quad E_y = k E_x, \quad I_0 = \frac{b h^3}{12}",
            r"\nu_x = 0.2, \quad \nu_y = \nu_x \frac{E_y}{E_x}, \quad G_{xy} = \frac{\sqrt{E_x E_y}}{2 (1 + \sqrt{\nu_x \nu_y})}",
            r"b_b = \frac{I_a}{I_0} b_0, \quad b_0 = 1000 \text{ mm}",
        ],
    },
    "mechanical/R-3402": {
        "group": "concrete-slabs",
        "slug": "r-3402-hollow-slab-moments",
        "featured_case": "R-3402-V1",
        "guidance": (
            "Use this for a hollow slab with tubes on walls or stiff beams on all four sides. Put the tubes "
            "along the direction with the larger moment. Then check the strength in both directions with "
            "R-3404."
        ),
        "formulas_latex": [
            r"k = \frac{E_y}{E_x} \text{ from Table 4.2.2}, \quad E_x = \frac{I_a}{I_0} E_c",
            r"l_{x1} = l_x, \quad l_{y1} = \frac{l_y}{k^{1/4}}, \quad \nu_1 = 0.2 \sqrt{k}",
            r"M_{x1}, \; M_{y1}, \; f_1 \text{ of the plain slab } l_{x1} \times l_{y1} \text{ from plate theory}",
            r"M_x = M_{x1}, \quad M_y = \sqrt{k} \, M_{y1}, \quad f = f_1",
            r"D_x = \frac{E_x h^3}{12 (1 - \nu_1^2)}",
        ],
    },
    "mechanical/R-3403": {
        "group": "concrete-slabs",
        "slug": "r-3403-hollow-floor-coefficients",
        "featured_case": "R-3403-V1",
        "guidance": (
            "Use this for a regular hollow floor on columns, with or without beams between them. Check the "
            "rules for spans and loads first, and run it once for each direction."
        ),
        "formulas_latex": [
            r"M_0 = \frac{q b l_n^2}{8}, \quad l_n \ge 0.65 l_1",
            r"M_1 = M_3 = 0.65 M_0, \quad M_2 = 0.35 M_0 \quad \text{(inner span)}",
            r"M_1, \; M_2, \; M_3 = \text{shares of } M_0 \text{ from Table 5.4.6} \quad \text{(end span)}",
            r"\text{Column strip: shares of Table 5.4.7 over } \frac{l_2}{l_1}, \; \alpha_1 \frac{l_2}{l_1} \text{ and } \beta_t",
            r"k_b = 0.85 \min \left( \alpha_1 \frac{l_2}{l_1}, \; 1 \right)",
        ],
    },
    "mechanical/R-3404": {
        "group": "concrete-slabs",
        "slug": "r-3404-hollow-slab-strength",
        "featured_case": "R-3404-V1",
        "guidance": (
            "Use this to choose the bars of a hollow slab with tubes and to see if it is strong enough in "
            "shear without stirrups. Shear across the tubes is often the weak point, because only thin "
            "flanges and ribs carry it."
        ),
        "formulas_latex": [
            r"M_u = \alpha_1 f_c x \left( h_0 - \frac{x}{2} \right), \quad x = \frac{f_y A_s}{\alpha_1 f_c} \le \min (h_f, \; \xi_b h_0)",
            r"h_f = \frac{h - D}{2}, \quad b = D + b_w",
            r"V_u = \frac{0.7 f_t b_w h_0}{b} \quad \text{(along the tubes)}",
            r"V_u = \min \left( 0.5 f_t (h - D), \; 0.5 \beta f_t b_w \right) \quad \text{(across the tubes)}",
            r"\beta = \frac{h + D}{2 (D + b_w)}",
            r"A_{min} = \max \left( 0.2 \%, \; 0.45 \frac{f_t}{f_y} \right) h",
        ],
    },
    "mechanical/R-3406": {
        "group": "concrete-slabs",
        "slug": "r-3406-hollow-slab-weight",
        "featured_case": "R-3406-V1",
        "guidance": (
            "Use this for the dead load of a hollow floor and to compare it with a solid slab. Count only the "
            "bodies that really lie in the panel, because the zones at the columns stay solid."
        ),
        "formulas_latex": [
            r"G = (V_u - V_{fil}) \gamma + n G_1, \quad V_u = l_x l_y h",
            r"h_{con} = \frac{G}{V_u \gamma} h",
            r"\rho_{void} = \frac{V_{fil}}{V_u}",
            r"V_{fil} = n \frac{\pi D^2}{4} l_b \text{ (tubes)} \quad \text{or} \quad n D l_b w_b \text{ (boxes)}",
        ],
    },
    "mechanical/R-3407": {
        "group": "concrete-slabs",
        "slug": "r-3407-grid-beams",
        "featured_case": "R-3407-V2",
        "guidance": (
            "Use this for floors of crossing beams over a large room without columns. Beams in the shorter "
            "direction are stiffer and take more load. If one side is more than about one and a half times "
            "the other, the long beams help little."
        ),
        "formulas_latex": [
            r"s_a = \frac{b}{n_a + 1}, \quad s_b = \frac{a}{n_b + 1}, \quad P = q s_a s_b",
            r"\text{At each crossing: } P = P_a + P_b, \quad w_a = w_b",
            r"w_a, \; w_b = \text{deflections of simple beams under } P_a \text{ and } P_b",
            r"w(x) = \frac{P (l - y) x \left[ l^2 - (l - y)^2 - x^2 \right]}{6 E_c I l}, \quad x \le y",
            r"M_a, \; M_b \text{ from equilibrium of each beam}",
            r"V_a = \text{end force from the crossings} + \frac{P}{4}",
            r"p_a = \frac{P_a}{P} \text{ at the middle}, \quad M_1 = \frac{q s_a a^2}{8}",
        ],
    },
    "mechanical/R-3408": {
        "group": "concrete-slabs",
        "slug": "r-3408-ribbed-slab-limits",
        "featured_case": "R-3408-V1",
        "guidance": (
            "Use this early in the design of a ribbed or waffle slab. It checks the sizes that the code "
            "allows and how much shear one rib can carry without links."
        ),
        "formulas_latex": [
            r"s \le 1500 \text{ mm}, \quad h_r = h - h_f \le 4 b_w",
            r"h_{fmin} = \max \left( \frac{s - b_w}{10}, \; 50 \text{ mm} \right), \quad s_{Tmax} = 10 h \quad \text{(EN 1992-1-1)}",
            r"b_w \ge 65 \text{ mm}, \quad b_v = b_w + t_b \quad \text{(IS 456)}",
            r"v_c = \max \left[ 0.12 k (100 \rho f_{ck})^{1/3}, \; 0.035 k^{1.5} \sqrt{f_{ck}} \right], \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"v_c = \tau_c (\rho, f_{ck}) \quad \text{(IS 456, Table 19)}",
            r"V_c = v_c b_v d",
        ],
    },
    "mechanical/R-3501": {
        "group": "concrete-slabs",
        "slug": "r-3501-stair-slab",
        "featured_case": "R-3501-V1",
        "guidance": (
            "Use this for a flight of stairs that spans from landing beam to landing beam. All loads count "
            "per plan area, so the slope makes the slab heavier but does not change the span. Add top bars at "
            "both ends, because the beams hold the slab a little."
        ),
        "formulas_latex": [
            r"\cos \alpha = \frac{g_s}{\sqrt{g_s^2 + r^2}}",
            r"g_w = \gamma \left( \frac{t}{\cos \alpha} + \frac{r}{2} \right), \quad g_k = g_w + g_f \frac{g_s + r}{g_s} + g_o",
            r"p = \gamma_G g_k + \gamma_Q q_k",
            r"m = \frac{p l_n^2}{n}, \quad v = \frac{p l_n \cos \alpha}{2}, \quad R = \frac{p l_n}{2}",
            r"a_m = \frac{\alpha_1 f_c x}{f_y}, \quad m = \alpha_1 f_c x \left( h_0 - \frac{x}{2} \right), \quad h_0 = t - a_s, \quad x \le \xi_b h_0",
            r"a_{min} = \max \left( 0.20 \%, \; 45 \frac{f_t}{f_y} \% \right) t, \; 0.15 \% \text{ with HRB500}, \quad a_n = \max (a_m, \; a_{min})",
            r"\eta_v = \frac{v}{0.7 \beta_h f_t h_0}, \quad \beta_h = \left( \frac{800}{h_0} \right)^{1/4} \le 1",
            r"a_c = \max (0.15 a_n, \; 0.15 \% \, t), \quad a_e = \max \left( \frac{a_n}{3}, \; \text{bars of 8 mm at 200 mm} \right), \quad l_e = \frac{l_n}{4}",
            r"\lambda = \frac{l_n}{t}",
        ],
    },
    "mechanical/R-3502": {
        "group": "concrete-slabs",
        "slug": "r-3502-side-beam-stair",
        "featured_case": "R-3502-V1",
        "guidance": (
            "Use this for a stair where each step rests on two beams along its sides. The slab between the "
            "beams can be thin, so this stair is lighter than a plain slab on long flights."
        ),
        "formulas_latex": [
            r"h_1 = \frac{t}{\cos \alpha} + \frac{r}{2}, \quad \cos \alpha = \frac{g_s}{\sqrt{g_s^2 + r^2}}",
            r"p = \gamma_G \left( \gamma h_1 + \frac{g_f (g_s + r)}{g_s} \right) + \gamma_Q q_k",
            r"M_1 = \frac{p g_s l_s^2}{8}",
            r"q = p \left( \frac{l_s}{2} + b \right) + \gamma_G \left( \frac{\gamma b (h - t)}{\cos \alpha} + g_r \right)",
            r"M = \frac{q l^2}{8}, \quad V = \frac{q l \cos \alpha}{2}, \quad R = \frac{q l}{2}",
            r"V_c = 0.7 f_t b h_0",
            r"a_v = \frac{V - V_c}{f_{yv} h_0} \ge \frac{0.24 f_t b}{f_{yv}} \text{ if } V > V_c",
        ],
    },
    "mechanical/R-3503": {
        "group": "concrete-slabs",
        "slug": "r-3503-folded-stair-slab",
        "featured_case": "R-3503-V1",
        "guidance": (
            "Use this when there is no beam between the flight and the landing. The bottom bars must not run "
            "around the inner corner, because their pull would push off the cover. Let the bars of both sides "
            "cross and end near the top face."
        ),
        "formulas_latex": [
            r"p_1 = \gamma_G \left( \gamma \left( \frac{t}{\cos \alpha} + \frac{r}{2} \right) + \frac{g_f (g_s + r)}{g_s} + g_o \right) + \gamma_Q q_k",
            r"p_2 = \gamma_G (\gamma t + g_f + g_o) + \gamma_Q q_k",
            r"R_1 = \frac{p_1 l_1 (l_2 + l_1 / 2) + p_2 l_2^2 / 2}{l_1 + l_2}, \quad R_2 = p_1 l_1 + p_2 l_2 - R_1",
            r"M = \frac{R_1^2}{2 p_1} \text{ at } x_m = \frac{R_1}{p_1}; \quad x_m > l_1: \; M = \frac{R_2^2}{2 p_2}",
            r"M_k = R_2 l_2 - \frac{p_2 l_2^2}{2}",
            r"A_s, \; A_k \ge A_{min}",
            r"l_a = \alpha_b \frac{f_y}{f_t} d \ge 200 \text{ mm}, \quad \alpha_b = 0.14 \text{ (ribbed)}, \; 0.16 \text{ (plain)}",
            r"F = 2 f_y A \sin \frac{\alpha}{2}",
        ],
    },
    "mechanical/R-3504": {
        "group": "concrete-slabs",
        "slug": "r-3504-spiral-stair",
        "featured_case": "R-3504-V1",
        "guidance": (
            "Use this for a spiral stair that stands free between two floors. It gives the three moments of "
            "the slab at the ends and in the middle."
        ),
        "formulas_latex": [
            r"\text{middle of the stair: only } M_0 \text{ and } H \text{, by symmetry}",
            r"\vec{M}(\varphi) = M_0 (1, 0, 0) + H R (0, -\varphi \tan\alpha, \sin\varphi) + q R^2 (1 - \cos\varphi - \varphi \sin\varphi, \; \varphi \cos\varphi - \sin\varphi, \; 0)",
            r"M, M_n, T \text{ along } (\cos\varphi, \sin\varphi, 0), \; (\sin\varphi \sin\alpha, -\cos\varphi \sin\alpha, \cos\alpha), \; (-\sin\varphi \cos\alpha, \cos\varphi \cos\alpha, \sin\alpha)",
            r"\int_0^{\theta_0 / 2} \left(\frac{M\, \partial M}{E I} + \frac{M_n\, \partial M_n}{E I_n} + \frac{T\, \partial T}{G J}\right) d\varphi = 0 \text{ for } M_0 \text{ and for } H",
            r"I = \frac{b h^3}{12}, \quad I_n = \frac{h b^3}{12}, \quad G J = \frac{k_t E}{2 (1 + \nu)} \beta h^3 b",
            r"V = \frac{q R \theta_0}{2}, \quad l = \frac{R \theta_0}{\cos\alpha}, \quad H_s = R \theta_0 \tan\alpha",
            r"N_e = \left|V \sin\alpha - H \sin\frac{\theta_0}{2} \cos\alpha\right|, \quad \kappa = \frac{E I}{G J}",
        ],
    },
    "mechanical/R-3505": {
        "group": "concrete-slabs",
        "slug": "r-3505-is456-stair-slab",
        "featured_case": "R-3505-V1",
        "guidance": (
            "Use this for the slab of a straight flight to Indian practice. First choose how the flight is "
            "supported, because this sets the span. The steps count as load, not as strength."
        ),
        "formulas_latex": [
            r"l = G + e_1 + e_2",
            r"l = G + \min \left( \frac{e_1}{2}, \; 1 \text{ m} \right) + \min \left( \frac{e_2}{2}, \; 1 \text{ m} \right) \quad \text{(landings across)}",
            r"w_1 = \gamma_f \left[ \gamma \left( \frac{t \sqrt{T^2 + R^2}}{T} + \frac{R}{2} \right) + w_f + w_l \right]",
            r"w_2 = \gamma_f (\gamma t + w_f + w_l)",
            r"M = \max_x \left( R_1 x - \int_0^x w (x - s) \, ds \right)",
            r"k_b = \frac{B - 0.15 \text{ m}}{B + 0.075 \text{ m}}",
            r"M = 0.36 f_{ck} b x (d - 0.42 x), \quad A_1 = \frac{M}{0.87 f_y (d - 0.42 x)}, \quad A_{min} = 0.0012 t",
        ],
    },
    "mechanical/R-3508": {
        "group": "concrete-slabs",
        "slug": "r-3508-cantilever-slab",
        "featured_case": "R-3508-V3",
        "guidance": (
            "Use this for balconies and canopies. The main bars lie at the top, and a slab with its bars at "
            "the bottom falls down as soon as the props are gone. Check overturning too when only a wall or a "
            "short piece of floor holds the slab."
        ),
        "formulas_latex": [
            r"m = \gamma_G \left[ \frac{\gamma h_t l^2}{2} + \frac{\gamma (h_r - h_t) l^2}{6} + \frac{g_f l^2}{2} + G_e l \right] + m_q",
            r"m_q = \gamma_Q \max \left( \frac{q_k l^2}{2}, \; F l \right)",
            r"a_m = \frac{\alpha_1 f_c x}{f_y}, \quad m = \alpha_1 f_c x \left( h_0 - \frac{x}{2} \right), \quad h_0 = h_r - a_s, \quad x \le \xi_b h_0",
            r"a_{min} = \max \left( 0.20 \%, \; 45 \frac{f_t}{f_y} \% \right) h_r, \quad a_n = \max (a_m, \; a_{min})",
            r"v = \gamma_G \left[ \frac{\gamma (h_r + h_t) l}{2} + g_f l + G_e \right] + \gamma_Q \max (q_k l, \; F)",
            r"\eta_v = \frac{v}{0.7 \beta_h f_t h_0}, \quad \beta_h = \left( \frac{800}{h_0} \right)^{1/4} \le 1",
            r"m_o = \text{the same loads with all arms longer by } x_0",
            r"m_h = k_r G_r (l_r - x_0), \quad \eta_o = \frac{m_o}{m_h}, \quad G_n = \frac{m_o}{k_r (l_r - x_0)}",
            r"\lambda = \frac{l}{h_r}",
        ],
    },
    "mechanical/R-3510": {
        "group": "concrete-slabs",
        "slug": "r-3510-slab-opening-bars",
        "featured_case": "R-3510-V1",
        "guidance": (
            "Use this when a pipe or duct needs a hole that cuts bars of the slab. Put the same amount of "
            "steel beside the hole and lead it far enough past the corners."
        ),
        "formulas_latex": [
            r"A_{c1} = \frac{a_1 b_o f_{y1}}{f_y}, \quad A_{c2} = \frac{a_2 a_o f_{y1}}{f_y}",
            r"A_1 = \frac{A_{c1}}{2}, \quad A_2 = \frac{A_{c2}}{2}",
            r"n = \left\lceil \frac{A}{\pi d^2 / 4} \right\rceil \ge 2",
            r"l_a = \alpha_b \frac{f_y}{f_t} d \ge 200 \text{ mm}, \quad \alpha_b = 0.14 \text{ (ribbed)}, \; 0.16 \text{ (plain)}",
            r"L_1 = a_o + 2 l_a, \quad L_2 = b_o + 2 l_a",
            r"M_s = \frac{p b_s l^2}{8} + \frac{p b_o}{2} \cdot \frac{1}{2} \left( \frac{l - a_o}{2} \right)^2",
        ],
    },
    "mechanical/R-3601": {
        "group": "concrete-walls",
        "slug": "r-3601-stiff-soft-floors",
        "featured_case": "R-3601-V1",
        "guidance": (
            "Use this to see how the kind of floor changes the forces of the walls. A stiff floor gives most "
            "force to the stiffest wall. A soft floor gives each wall the load of its own area."
        ),
        "formulas_latex": [
            r"q = \frac{V}{a + b}",
            r"\text{Rigid: } F_i = \frac{V K_i}{\sum K} + \frac{V e K_i (x_i - x_c)}{\sum K (x - x_c)^2}",
            r"\text{Flexible: } F_1 = \frac{q a}{2}, \quad F_2 = \frac{q (a + b)}{2}, \quad F_3 = \frac{q b}{2}",
            r"\text{Half-stiff: } F_i = \frac{F_{i,rigid} + F_{i,flexible}}{2}",
            r"x_c = \frac{\sum K x}{\sum K}, \quad e = \frac{a + b}{2} - x_c",
            r"M_2 = F_1 a - \frac{q a^2}{2}, \quad M = \max \left( |M_2|, \; \frac{F_1^2}{2 q}, \; \frac{F_3^2}{2 q} \right)",
            r"C = \frac{M}{0.9 B}",
        ],
    },
    "mechanical/R-3602": {
        "group": "concrete-walls",
        "slug": "r-3602-transfer-floor-shear",
        "featured_case": "R-3602-V1",
        "guidance": (
            "Use this for the floor of the storey where walls end on a frame. The shear force of these walls "
            "must cross the floor to the walls that go down, so the floor is thick and has strong bars."
        ),
        "formulas_latex": [
            r"V_f = k V_{f0}, \quad k = 1.0, \; 1.5, \; 2.0 \text{ for intensity 6, 7, 8}",
            r"V_{max} = \frac{0.1 \beta_c f_c b_f t_f}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
            r"\eta = \frac{V_f}{V_{max}}",
            r"t_{req} = \max \left( \frac{\gamma_{RE} V_f}{0.1 \beta_c f_c b_f}, \; 180 \text{ mm} \right)",
            r"A_{req} = \frac{\gamma_{RE} V_f}{f_y}, \quad a_{req} = \frac{A_{req}}{b_f}, \quad \eta_s = \frac{A_{req}}{A_s}",
            r"a_{min} = 0.25 \, \% \cdot t_f",
            r"b_e = 2 t_f, \quad A_e = 1 \, \% \cdot b_e h_e",
        ],
    },
    "mechanical/R-3603": {
        "group": "concrete-walls",
        "slug": "r-3603-floor-in-plane",
        "featured_case": "R-3603-V1",
        "guidance": (
            "Use this for floors with few walls or walls that stand far apart. The edges of the floor need "
            "enough bars for the chord force. If the wall is shorter than the floor is deep, a beam beside it "
            "must collect the force."
        ),
        "formulas_latex": [
            r"\text{Simple: } M = \frac{w L^2}{8}, \quad M_s = 0",
            r"\text{Fixed: } M = \frac{w L^2}{24}, \quad M_s = \frac{w L^2}{12}",
            r"R = \frac{w L}{2}",
            r"T = \frac{\max (M, \; M_s)}{z}, \quad z = 0.9 B \text{ if not given}, \quad A_T = \frac{T}{f_y}",
            r"v = \frac{R}{B}, \quad \tau = \frac{v}{t}, \quad r_\tau = \frac{\tau}{f_t}",
            r"v_w = \frac{R}{l_w}",
            r"\text{End: } N_c = R \left( 1 - \frac{l_w}{B} \right), \quad \text{middle: } N_c = \frac{R}{2} \left( 1 - \frac{l_w}{B} \right)",
            r"A_c = \frac{N_c}{f_y}",
        ],
    },
    "mechanical/R-3604": {
        "group": "concrete-seismic",
        "slug": "r-3604-floor-diaphragm",
        "featured_case": "R-3604-V1",
        "guidance": (
            "Use this where a floor hands its earthquake force to a core or a wall. It tells you whether the "
            "joint is long enough and how many bars must cross it."
        ),
        "formulas_latex": [
            r"v_d = \frac{\gamma_{dv} V_d}{l_j}, \quad \tau_d = \frac{v_d}{h}",
            r"\tau_1 = 1.5 f_{ctd}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{1.5}",
            r"\tau_2 = 0.5 \nu f_{cd}, \quad \nu = 0.6 \left(1 - \frac{f_{ck}}{250}\right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"l_{min} = \frac{\gamma_{dv} V_d}{\min(\tau_1, \tau_2)\, h}",
            r"a_{sj} = \frac{\gamma_{ds} V_d}{l_j f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"a_{min} = \max\left(0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013\right) d",
        ],
    },
    "mechanical/R-3605": {
        "group": "concrete-seismic",
        "slug": "r-3605-aci-floor-diaphragm",
        "featured_case": "R-3605-V1",
        "guidance": (
            "Use this for a floor or roof slab, or a topping on precast floors, that carries earthquake "
            "forces to the walls. It gives the shear strength and the steel along the edges. This is the 1995 "
            "edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"\varphi V_n = \varphi\, l_w t\left(\alpha_c\sqrt{f_{ck}} + \rho_n f_{yk}\right) \le \varphi\, 8\sqrt{f_{ck}}\, l_w t \text{ (psi)}",
            r"\varphi = 0.60 \text{ or } 0.85, \quad \alpha_c = 3 \text{ for } \frac{h_w}{l_w} \le 1.5, \; 2 \text{ for } \frac{h_w}{l_w} \ge 2",
            r"\rho_r = \frac{V_u/(\varphi\, l_w t) - \alpha_c\sqrt{f_{ck}}}{f_{yk}}",
            r"\rho_{min} = 0.0020 \text{ below } 60000 \text{ psi}, \; 0.0018 \text{ at } 60000 \text{ psi}",
            r"T_u = \frac{M_u}{z} + N_u, \quad A_{ch} = \frac{T_u}{0.90 f_{yk}}",
            r"A_{co} = \frac{F_c}{0.90 f_{yk}}, \quad \sigma_c = \frac{F_c}{A_c} \le 0.2 f_{ck} \text{ without close ties}",
        ],
    },
    "mechanical/R-4001": {
        "group": "concrete-columns",
        "slug": "r-4001-tied-column-capacity",
        "featured_case": "R-4001-V1",
        "guidance": (
            "Use this for an inner column of a building whose moments are small, or for a post. The force "
            "shortens concrete and bars together, and a slender column may buckle. Leave the bar area out to "
            "get the bars that are needed. If a moment acts as well, go to mechanical/R-4104."
        ),
        "formulas_latex": [
            r"N_u = 0.9 \varphi (f_c A + f'_y A'_s), \quad \eta = \frac{N}{N_u}",
            r"\text{above } 3 \, \% \text{ of bars: } A - A'_s \text{ in place of } A",
            r"\varphi \text{ from Table 6.2.15 with } r_l = \frac{l_0}{b}, \text{ for a round column } \frac{l_0}{d}, \text{ linear between the values}",
            r"A_N = \frac{\dfrac{N}{0.9 \varphi} - f_c A}{f'_y}; \quad \text{above } 3 \, \% \text{ of bars: divided by } f'_y - f_c",
            r"A_{min} = 0.60, \; 0.55, \; 0.50 \, \% \text{ of } A \text{ for HPB300, HRB400, HRB500}, \quad 0.10 \, \% \text{ more above C60}",
        ],
    },
    "mechanical/R-4002": {
        "group": "concrete-columns",
        "slug": "r-4002-spiral-column-capacity",
        "featured_case": "R-4002-V1",
        "guidance": (
            "Use this when a round column must carry more and cannot get thicker. A close spiral holds the "
            "concrete core together, so the core can take more stress. It helps only a stocky column, and "
            "only if the spiral is strong enough. The result says whether the spiral counts."
        ),
        "formulas_latex": [
            r"N_s = 0.9 (f_c A_{cor} + f'_y A'_s + 2 \alpha f_{yv} A_{ss0})",
            r"A_{ss0} = \frac{\pi d_{cor} A_{ss1}}{s}, \quad A_{ss1} = \frac{\pi d_v^2}{4}, \quad A_{cor} = \frac{\pi d_{cor}^2}{4}",
            r"N_t = 0.9 \varphi (f_c A + f'_y A'_s); \quad \text{above } 3 \, \% \text{ of bars } A - A'_s \text{ in place of } A",
            r"N_u = \min(N_s, 1.5 N_t); \quad N_u = N_t \text{ if } r_l = \frac{l_0}{d} > 12, \; r_s = \frac{A_{ss0}}{A'_s} < 0.25 \text{ or } N_s < N_t",
            r"\alpha = 1.0 \text{ up to C50}, \quad 0.85 \text{ for C80, linear between}",
            r"s_n = \frac{\pi d_{cor} A_{ss1}}{A_n}, \quad A_n = \frac{\dfrac{N}{0.9} - f_c A_{cor} - f'_y A'_s}{2 \alpha f_{yv}}",
            r"s_{max} = \min \left( 80 \text{ mm}, \frac{d_{cor}}{5} \right)",
        ],
    },
    "mechanical/R-4003": {
        "group": "concrete-columns",
        "slug": "r-4003-column-effective-length",
        "featured_case": "R-4003-V1",
        "guidance": (
            "Use this before you check a column for buckling. The effective length depends on how well the "
            "ends are held. In a frame the beams hold both ends, in a hall the roof holds the top only a "
            "little. For a crane column the parts above and below the crane beam have their own lengths."
        ),
        "formulas_latex": [
            r"l_0 = k_l H, \quad r_l = \frac{l_0}{b}",
            r"\text{frame, cast floors: } k_l = 1.0 \text{ in the ground storey}, \; 1.25 \text{ above}; \quad \text{precast floors: } 1.25 \text{ and } 1.5",
            r"\text{hall without a crane: } k_l = 1.5 \text{ across one span}, \; 1.25 \text{ across more spans}; \quad \text{along the hall } 1.0 \text{ with bracing}, \; 1.2 \text{ without}",
            r"\text{above the crane beam: } k_l = 2.0 \text{ across } \left( 2.5 \text{ for } \frac{H}{H_l} < 0.3 \right), \; 1.25 \text{ along with bracing}, \; 1.5 \text{ without}",
            r"\text{below the crane beam: } k_l = 1.0 \text{ across}, \; 0.8 \text{ along with bracing}, \; 1.0 \text{ without}",
            r"\text{open runway: } k_l = 2.0 \text{ across}, \; 1.0 \text{ along with bracing}",
        ],
    },
    "mechanical/R-4004": {
        "group": "concrete-columns",
        "slug": "r-4004-first-column-size",
        "featured_case": "R-4004-V1",
        "guidance": (
            "Use this at the start of a design, when only the floors and the grid of columns are known. The "
            "axial force ratio limits how hard a column may be pressed, so it gives a first size. A load of "
            "12 to 15 kPa per floor is common for concrete buildings. Check the column fully later."
        ),
        "formulas_latex": [
            r"A_n = \frac{N_d}{\mu_l f_c}, \quad N_d = N \text{ or } n_f A_f q",
            r"\mu_l \text{ from Table 11.4.16, or } \mu",
            r"a_c = \sqrt{A_n}, \quad d_c = \sqrt{\frac{4 A_n}{\pi}}, \quad h = \frac{A_n}{b}, \text{ rounded up to steps } s_r",
            r"b_{min} = 400 \text{ mm}, \quad \text{for grade four, low buildings or no earthquake } 300 \text{ mm}; \quad \text{round columns } 50 \text{ mm more}",
        ],
    },
    "mechanical/R-4005": {
        "group": "concrete-columns",
        "slug": "r-4005-column-bars-ties",
        "featured_case": "R-4005-V1",
        "guidance": (
            "Use this once the bars of a column are chosen, to see whether they fit and follow the rules. The "
            "bars need room for the concrete to flow between them, and the ties keep them from buckling "
            "outward. Each rule that is not met gives its own warning. For frames in earthquakes go on to "
            "mechanical/R-4305."
        ),
        "formulas_latex": [
            r"\rho = \frac{A_s}{A}, \quad A_s = (2 n_b + 2 n_h - 4) \frac{\pi d^2}{4}; \quad \text{round: } n_b \frac{\pi d^2}{4}",
            r"\rho_{min} = 0.60, \; 0.55, \; 0.50 \, \% \text{ for HPB300, HRB400, HRB500}, \; 0.10 \, \% \text{ more above C60}; \quad \text{one face } 0.20 \, \%; \quad \text{at most } 5 \, \%",
            r"s_{max} = \min(400 \text{ mm}, b, h, 15 d); \quad \rho > 3 \, \%: \; \min(10 d, 200 \text{ mm})",
            r"d_{min} = \max \left( \frac{d}{4}, 6 \text{ mm} \right); \quad \rho > 3 \, \%: \; \max \left( \frac{d}{4}, 8 \text{ mm} \right)",
            r"a_b = \frac{b - 2 c - 2 d_v - d}{n_b - 1}, \text{ the same with } h; \quad a_n = a_b - d \ge 50 \text{ mm}",
            r"l_h = 5 d_v; \quad \rho > 3 \, \%: \; 10 d_v",
        ],
    },
    "mechanical/R-4101": {
        "group": "concrete-columns",
        "slug": "r-4101-slender-column-moment",
        "featured_case": "R-4101-V1",
        "guidance": (
            "Use this for a slender column in a frame, after the moments at its ends are known. The column "
            "bows between its ends, and the force then acts beside its middle. The first lines tell whether "
            "this can be left out. If not, the larger end moment is raised. Take the design moment to "
            "mechanical/R-4104."
        ),
        "formulas_latex": [
            r"\text{not needed: } r_e \le 0.9, \; \mu_N = \frac{N}{f_c A} \le 0.9 \text{ and } r_l = \frac{l_c}{i} \le r_m = 34 - 12 r_e, \quad r_e = \pm \frac{M_1}{M_2}",
            r"M = k_M M_2, \quad k_M = C_m \eta_{ns} \ge 1.0",
            r"C_m = 0.7 + 0.3 r_e \ge 0.7",
            r"\eta_{ns} = 1 + \frac{1}{1300 \dfrac{M_2 / N + e_a}{h_0}} \left( \frac{l_c}{h} \right)^2 \zeta_c",
            r"\zeta_c = \frac{0.5 f_c A}{N} \le 1.0, \quad e_a = \max \left( 20 \text{ mm}, \frac{h}{30} \right)",
            r"i = \frac{h}{\sqrt{12}}, \quad \text{round: } \frac{h}{4}",
        ],
    },
    "mechanical/R-4102": {
        "group": "concrete-columns",
        "slug": "r-4102-storey-sway-factor",
        "featured_case": "R-4102-V1",
        "guidance": (
            "Use this for a building that wind or an earthquake moves sideways. The weight then stands beside "
            "the feet of the columns and pushes further. For a frame, enter one storey at a time. For a "
            "building with walls, enter the whole height. Programs that count this effect themselves need no "
            "factor."
        ),
        "formulas_latex": [
            r"M = M_{ns} + \eta_s M_s, \quad \eta_s = \frac{1}{1 - r_G}",
            r"\text{frame: } r_G = \frac{G}{D H_0}",
            r"\text{wall: } r_G = \frac{0.14 H^2 G}{B}",
            r"\Delta = \eta_{\Delta} \Delta_1, \quad \eta_{\Delta} = \frac{1}{1 - r_G / r_D}",
            r"\text{reduced stiffness: } 0.4 E_c I \text{ for beams}, \; 0.6 E_c I \text{ for columns}, \; 0.45 E_c I \text{ for walls } (0.7 \text{ without cracks})",
        ],
    },
    "mechanical/R-4103": {
        "group": "concrete-columns",
        "slug": "r-4103-bent-column-second-order",
        "featured_case": "R-4103-V2",
        "guidance": (
            "Use this for the columns of a single-storey workshop after a first-order analysis. The effective "
            "length comes from the table of the code for bents. Then design the section with the raised "
            "moment."
        ),
        "formulas_latex": [
            r"M = \eta_s M_0",
            r"\eta_s = 1 + \frac{1}{1500 \, e_i / h_0} \left( \frac{l_0}{h} \right)^2 \zeta_c",
            r"\zeta_c = \frac{0.5 f_c A}{N} \le 1",
            r"e_i = e_0 + e_a, \quad e_0 = \frac{M_0}{N}, \quad e_a = \max \left( 20 \text{ mm}, \; \frac{h}{30} \right)",
            r"A = b h + 2 (b_f - b) h_f",
        ],
    },
    "mechanical/R-4104": {
        "group": "concrete-columns",
        "slug": "r-4104-eccentric-column-bars",
        "featured_case": "R-4104-V1",
        "guidance": (
            "Use this to find the bars of a frame column. Try every load combination: with a large force more "
            "moment asks for more bars, but with a small force less axial force can be worse. Equal bars at "
            "both faces suit columns that wind or earthquakes bend both ways."
        ),
        "formulas_latex": [
            r"e_i = \frac{M}{N} + e_a, \quad e_a = \max \left( 20 \text{ mm}, \frac{h}{30} \right), \quad e = e_i + \frac{h}{2} - a_s",
            r"N = \alpha_1 f_c b x + f'_y A'_s - \sigma_s A_s",
            r"N e = \alpha_1 f_c b x \left( h_0 - \frac{x}{2} \right) + f'_y A'_s (h_0 - a'_s)",
            r"\sigma_s = f_y \text{ for } x \le x_b = \xi_b h_0, \text{ else } E_s \varepsilon_{cu} \left( \frac{\beta_1 h_0}{x} - 1 \right), \text{ between } -f'_y \text{ and } f_y",
            r"x < 2 a'_s: \quad N \left( e_i - \frac{h}{2} + a'_s \right) = f_y A_s (h_0 - a'_s)",
            r"\text{layout least}, \; N > f_c b h: \quad N \left( \frac{h}{2} - a'_s - \frac{M}{N} + e_a \right) \le f_c b h \left( \frac{h}{2} - a'_s \right) + f'_y A_s (h_0 - a'_s)",
            r"\text{each face at least } 0.20 \, \% \text{ of } b h, \text{ both together } A_{min} = 0.60, \; 0.55, \; 0.50 \, \% \text{ of } b h, \; 0.10 \, \% \text{ more above C60}",
            r"\text{with an earthquake } \gamma_{RE} N \text{ and } \gamma_{RE} M \text{ in place of } N \text{ and } M",
        ],
    },
    "mechanical/R-4105": {
        "group": "concrete-columns",
        "slug": "r-4105-eccentric-column-check",
        "featured_case": "R-4105-V1",
        "guidance": (
            "Use this to check a column whose bars are known. The strength is given along the line of "
            "constant eccentricity, so force and moment grow together. The second strength keeps the force "
            "and asks how much moment is left. Check both the largest and the smallest axial force."
        ),
        "formulas_latex": [
            r"N_u: \text{ the point of the strength curve with } M_s = N_u e_i, \quad \eta = \frac{N}{N_u}",
            r"e_i = \frac{M}{N} + e_a, \quad e_a = \max \left( 20 \text{ mm}, \frac{h}{30} \right)",
            r"N = \alpha_1 f_c b x + f'_y A'_s - \sigma_s A_s",
            r"M_s = \frac{\alpha_1 f_c b x (h - x)}{2} + f'_y A'_s \left( \frac{h}{2} - a'_s \right) + \sigma_s A_s \left( \frac{h}{2} - a_s \right)",
            r"\sigma_s = f_y \text{ for } x \le \xi_b h_0, \text{ else } E_s \varepsilon_{cu} \left( \frac{\beta_1 h_0}{x} - 1 \right), \text{ between } -f'_y \text{ and } f_y",
            r"x < 2 a'_s: \quad M_s = f_y A_s (h_0 - a'_s) + N \left( \frac{h}{2} - a'_s \right)",
            r"\text{different bars}, \; N > f_c b h: \quad N_u \le \frac{f_c b h \left( \dfrac{h}{2} - a'_s \right) + f'_y A_s (h_0 - a'_s)}{\dfrac{h}{2} - a'_s - \dfrac{M}{N} + e_a}",
            r"M_u = M_s - N e_a \text{ at the given } N",
            r"\text{with an earthquake all strengths are divided by } \gamma_{RE}",
        ],
    },
    "mechanical/R-4106": {
        "group": "concrete-columns",
        "slug": "r-4106-i-section-column",
        "featured_case": "R-4106-V1",
        "guidance": (
            "Use this for columns of workshops, T-shaped piers and box sections. The flange near the force "
            "gives a large pressed area, so the section saves concrete."
        ),
        "formulas_latex": [
            r"N = \alpha_1 f_c A_c (x) + f'_y A'_s - \sigma_s A_s",
            r"\sigma_s = f_y \text{ for } \xi \le \xi_b, \quad \sigma_s = \frac{f_y (\xi - \beta_1)}{\xi_b - \beta_1} \ge -f'_y \text{ else}",
            r"N (e_i + h_0 - y) = \alpha_1 f_c S_c (x) + f'_y A'_s (h_0 - a'_s)",
            r"x < 2 a'_s: \; N (e_i - y + a'_s) = f_y A_s (h_0 - a'_s)",
            r"M_u = N (e_i - e_a), \quad e_a = \max \left( 20 \text{ mm}, \; \frac{h}{30} \right)",
            r"\eta_r = \frac{N (y - a'_s - e_0 + e_a)}{f_c \left[ b h (h'_0 - \frac{h}{2}) + (b_f - b) h_f (h'_0 - \frac{h_f}{2}) + (b'_f - b) h'_f (\frac{h'_f}{2} - a'_s) \right] + f'_y A_s (h'_0 - a_s)}",
        ],
    },
    "mechanical/R-4107": {
        "group": "concrete-columns",
        "slug": "r-4107-column-web-bars",
        "featured_case": "R-4107-V1",
        "guidance": (
            "Use this for long columns and short walls that have bars along their sides too. The web bars add "
            "to the strength, mostly for bending together with a middle axial force."
        ),
        "formulas_latex": [
            r"N = \alpha_1 f_c [\xi b h_0 + (b_f - b) h_f] + f_y A_s - \sigma_s A_s + N_{sw}, \quad \xi = \frac{x}{h_0}, \quad h_0 = h - a_s",
            r"N e = \alpha_1 f_c \left[ \xi (1 - 0.5 \xi) b h_0^2 + (b_f - b) h_f \left( h_0 - \frac{h_f}{2} \right) \right] + f_y A_s (h_0 - a_s) + M_{sw}",
            r"N_{sw} = \left( 1 + \frac{\xi - \beta_1}{0.5 \beta_1 \omega} \right) f_{yw} A_{sw}, \quad \omega = \frac{h_{sw}}{h_0}, \quad h_{sw} = h_0 - a_s",
            r"M_{sw} = \left[ 0.5 - \left( \frac{\xi - \beta_1}{\beta_1 \omega} \right)^2 \right] f_{yw} A_{sw} h_{sw}, \quad \xi \le \beta_1 \text{ in both}",
            r"x \le x_b: \; \sigma_s = f_y, \quad \text{else } \sigma_s = E_s \varepsilon_{cu} \left( \frac{\beta_1 h_0}{x} - 1 \right) \ge -f_y",
            r"e_i = e - \frac{h}{2} + a_s, \quad e_a = \max \left( 20 \text{ mm}, \; \frac{h}{30} \right)",
            r"M_u = N (e_i - e_a)",
            r"\eta = \frac{M}{M_u}",
        ],
    },
    "mechanical/R-4108": {
        "group": "concrete-columns",
        "slug": "r-4108-ring-column",
        "featured_case": "R-4108-V1",
        "guidance": (
            "Use this for hollow piles, poles, towers and chimneys of concrete. Enter the moment at the foot "
            "with the effect of the sway. For bending without an axial force use the calculation for ring "
            "sections in bending."
        ),
        "formulas_latex": [
            r"N = \alpha \alpha_1 f_c A + (\alpha - \alpha_t) f_y A_s, \quad \alpha_t = 1 - 1.5 \alpha \ge 0",
            r"N e_i = \alpha_1 f_c A (r_1 + r_2) \frac{\sin \pi \alpha}{2 \pi} + f_y A_s r_s \frac{\sin \pi \alpha + \sin \pi \alpha_t}{\pi}",
            r"\alpha < \frac{1}{\pi} \arccos \frac{2 r_1}{r_1 + r_2}: \; N = \alpha \alpha_1 f_c A_2 \left( 1 - \frac{\sin 2 \pi \alpha}{2 \pi \alpha} \right) + (\alpha - \alpha_t) f_y A_s, \quad \alpha_t = 1.25 - 2 \alpha",
            r"N e_i = \frac{2}{3} \alpha_1 f_c A_2 r_2 \frac{\sin^3 \pi \alpha}{\pi} + f_y A_s r_s \frac{\sin \pi \alpha + \sin \pi \alpha_t}{\pi}, \quad A_2 = \pi r_2^2",
            r"M_u = N (e_i - e_a), \quad e_a = \max \left( 20 \text{ mm}, \; \frac{2 r_2}{30} \right)",
            r"\eta = \frac{M}{M_u}, \quad n = \frac{N}{f_c A}",
        ],
    },
    "mechanical/R-4109": {
        "group": "concrete-columns",
        "slug": "r-4109-force-moment-curve",
        "featured_case": "R-4109-V1",
        "guidance": (
            "Use this to draw the strength curve of a column by hand or to test a program. Above the balanced "
            "point more force costs moment, below it more force helps. Give a force to get the point of the "
            "curve at that level, and repeat with other forces to fill the curve in."
        ),
        "formulas_latex": [
            r"N = \alpha_1 f_c b x + f'_y A'_s - \sigma_s A_s",
            r"M = \frac{\alpha_1 f_c b x (h - x)}{2} + f'_y A'_s \left( \frac{h}{2} - a'_s \right) + \sigma_s A_s \left( \frac{h}{2} - a_s \right)",
            r"N_b, \; M_b \text{ at } x = x_b = \xi_b h_0; \quad N_h, \; M_h \text{ at } x = h",
            r"N_0 = \alpha_1 f_c b h + f'_y (A_s + A'_s)",
            r"\sigma_s = f_y \text{ for } x \le x_b, \text{ else } E_s \varepsilon_{cu} \left( \frac{\beta_1 h_0}{x} - 1 \right), \text{ between } -f'_y \text{ and } f_y; \quad \text{the concrete counts up to } x = h",
            r"x < 2 a'_s: \quad M = f_y A_s (h_0 - a'_s) + N \left( \frac{h}{2} - a'_s \right)",
            r"\text{with an earthquake all values are divided by } \gamma_{RE}",
        ],
    },
    "mechanical/R-4112": {
        "group": "concrete-columns",
        "slug": "r-4112-tension-member-bars",
        "featured_case": "R-4112-V2",
        "guidance": (
            "Use this for hangers, ties of arches and trusses, tank walls, and columns that an earthquake "
            "lifts. The concrete cracks through and the bars take the whole pull. When the pull acts between "
            "the bars, both faces are in tension. Crack width often asks for more bars than strength does."
        ),
        "formulas_latex": [
            r"e_0 = \frac{M}{N}, \quad \text{pull between the bars: } e_0 \le \frac{h}{2} - a_s",
            r"\text{between the bars or layout equal: } A_1 = \frac{N \left( \dfrac{h}{2} - a'_s + e_0 \right)}{f_y (h_0 - a'_s)}",
            r"\text{between the bars, layout least: } A_2 = \frac{N \left( \dfrac{h}{2} - a_s - e_0 \right)}{f_y (h_0 - a'_s)}",
            r"\text{outside: } N \left( e_0 - \frac{h}{2} + a_s \right) = \alpha_1 f_c b x \left( h_0 - \frac{x}{2} \right) + f'_y A_2 (h_0 - a'_s), \quad x \le \xi_b h_0, \; A_2 = 0 \text{ where it is not needed}",
            r"\text{outside: } A_1 = \frac{N + \alpha_1 f_c b x + f'_y A_2}{f_y}",
            r"A_{min} = \max \left( 0.20 \, \%, \; 0.45 \frac{f_t}{f_y} \right) b h; \quad \text{compressed bars that count: } 0.20 \, \% \text{ of } b h",
            r"\text{with an earthquake } \gamma_{RE} N \text{ and } \gamma_{RE} M \text{ in place of } N \text{ and } M",
        ],
    },
    "mechanical/R-4113": {
        "group": "concrete-columns",
        "slug": "r-4113-two-way-eccentric-tension",
        "featured_case": "R-4113-V1",
        "guidance": (
            "Use this for a tie or a hanger that is pulled and bent in both directions at once, with the same "
            "bars at opposite faces."
        ),
        "formulas_latex": [
            r"N \le N_u = \frac{1}{\dfrac{1}{N_{u0}} + \dfrac{e_0}{M_u}}",
            r"\frac{e_0}{M_u} = \sqrt{\left(\frac{e_x}{M_{ux}}\right)^2 + \left(\frac{e_y}{M_{uy}}\right)^2}, \quad e_x = \frac{M_x}{N}, \; e_y = \frac{M_y}{N}",
            r"N_{u0} = f_y A_t, \quad A_t = 4A_c + 2A_x + 2A_y",
            r"M_{ux} = f_y (2A_c + A_x)(h - 2a_s)",
            r"M_{uy} = f_y (2A_c + A_y)(b - 2a_s)",
            r"\eta = k_s = \frac{N}{N_u}",
        ],
    },
    "mechanical/R-4114": {
        "group": "concrete-columns",
        "slug": "r-4114-i-section-crack-width",
        "featured_case": "R-4114-V1",
        "guidance": (
            "Use this after the strength check of a column or a tie with a large moment. Enter forces in "
            "normal use, not design forces. Thin bars close together keep the cracks narrow."
        ),
        "formulas_latex": [
            r"\text{Push: } \sigma_{sq} = \frac{N_q (e - z)}{A_s z}, \quad e = \eta_s e_0 + y_s, \quad e_0 = \frac{M_q}{N_q}",
            r"z = \left[ 0.87 - 0.12 (1 - \gamma'_f) \left( \frac{h_0}{e} \right)^2 \right] h_0 \le 0.87 h_0, \quad \gamma'_f = \frac{(b'_f - b) h'_f}{b h_0}",
            r"\eta_s = 1 + \frac{1}{4000 e_0 / h_0} \left( \frac{l_0}{h} \right)^2, \quad 1 \text{ for } l_0 / h \le 14",
            r"\text{Pull: } \sigma_{sq} = \frac{N_q e}{A_s (h_0 - a'_s)}, \quad e = e_0 + h_0 - y_s - a'_s",
            r"\rho_{te} = \frac{A_s}{0.5 b h + (b_f - b) h_f} \ge 0.01, \quad \psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1",
            r"w_{max} = \alpha_{cr} \psi \frac{\sigma_{sq}}{E_s} \left( 1.9 c_s + \frac{0.08 d}{\nu \rho_{te}} \right), \quad \alpha_{cr} = 1.9 \text{ (push)}, \; 2.4 \text{ (pull)}",
        ],
    },
    "mechanical/R-4201": {
        "group": "concrete-columns",
        "slug": "r-4201-column-shear-strength",
        "featured_case": "R-4201-V1",
        "guidance": (
            "Use this for the ties of a column or a tie beam without an earthquake. Compression helps against "
            "shear, tension hurts. Take the axial force that acts at the same time as the shear force, not "
            "the largest one. Leave the spacing out to get the one that is needed."
        ),
        "formulas_latex": [
            r"V_u = \min(V_c + V_s + V_N, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"V_c = \frac{1.75}{\lambda + 1} f_t b h_0, \quad V_s = f_{yv} \frac{A_{sv}}{s} h_0, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"\text{compression: } V_N = 0.07 N, \quad N \le 0.3 f_c b h",
            r"\text{tension: } V_N = -0.2 N, \text{ but } V_u \ge V_s \text{ and } V_s \ge 0.36 f_t b h_0",
            r"\text{column: } \lambda = \frac{H_n}{2 h_0} \text{ or } \frac{M}{V h_0}, \; 1 \le \lambda \le 3; \quad \text{even load: } \lambda = 1.5; \quad \text{point loads: } \lambda = \frac{a}{h_0}, \; 1.5 \le \lambda \le 3",
            r"V_{max} = 0.25 \beta_c f_c b h_0 \text{ for } \frac{h_0}{b} \le 4, \quad 0.20 \beta_c f_c b h_0 \text{ for } \frac{h_0}{b} \ge 6, \text{ linear between}",
            r"s_{max} = \frac{A_{sv}}{a_n}, \quad a_n = \frac{V - V_c - V_N}{f_{yv} h_0}",
        ],
    },
    "mechanical/R-4203": {
        "group": "concrete-columns",
        "slug": "r-4203-two-way-column-shear",
        "featured_case": "R-4203-V1",
        "guidance": (
            "Use this for corner columns and other columns with shear forces in both directions at the same "
            "time. A column that is strong enough in each direction alone can still fail under both."
        ),
        "formulas_latex": [
            r"V = \sqrt{V_x^2 + V_y^2}, \quad \theta = \arctan \frac{V_y}{V_x}",
            r"V_{cx} = \frac{1.75}{\lambda_x + 1} f_t b h_0 + 0.07 N, \quad V_{ux} = V_{cx} + f_{yv} \frac{n_x \pi d_v^2}{4 s} h_0",
            r"V_{cy} = \frac{1.75}{\lambda_y + 1} f_t h b_0 + 0.07 N, \quad V_{uy} = V_{cy} + f_{yv} \frac{n_y \pi d_v^2}{4 s} b_0",
            r"\lambda_x = \frac{H_n}{2 h_0}, \quad \lambda_y = \frac{H_n}{2 b_0}, \quad 1 \le \lambda \le 3, \quad N \le 0.3 f_c b h",
            r"V_u = \frac{1}{\sqrt{\left( \dfrac{\cos \theta}{V_{ux}} \right)^2 + \left( \dfrac{\sin \theta}{V_{uy}} \right)^2}} \le V_{max}",
            r"V_{max} = 0.25 \beta_c f_c \min (b h_0, \; h b_0)",
            r"\eta = \frac{V}{V_u}",
        ],
    },
    "mechanical/R-4301": {
        "group": "concrete-seismic",
        "slug": "r-4301-strong-column-moment",
        "featured_case": "R-4301-V1",
        "guidance": (
            "Use this at every joint of a frame in a region with earthquakes. If columns yield first, a whole "
            "storey can fall. If beams yield first, the building bends but stands. So the code raises the "
            "column moments above those of the beams. At the foot of the ground storey the moment is raised "
            "as well."
        ),
        "formulas_latex": [
            r"S_c = \eta_c S_b, \text{ but at least } M_u + M_l",
            r"M_{ud} = k_c S_c \frac{M_u}{M_u + M_l}, \quad M_{ld} = k_c S_c \frac{M_l}{M_u + M_l}",
            r"\text{frames alone: } \eta_c = 1.5, \; 1.3, \; 1.2 \text{ for grades two, three, four}",
            r"\text{frames with walls: } \eta_c = 1.4, \; 1.2, \; 1.1, \; 1.1 \text{ for grades one to four}",
            r"\text{grade one in a frame structure or at intensity 9: } S_c = 1.2 S_{bua}",
            r"\text{foot of the ground storey, frames alone: } M_{ud} = k_c \eta_c M_u, \quad \eta_c = 1.7, \; 1.5, \; 1.3, \; 1.2",
            r"k_c = 1.1 \text{ for corner columns, else } 1.0",
        ],
    },
    "mechanical/R-4302": {
        "group": "concrete-seismic",
        "slug": "r-4302-seismic-column-force",
        "featured_case": "R-4302-V1",
        "guidance": (
            "Use this after mechanical/R-4301. A column that bends can sway back and forth many times, but a "
            "column that shears off drops the floor above. So the shear force is taken from the raised end "
            "moments and raised once more. Then size the ties with mechanical/R-4303."
        ),
        "formulas_latex": [
            r"V_d = k_c \eta_v \frac{M_s}{H_n}, \quad M_s = M_t + M_b, \quad V_d \ge k_c V_E",
            r"\text{frames alone: } \eta_v = 1.3, \; 1.2, \; 1.1 \text{ for grades two, three, four}",
            r"\text{frames with walls: } \eta_v = 1.4, \; 1.2, \; 1.1, \; 1.1 \text{ for grades one to four}",
            r"\text{grade one in a frame structure or at intensity 9: } \eta_v = 1.2, \quad M_s = M_{tua} + M_{bua}",
            r"k_c = 1.1 \text{ for corner columns, else } 1.0",
        ],
    },
    "mechanical/R-4303": {
        "group": "concrete-seismic",
        "slug": "r-4303-seismic-column-shear",
        "featured_case": "R-4303-V1",
        "guidance": (
            "Use this for the ties of a frame column under a load combination with an earthquake. Short "
            "columns, for example beside a low wall or a window band, attract much shear force and fail "
            "suddenly, so their section limit is lower. Take the smallest axial force that can act with the "
            "shear force."
        ),
        "formulas_latex": [
            r"V_u = \min(V_c + V_s + V_N, V_{max}), \quad \eta = \frac{V}{V_u}, \quad \gamma_{RE} = 0.85",
            r"V_c = \frac{1.05}{\lambda + 1} \frac{f_t b h_0}{\gamma_{RE}}, \quad V_s = \frac{f_{yv}}{\gamma_{RE}} \frac{A_{sv}}{s} h_0, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"\text{compression: } V_N = \frac{0.056 N}{\gamma_{RE}}, \quad N \le 0.3 f_c b h",
            r"\text{tension: } V_N = -\frac{0.2 N}{\gamma_{RE}}, \text{ but } V_u \ge V_s \text{ and } V_s \ge \frac{0.36 f_t b h_0}{\gamma_{RE}}",
            r"\lambda = \frac{H_n}{2 h_0} \text{ or } \frac{M}{V h_0}, \quad 1 \le \lambda \le 3",
            r"V_{max} = \frac{k_s \beta_c f_c b h_0}{\gamma_{RE}}, \quad k_s = 0.20 \text{ for } \lambda > 2, \text{ else } 0.15; \quad \text{transfer columns } 0.15",
            r"s_{max} = \frac{A_{sv}}{a_n}, \quad a_n = \frac{\gamma_{RE} (V - V_c - V_N)}{f_{yv} h_0}",
        ],
    },
    "mechanical/R-4304": {
        "group": "concrete-seismic",
        "slug": "r-4304-axial-force-ratio",
        "featured_case": "R-4304-V1",
        "guidance": (
            "Use this early for every column of a frame in a region with earthquakes. A column that is "
            "pressed too hard cannot bend much before it crushes. If the ratio is above its limit, a larger "
            "section or stronger concrete helps most, then denser ties, then extra bars in the core."
        ),
        "formulas_latex": [
            r"\mu_N = \frac{N}{f_c A}, \quad \eta = \frac{\mu_N}{\mu_l}, \quad N_l = \mu_l f_c A, \quad A_n = \frac{N}{\mu_l f_c}",
            r"\text{frames alone: } \mu_t = 0.65, \; 0.75, \; 0.85, \; 0.90 \text{ for grades one to four}",
            r"\text{with walls or a tube: } \mu_t = 0.75, \; 0.85, \; 0.90, \; 0.95",
            r"\text{columns that carry walls: } \mu_t = 0.60, \; 0.70 \text{ for grades one and two}",
            r"\text{C65, C70: } 0.05 \text{ less}; \quad \text{C75, C80: } 0.10 \text{ less}; \quad \lambda \le 2: \; 0.05 \text{ less}",
            r"\text{dense ties: } 0.10 \text{ more}; \quad \text{core bars: } 0.05 \text{ more}; \quad \text{both: } 0.15 \text{ more}; \quad \mu_l \le 1.05",
        ],
    },
    "mechanical/R-4305": {
        "group": "concrete-seismic",
        "slug": "r-4305-seismic-column-bars",
        "featured_case": "R-4305-V1",
        "guidance": (
            "Use this once the bars and ties of a frame column are chosen. The ends of a column get the "
            "largest moments in an earthquake, so the ties must stand close there. Corner columns, short "
            "columns and columns under walls need close ties over the whole height. Each rule that is not met "
            "gives its own warning."
        ),
        "formulas_latex": [
            r"\rho_{min} \text{ for grades one to four: } 0.90, 0.70, 0.60, 0.50 \, \%; \quad \text{frames alone } 1.00, 0.80, 0.70, 0.60 \, \%; \quad \text{corner and transfer columns } 1.10, 0.90, 0.80, 0.70 \, \%",
            r"\text{HRB400: } 0.05 \, \% \text{ more}; \quad \text{above C60: } 0.10 \, \% \text{ more}; \quad A_{min} = \rho_{min} b h, \quad A_f = 0.20 \, \% \text{ of } b h",
            r"l_d = \max \left( b, h, \frac{H_n}{6}, 500 \text{ mm} \right), \text{ at the foot at least } \frac{H_n}{3}",
            r"l_d = H_n \text{ for } \lambda \le 2, \text{ transfer columns, and corner columns of grades one and two}",
            r"s_{max} = \min(6 d, 100 \text{ mm}) \text{ for one}, \; \min(8 d, 100 \text{ mm}) \text{ for two}, \; \min(8 d, 150 \text{ mm}) \text{ for three and four } (100 \text{ mm at the foot})",
            r"150 \text{ mm above the foot: grade one with } d_v > 12 \text{ mm and } a_v \le 150 \text{ mm, grade two with } d_v \ge 10 \text{ mm and } a_v \le 200 \text{ mm}",
            r"\lambda \le 2 \text{ or transfer column: } s_{max} \le \min(6 d, 100 \text{ mm})",
            r"d_{min} = 10, 8, 8, 8 \text{ mm}; \quad 6 \text{ mm for three and four with sides up to } 400 \text{ mm}; \quad \text{transfer columns } 10 \text{ mm}",
            r"a_{max} = 200 \text{ mm for one}, \; \max(250 \text{ mm}, 20 d_v) \text{ for two and three}, \; 300 \text{ mm for four}; \quad s_o = 10 d \text{ for one and two}, \; 15 d \text{ for three and four}",
        ],
    },
    "mechanical/R-4306": {
        "group": "concrete-seismic",
        "slug": "r-4306-column-tie-volume",
        "featured_case": "R-4306-V1",
        "guidance": (
            "Use this with mechanical/R-4305 for the dense zones of a frame column. It asks how much tie "
            "steel wraps the core, counted by volume. A column with more axial force needs more, and spirals "
            "work better than square ties. Measure the core between the inner faces of the outer tie."
        ),
        "formulas_latex": [
            r"\rho_v = \max(\rho_1, \rho_2), \quad \rho_1 = \frac{\lambda_v f_c}{f_{yv}}, \quad f_c \text{ at least that of C35}",
            r"\lambda_v \text{ from Table 11.4.17 with } \mu_N, \text{ linear between the values}",
            r"\text{above C60: } \lambda_v \text{ is } 0.02 \text{ more for } \mu_N \le 0.6, \text{ else } 0.03 \text{ more}; \quad \text{transfer column: } 0.02 \text{ more}",
            r"\rho_2 = 0.8, \; 0.6, \; 0.4, \; 0.4 \, \% \text{ for grades one to four}; \quad \text{transfer column } 1.5 \, \%",
            r"\lambda \le 2: \; \rho_2 = 1.2 \, \%, \quad \text{grade one at intensity 9: } 1.5 \, \%",
            r"\rho_r = \frac{A_v (n_1 b_c + n_2 h_c)}{b_c h_c s}, \quad \text{round: } \frac{4 A_v}{d_{cor} s}, \quad A_v = \frac{\pi d_v^2}{4}",
            r"s_{max}: \text{ the spacing at which } \rho_r = \rho_v, \quad \eta = \frac{\rho_v}{\rho_r}",
        ],
    },
    "mechanical/R-4307": {
        "group": "concrete-seismic",
        "slug": "r-4307-transfer-column",
        "featured_case": "R-4307-V1",
        "guidance": (
            "Use this for columns that carry a transfer beam. If such a column fails, all storeys above lose "
            "their support. So the code raises its forces and asks for close ties over the whole height."
        ),
        "formulas_latex": [
            r"N = N_G + k_N N_E, \quad k_N = 1.5, \; 1.2 \text{ for grade one, two}",
            r"M = k_M M_0, \quad k_M = 1.5, \; 1.3 \text{ for grade one, two}, \; 1.1 \text{ times as much for a corner column}",
            r"V = V_0, \quad 1.1 V_0 \text{ for a corner column}",
            r"V_{max} = \frac{0.15 \beta_c f_c b h_0}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85, \quad \eta = \frac{V}{V_{max}}",
            r"n_c \le 10: \; V_{min} = 2 \, \% \cdot V_b \text{ for } n_s \le 2, \; 3 \, \% \text{ for more}",
            r"n_c > 10: \; V_{min} = 20 \, \% \cdot \frac{V_b}{n_c} \text{ for } n_s \le 2, \; 30 \, \% \text{ for more}",
            r"V_{c1} = \max (V_c, \; V_{min}), \quad k_V = \frac{V_{c1}}{V_c}",
            r"b_{min} = 450 \text{ mm}, \quad h_{min} = \max \left( \frac{L_b}{12}, \; 450 \text{ mm} \right)",
            r"s_{max} = \min (100 \text{ mm}, \; 6 d), \quad \rho_v = 1.5 \, \%",
        ],
    },
    "mechanical/R-4308": {
        "group": "concrete-seismic",
        "slug": "r-4308-special-grade-column",
        "featured_case": "R-4308-V1",
        "guidance": (
            "Use this for columns of very tall buildings, or of high buildings with walls that end on "
            "columns, where JGJ 3 asks for the special seismic grade."
        ),
        "formulas_latex": [
            r"M_c = k\, \eta_c M_b k_c, \quad \eta_c = 1.2 \cdot 1.4 = 1.68 \text{ at a joint}",
            r"M_c = k \cdot 1.8\, M_0 \text{ at a transfer end}",
            r"V_c = k\, \eta_{vc}\,\frac{M_s}{H_n}, \quad \eta_{vc} = 1.68, \quad k = 1.1 \text{ for corner columns}",
            r"N = N_G + 1.8 N_E \text{ for transfer columns}",
            r"\lambda_v = \lambda_{v,table} + 0.02, \quad +\,0.03 \text{ for transfer columns}",
            r"\rho_v = \lambda_v\,\frac{f_c}{f_{yv}} \ge 0.8\,\%, \quad \ge 1.6\,\% \text{ for transfer columns}",
            r"\rho_{min} = 1.4\,\%, \; 1.6\,\% \text{ for corner and transfer columns}, \quad A_{min} = \rho_{min} A",
        ],
    },
    "mechanical/R-4309": {
        "group": "concrete-seismic",
        "slug": "r-4309-high-strength-frame",
        "featured_case": "R-4309-V1",
        "guidance": (
            "Use this to see all extra rules at once when the concrete of a frame in an earthquake zone is "
            "stronger than C50."
        ),
        "formulas_latex": [
            r"\beta_c = 1.0 \text{ at C50 to } 0.8 \text{ at C80}",
            r"\Delta\mu = 0 \text{ up to C60}, \; 0.05 \text{ for C65, C70}, \; 0.10 \text{ for C75, C80}",
            r"\Delta\lambda = 0.02 \text{ for } \mu_N \le 0.6, \text{ else } 0.03, \quad \Delta\rho = 0.1\,\% \text{ above C60}",
            r"\rho_v = \lambda_v\,\frac{f_c}{f_{yv}}, \text{ at least } 0.8,\; 0.6,\; 0.4,\; 0.4\,\%",
            r"\rho_{max} = 3\,\% \text{ for HRB335}, \; 2.6\,\% \text{ for HRB400}",
            r"d_{min} = 12,\; 10,\; 10,\; 8 \text{ mm for grades one to four}",
            r"\tau_{max} = \frac{0.20 \beta_c f_c}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
        ],
    },
    "mechanical/R-4402": {
        "group": "concrete-columns",
        "slug": "r-4402-shaped-column-eccentricity",
        "featured_case": "R-4402-V1",
        "guidance": (
            "Use this before you check the bending strength of an L-, T- or cross-shaped column. Enter the "
            "two moments that act together with the axial force. The limbs run along x and y."
        ),
        "formulas_latex": [
            r"\eta_\alpha = 1 + \left( \frac{l_c}{r_\alpha} \right)^2 \frac{C}{e_i / r_\alpha}",
            r"C = \frac{1}{6000} \left[ 0.232 + 0.604 \frac{e_i}{r_\alpha} - 0.106 \left( \frac{e_i}{r_\alpha} \right)^2 \right]",
            r"e_i = \frac{\sqrt{M_x^2 + M_y^2}}{N} + e_a, \quad e_a = \max (20 \text{ mm}, \; 0.15 r_{min})",
            r"r_\alpha = \sqrt{\frac{I_\alpha}{A}}, \quad I_\alpha = I_y \cos^2 \alpha + I_x \sin^2 \alpha + 2 I_{xy} \sin \alpha \cos \alpha",
            r"\tan \alpha = \frac{M_x}{M_y}",
            r"\eta_\alpha = 1 \text{ if } \frac{l_c}{r_\alpha} \le 17.5; \quad \frac{l_c}{r_\alpha} \le 70",
        ],
    },
    "mechanical/R-4403": {
        "group": "concrete-columns",
        "slug": "r-4403-shaped-column-shear",
        "featured_case": "R-4403-V1",
        "guidance": (
            "Use this for the ties of an L-, T-, cross- or Z-shaped column. Check each direction with the "
            "limb that runs along the shear force. If the limit of the section governs, make the limb longer "
            "or thicker."
        ),
        "formulas_latex": [
            r"V_u = \min \left( \frac{V_t + V_s + V_N}{\gamma_{RE}}, \; V_{max} \right), \quad \gamma_{RE} = 0.85 \text{ with an earthquake, otherwise } 1",
            r"V_t = \frac{1.75}{\lambda + 1} f_t b_c h_{c0}, \; \text{with an earthquake } \frac{1.05}{\lambda + 1} f_t b_c h_{c0}; \quad 1 \le \lambda \le 3",
            r"V_s = f_{yv} \frac{A_{sv}}{s} h_{c0}, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"V_N = 0.07 N, \; \text{with an earthquake } 0.056 N; \quad N \le 0.3 f_c A \quad \text{(compression)}",
            r"V_N = -0.2 |N|, \quad V_u \ge \frac{V_s}{\gamma_{RE}}, \quad V_s \ge 0.36 f_t b_c h_{c0} \quad \text{(tension)}",
            r"V_{max} = 0.25 f_c b_c h_{c0}; \; \text{with an earthquake } \frac{k f_c b_c h_{c0}}{\gamma_{RE}}, \; k = 0.20 \; (\lambda > 2) \text{ or } 0.15 \; (\lambda \le 2)",
        ],
    },
    "mechanical/R-4404": {
        "group": "concrete-columns",
        "slug": "r-4404-shaped-column-axial-ratio",
        "featured_case": "R-4404-V1",
        "guidance": (
            "Use this to choose the size of a specially shaped column in an earthquake region. If the ratio "
            "is a little too high, hidden columns at the ends of the limbs help. For the ties, read λ_v from "
            "Table 6.2.9 of the code."
        ),
        "formulas_latex": [
            r"\mu_N = \frac{N}{f_c A} \le \mu_{lim}",
            r"\text{Frame, grades two to four: } \mu_{lim} = 0.50, 0.60, 0.70 \text{ (L, Z)}; \; 0.55, 0.65, 0.75 \text{ (T)}; \; 0.60, 0.70, 0.80 \text{ (cross)}",
            r"\text{With walls, grades one to four: } 0.40, 0.55, 0.65, 0.75 \text{ (L, Z)}; \; 0.45, 0.60, 0.70, 0.80 \text{ (T)}; \; 0.50, 0.65, 0.75, 0.85 \text{ (cross)}",
            r"-0.05 \text{ for } \lambda \le 2 \text{ and for HRB500}; \quad \text{hidden columns} +0.05 \text{ or} +0.10",
            r"\rho_n = \max \left( \lambda_v \frac{f_c}{f_{yv}}, \; \rho_{min} \right), \quad f_c \ge 16.7 \text{ MPa}",
            r"\rho_{min} = 1.0, \; 0.8, \; 0.6, \; 0.5 \%; \quad 1.2 \% \text{ if } \lambda \le 2",
        ],
    },
    "mechanical/R-4405": {
        "group": "concrete-joints",
        "slug": "r-4405-shaped-column-joint",
        "featured_case": "R-4405-V1",
        "guidance": (
            "Use this for the joints between frame beams and an L-, T- or cross-shaped column. These joints "
            "are thin and often need more ties than the column itself. Fibres in the concrete help when there "
            "is no room for more ties."
        ),
        "formulas_latex": [
            r"V_u = \min (V_t + V_s, \; V_{max}), \quad b_j = b_c, \; h_j = h_c",
            r"V_{max} = 0.26 \alpha \zeta_v \zeta_h f_c b_j h_j; \; \text{with an earthquake } \frac{0.21}{\gamma_{RE}} \alpha \zeta_N \zeta_v \zeta_h f_c b_j h_j",
            r"V_t = 1.38 \alpha \left( 1 + \frac{0.3 N}{f_c A} \right) \zeta_v \zeta_h f_t b_j h_j; \; \text{with an earthquake } \frac{1.1}{\gamma_{RE}} \alpha \zeta_N (\ldots); \; N \le 0.3 f_c A",
            r"V_s = \frac{f_{yv} A_{svj} (h_{b0} - a'_s)}{s \gamma_{RE}}",
            r"\zeta_v \text{ from Table 5.3.4-1; unequal limbs: } 1 + (\zeta_v - 1) \frac{h_f}{b_c}, \; 1 + (\zeta_v - 1) \frac{b_f}{h_c} \text{ or } 1 + (\zeta_v - 1) \frac{b_f h_f}{b_c h_c}",
            r"\alpha = 1; \; 1.1 \text{ with polypropylene fibres}; \; 1.2 \text{ with steel fibres}",
        ],
    },
    "mechanical/R-4501": {
        "group": "concrete-columns",
        "slug": "r-4501-column-slenderness-limit",
        "featured_case": "R-4501-V1",
        "guidance": (
            "Use this first for every column. If the slenderness is below the limit, you can leave out "
            "second-order effects. If not, go on with nominal stiffness or nominal curvature. The flexibility "
            "of each end compares the rotation of the joint with the stiffness of the column. Zero is fully "
            "fixed, and the code asks for at least 0.1."
        ),
        "formulas_latex": [
            r"l_e = \beta l, \quad \text{or } l_0 \text{ if given}",
            r"\text{braced: } \beta = 0.5 \sqrt{ \left( 1 + \frac{k_1}{0.45 + k_1} \right) \left( 1 + \frac{k_2}{0.45 + k_2} \right) }",
            r"\text{unbraced: } \beta = \max \left[ \sqrt{1 + \frac{10 k_1 k_2}{k_1 + k_2}}, \; \left( 1 + \frac{k_1}{1 + k_1} \right) \left( 1 + \frac{k_2}{1 + k_2} \right) \right]",
            r"\lambda = \frac{l_e}{i}, \quad i = \sqrt{\frac{I}{A_c}}",
            r"\lambda_{lim} = \frac{20 A B C}{\sqrt{n}}",
            r"n = \frac{N_{Ed}}{A_c f_{cd}}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"A = \frac{1}{1 + 0.2 \varphi_{ef}}, \quad \text{or } 0.7",
            r"B = \sqrt{1 + \frac{2 A_s f_{yd}}{A_c f_{cd}}}, \quad f_{yd} = \frac{f_{yk}}{1.15}, \quad \text{or } 1.1",
            r"C = 1.7 - r_m, \quad \text{or } 0.7, \quad \text{unbraced: always } 0.7",
            r"\eta = \frac{\lambda}{\lambda_{lim}}",
        ],
    },
    "mechanical/R-4502": {
        "group": "concrete-columns",
        "slug": "r-4502-geometric-imperfections",
        "featured_case": "R-4502-V1",
        "guidance": (
            "Use this because no column stands quite upright. For a single column take the eccentricity or "
            "the side force. For walls that brace a whole building take the side force of each floor, and add "
            "it to the wind. Many columns in a row lean less on average, and the code allows for this."
        ),
        "formulas_latex": [
            r"\theta_i = \frac{\alpha_h \alpha_m}{200}",
            r"\alpha_h = \frac{2}{\sqrt{l}}, \quad \frac{2}{3} \le \alpha_h \le 1, \quad l \text{ in m}",
            r"\alpha_m = \sqrt{0.5 \left( 1 + \frac{1}{m} \right)}",
            r"e_i = \theta_i \frac{l_0}{2}, \quad e_s = \frac{l_0}{400}, \quad M_i = N e_i",
            r"\text{column: } H_i = \theta_i N \text{ (unbraced)}, \quad 2 \theta_i N \text{ (braced)}",
            r"\text{bracing: } H_i = \theta_i (N_b - N_a), \quad \text{floor: } \theta_i \frac{N_a + N_b}{2}, \quad \text{roof: } \theta_i N_a",
            r"e_0 = \max \left( \frac{h}{30}, \; 20 \text{ mm} \right), \quad M_0 = N e_0",
        ],
    },
    "mechanical/R-4503": {
        "group": "concrete-columns",
        "slug": "r-4503-nominal-stiffness",
        "featured_case": "R-4503-V1",
        "guidance": (
            "Use this for a slender column when you know its bars, or as a start for a frame analysis with "
            "lower stiffness. If the axial force comes close to the buckling load, the moment grows very "
            "fast, so choose a larger section. After you change the bars, run it again."
        ),
        "formulas_latex": [
            r"M_m = k_M M_{0Ed}, \quad k_M = 1 + \frac{\beta}{N_B / N_{Ed} - 1}, \quad \beta = \frac{\pi^2}{c_0}",
            r"M_{0Ed} = \max(0.6 M_{02} + 0.4 M_{01}, \; 0.4 M_{02}) + N_{Ed} e_i",
            r"N_B = \frac{\pi^2 EI}{l_0^2}",
            r"EI = K_c E_{cd} I_c + K_s E_s A_s i_s^2, \quad E_{cd} = \frac{E_{cm}}{1.2}",
            r"\text{detailed } (\rho \ge 0.2 \, \%): \; K_c = \frac{k_1 k_2}{1 + \varphi_{ef}}, \; K_s = 1",
            r"k_1 = \sqrt{\frac{f_{ck}}{20}}, \quad k_2 = \min \left( \frac{n \lambda}{170}, \; 0.20 \right)",
            r"\text{simple } (\rho \ge 1 \, \%): \; K_c = \frac{0.3}{1 + 0.5 \varphi_{ef}}, \; K_s = 0",
            r"n = \frac{N_{Ed}}{A_c f_{cd}}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}, \quad \lambda = \frac{l_0}{\sqrt{I_c / A_c}}",
            r"E_{cm} = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3} \text{ MPa}, \quad E_s = 200000 \text{ MPa}",
            r"M_{Ed} = \max \left[ M_m, \; M_{02} + N_{Ed} e_i, \; N_{Ed} \max \left( \frac{h}{30}, 20 \text{ mm} \right) \right], \quad M_2 = M_m - M_{0Ed}, \quad \rho = \frac{A_s}{A_c}",
        ],
    },
    "mechanical/R-4504": {
        "group": "concrete-columns",
        "slug": "r-4504-nominal-curvature",
        "featured_case": "R-4504-V1",
        "guidance": (
            "Use this for a single slender column with a known effective length. It guesses how much the "
            "column bends when its bars yield. For most columns it is the quicker way. If the bars are spread "
            "along the sides, use a smaller effective depth, as 5.8.8.3 (2) of the code explains."
        ),
        "formulas_latex": [
            r"M_m = M_{0Ed} + M_2, \quad M_2 = N_{Ed} e_2",
            r"M_{0Ed} = \max(0.6 M_{02} + 0.4 M_{01}, \; 0.4 M_{02}) + N_{Ed} e_i",
            r"e_2 = \frac{\kappa l_0^2}{c}",
            r"\kappa = K_r K_\varphi \frac{\varepsilon_{yd}}{0.45 d}, \quad \varepsilon_{yd} = \frac{f_{yd}}{E_s}, \quad f_{yd} = \frac{f_{yk}}{1.15}, \quad E_s = 200000 \text{ MPa}",
            r"K_r = \min \left( \frac{1 + \omega - n}{1 + \omega - 0.4}, \; 1 \right)",
            r"\omega = \frac{A_s f_{yd}}{A_c f_{cd}}, \quad n = \frac{N_{Ed}}{A_c f_{cd}}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"K_\varphi = \max(1 + \beta \varphi_{ef}, \; 1), \quad \beta = 0.35 + \frac{f_{ck}}{200} - \frac{\lambda}{150}",
            r"\lambda = \frac{l_0}{\sqrt{I_c / A_c}}",
            r"M_{Ed} = \max \left[ M_m, \; M_{02} + N_{Ed} e_i, \; N_{Ed} \max \left( \frac{h}{30}, 20 \text{ mm} \right) \right]",
        ],
    },
    "mechanical/R-4505": {
        "group": "concrete-columns",
        "slug": "r-4505-biaxial-bending",
        "featured_case": "R-4505-V1",
        "guidance": (
            "Use this for corner columns and other columns that bend in both directions. First find the "
            "moment strength about each axis with the same axial force, for example with the strength curve "
            "in this group. Add the second-order part to both moments. Count the lean of the column only in "
            "the worse direction."
        ),
        "formulas_latex": [
            r"\eta = r_y^a + r_z^a \le 1, \quad r_y = \frac{M_y}{M_{Ry}}, \quad r_z = \frac{M_z}{M_{Rz}}",
            r"\text{rectangle: } a = 1.0, \; 1.5, \; 2.0 \text{ for } p \le 0.1, \; 0.7, \; 1.0",
            r"\text{circle: } a = 2",
            r"p = \frac{N_{Ed}}{N_{Rd}}, \quad N_{Rd} = A_c f_{cd} + A_s f_{yd}",
            r"f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"e_y = \frac{M_z}{N_{Ed}}, \quad e_z = \frac{M_y}{N_{Ed}}",
            r"r_e = \frac{\min(e_y / h, \; e_z / b)}{\max(e_y / h, \; e_z / b)}, \quad r_\lambda = \max \left( \frac{\lambda_y}{\lambda_z}, \frac{\lambda_z}{\lambda_y} \right)",
            r"r_\lambda \le 2 \text{ and } r_e \le 0.2: \; \text{separate checks are enough}",
        ],
    },
    "mechanical/R-4506": {
        "group": "concrete-columns",
        "slug": "r-4506-axial-moment-strength",
        "featured_case": "R-4506-V2",
        "guidance": (
            "Use this to choose the bars of a column. Enter the axial force and the moment with second-order "
            "effects, guess the bars, and read the needed steel. Check the smallest axial force too: below "
            "the balanced point, less force means less moment strength. The needed steel keeps your pattern "
            "of bars."
        ),
        "formulas_latex": [
            r"N_{Ed} = \sigma_c A_y + \sum A_i \sigma_i \; \Rightarrow \; x",
            r"M_{Rd} = \sigma_c S_y + \sum A_i \sigma_i \left( \frac{h}{2} - d_i \right)",
            r"\sigma_c = c \, \eta_c f_{cd}, \quad y = \min(\lambda x, h), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}, \quad c = 1.0 \text{ (rectangle)}, \; 0.9 \text{ (circle)}",
            r"f_{ck} \le 50 \text{ MPa: } \lambda = 0.8, \; \eta_c = 1.0, \quad \text{above: } \lambda = 0.8 - \frac{f_{ck} - 50}{400}, \; \eta_c = 1.0 - \frac{f_{ck} - 50}{200}",
            r"\sigma_i = E_s \varepsilon_i, \quad |\sigma_i| \le \frac{f_{yk}}{\gamma_s}, \quad E_s = 200000 \text{ MPa}",
            r"x \le h: \quad \varepsilon_i = \varepsilon_{cu3} \frac{x - d_i}{x}",
            r"x > h: \quad \varepsilon_i = \varepsilon_{c3} \frac{x - d_i}{x - (1 - \varepsilon_{c3} / \varepsilon_{cu3}) h}",
            r"M_{Ed} = \max \left[ M_{in}, \; N_{Ed} \max \left( \frac{h}{30}, 20 \text{ mm} \right) \right], \quad \eta = \frac{M_{Ed}}{M_{Rd}}",
            r"x_{bal} = \frac{\varepsilon_{cu3}}{\varepsilon_{cu3} + f_{yd} / E_s} d_{max}",
            r"A_y, \; S_y: \text{ area of the pressed zone of depth } y \text{ and its moment about the middle}",
        ],
    },
    "mechanical/R-4507": {
        "group": "concrete-columns",
        "slug": "r-4507-global-second-order",
        "featured_case": "R-4507-V1",
        "guidance": (
            "Use this early in the design of a building held by walls or cores. If the walls are stiff "
            "enough, you need no second order analysis of the whole building. Check both directions."
        ),
        "formulas_latex": [
            r"E_{cd} = \frac{E_{cm}}{\gamma_{CE}}, \quad E_{cm} = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3}",
            r"EI = 0.4 E_{cd} I_c \text{ (cracked)}, \; 0.8 E_{cd} I_c \text{ (uncracked)}",
            r"\text{Stiff base: } F_{lim} = k_1 \frac{n_s}{n_s + 1.6} \cdot \frac{E_{cd} I_c}{L^2}, \quad k_1 = 0.31 \text{ (cracked)}, \; 0.62 \text{ (uncracked)}",
            r"\xi = 7.8 \frac{n_s}{n_s + 1.6} \cdot \frac{1}{1 + 0.7 k}, \quad k = \frac{EI}{C_b L}",
            r"F_{BB} = \frac{\xi EI}{L^2}, \quad F_{VB} = \frac{F_{BB}}{1 + F_{BB} / S}",
            r"\text{Other cases: } F_{lim} = 0.1 F_{VB}",
            r"I_{req} = \frac{I_c F_{VEd}}{F_{lim}}",
        ],
    },
    "mechanical/R-4508": {
        "group": "concrete-columns",
        "slug": "r-4508-column-detailing",
        "featured_case": "R-4508-V1",
        "guidance": (
            "Use this after the design for strength, to check the rules for bars and ties. Close to a beam or "
            "slab, and where bars overlap, the ties stand closer. Every corner bar needs a tie around it, and "
            "no bar may be more than 150 mm from a bar that is held."
        ),
        "formulas_latex": [
            r"A_{min} = \max(A_N, \; 0.002 A_c), \quad A_N = \frac{0.10 N_{Ed}}{f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"A_{max} = 0.04 A_c, \quad A_{lap} = 0.08 A_c",
            r"\varphi_{min} = \max \left( 6 \text{ mm}, \; \frac{\varphi_{max}}{4} \right)",
            r"s_{max} = \min(20 \varphi, \; b, \; 400 \text{ mm}), \quad b: \text{ shorter side or diameter}",
            r"s_{end} = 0.6 s_{max}",
            r"l_d: \text{ longer side of the section}",
            r"A_s = n_b \frac{\pi \varphi^2}{4}, \quad \text{or } A_{in}, \quad \rho = \frac{A_s}{A_c}",
        ],
    },
    "mechanical/R-4509": {
        "group": "concrete-seismic",
        "slug": "r-4509-seismic-column-hoops",
        "featured_case": "R-4509-V1",
        "guidance": (
            "Use this for columns of frames in an earthquake zone. The hoops at the ends hold the core "
            "together when the cover breaks off. If you need more, cross-ties on the middle bars help more "
            "than thicker hoops. Do the check for both directions, and use the largest axial force of the "
            "seismic case."
        ),
        "formulas_latex": [
            r"V_{Ed} = \gamma_{Rd} \frac{M_1 \min(1, r_1) + M_2 \min(1, r_2)}{l_{cl}}, \quad \gamma_{Rd} = 1.1 \text{ (DCM)}, \; 1.3 \text{ (DCH)}",
            r"\nu_d = \frac{N_{Ed}}{b_c h_c f_{cd}}, \quad f_{cd} = \frac{f_{ck}}{\gamma_c}, \quad \nu_{max} = 0.65 \text{ (DCM)}, \; 0.55 \text{ (DCH)}",
            r"T_1 \ge T_C: \; \mu_\varphi = 2 q_o - 1, \quad T_1 < T_C: \; \mu_\varphi = 1 + 2 (q_o - 1) \frac{T_C}{T_1}, \quad \text{class B: } 1.5 \mu_\varphi",
            r"\alpha \omega_{req} = 30 \mu_\varphi \nu_d \varepsilon_{syd} \frac{b_c}{b_o} - 0.035, \quad \varepsilon_{syd} = \frac{f_{yk}}{1.15 E_s}, \quad b_o = b_c - 2 c_h",
            r"\omega_{req} \ge 0.08 \text{ (DCM, base)}, \quad 0.12 \text{ (DCH, base)}, \quad 0.08 \text{ (DCH, above)}",
            r"\alpha = \left( 1 - \frac{\sum b_i^2}{6 b_o h_o} \right) \left( 1 - \frac{s}{2 b_o} \right) \left( 1 - \frac{s}{2 h_o} \right), \quad h_o = h_c - 2 c_h",
            r"\omega_{wd} = \frac{A_1 (n_b h_o + n_h b_o)}{b_o h_o s} \cdot \frac{f_{ywd}}{f_{cd}}, \quad A_1 = \frac{\pi d_{bw}^2}{4}, \quad f_{ywd} = \frac{f_{ywk}}{1.15}",
            r"\text{DCM: } s_{max} = \min \left( \frac{b_o}{2}, 175 \text{ mm}, 8 d_{bL} \right), \quad \text{DCH: } \min \left( \frac{b_{in}}{3}, 125 \text{ mm}, 6 d_{bL} \right)",
            r"\text{DCM: } l_{cr} = \max \left( h_c, \frac{l_{cl}}{6}, 450 \text{ mm} \right), \quad \text{DCH: } \max \left( 1.5 h_c, \frac{l_{cl}}{6}, 600 \text{ mm} \right), \quad \frac{l_{cl}}{h_c} < 3: \; l_{cl}",
            r"d_{min} = 6 \text{ mm}, \quad \text{DCH also } 0.4 d_{bM} \sqrt{\frac{f_{ydL}}{f_{ydw}}}",
            r"b_i = \max \left( \frac{b_o}{n_b - 1}, \frac{h_o}{n_h - 1} \right), \quad b_{max} = 200 \text{ mm (DCM)}, \; 150 \text{ mm (DCH)}, \quad \rho_l = \frac{A_s}{b_c h_c}",
        ],
    },
    "mechanical/R-4601": {
        "group": "concrete-columns",
        "slug": "r-4601-aci-column-strength",
        "featured_case": "R-4601-V1",
        "guidance": (
            "Use this to check a rectangular or round column with an axial force and a moment about one axis. For a "
            "slender column, first enlarge the moment with R-4602. This is the 1995 edition: use it to check "
            "old calculations."
        ),
        "formulas_latex": [
            r"P_n = 0.85 f_{ck} A_c + \sum \sigma_s A_b, \quad M_n = 0.85 f_{ck} A_c y_c + \sum \sigma_s A_b \left( \frac{h}{2} - y \right)",
            r"\sigma_s = 29000000 \cdot 0.003 \frac{c - y}{c} \text{ in psi}, \quad -f_{yk} \le \sigma_s \le f_{yk}",
            r"A_c \text{: part of the section with the depth } \beta_1 c, \text{ less the bars in it}",
            r"\beta_1 = 0.85 - 0.05 \frac{f_{ck} - 4000}{1000}, \quad 0.65 \le \beta_1 \le 0.85, \quad f_{ck} \text{ in psi}",
            r"\varphi P_{max} = 0.80 \cdot 0.70 P_o \text{ (ties)}, \quad 0.85 \cdot 0.75 P_o \text{ (spiral)}",
            r"P_o = 0.85 f_{ck} (A_g - A_{st}) + f_{yk} A_{st}",
            r"\varphi = 0.70 \text{ or } 0.75, \quad \text{in line up to } 0.90 \text{ for } P_u \text{ from } 0.10 f_{ck} A_g \text{ down to } 0",
            r"\text{that limit is } \varphi P_b \text{ if smaller and } f_{yk} > 60000 \text{ psi or } \frac{h - 2 d_1}{h} < 0.70",
            r"\text{Balanced point: } c = \frac{87000}{87000 + f_{yk}} d, \quad f_{yk} \text{ in psi}",
        ],
    },
    "mechanical/R-4602": {
        "group": "concrete-columns",
        "slug": "r-4602-aci-moment-magnifier",
        "featured_case": "R-4602-V1",
        "guidance": (
            "Use this for a long, thin column. The axial force bends it further, so the moment for the "
            "section check must be larger. Then check the section with R-4601. This is the 1995 edition: use "
            "it to check old calculations."
        ),
        "formulas_latex": [
            r"\lambda = \frac{k l_u}{r}, \quad r = 0.30 h \text{ (rectangle)}, \quad 0.25 h \text{ (circle)}",
            r"\text{Nonsway: } \lambda_{lim} = 34 - 12 \frac{M_1}{M_2}, \quad \frac{M_1}{M_2} \ge -0.5",
            r"\text{Sway: } \lambda_{lim} = 22, \quad M_e = M_2 + \delta_s M_{2s}",
            r"P_c = \frac{\pi^2 EI}{(k l_u)^2}",
            r"EI = \frac{0.4 E_c I_g}{1 + \beta_d} \quad \text{or} \quad \frac{0.2 E_c I_g + E_s I_{se}}{1 + \beta_d}",
            r"M_c = \delta_{ns} \max (M_e, M_{min}), \quad M_{min} = P_u (0.6 \text{ in} + 0.03 h)",
            r"\delta_{ns} = \frac{C_m}{1 - \frac{P_u}{0.75 P_c}} \ge 1",
            r"C_m = 0.6 + 0.4 \frac{M_1}{M_2} \ge 0.4, \quad 1 \text{ with side loads}",
            r"\delta_s = \frac{1}{1 - Q} \le 1.5, \quad \text{or } \frac{1}{1 - \frac{\Sigma P_u}{0.75 \, \Sigma P_c}}",
            r"\text{Sway frames need } \delta_{ns} \text{ with } k = 1 \text{ for } \frac{l_u}{r} > \frac{35}{\sqrt{P_u / (f_{ck} A_g)}}",
        ],
    },
    "mechanical/R-4603": {
        "group": "concrete-columns",
        "slug": "r-4603-aci-column-details",
        "featured_case": "R-4603-V1",
        "guidance": (
            "Use this for the details of a column: enough bars, ties or a spiral that are close enough, and "
            "the shear strength. This is the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"A_{min} = 0.01 A_g, \quad A_{max} = 0.08 A_g",
            r"\text{Ties: } s_{max} = \min (16 d_b, \; 48 d_t, \; \text{smallest side})",
            r"d_m = \frac{3}{8} \text{ in for bars up to No. 10 (32 mm)}, \quad \text{else } \frac{1}{2} \text{ in}",
            r"\rho_s = 0.45 \left( \frac{A_g}{A_c} - 1 \right) \frac{f_{ck}}{f_{yv}}, \quad A_c = \frac{\pi D_c^2}{4}",
            r"\rho_1 = \frac{4 A_t (D_c - d_t)}{D_c^2 s}, \quad A_t = \frac{\pi d_t^2}{4}",
            r"\text{Spiral: } s_{max} \text{ from } \rho_1 = \rho_s, \quad \text{clear gap at most 3 in}",
            r"\varphi V_c = 0.85 \cdot 2 \left( 1 + \frac{N_u}{2000 A_g} \right) \sqrt{f_{ck}} b d \text{ in psi}",
            r"\varphi V_n = \varphi V_c + \frac{0.85 A_v f_{yv} d}{s}",
            r"s_v = \frac{d}{2} \le 24 \text{ in}, \quad \text{half of it for } V_s > 4 \sqrt{f_{ck}} b d",
        ],
    },
    "mechanical/R-4604": {
        "group": "concrete-seismic",
        "slug": "r-4604-aci-special-frame-column",
        "featured_case": "R-4604-V1",
        "guidance": (
            "Use this for a column of a frame that must bend back and forth in a strong earthquake. It checks "
            "that the column is stronger than the beams, the close ties at its ends and the shear. This is "
            "the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"r_m = \frac{\Sigma M_e}{\Sigma M_g} \ge \frac{6}{5}",
            r"A_r = \max\left[0.09,\; 0.3\left(\frac{A_g}{A_{ch}} - 1\right)\right]\frac{s h_c f_{ck}}{f_{yv}} \text{ (rectangle)}",
            r"\rho_s = \max\left[0.12,\; 0.45\left(\frac{A_g}{A_c} - 1\right)\right]\frac{f_{ck}}{f_{yv}}, \quad A_c = \frac{\pi h_c^2}{4} \text{ (circle)}",
            r"A_r = \frac{\rho_s h_c^2 s}{4(h_c - d_t)}, \quad d_t \text{ is the diameter of the bar}",
            r"s_{max} = \min\left(\tfrac{1}{4} \text{ smaller side},\; 4 \text{ in}\right), \quad l_o = \max\left(h,\; \frac{H_n}{6},\; 18 \text{ in}\right), \quad s_m = \min(6 d_b,\; 6 \text{ in})",
            r"V_e = \frac{M_{pr1} + M_{pr2}}{H_n} \ge V_a",
            r"\varphi V_n = 0.85\left[2\left(1 + \frac{P_u}{2000 A_g}\right)\sqrt{f_{ck}}\, b d + \frac{A_{sh} f_{yv} d}{s}\right] \text{ (psi)}",
            r"1\,\% \le \rho_g \le 6\,\%",
        ],
    },
    "mechanical/R-4701": {
        "group": "concrete-columns",
        "slug": "r-4701-short-column",
        "featured_case": "R-4701-V1",
        "guidance": (
            "Use this first for every column. It tells you if the column is short, and gives the axial "
            "strength of a short column with a small eccentricity. For a column of a frame, enter the "
            "stiffness I/l of the columns and beams that meet at both ends, added up. Use the stability index "
            "to see if the storey can sway."
        ),
        "formulas_latex": [
            r"l_{ex} = k l, \quad \lambda_x = \frac{l_{ex}}{h}, \quad \lambda_y = \frac{k_y l}{b}",
            r"k = 0.65, \; 0.80, \; 1.00 \text{ (ends stay in place)}; \quad 1.20, \; 1.50, \; 2.00, \; 2.00 \text{ (others)}",
            r"\text{Frame: } \beta = \frac{K_c}{K_c + m K_b}, \quad m = 0.5 \text{ (no sway)}, \; 1.5 \text{ (sway)}, \quad g = \frac{1 - \beta}{\beta}",
            r"\text{No sway: } \left( \frac{s}{4} + g_1 \right) \left( \frac{s}{4} + g_2 \right) = \left( \frac{t}{4} \right)^2, \quad k = \frac{\pi}{u}",
            r"s = \frac{u (\sin u - u \cos u)}{D_u}, \quad t = \frac{u (u - \sin u)}{D_u}, \quad D_u = 2 - 2 \cos u - u \sin u",
            r"\text{Sway: } \left( \frac{u}{4 \tan u} + g_1 \right) \left( \frac{u}{4 \tan u} + g_2 \right) = \left( \frac{u}{4 \sin u} \right)^2, \quad k = \frac{\pi}{u} \ge 1.2",
            r"e_x = \max \left( \frac{l}{500} + \frac{h}{30}, \; 20 \text{ mm} \right), \quad e_y \text{ with } b",
            r"P_R = 0.4 f_{ck} (A_g - A_{sc}) + 0.67 f_{yk} A_{sc}, \quad \lambda < 12, \; e_x \le 0.05 h, \; e_y \le 0.05 b",
            r"\rho_h \ge \rho_{min}: \; 1.05 P_R",
            r"\rho_h = \frac{\pi \varphi_h^2 (D_c - \varphi_h)}{D_c^2 s_h}, \quad \rho_{min} = 0.36 \left( \frac{A_g}{A_c} - 1 \right) \frac{f_{ck}}{f_{yh}}, \quad A_c = \frac{\pi D_c^2}{4}",
            r"Q = \frac{\Sigma P \, \Delta_u}{H_u h_s}, \quad \eta = \frac{P_u}{P_R}, \quad p = \frac{A_{sc}}{A_g}",
        ],
    },
    "mechanical/R-4703": {
        "group": "concrete-columns",
        "slug": "r-4703-column-interaction",
        "featured_case": "R-4703-V2",
        "guidance": (
            "Use this to choose the bars of a column. Enter the axial force and the moment, guess the bars, "
            "and read the needed steel. For a slender column, enter the moment with the added part. Check the "
            "smallest axial force too: below the balanced point, less force means less moment strength."
        ),
        "formulas_latex": [
            r"P_u = \int \sigma_c \, dA + \sum A_i (\sigma_i - \sigma_{ci}) \; \Rightarrow \; x_u",
            r"M_R = \int \sigma_c \left( \frac{h}{2} - y \right) dA + \sum A_i (\sigma_i - \sigma_{ci}) \left( \frac{h}{2} - y_i \right)",
            r"\sigma_c = f_{cd} (2 e - e^2), \quad e = \min \left( \frac{\varepsilon}{0.002}, \; 1 \right), \quad f_{cd} = \frac{0.67 f_{ck}}{1.5}",
            r"x_u \le h: \; \varepsilon = 0.0035 \frac{x_u - y}{x_u}",
            r"x_u > h: \; \varepsilon = 0.002 \frac{x_u - y}{x_u - 3 h / 7}",
            r"\sigma_i: \text{ Figure 23 of the code}, \; \le 0.87 f_{yk}, \quad \sigma_{ci}: \text{ stress of the concrete at the bar}",
            r"e_{min} = \max \left( \frac{l}{500} + \frac{h}{30}, \; 20 \text{ mm} \right), \quad M_u = \max(M_{in}, \; P_u e_{min}), \quad \eta = \frac{M_u}{M_R}",
            r"P_b, \; M_b: \text{ at } x_u = \frac{0.0035}{0.0055} y_{max}, \quad y_{max}: \text{ depth of the outer bars}",
            r"y: \text{ depth from the pressed edge}, \quad p = \frac{A_{sc}}{A_g}",
        ],
    },
    "mechanical/R-4704": {
        "group": "concrete-columns",
        "slug": "r-4704-biaxial-bending",
        "featured_case": "R-4704-V1",
        "guidance": (
            "Use this for corner columns and for other columns with moments in both directions. First find "
            "the moment strength about each axis for this axial force with mechanical/R-4703. Do not enter "
            "the strength for pure bending. If the size and length are known, enter them to see the least "
            "moments too."
        ),
        "formulas_latex": [
            r"U = r_x^{\alpha_n} + r_y^{\alpha_n} \le 1, \quad r_x = \frac{M_{ux}}{M_{x1}}, \quad r_y = \frac{M_{uy}}{M_{y1}}",
            r"P_{uz} = 0.45 f_{ck} (A_g - A_{sc}) + 0.75 f_{yk} A_{sc}, \quad \nu = \frac{P_u}{P_{uz}}",
            r"\nu \le 0.2: \; \alpha_n = 1, \quad \text{between: } \alpha_n = 1 + \frac{\nu - 0.2}{0.6}, \quad \nu \ge 0.8: \; \alpha_n = 2",
            r"\eta = U^{1 / \alpha_n}",
            r"M_{x0} = P_u \max \left( \frac{l}{500} + \frac{h}{30}, 20 \text{ mm} \right), \quad M_{y0} = P_u \max \left( \frac{l}{500} + \frac{b}{30}, 20 \text{ mm} \right)",
        ],
    },
    "mechanical/R-4705": {
        "group": "concrete-columns",
        "slug": "r-4705-slender-column",
        "featured_case": "R-4705-V1",
        "guidance": (
            "Use this when mechanical/R-4701 says that the column is slender. A slender column bows, and the "
            "axial force beside the bow makes more moment. Give the smaller end moment a minus sign if the "
            "column bends in an S shape. The balanced force comes from mechanical/R-4703; without it nothing "
            "is taken off."
        ),
        "formulas_latex": [
            r"\lambda_x = \frac{l_{ex}}{h}, \quad \lambda_y = \frac{l_{ey}}{b}",
            r"\lambda_x \ge 12: \; M_{ax} = k_x \frac{P_u h}{2000} \lambda_x^2, \quad \lambda_y \ge 12: \; M_{ay} = k_y \frac{P_u b}{2000} \lambda_y^2",
            r"k_x = \min \left( \frac{P_{uz} - P_u}{P_{uz} - P_{bx}}, \; 1 \right), \quad k_y \text{ with } P_{by}",
            r"P_{uz} = 0.45 f_{ck} (b h - A_{sc}) + 0.75 f_{yk} A_{sc}",
            r"\text{No sway: } M_{ix} = \max(0.4 M_{x1} + 0.6 M_{x2}, \; 0.4 M_{x2})",
            r"\text{Sway, or loads across the column: } M_{ix} = M_{x2}",
            r"M_{x0} = P_u \max \left( \frac{l}{500} + \frac{h}{30}, \; 20 \text{ mm} \right)",
            r"M_{ux} = \max \left[ \max(M_{ix}, M_{x0}) + M_{ax}, \; M_{x2} \right]",
            r"\text{Direction } y \text{ in the same way, with } b, \; M_{y1}, \; M_{y2}",
        ],
    },
    "mechanical/R-4706": {
        "group": "concrete-seismic",
        "slug": "r-4706-ductile-column",
        "featured_case": "R-4706-V1",
        "guidance": (
            "Use this for columns of frames that resist earthquakes. If the hoops are too weak, cross-ties "
            "that shorten the free legs help more than thicker hoops. Enter the moment strengths of the beams "
            "to get the shear force and the check that the columns are stronger than the beams."
        ),
        "formulas_latex": [
            r"\text{Rectangle: } A_{req} = \max \left[ 0.18 \left( \frac{A_g}{A_k} - 1 \right), \; 0.05 \right] \frac{s_v h_l f_{ck}}{f_{yv}}",
            r"\text{Circle: } A_{req} = \max \left[ 0.09 \left( \frac{A_g}{A_k} - 1 \right), \; 0.024 \right] \frac{s_v D_k f_{ck}}{f_{yv}}",
            r"A_k = (b - 2 c)(h - 2 c), \quad \text{circle: } A_k = \frac{\pi D_k^2}{4}, \; D_k = h - 2 c",
            r"A_{sh} = \frac{\pi \varphi_t^2}{4}, \quad \eta = \frac{A_{req}}{A_{sh}}, \quad s_A = \frac{s_v A_{sh}}{A_{req}}",
            r"s_1 = \min \left( \frac{b_s}{4}, \; 6 d_b, \; 100 \text{ mm} \right), \quad s_2 = \frac{b_s}{2}, \quad b_s: \text{ shorter side}",
            r"l_o = \max \left( \text{longer side}, \; \frac{l_c}{6}, \; 450 \text{ mm} \right)",
            r"\varphi_{min} = 8 \text{ mm for long bars up to } 32 \text{ mm, else } 10 \text{ mm}",
            r"\nu = \frac{P_u}{A_g f_{ck}} \le 0.40, \quad b_{min} = \max(300 \text{ mm}, \; 20 d_{bb})",
            r"V_h = \frac{1.4 \max(M_{h1} + M_{s2}, \; M_{s1} + M_{h2})}{h_{st}}, \quad V_u = \max(V_h, V_a)",
            r"M_{req} = 1.4 \max(M_{h1} + M_{s2}, \; M_{s1} + M_{h2}), \quad r_c = \frac{M_c}{\max(M_{h1} + M_{s2}, \; M_{s1} + M_{h2})} \ge 1.4",
        ],
    },
    "mechanical/R-4801": {
        "group": "concrete-columns",
        "slug": "r-4801-workshop-bent",
        "featured_case": "R-4801-V1",
        "guidance": (
            "Use this for the columns of a one-storey workshop with cranes. The stiff roof beam ties the "
            "column tops together, so each column takes a share of the force that fits its stiffness."
        ),
        "formulas_latex": [
            r"\delta = \frac{H^3}{3 E_c I_l} \left[ 1 + \left( \frac{H_u}{H} \right)^3 \left( \frac{I_l}{I_u} - 1 \right) \right]",
            r"\Delta_q = \frac{q H^4}{8 E_c I_l} \left[ 1 + \left( \frac{H_u}{H} \right)^4 \left( \frac{I_l}{I_u} - 1 \right) \right]",
            r"\Delta_M = \frac{M (H^2 - H_u^2)}{2 E_c I_l}",
            r"\Delta_T = T \int_y^H \frac{s (s - y)}{E_c I} \, ds",
            r"u = \frac{W + \sum \Delta_i / \delta_i}{\sum 1 / \delta_i}, \quad X_i = \frac{u - \Delta_i}{\delta_i}",
            r"M_0 = X H + \frac{q H^2}{2} + T (H - y) + M, \quad V_0 = X + q H + T",
        ],
    },
    "mechanical/R-4803": {
        "group": "concrete-columns",
        "slug": "r-4803-workshop-column-links",
        "featured_case": "R-4803-V1",
        "guidance": (
            "Use this for concrete columns of single storey workshops in an earthquake region. Choose the "
            "zone of the column, and read how long the close links must run and how thick they are."
        ),
        "formulas_latex": [
            r"\text{top: } l_z = \max(500 \text{ mm}, h)",
            r"\text{crane girder: } l_z = h_c + 300 \text{ mm}; \quad \text{corbel: } l_z = h_b",
            r"\text{base: } l_z = h_f + 500 \text{ mm}; \quad \text{brace or restraint: } l_z \ge 600 \text{ mm}",
            r"d_{min} \text{ from Table 11.5.2}, \quad s_{max} = 100 \text{ mm}",
            r"\text{restraint within } 2 h: \; l_1 = h, \; l_2 = \max\left(\frac{h}{2}, 300 \text{ mm}\right)",
            r"\frac{h}{6} \le e_0 \le \frac{h}{4}: \; \rho_{min} = 1.2 \% \text{ (one)}, \; 1.0 \% \text{ (two)}, \; 0.8 \% \text{ (three, four)}",
        ],
    },
    "mechanical/R-4804": {
        "group": "concrete-joints",
        "slug": "r-4804-low-roof-corbel",
        "featured_case": "R-4804-V1",
        "guidance": (
            "Use this for workshops with a high and a low bay. In an earthquake the low roof pulls at the "
            "column, and many of these corbels were torn off in past earthquakes."
        ),
        "formulas_latex": [
            r"a_u = \max(a, 0.3 h_0)",
            r"A_{s1} = \gamma_{RE} \frac{N_G a_u}{0.85 h_0 f_y}",
            r"A_{s2} = \gamma_{RE} \frac{1.2 N_E}{f_y}",
            r"A_{min} = \max\left(0.0020 b h, 0.45 \frac{f_t}{f_y} b h, 452 \text{ mm}^2\right)",
            r"A_s = \max(A_{s1}, A_{min}) + A_{s2}",
            r"\rho = \frac{\max(A_{s1}, A_{min})}{b h_0}",
        ],
    },
    "mechanical/R-5001": {
        "group": "concrete-walls",
        "slug": "r-5001-wall-bending-strength",
        "featured_case": "R-5001-V1",
        "guidance": (
            "Use this for the vertical bars of a shear wall. Give the axial force and the moment of one load "
            "combination, and it returns the bars that each end needs. With known bars it checks the wall. "
            "More axial force often helps a wall, so try the smallest one too. Spread bars count only where "
            "they are pulled."
        ),
        "formulas_latex": [
            r"N = A'_s f'_y - A_s \sigma_s - N_{sw} + N_c, \quad A'_s = A_s",
            r"M_u = A'_s f'_y (h_{w0} - a'_s) - M_{sw} + M_c - N \left( h_{w0} - \frac{h_w}{2} \right), \quad h_{w0} = h_w - a'_s",
            r"N_c = \alpha_1 f_c b_w x + \alpha_1 f_c (b'_f - b_w) \min(x, h'_f)",
            r"M_c = \alpha_1 f_c b_w x \left( h_{w0} - \frac{x}{2} \right) + \alpha_1 f_c (b'_f - b_w) \min(x, h'_f) \left( h_{w0} - \frac{\min(x, h'_f)}{2} \right)",
            r"x \le x_b = \xi_b h_{w0}: \quad \sigma_s = f_y, \quad N_{sw} = (h_{w0} - 1.5 x) b_w f_{yw} \rho_w, \quad M_{sw} = N_{sw} \frac{h_{w0} - 1.5 x}{2}",
            r"x > x_b: \quad \sigma_s = \frac{f_y}{\xi_b - \beta_1} \left( \frac{x}{h_{w0}} - \beta_1 \right), \quad N_{sw} = M_{sw} = 0",
            r"\text{with an earthquake } \gamma_{RE} N \text{ and } \gamma_{RE} M \text{ in place of } N \text{ and } M, \quad \gamma_{RE} = 0.85",
        ],
    },
    "mechanical/R-5002": {
        "group": "concrete-walls",
        "slug": "r-5002-wall-in-tension",
        "featured_case": "R-5002-V1",
        "guidance": (
            "Use this when wind or an earthquake lifts one of two coupled walls, so that it is pulled instead "
            "of pressed. The formula joins the strength for a pure pull and for pure bending by a straight "
            "line. If the whole section is in tension, the wall cracks through and becomes very soft, so try "
            "to avoid it."
        ),
        "formulas_latex": [
            r"N_u = \frac{1}{\dfrac{1}{N_{0u}} + \dfrac{e_0}{M_{wu}}}, \quad e_0 = \frac{M}{N}, \quad \eta = \frac{N}{N_u}",
            r"N_{0u} = 2 A_s f_y + A_{sw} f_{yw}",
            r"M_{wu} = A_s f_y (h_{w0} - a'_s) + A_{sw} f_{yw} \frac{h_{w0} - a'_s}{2}, \quad h_{w0} = h_w - a'_s",
            r"A_{sw} = \rho_w b_w (h_{w0} - a'_s)",
            r"A_n = \frac{1}{2 f_y} \left( N + \frac{2 M}{h_{w0} - a'_s} - A_{sw} f_{yw} \right)",
            r"\text{with an earthquake } N_u, N_{0u} \text{ and } M_{wu} \text{ are divided by } \gamma_{RE} = 0.85",
        ],
    },
    "mechanical/R-5003": {
        "group": "concrete-walls",
        "slug": "r-5003-wall-shear-strength",
        "featured_case": "R-5003-V1",
        "guidance": (
            "Use this for the horizontal bars of a shear wall. First raise the shear force with "
            "mechanical/R-5004. Take the axial force that acts at the same time: the smallest compression, or "
            "the largest tension. Leave the spacing out to get the one that is needed."
        ),
        "formulas_latex": [
            r"V_u = \min(\max(V_c + V_N, 0) + V_s, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"V_c = \frac{0.5 f_t b_w h_{w0}}{\lambda_u - 0.5}, \quad V_s = f_{yh} \frac{A_{sh}}{s_u} h_{w0}, \quad A_{sh} = n \frac{\pi d^2}{4}, \quad h_{w0} = h_w - a'_s",
            r"V_N = \pm \frac{0.13 N}{\lambda_u - 0.5} \frac{A_w}{A}, \; + \text{ for compression with } N \le 0.2 f_c b_w h_w, \; - \text{ for tension}; \quad A_w = b_w h_w, \; A = A_w + A_f",
            r"V_{max} = 0.25 \beta_c f_c b_w h_{w0}",
            r"\text{earthquake: } 0.4 \text{ for } 0.5, \; 0.1 \text{ for } 0.13, \; 0.8 V_s \text{ for } V_s, \text{ all over } \gamma_{RE} = 0.85",
            r"\text{earthquake: } V_{max} = \frac{k_s \beta_c f_c b_w h_{w0}}{\gamma_{RE}}, \quad k_s = 0.20 \text{ for } \lambda > 2.5, \text{ else } 0.15",
            r"\lambda_u = \lambda, \text{ but } 1.5 \le \lambda_u \le 2.2",
            r"a_n = \frac{V - \max(V_c + V_N, 0)}{f_{yh} h_{w0}}, \quad s_n = \frac{A_{sh}}{a_n}",
        ],
    },
    "mechanical/R-5004": {
        "group": "concrete-walls",
        "slug": "r-5004-wall-design-shear",
        "featured_case": "R-5004-V1",
        "guidance": (
            "Use this before you size the bars of a shear wall in a region with earthquakes. A wall should "
            "bend before it shears off, so the code raises the shear force of the analysis. Above the bottom "
            "zone a wall of grade one gets more moment too, so that it yields at its foot. The section limit "
            "shows if the wall is thick enough."
        ),
        "formulas_latex": [
            r"V = k_V V_w, \quad M = k_M M_w",
            r"\text{bottom zone: } k_V = 1.6, \; 1.4, \; 1.2 \text{ for grades one, two, three}; \quad 1.0 \text{ for four}",
            r"\text{bottom zone, grade one at intensity 9: } k_V = 1.1 r_M",
            r"\text{above it: } k_V = 1.3, \; k_M = 1.2 \text{ for grade one, else } 1.0; \quad \text{short walls } k_V = 1.4, \; 1.2, \; 1.1 \text{ for one, two, three}",
            r"\text{other wall of a pair in tension: } k_V \text{ and } k_M \text{ times } 1.25",
            r"V_{max} = \frac{k_s \beta_c f_c b_w h_{w0}}{\gamma_{RE}}, \quad k_s = 0.20 \text{ for } \lambda > 2.5, \text{ else } 0.15, \quad \gamma_{RE} = 0.85",
            r"\text{without an earthquake } V_{max} = 0.25 \beta_c f_c b_w h_{w0}",
            r"\eta = \frac{V}{V_{max}}, \quad b_n = b_w \frac{V}{V_{max}}, \quad h_{w0} = h_w - a'_s",
        ],
    },
    "mechanical/R-5005": {
        "group": "concrete-walls",
        "slug": "r-5005-wall-joint-sliding",
        "featured_case": "R-5005-V1",
        "guidance": (
            "Use this for walls of seismic grade one, at every floor where casting stopped. The joint is a "
            "weak plane, and an earthquake can make the upper part slide on it. Vertical bars and the weight "
            "above hold it. If they are too weak, the result gives the dowel bars that are missing."
        ),
        "formulas_latex": [
            r"V_u = V_s + V_N, \quad \eta = \frac{V_{wj}}{V_u}",
            r"V_s = \frac{0.6 f_y (A_v + A_d)}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
            r"V_N = \frac{0.8 N}{\gamma_{RE}}, \text{ negative for tension}",
            r"A_n = \frac{\gamma_{RE} V_{wj} - 0.8 N}{0.6 f_y}, \quad A_x = A_n - A_v",
        ],
    },
    "mechanical/R-5007": {
        "group": "concrete-walls",
        "slug": "r-5007-wall-side-buckling",
        "featured_case": "R-5007-V2",
        "guidance": (
            "Use this for thin or high walls, for example beside an entrance hall over two storeys. A thin "
            "wall can bow out of its plane under its load. Walls that cross it at its ends hold it and make "
            "the effective height smaller. Enter each part of a T or I as its own case."
        ),
        "formulas_latex": [
            r"q_u = \frac{E_c t^3}{10 l_0^2}, \quad l_0 = \beta h, \quad \eta = \frac{q}{q_u}",
            r"\text{single: } \beta = 1.0",
            r"\text{flange and web with one flange: } \beta = \frac{1}{\sqrt{1 + \left( \dfrac{h}{2 b_s} \right)^2}} \ge 0.25",
            r"\text{web with two flanges: } \beta = \frac{1}{\sqrt{1 + \left( \dfrac{3 h}{2 b_s} \right)^2}} \ge 0.20",
            r"t_n = \sqrt[3]{\frac{10 q l_0^2}{E_c}}, \quad r_l = \frac{l_0}{t}",
            r"\text{whole wall: } N_u = \frac{1.2 E_c I}{h^2}, \quad \eta_w = \frac{N}{N_u}",
        ],
    },
    "mechanical/R-5008": {
        "group": "concrete-walls",
        "slug": "r-5008-wall-out-of-plane",
        "featured_case": "R-5008-V1",
        "guidance": (
            "Use this for a wall that carries a floor on one side only or a wall under wind across its face. "
            "Also check the smallest bars of a wall, because they often govern."
        ),
        "formulas_latex": [
            r"\lambda_t = \frac{k_h H}{t}",
            r"\eta_{ns} = 1 + \frac{\lambda_t^2 \zeta_c}{1300 (M_0 / N + e_a) / h_0}, \quad \zeta_c = \frac{0.5 f_c t}{N} \le 1",
            r"M = \eta_{ns} M_0, \quad e_i = \frac{M}{N} + e_a, \quad e_a = \max \left( 20 \text{ mm}, \; \frac{t}{30} \right)",
            r"N \le \alpha_1 f_c x + f_y a_M - \sigma_s a_M",
            r"N \left( e_i + \frac{t}{2} - a_s \right) \le \alpha_1 f_c x \left( h_0 - \frac{x}{2} \right) + f_y a_M (h_0 - a_s), \quad h_0 = t - a_s",
            r"x < 2 a_s: \; N \left( e_i - \frac{t}{2} + a_s \right) \le f_y a_M (h_0 - a_s)",
            r"N \le 0.9 \varphi (f_c t + 2 f_y a_N)",
            r"a_f = \max (a_M, \; a_N), \quad \rho = \frac{2 a_f}{t}, \quad \eta = \frac{a_f}{a_g}",
            r"n = \frac{N}{f_c t}",
        ],
    },
    "mechanical/R-5009": {
        "group": "concrete-walls",
        "slug": "r-5009-low-building-wall",
        "featured_case": "R-5009-V1",
        "guidance": (
            "Use this for the concrete walls of a house or another low building. It shows how thin the wall "
            "may be and how few bars are enough."
        ),
        "formulas_latex": [
            r"H \le 10 \text{ m, at most 3 storeys}: \; b_{min} = 120 \text{ mm}, \; \rho_{min} = 0.15\,\%",
            r"a_{min} = \rho_{min} b_w",
            r"s_{max} = \min\left(\frac{n \pi d^2}{4 a_{min}},\; 300 \text{ mm}\right)",
            r"a_s = \frac{n \pi d^2}{4 s_1}, \quad \rho = \frac{a_s}{b_w}, \quad \eta = \frac{s_1}{s_{max}}",
            r"a_2 = 0.0020\, b_w, \quad m = 2 \cdot 7850\, a_s",
        ],
    },
    "mechanical/R-5101": {
        "group": "concrete-walls",
        "slug": "r-5101-wall-bottom-zone",
        "featured_case": "R-5101-V1",
        "guidance": (
            "Use this at the start of a wall design. In a strong earthquake a tall wall yields at its foot, "
            "so this zone gets more horizontal bars, a higher design shear force and stronger ends. The "
            "height counts from the top of the basement. Walls that stand on columns need a higher zone."
        ),
        "formulas_latex": [
            r"h_z = \max(h_s, h_H), \quad h_H = \frac{H}{10}",
            r"h_s = h_2, \text{ with a transfer storey } h_t + h_2",
            r"H \le 24 \text{ m, no transfer storey, } h_1 \text{ given: } h_z = h_1",
            r"h_g = h_z + h_d, \quad r_z = \frac{h_z}{H}",
        ],
    },
    "mechanical/R-5102": {
        "group": "concrete-walls",
        "slug": "r-5102-wall-axial-ratio",
        "featured_case": "R-5102-V1",
        "guidance": (
            "Use this early to choose the thickness of a shear wall. A wall that is pressed hard by the "
            "weight of the building cannot bend much before it crushes. The result also tells whether the "
            "ends of the wall need confinement with close ties or only ordinary ends."
        ),
        "formulas_latex": [
            r"\mu_N = \frac{\gamma_G N_G}{f_c A}, \quad A = b_w h_w + A_f, \quad \eta = \frac{\mu_N}{\mu_l}",
            r"\mu_l = 0.5 \text{ for grade one}, \; 0.4 \text{ at intensity 9}, \; 0.6 \text{ for two and three}",
            r"\text{short walls: } \mu_l = 0.45, \; 0.50, \; 0.55 \text{ for one, two, three}, \; 0.1 \text{ less for a straight one}",
            r"N_l = \frac{\mu_l f_c A}{\gamma_G}, \quad A_n = \frac{\gamma_G N_G}{\mu_l f_c}",
            r"\mu_p = 0.2 \text{ for grade one}, \; 0.1 \text{ at intensity 9}, \; 0.3 \text{ for two and three}; \quad k_e = 1 \text{ for } \mu_N > \mu_p",
        ],
    },
    "mechanical/R-5103": {
        "group": "concrete-walls",
        "slug": "r-5103-confined-wall-ends",
        "featured_case": "R-5103-V1",
        "guidance": (
            "Use this for the ends of a wall in and just above the bottom zone, if mechanical/R-5102 asks for "
            "confinement. The ends take the largest strain in an earthquake. Close ties hold the concrete "
            "there together. The core gets the vertical bars, and lighter ties go on over the rest of the "
            "length."
        ),
        "formulas_latex": [
            r"l_c = \max(k_c h_w, l_{min}), \quad l_{min} = \max(b_w, 400 \text{ mm}) \text{ for a straight end}, \; b_f + 300 \text{ mm for the others}",
            r"\text{straight end: } k_c = 0.15 \text{ for low } \mu_N, \; 0.20 \text{ for high}; \quad \text{grade one at intensity 9: } 0.20 \text{ and } 0.25; \quad \text{other ends } 0.05 \text{ less}",
            r"\text{high: } \mu_N > 0.3 \text{ for grade one}, \; 0.2 \text{ at intensity 9}, \; 0.4 \text{ for two and three}",
            r"\lambda_v = 0.12 \text{ for low } \mu_N, \; 0.20 \text{ for high}; \quad \rho_v = \frac{\lambda_v f_c}{f_{yv}}, \; f_c \text{ at least that of C35}",
            r"\rho_o = \frac{\rho_v}{2}, \quad \rho_t = 0.7 \rho_v",
            r"A_c = b_w \max \left( b_w, \frac{l_c}{2}, 400 \text{ mm} \right) \text{ for a straight end}, \quad b_f h_f + 300 \text{ mm} \cdot b_w \text{ for an end column}",
            r"\text{flange: } A_c = b_f (b_w + n \max(b_f, 300 \text{ mm})) + b_w \max(b_w, 300 \text{ mm}), \; n = 2, \text{ at a corner } n = 1",
            r"A_{min} = \max(A_r, A_b), \quad A_r = 1.2, \; 1.0, \; 1.0 \, \% \text{ of } A_c, \quad A_b = 8 \text{ d16}, \; 6 \text{ d16}, \; 6 \text{ d14 for grades one, two, three}",
            r"\eta = \frac{A_{min}}{A_s}",
        ],
    },
    "mechanical/R-5104": {
        "group": "concrete-walls",
        "slug": "r-5104-ordinary-wall-ends",
        "featured_case": "R-5104-V1",
        "guidance": (
            "Use this for the ends of a wall above the bottom zone, and in it when mechanical/R-5102 says "
            "that ordinary ends are enough. Every end and every side of a door gets some stronger vertical "
            "bars and ties. The result gives the least bars, their number and diameter, and the ties."
        ),
        "formulas_latex": [
            r"A_{min} = \max(A_r, A_b), \quad A_r = k_s A_c, \quad A_b = n \frac{\pi d^2}{4}, \quad \eta = \frac{A_{min}}{A_s}",
            r"\text{bottom zone: } k_s = 1.0, \; 0.8, \; 0.6, \; 0.5 \, \%; \quad 6 \text{ d16}, \; 6 \text{ d14}, \; 6 \text{ d12}, \; 4 \text{ d12 for grades one to four}",
            r"\text{above it: } k_s = 0.8, \; 0.6, \; 0.5, \; 0.4 \, \%; \quad 6 \text{ d14}, \; 6 \text{ d12}, \; 4 \text{ d12}, \; 4 \text{ d12}",
            r"\text{bottom zone: } d_v = 8, 8, 6, 6 \text{ mm}, \; s_{max} = 100, 150, 150, 200 \text{ mm}; \quad \text{above it } s_{max} = 150, 200, 200, 250 \text{ mm}",
            r"\text{without an earthquake: } 4 \text{ d12}, \quad d_v = 6 \text{ mm}, \quad s_{max} = 250 \text{ mm}",
            r"A_c = b_w \max(b_w, 400 \text{ mm}) \text{ for a straight end}, \; b_w (b_f + 300 \text{ mm}) \text{ at a flange}, \; b_f b_w + 300 \text{ mm} \cdot (b_f + b_w) \text{ at a corner}, \; b_f h_f \text{ for a column}",
            r"\text{complex building: } k_s \; 0.1 \, \% \text{ more}, \quad \rho_v = \frac{0.1 f_c}{f_{yv}}, \; f_c \text{ at least that of C35}",
        ],
    },
    "mechanical/R-5105": {
        "group": "concrete-walls",
        "slug": "r-5105-wall-thickness-bars",
        "featured_case": "R-5105-V1",
        "guidance": (
            "Use this for the net of bars in a shear wall, away from its ends. It gives the least thickness, "
            "how many layers of bars are needed, and the largest spacing for the bar that you choose. The "
            "same rule holds for vertical and horizontal bars. Shear strength may ask for more horizontal "
            "bars."
        ),
        "formulas_latex": [
            r"b_{min} \text{ for grades one and two: } 200 \text{ mm in the bottom zone}, \; 160 \text{ mm above}; \quad \text{straight walls } 220 \text{ and } 180 \text{ mm}",
            r"b_{min} = 160 \text{ mm for the others}; \quad \text{straight walls in the bottom zone } 180 \text{ mm}; \quad \text{short walls at least } 200 \text{ and } 180 \text{ mm}",
            r"b_g = \frac{h_n}{16}, \frac{h_n}{20} \text{ for one and two}; \; \frac{h_n}{20}, \frac{h_n}{25} \text{ for three and four}; \; \text{straight walls } \frac{h_n}{12}, \frac{h_n}{16} \text{ and } \frac{h_n}{16}, \frac{h_n}{20}; \; \text{no earthquake } \frac{h_n}{25}",
            r"\rho_{min} = 0.25 \, \% \text{ for grades one to three, tall frame and wall buildings and special places, else } 0.20 \, \%; \quad \text{transfer buildings, bottom zone } 0.30 \, \%",
            r"s_{max} = \min \left( \frac{n \pi d^2}{4 \rho_{min} b_w}, 300 \text{ mm} \right); \quad 200 \text{ mm in special places and with } \rho_{min} = 0.30 \, \%",
            r"\rho = \frac{n \pi d^2}{4 b_w s}, \quad a_s = \frac{n \pi d^2}{4 s}",
            r"n_{min} = 2 \text{ up to } 400 \text{ mm}, \; 3 \text{ up to } 700 \text{ mm, else } 4; \quad d_{max} = \frac{b_w}{10}",
            r"\text{short walls: } \rho_a = 1.2 \, \% \text{ for one and two}, \; 1.0 \, \% \text{ for three and four}; \quad \text{above the bottom zone } 0.2 \, \% \text{ less}",
        ],
    },
    "mechanical/R-5106": {
        "group": "concrete-walls",
        "slug": "r-5106-short-leg-wall",
        "featured_case": "R-5106-V1",
        "guidance": (
            "Use this for housing with many small walls between rooms. Short legs bend more and crack earlier "
            "than long walls, so they need more bars and less axial force. Keep enough long walls beside "
            "them."
        ),
        "formulas_latex": [
            r"r_w = \frac{h_w}{b_w}, \quad k_s = 1 \text{ for } 4 < r_w \le 8 \text{ and } b_w \le 300 \text{ mm}",
            r"b_{min} = 200 \text{ mm at the bottom}, \; 180 \text{ mm above}",
            r"\rho_{min} = 1.2 \, \% \text{ at the bottom, } 1.0 \, \% \text{ above for grades one and two; } 1.0 \, \%, \; 0.8 \, \% \text{ for three and four}",
            r"A_{min} = \rho_{min} A_w, \quad \eta_s = \frac{A_{min}}{A_s}",
            r"k_V = 1.6, \; 1.4, \; 1.2 \text{ at the bottom}, \quad 1.4, \; 1.2, \; 1.1 \text{ above, for grades one to three}",
            r"\mu_{lim} = 0.45, \; 0.50, \; 0.55 \text{ for grades one to three}, \; 0.1 \text{ less for a straight wall}",
            r"\eta_N = \frac{\mu_N}{\mu_{lim}}",
            r"k_m = 1 \text{ for } p_M \ge 30 \, \%",
            r"H_{max} = 100, \; 80, \; 60 \text{ m for intensity 7, 8 (0.20 g), 8 (0.30 g)}",
        ],
    },
    "mechanical/R-5107": {
        "group": "concrete-walls",
        "slug": "r-5107-framed-shear-wall",
        "featured_case": "R-5107-V1",
        "guidance": (
            "Use this when a shear wall stands between two frame columns. It gives the hidden beam at the "
            "floor and the length of the wall bars in the columns."
        ),
        "formulas_latex": [
            r"b_{min} = 200 \text{ mm in the bottom zone for grades one and two, else } 160 \text{ mm}",
            r"b_a = b_w, \quad h_a = 2 b_w \text{ or } h_b",
            r"\rho_{min} = \max\left(\rho_1, k \frac{f_t}{f_y}\right), \quad A_{sa} = \rho_{min} b_a h_a",
            r"A_{sw} = 0.25\% \cdot b_w \cdot 1000 \text{ mm}",
            r"l_{aE} = \zeta_{aE} \alpha \frac{f_y}{f_t} d \ge 200 \text{ mm}",
            r"l_t = H_n \text{ in the bottom zone or beside an opening, else } \max\left(h_c, \frac{H_n}{6}, 500 \text{ mm}\right)",
        ],
    },
    "mechanical/R-5108": {
        "group": "concrete-walls",
        "slug": "r-5108-special-grade-wall",
        "featured_case": "R-5108-V1",
        "guidance": (
            "Use this for walls and tubes of very tall buildings where JGJ 3 asks for the special seismic "
            "grade. It raises forces and least bars above those of grade one."
        ),
        "formulas_latex": [
            r"M = 1.1 M_w, \quad V = 1.9 V_w \text{ in the bottom zone}",
            r"M = 1.3 M_w, \quad V = 1.4 V_w \text{ above it}",
            r"V_{max} = \frac{k_s \beta_c f_c b_w h_{w0}}{\gamma_{RE}}, \quad k_s = 0.20 \text{ for } \lambda > 2.5, \text{ else } 0.15",
            r"\rho_{min} = 0.40\,\% \text{ in the bottom zone}, \; 0.35\,\% \text{ above}, \quad a_{min} = \rho_{min} b_w",
            r"s_{max} = \min\left(\frac{n \pi d^2}{4 a_{min}},\; 300 \text{ mm}\right)",
            r"A_e = 1.4\,\% \cdot A_c \text{ in a confined end, at least 8 bars of 16 mm}, \; 1.2\,\% \text{ in other ends}",
            r"\lambda_v = 1.2 \cdot 0.12, \; 1.2 \cdot 0.20 \text{ for } \mu_N > 0.3, \quad \rho_v = \frac{\lambda_v f_c}{f_{yv}}",
        ],
    },
    "mechanical/R-5201": {
        "group": "concrete-walls",
        "slug": "r-5201-coupling-beam-force",
        "featured_case": "R-5201-V1",
        "guidance": (
            "Use this for the beam above a door or window that joins two parts of a wall. When the building "
            "sways, both its ends bend the same way, and a short beam then gets a very large shear force. If "
            "it is above the limit, making the beam lower helps more than making it higher."
        ),
        "formulas_latex": [
            r"V = V_M + V_{Gb}, \quad V_M = \eta_{vb} \frac{M_l + M_r}{l_n}, \quad V \ge V_b",
            r"\eta_{vb} = 1.3, \; 1.2, \; 1.1 \text{ for grades one, two, three}; \quad 1.1 \text{ for grade one at intensity 9 with the real strengths}",
            r"\text{grade four and no earthquake: } V = V_b",
            r"V_{max} = \frac{k_s \beta_c f_c b_b h_{b0}}{\gamma_{RE}}, \quad k_s = 0.20 \text{ for } r_b > 2.5, \text{ else } 0.15, \quad \gamma_{RE} = 0.85",
            r"\text{without an earthquake } V_{max} = 0.25 \beta_c f_c b_b h_{b0}",
            r"r_b = \frac{l_n}{h_b}, \quad \eta = \frac{V}{V_{max}}",
        ],
    },
    "mechanical/R-5202": {
        "group": "concrete-walls",
        "slug": "r-5202-coupling-beam-shear",
        "featured_case": "R-5202-V1",
        "guidance": (
            "Use this for the stirrups of a coupling beam, after mechanical/R-5201 gave the shear force. In "
            "an earthquake cracks open in both directions, so the concrete counts less, most of all in a "
            "short beam. Leave the spacing out to get the largest one that is enough."
        ),
        "formulas_latex": [
            r"V_u = \min(V_c + V_s, V_{max}), \quad \eta = \frac{V}{V_u}",
            r"V_c = 0.7 f_t b_b h_{b0}, \quad V_s = f_{yv} \frac{A_{sv}}{s_u} h_{b0}, \quad A_{sv} = n \frac{\pi d_v^2}{4}",
            r"\text{earthquake}, r_b > 2.5: \quad V_c = \frac{0.42 f_t b_b h_{b0}}{\gamma_{RE}}, \quad V_s = \frac{f_{yv}}{\gamma_{RE}} \frac{A_{sv}}{s_u} h_{b0}",
            r"\text{earthquake}, r_b \le 2.5: \quad V_c = \frac{0.38 f_t b_b h_{b0}}{\gamma_{RE}}, \quad V_s = \frac{0.9 f_{yv}}{\gamma_{RE}} \frac{A_{sv}}{s_u} h_{b0}",
            r"V_{max} = 0.25 \beta_c f_c b_b h_{b0}; \quad \text{earthquake: } 0.20 \text{ for } r_b > 2.5, \text{ else } 0.15, \text{ over } \gamma_{RE} = 0.85",
            r"r_b = \frac{l_n}{h_b}",
            r"a_n = \frac{V - V_c}{f_{yv} h_{b0}} \text{ with the factors above}, \quad s_n = \frac{A_{sv}}{a_n}",
        ],
    },
    "mechanical/R-5203": {
        "group": "concrete-walls",
        "slug": "r-5203-coupling-beam-bars",
        "featured_case": "R-5203-V1",
        "guidance": (
            "Use this for the bars along a coupling beam. A short beam with too many bars would shear off "
            "before it bends, so there is an upper limit as well as a lower one. The horizontal bars of the "
            "wall run on through the beam as side bars. All bars go well into the walls on both sides."
        ),
        "formulas_latex": [
            r"A_{min} = \rho_{min} b_b h_b, \quad A_{max} = \rho_{max} b_b h_{b0}, \quad \rho = \frac{A_s}{b_b h_{b0}}, \quad r_b = \frac{l_n}{h_b}",
            r"\text{earthquake: } \rho_{min} = \max \left( 0.20 \, \%, 0.45 \frac{f_t}{f_y} \right) \text{ for } r_b \le 0.5, \; \max \left( 0.25 \, \%, 0.55 \frac{f_t}{f_y} \right) \text{ for } r_b \le 1.5, \text{ above that as a frame beam}",
            r"\text{no earthquake: } \rho_{min} = 0.20 \, \% \text{ for } r_b \le 1.5, \text{ above that } \max \left( 0.20 \, \%, 0.45 \frac{f_t}{f_y} \right)",
            r"\text{earthquake: } \rho_{max} = 0.6, \; 1.2, \; 1.5 \, \% \text{ for } r_b \le 1.0, \; 2.0, \; 2.5, \text{ above that } 2.5 \, \%; \quad \text{no earthquake } 2.5 \, \%",
            r"l_w = \max(l_{aE}, 600 \text{ mm})",
            r"\text{stirrups: } s_{max} \text{ and } d_v \text{ as in the dense zone of a frame beam}; \quad \text{no earthquake } 150 \text{ mm and } 6 \text{ mm}",
            r"\text{side bars: } \rho_s = 0.30 \, \% \text{ for } r_b \le 2.5; \quad h_b > 700 \text{ mm: } d_s = 8 \text{ mm}, \; s_s = 200 \text{ mm}",
        ],
    },
    "mechanical/R-5204": {
        "group": "concrete-walls",
        "slug": "r-5204-coupling-beam-reduction",
        "featured_case": "R-5204-V1",
        "guidance": (
            "Use this when the shear check of a coupling beam fails. First lower the moments. If that is not "
            "enough, make the beam lower, so that it attracts less force, or leave it out in a second "
            "analysis."
        ),
        "formulas_latex": [
            r"V_b = \eta_{vb} \frac{M_b}{l_n} + V_{Gb}, \quad \eta_{vb} = 1.3, \; 1.2, \; 1.1, \; 1.0 \text{ for grade one to four}",
            r"V_{max} = \frac{k \beta_c f_c b_b h_{b0}}{\gamma_{RE}}, \quad k = 0.20 \text{ for } r_l > 2.5, \text{ else } 0.15, \quad \gamma_{RE} = 0.85",
            r"M_u = \frac{(V_{max} - V_{Gb}) l_n}{\eta_{vb}}",
            r"\psi = \min \left( 1, \; \frac{M_u}{M_b} \right)",
            r"M_1 = \psi M_b, \quad V_1 = \eta_{vb} \frac{M_1}{l_n} + V_{Gb}",
            r"M_{min} = \max (0.8 M_e, \; M_w) \text{ for intensity 6 and 7}, \quad \max (0.5 M_e, \; M_w) \text{ for 8 and 9}",
            r"\eta = \frac{M_{min}}{M_u}, \quad r_l = \frac{l_n}{h_b}",
        ],
    },
    "mechanical/R-5205": {
        "group": "concrete-walls",
        "slug": "r-5205-diagonal-coupling-beam",
        "featured_case": "R-5205-V1",
        "guidance": (
            "Use this for short coupling beams in walls of grade one or two when stirrups alone are not "
            "enough. Single crossed bars fit into beams from 250 mm. Groups and struts need 400 mm."
        ),
        "formulas_latex": [
            r"V_{max} = \frac{0.25 \beta_c f_c b h_0}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
            r"\text{Crossed bars: } V_u = \frac{0.4 f_t b h_0 + (2 \sin \alpha + 0.6 \eta_s) f_{yd} A_{sd}}{\gamma_{RE}} \le V_{max}",
            r"\eta_s = \frac{f_{yv} h_0}{s f_{yd} A_{sd}} \cdot \frac{n \pi d_v^2}{4}, \quad 0.6 \le \eta_s \le 1.2",
            r"\text{Groups and struts: } V_u = \frac{2 f_{yd} A_{sd} \sin \alpha}{\gamma_{RE}} \le V_{max}",
            r"A_{min} = \text{2 bars of 12 mm for crossed bars, 4 bars of 14 mm for groups and struts}",
            r"A_{req} = \max (A_V, \; A_{min}), \quad V_u(A_V) = V_{wb}",
            r"\eta = \frac{V_{wb}}{V_u}, \quad \eta_m = \frac{V_{wb}}{V_{max}}, \quad r_l = \frac{l_n}{h}",
        ],
    },
    "mechanical/R-5206": {
        "group": "concrete-walls",
        "slug": "r-5206-wall-openings",
        "featured_case": "R-5206-V1",
        "guidance": (
            "Use this for pipes and small openings that come late in the design. Plan holes in coupling beams "
            "in the middle of the span and of the height."
        ),
        "formulas_latex": [
            r"A_h = n_l m_h \frac{\pi d_h^2}{4}, \quad m_h = \frac{h_w}{s_v} \text{ rounded up}",
            r"A_v = n_l m_v \frac{\pi d_v^2}{4}, \quad m_v = \frac{b_w}{s_h} \text{ rounded up}",
            r"n_h = \frac{A_h / 2}{\pi d_e^2 / 4}, \quad n_v = \frac{A_v / 2}{\pi d_e^2 / 4} \text{, rounded up, at least 2}",
            r"l_h = b_w + 2 l_a, \quad l_v = h_w + 2 l_a",
            r"h_{min} = \max \left( \frac{h_b}{3}, \; 200 \text{ mm} \right)",
            r"h_o = h_1 \text{ or } \frac{h_b - h_w}{2}, \quad h_u = h_b - h_w - h_o",
            r"\eta = \frac{h_{min}}{\min (h_o, \; h_u)}, \quad h_{wmax} = h_b - 2 h_{min}",
        ],
    },
    "mechanical/R-5207": {
        "group": "concrete-walls",
        "slug": "r-5207-eurocode-coupling-beam",
        "featured_case": "R-5207-V1",
        "guidance": (
            "Use this for short beams above doors that join two walls in an earthquake area. Such beams fail "
            "along the diagonal, and bars along both diagonals stop this. Long beams can have normal bars and "
            "links."
        ),
        "formulas_latex": [
            r"V_{Ed} = \frac{2 M_{Ed}}{l}",
            r"\text{Ordinary beam if } V_{Ed} \le V_{cr} = f_{ctd} b_w d \text{ or } \frac{l}{h} \ge 3",
            r"f_{ctd} = \frac{0.7 f_{ctm}}{1.5}",
            r"\tan \alpha = \frac{h - 2 a_d}{l}",
            r"A_{si} = \frac{V_{Ed}}{2 f_{yd} \sin \alpha}, \quad V_g = 2 A_g f_{yd} \sin \alpha, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"b_c = 0.5 b_w, \quad l_a = 1.5 l_{bd}",
        ],
    },
    "mechanical/R-5301": {
        "group": "concrete-walls",
        "slug": "r-5301-wall-equivalent-stiffness",
        "featured_case": "R-5301-V3",
        "guidance": (
            "Use this when a program or a hand method needs one stiffness for a whole wall. Shear makes a "
            "wall softer than bending alone, most of all a low one. Small openings in every storey make it "
            "softer still. For large openings with low lintels the wall acts like a frame, and this result is "
            "too stiff."
        ),
        "formulas_latex": [
            r"B_e = E_c I_e = \frac{H^3}{k_b u_1}, \quad u_1: \text{ deflection at the top for a whole force of 1}",
            r"u_1 = \frac{H^3 m_I}{k_b E_c} + \frac{1.2 k_v H m_A}{0.4 E_c} + \frac{k_v H m_p}{E_c}",
            r"\text{uniform: } k_b = 8, \; k_v = \frac{1}{2}; \quad \text{triangle: } k_b = \frac{60}{11}, \; k_v = \frac{2}{3}; \quad \text{top: } k_b = 3, \; k_v = 1",
            r"\text{solid wall: } m_I = \frac{1}{I_1}, \; m_A = \frac{1}{A_1}, \; m_p = 0; \quad I_1 = \frac{b_w L_w^3}{12}, \; A_1 = b_w L_w",
            r"\text{openings}, \; r = \frac{h_o}{h_s}: \quad m_I = \frac{r}{I_2} + \frac{1 - r}{I_1}, \quad m_A = \frac{r}{b_w (a_1 + a_2)} + \frac{1 - r}{A_1}",
            r"\text{piers } a_1 \text{ and } a_2 \text{ beside the opening: } m_p = \frac{h_o^3}{b_w (a_1^3 + a_2^3) h_s}",
            r"k_e = \frac{I_e}{I_1}, \quad u_t = F u_1",
        ],
    },
    "mechanical/R-5302": {
        "group": "concrete-walls",
        "slug": "r-5302-coupled-walls",
        "featured_case": "R-5302-V1",
        "guidance": (
            "Use this for a first design of two walls with a door or a corridor between them, and to check "
            "the result of a program. The beam with the largest shear force stands somewhat below the middle "
            "of the height when the beams are stiff."
        ),
        "formulas_latex": [
            r"I_{b0} = \frac{I_b}{1 + \dfrac{12 E I_b \cdot 1.2}{0.4 E A_b l_b^2}}",
            r"\gamma = \frac{12 I_{b0} l}{h l_b^3 I}, \quad I = I_1 + I_2",
            r"k^2 = \gamma \left( l + \frac{I}{l} \left( \frac{1}{A_1} + \frac{1}{A_2} \right) \right), \quad \alpha_H = k H",
            r"N'' - k^2 N = -\gamma M(z), \quad N(H) = 0, \quad N'(0) = 0",
            r"V_b = \max (-N') \, h, \quad M_b = \frac{V_b l_b}{2}",
            r"M_1 = (M_0 - N l) \frac{I_1}{I}, \quad M_2 = (M_0 - N l) \frac{I_2}{I}",
            r"E I y'' = M(z) - N l, \quad \Delta = y(H)",
            r"p_N = \frac{N l}{M_0}",
            r"M_0 = \frac{V_0 H}{2} \text{ (uniform)}, \quad \frac{2 V_0 H}{3} \text{ (triangle)}, \quad V_0 H \text{ (point)}",
        ],
    },
    "mechanical/R-5303": {
        "group": "concrete-walls",
        "slug": "r-5303-wide-column-frame",
        "featured_case": "R-5303-V1",
        "guidance": (
            "Use this for shear walls with large, regular openings. It turns the wall into a frame, so that "
            "the drift and the moments of the piers can be found by hand."
        ),
        "formulas_latex": [
            r"l_c = \frac{h_b}{2} - 0.25 b_c \ge 0, \quad \text{at the ends of a beam } \frac{b_c}{2} - 0.25 h_b \ge 0",
            r"h_n = h - 2 l_c, \quad l_n \text{ in the same way}",
            r"\beta_v = \frac{12 \cdot 1.2\, E I}{G A h_n^2}, \quad G = \frac{E}{2 (1 + \nu)}",
            r"K = \frac{6 E I}{l_n (1 + \beta_v)} \cdot \frac{l}{l_n} \left(1 + \frac{2 l_{near}}{l_n}\right) \text{ for the pier } K_c \text{ and the beams } K_1, K_2",
            r"K_b = K_1 + K_2",
            r"D_0 = \frac{12 E I}{h_n^3 (1 + \beta_v)}",
            r"\text{typical: } \alpha_c = \frac{K_b}{K_b + 2 K_c}, \quad D = \alpha_c D_0",
            r"\text{bottom: } \alpha_c = 1 - \frac{D_0 h^2 / 2}{K_t + K_b + D_0 h^2 / 4}, \quad K_t \text{ when only the top of the pier turns}",
            r"K_t = \frac{4 E I}{h_n (1 + \beta_v)} \left[1 + \frac{\beta_v}{4} + \frac{3 l_c}{h_n} \left(1 + \frac{l_c}{h_n}\right)\right]",
            r"\Delta u = \frac{V}{D}, \quad M_c = \frac{V h_n}{2}, \quad M_j = \frac{V h}{2}",
        ],
    },
    "mechanical/R-5304": {
        "group": "concrete-walls",
        "slug": "r-5304-frame-wall-interaction",
        "featured_case": "R-5304-V1",
        "guidance": (
            "Use this to see early how much of the load the walls take. A wall bends like a cantilever and a "
            "frame shears like a pile of cards. Near the base the wall holds the frame, and near the top the "
            "frame holds the wall."
        ),
        "formulas_latex": [
            r"\lambda = H \sqrt{\frac{C_f + C_b}{E I}}",
            r"E I \theta'' - (C_f + C_b) \theta = -V(z), \quad \theta(0) = 0, \quad \theta'(H) = 0",
            r"V_f = C_f \theta, \quad V_w = V - V_f, \quad m_b = C_b \theta",
            r"M_w = E I \theta'(0), \quad M_z = E I \theta'(z)",
            r"p_M = \frac{M_w}{M_0}, \quad p_f = \frac{V_{fmax}}{V_0}",
            r"\Delta = \frac{M_0 - M_w}{C_f + C_b}",
            r"n_\theta = \frac{1}{\theta_{max}}",
            r"V(z) = V_0 \left( 1 - \frac{z}{H} \right) \text{ (uniform)}, \quad V_0 \left( 1 - \frac{z^2}{H^2} \right) \text{ (triangle)}, \quad V_0 \text{ (point)}",
            r"M_0 = \frac{V_0 H}{2} \text{ (uniform)}, \quad \frac{2 V_0 H}{3} \text{ (triangle)}, \quad V_0 H \text{ (point)}",
        ],
    },
    "mechanical/R-5305": {
        "group": "concrete-walls",
        "slug": "r-5305-frame-shear-adjustment",
        "featured_case": "R-5305-V1",
        "guidance": (
            "Use this storey by storey for a building of frames and walls in a region with earthquakes. Stiff "
            "walls take most of the push in the analysis, and the frames look almost unloaded. When the walls "
            "crack, the frames must take more. So their shear force is raised to a least value, and with it "
            "the moments of columns and beams."
        ),
        "formulas_latex": [
            r"V_f \ge 0.2 V_0: \; V_a = V_f, \quad \text{else } V_a = \min(V_1, V_2), \text{ but not below } V_f",
            r"V_1 = 0.2 V_0, \quad V_2 = 1.5 V_{fmax}",
            r"k_f = \frac{V_a}{V_f}, \quad r_f = \frac{V_f}{V_0}",
            r"V_{ca} = k_f V_c, \quad M_{ca} = k_f M_c, \quad M_{ba} = k_f M_b",
        ],
    },
    "mechanical/R-5306": {
        "group": "concrete-walls",
        "slug": "r-5306-frame-overturning-share",
        "featured_case": "R-5306-V1",
        "guidance": (
            "Use this after the first analysis of a building that has both frames and walls. The share of the "
            "frames at the foot shows which of the two really carries the building, and the design rules "
            "follow from it. A building with few walls gets the stricter rules of a frame building for its "
            "columns."
        ),
        "formulas_latex": [
            r"r_M = \frac{M_c}{M_0}, \quad M_w = M_0 - M_c",
            r"k_g = 1: \; r_M \le 10 \, \%, \text{ a building with walls alone}",
            r"k_g = 2: \; 10 \, \% < r_M \le 50 \, \%, \text{ a building of frames and walls}",
            r"k_g = 3: \; 50 \, \% < r_M \le 80 \, \%, \quad k_f = 1",
            r"k_g = 4: \; r_M > 80 \, \%, \quad k_f = 1 \text{ and } k_h = 1",
        ],
    },
    "mechanical/R-5307": {
        "group": "concrete-walls",
        "slug": "r-5307-flat-slab-wall-shares",
        "featured_case": "R-5307-V1",
        "guidance": (
            "Use this for buildings with flat slabs that rest on columns, with a few walls beside them. Such "
            "joints are weak in an earthquake, so the walls must be able to carry the whole shear force "
            "alone."
        ),
        "formulas_latex": [
            r"V_{Ew1} = V_E, \quad k_{Ew} = \frac{V_E}{V_{Ew}}",
            r"V_{Ef1} = \max (0.2 V_E, \; V_E - V_{Ew}), \quad k_{Ef} = \frac{V_{Ef1}}{V_E - V_{Ew}}",
            r"p_f = \frac{V_E - V_{Ew}}{V_E}",
            r"V_{Ww1} = \max (0.8 V_W, \; V_{Ww}), \quad k_{Ww} = \frac{V_{Ww1}}{V_{Ww}}",
        ],
    },
    "mechanical/R-5308": {
        "group": "concrete-walls",
        "slug": "r-5308-wall-torsion-shares",
        "featured_case": "R-5308-V2",
        "guidance": (
            "Use this to split wind or earthquake forces between walls when they do not stand evenly in the "
            "plan. The floor then moves and twists, and walls far from the centre of stiffness get more "
            "force. Take the stiffness of each wall from mechanical/R-5301 or from a unit load. Walls at "
            "right angles help against the twist."
        ),
        "formulas_latex": [
            r"x_c = \frac{\sum D_i x_i}{\sum D_i}, \quad e = x_V - x_c, \quad T = V e",
            r"K_t = \sum D_i (x_i - x_c)^2 + K_y",
            r"V_i = V \frac{D_i}{\sum D_i} + V (e \pm e_a) \frac{D_i (x_i - x_c)}{K_t}, \text{ the larger one of both signs counts}",
            r"u_c = \frac{V}{\sum D_i}, \quad \theta = \frac{V (|e| + e_a)}{K_t}",
            r"k_t = \max \left( \frac{V_i \sum D_i}{V D_i} \right)",
        ],
    },
    "mechanical/R-5401": {
        "group": "concrete-walls",
        "slug": "r-5401-tube-frame-shear",
        "featured_case": "R-5401-V1",
        "guidance": (
            "Use this for towers with a concrete core and columns around the edge. The core cracks first in a "
            "strong earthquake and hands a part of its force to the frame. So the frame needs more strength "
            "than the analysis says."
        ),
        "formulas_latex": [
            r"k = 2, \; V_{fmax} < 0.1 V_0: \quad V_{f1} = 0.15 V_0",
            r"k = 3, \; V_f < 0.2 V_0, \; V_{fmax} \ge 0.1 V_0: \quad V_{f1} = \min (0.2 V_0, \; 1.5 V_{fmax})",
            r"k = 1 \text{ for all others}: \quad V_{f1} = V_f",
            r"k_f = \frac{V_{f1}}{V_f}, \quad V_{f1} \ge V_f",
            r"k = 2: \quad V_{c1} = \min (1.1 V_c, \; V_0), \quad k_c = \frac{V_{c1}}{V_c}",
            r"M_{c1} = k_f M_c, \quad M_{b1} = k_f M_b",
            r"p_f = \frac{V_f}{V_0}, \quad p_{max} = \frac{V_{fmax}}{V_0}",
        ],
    },
    "mechanical/R-5402": {
        "group": "concrete-walls",
        "slug": "r-5402-tube-beam",
        "featured_case": "R-5402-V2",
        "guidance": (
            "Use this for the short beams between the columns of a framed tube and for the beams over the "
            "doors of a core. Short beams break along a diagonal. Struts along both diagonals keep them "
            "ductile."
        ),
        "formulas_latex": [
            r"V_{max} = \frac{k \beta_c f_c b_b h_{b0}}{\gamma_{RE}}, \quad r_l = \frac{l_n}{h_b}, \quad \eta = \frac{V_b}{V_{max}}",
            r"\text{No earthquake: } k = 0.25, \quad \gamma_{RE} = 1",
            r"\text{Earthquake: } k = 0.20 \text{ for } r_l > 2.5, \text{ else } 0.15, \quad \gamma_{RE} = 0.85",
            r"A_V = \frac{\gamma_{RE} V_b}{2 f_y \sin \alpha}",
            r"A_s = \max (A_V, \; 616 \text{ mm}^2), \quad 616 \text{ mm}^2 = \text{4 bars of 14 mm}",
            r"n = \frac{A_s}{\pi d^2 / 4} \text{, rounded up, at least 4}",
            r"l_{a1} = 1.15 l_a \text{ with an earthquake, else } l_a",
            r"s_{max} = 100 \text{ mm with an earthquake}, \; 200 \text{ mm with struts}, \; 150 \text{ mm without an earthquake}",
            r"d_{min} = 10 \text{ mm with an earthquake, else } 8 \text{ mm}",
        ],
    },
    "mechanical/R-5403": {
        "group": "concrete-walls",
        "slug": "r-5403-core-wall-detailing",
        "featured_case": "R-5403-V1",
        "guidance": (
            "Use this when you detail the core of a tall building. It gives the least bars, the length of the "
            "held corner and how far openings must stay away from the corner."
        ),
        "formulas_latex": [
            r"b_{min} = 200 \text{ mm (outside)}, \; 160 \text{ mm (inside)}",
            r"\text{bottom zone: } \rho_{min} = 0.30 \%; \quad \text{above: } \rho_{min} = 0.25 \%",
            r"a_{min} = \rho_{min} b_w, \quad a_1 = \frac{a_{min}}{n_l}",
            r"\text{corner, bottom zone: } l_c = \frac{h_w}{4}",
            r"c_o = \max(500 \text{ mm}, b_w)",
        ],
    },
    "mechanical/R-5404": {
        "group": "concrete-walls",
        "slug": "r-5404-transfer-beam",
        "featured_case": "R-5404-V1",
        "guidance": (
            "Use this for the first size of a beam that carries a wall or a column. Its shear force is very "
            "large, so the section is often governed by the shear limit. Then place at least the bars and "
            "stirrups that are given here."
        ),
        "formulas_latex": [
            r"\text{No earthquake: } V_{max} = 0.20 \beta_c f_c b h_0",
            r"\text{Earthquake: } V_{max} = \frac{0.15 \beta_c f_c b h_0}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
            r"\eta = \frac{V}{V_{max}}",
            r"h_{min} = \frac{l_0}{8}",
            r"\text{Wall: } b_{min} = \max (2 b_c, \; 400 \text{ mm}), \quad \text{column: } b_{min} = b_c",
            r"A_{min} = \rho_{min} b h, \quad \rho_{min} = 0.60, \; 0.50, \; 0.40 \, \% \text{ for special, one, two, else } 0.30 \, \%",
            r"\rho_{sv} = k \frac{f_t}{f_{yv}}, \quad k = 1.3, \; 1.2, \; 1.1 \text{ for special, one, two, else } 0.9",
            r"s = \frac{n \pi d_v^2 / 4}{\rho_{sv} b} \le 100 \text{ mm}",
            r"l_z = 1.5 h",
            r"d_w = 16 \text{ mm with axial tension, else } 12 \text{ mm}",
        ],
    },
    "mechanical/R-5405": {
        "group": "concrete-walls",
        "slug": "r-5405-transfer-stiffness-ratio",
        "featured_case": "R-5405-V1",
        "guidance": (
            "Use this when walls end on a transfer floor and the storeys below are more open. If the lower "
            "part is much softer, an earthquake concentrates its damage there. Aim at a ratio near 1."
        ),
        "formulas_latex": [
            r"\text{Shear: } \gamma_e = \frac{G_1 A_1}{G_2 A_2} \cdot \frac{h_2}{h_1}, \quad G = 0.4 E_c",
            r"A_1 = A_{w1} + C_1 A_{c1}, \quad A_2 = A_{w2} + C_2 A_{c2}",
            r"C_1 = 2.5 \left( \frac{h_{c1}}{h_1} \right)^2 \le 1, \quad C_2 = 2.5 \left( \frac{h_{c2}}{h_2} \right)^2 \le 1",
            r"\text{Displacement: } \gamma_e = \frac{\Delta_2 H_1}{\Delta_1 H_2}",
            r"\text{Shear: } \gamma_{min} = 0.5 \text{ with earthquakes, else } 0.4",
            r"\text{Displacement: } \gamma_{min} = 0.8 \text{ with earthquakes, else } 0.5",
            r"\eta = \frac{\gamma_{min}}{\gamma_e}",
        ],
    },
    "mechanical/R-5406": {
        "group": "concrete-walls",
        "slug": "r-5406-wall-above-transfer-beam",
        "featured_case": "R-5406-V1",
        "guidance": (
            "Use this for the first wall panels on a transfer beam in a tall building. The stresses come from "
            "a finite element analysis of the wall and the beam."
        ),
        "formulas_latex": [
            r"A_s = \frac{h_c b_w (\gamma \sigma_{01} - f_c)}{f_y} \ge 0",
            r"A_{sw} = \frac{l_z b_w (\gamma \sigma_{02} - f_c)}{f_y} \ge 0",
            r"A_{sh} = \frac{l_z b_w \gamma \sigma_x}{f_y}",
            r"l_z = 0.2\, l_n",
            r"\gamma = \gamma_{RE} = 0.85 \text{ with earthquake, otherwise } 1",
        ],
    },
    "mechanical/R-5407": {
        "group": "concrete-slabs",
        "slug": "r-5407-transfer-slab",
        "featured_case": "R-5407-V1",
        "guidance": (
            "Use this for the slab or box that carries the upper walls of a tower on fewer columns below. "
            "Take the moments from a finite element model and check the least bars here."
        ),
        "formulas_latex": [
            r"\text{thick slab: } a_{min} = 0.6 \% \cdot h, \quad a_f = \frac{a_{min}}{2}",
            r"\text{hidden beams: } \rho_{vmin} = 0.45 \%, \quad h_n = 150 \text{ mm}",
            r"\text{thick slab: } x = h_0 \left(1 - \sqrt{1 - \frac{2 m}{f_c h_0^2}}\right), \quad h_0 = h - a_s, \quad a_m = \frac{f_c x}{f_y}, \quad a_n = \max(a_m, a_f)",
            r"\text{box: } h_{min} = 180 \text{ mm}, \quad n_t = \frac{m}{H_b - h}, \quad \sigma_c = \frac{n_t}{h}",
            r"\text{box: } a_m = \frac{n_t}{f_y} + \frac{2 f_c x_l}{f_y}, \quad x_l \text{ from } m_l \text{ like } x",
        ],
    },
    "mechanical/R-5408": {
        "group": "concrete-tall",
        "slug": "r-5408-outrigger-levels",
        "featured_case": "R-5408-V1",
        "guidance": (
            "Use this in the first design of a tall building with a core. It shows how much one or two "
            "outriggers help, and at which height they help most."
        ),
        "formulas_latex": [
            r"S = \frac{1}{E I}, \quad S_1 = \frac{2}{E_c A_c d^2}, \quad x = H - z",
            r"\sum_j M_j (S + S_1) (H - \max(x_i, x_j)) + s_o M_i = S \theta_i",
            r"\theta_i = \frac{w (H^3 - x_i^3)}{6} \text{ (uniform)}, \quad w \left(\frac{H^3 - x_i^3}{6} - \frac{H^4 - x_i^4}{24 H}\right) \text{ (triangle)}",
            r"\Delta_0 = \frac{w H^4 S}{8} \text{ (uniform)}, \quad \frac{11 w H^4 S}{120} \text{ (triangle)}",
            r"\Delta = \Delta_0 - \frac{S}{2} \sum M_i (H^2 - x_i^2)",
            r"M_0 = \frac{w H^2}{2} \text{ (uniform)}, \; \frac{w H^2}{3} \text{ (triangle)}, \quad M_b = M_0 - \sum M_i",
            r"N = \frac{\sum M_i}{d}, \quad N_1 = \frac{M_1}{d}",
            r"z_{opt}: \; \Delta \text{ with one outrigger is smallest}",
        ],
    },
    "mechanical/R-5409": {
        "group": "concrete-walls",
        "slug": "r-5409-split-level-members",
        "featured_case": "R-5409-V1",
        "guidance": (
            "Use this where the floors of two parts of a building meet at different heights. The columns "
            "there are short and take a lot of shear, so the code asks for more."
        ),
        "formulas_latex": [
            r"\text{column, earthquakes: } h_{min} = 600 \text{ mm, C30 or better, close links over the whole height}",
            r"S = S_{GE} + S_{Eh} + 0.4 S_{Ev} \le R_k",
            r"\text{wall: } h_{min} = 200 \text{ mm, or } 250 \text{ mm for earthquakes}",
            r"\text{wall: } \rho_{min} = 0.3 \%, \text{ or } 0.5 \% \text{ for earthquakes}; \quad a_{min} = \rho_{min} h",
        ],
    },
    "mechanical/R-5410": {
        "group": "concrete-tall",
        "slug": "r-5410-link-bridge-bearing",
        "featured_case": "R-5410-V1",
        "guidance": (
            "Use this for a footbridge or a few storeys that hang between two towers. Take the movements of "
            "the towers in a rare earthquake at the level of the bridge."
        ),
        "formulas_latex": [
            r"u_T = 10^{-5} \, \Delta T \, L \, k_m",
            r"u = u_1 + u_2 + u_T, \quad w_g = u, \quad v = v_1 + v_2",
            r"l_s = u + \frac{l_b}{2} + c_e",
            r"F_v = \alpha_v g_E L, \quad \alpha_v = 0.08 \; (0.15g), \; 0.10 \; (0.20g), \; 0.15 \; (0.30g), \; 0.20 \; (0.40g)",
            r"R_{max}, R_{min} = \frac{(1 \pm \alpha_v) g_E L}{2}",
        ],
    },
    "mechanical/R-5411": {
        "group": "concrete-tall",
        "slug": "r-5411-overhanging-storeys",
        "featured_case": "R-5411-V1",
        "guidance": (
            "Use this for storeys that stand out over the storeys below. The up and down shaking of an "
            "earthquake counts as extra weight at the root of the overhang."
        ),
        "formulas_latex": [
            r"\alpha_v = \max(\text{table value}, \alpha_a); \quad 0.08 \; (0.15g), \; 0.10 \; (0.20g), \; 0.15 \; (0.30g), \; 0.20 \; (0.40g)",
            r"F_v = \alpha_v (g_E l + G_E)",
            r"M_G = \frac{g_E l^2}{2} + G_E l, \quad V_G = g_E l + G_E",
            r"M_v = \alpha_v M_G, \quad V_v = \alpha_v V_G",
            r"M = \gamma_G M_G + \gamma_{Ev} M_v, \quad V = \gamma_G V_G + \gamma_{Ev} V_v",
            r"S = M_G + 0.4 M_{Eh} + M_{Ev} \le R_k",
        ],
    },
    "mechanical/R-5501": {
        "group": "concrete-walls",
        "slug": "r-5501-plain-wall-eurocode",
        "featured_case": "R-5501-V1",
        "guidance": (
            "Use this for walls of buildings that carry mostly vertical load, such as cellar and party walls. "
            "The plain strength is safe even with a net of bars in the wall. If the load lies far off the "
            "middle or the wall is slender, design it as a reinforced wall instead. The limits for bars at "
            "the end are for reinforced walls."
        ),
        "formulas_latex": [
            r"N_{Rd} = b_w h_w f_{pl} \Phi, \quad f_{pl} = \frac{\alpha_{pl} f_{ck}}{\gamma_c}, \quad \eta = \frac{N_{Ed}}{N_{Rd}}",
            r"\Phi = 1.14 \left( 1 - \frac{2 e_{tot}}{h_w} \right) - 0.02 \frac{l_0}{h_w} \le 1 - \frac{2 e_{tot}}{h_w}",
            r"e_{tot} = e_0 + e_i, \quad e_i = \frac{l_0}{400}",
            r"l_0 = \beta l_w, \quad \frac{l_0}{h_w} \le 25, \quad \lambda = \frac{l_0 \sqrt{12}}{h_w}",
            r"\text{two edges: } \beta = 1, \quad \text{cantilever: } \beta = 2",
            r"\text{three edges: } \beta = \frac{1}{1 + \left( \frac{l_w}{3 b} \right)^2}",
            r"\text{four edges: } \beta = \frac{1}{1 + \left( \frac{l_w}{b} \right)^2} \; (b \ge l_w), \quad \beta = \frac{b}{2 l_w} \; (b < l_w)",
            r"\text{rigid ends: } 0.85 \beta",
            r"a_1 = 0.002 A_c, \quad a_2 = 0.04 A_c, \quad a_3 = \max(0.25 a_v, \; 0.001 A_c)",
            r"s_v = \min(3 h_w, \; 400 \text{ mm}), \quad s_h = 400 \text{ mm}",
        ],
    },
    "mechanical/R-5502": {
        "group": "concrete-walls",
        "slug": "r-5502-ductile-wall-eurocode",
        "featured_case": "R-5502-V2",
        "guidance": (
            "Use this for the base of a wall that carries the earthquake load of a building. First get the "
            "bending strength of the wall with its real bars. The shear force is raised so that the wall "
            "bends before it shears. The ends of the wall need close hoops over the length and height that "
            "come out here."
        ),
        "formulas_latex": [
            r"V_{Ed} = \varepsilon V'_{Ed}, \quad \text{class medium: } \varepsilon = 1.5",
            r"\text{high, } \frac{h_w}{l_w} > 2: \quad \varepsilon = q \sqrt{ \left( \frac{1.2 M_{Rd}}{q M_{Ed}} \right)^2 + 0.1 S_r^2 }, \quad 1.5 \le \varepsilon \le q",
            r"\text{high, } \frac{h_w}{l_w} \le 2: \quad \varepsilon = \frac{1.2 M_{Rd}}{M_{Ed}} \le q",
            r"h_{cr} = \max \left( l_w, \frac{h_w}{6} \right) \le 2 l_w, \quad h_{cr} \le h_s \; (n \le 6) \text{ or } 2 h_s \; (n \ge 7)",
            r"\nu_d = \frac{N_{Ed}}{l_w b_w f_{cd}}, \quad \nu_{max} = 0.40 \text{ (medium)}, \; 0.35 \text{ (high)}",
            r"\mu_\varphi = 2 q_M - 1 \; (T_1 \ge T_C), \quad 1 + 2 (q_M - 1) \frac{T_C}{T_1} \; (T_1 < T_C), \quad q_M = q_o \frac{M_{Ed}}{M_{Rd}}",
            r"\text{steel of class B: } 1.5 \mu_\varphi",
            r"\omega_a = 30 \mu_\varphi (\nu_d + \omega_v) \varepsilon_{yd} \frac{b_w}{b_o} - 0.035, \quad \omega_v = \rho_v \frac{f_{yd}}{f_{cd}}, \quad \varepsilon_{yd} = \frac{f_{yd}}{E_s}",
            r"x_u = (\nu_d + \omega_v) l_w \frac{b_w}{b_o}",
            r"l_c = \max \left[ x_u \left( 1 - \frac{0.0035}{\varepsilon_c} \right), \; 0.15 l_w, \; 1.5 b_w \right], \quad \varepsilon_c = 0.0035 + 0.1 \omega_a",
            r"\omega_{wd} = \max \left( \frac{\omega_a}{\alpha}, \; 0.08 \right), \quad \text{high: } 0.12",
            r"b_1 = \max \left( 150 \text{ mm}, \frac{h_s}{20} \right), \quad b_2 = \max \left( 200 \text{ mm}, \frac{h_s}{15} \right), \quad l_c > \max(2 b_w, 0.2 l_w): \; \frac{h_s}{10}",
        ],
    },
    "mechanical/R-5503": {
        "group": "concrete-walls",
        "slug": "r-5503-large-wall",
        "featured_case": "R-5503-V1",
        "guidance": (
            "Use this for long walls in low, stiff buildings. Such walls lift and rock instead of forming a "
            "hinge, so they need fewer bars than ductile walls."
        ),
        "formulas_latex": [
            r"k_V = \frac{q + 1}{2}, \quad V_{Ed} = k_V V_a",
            r"q > 2: \; N_{max} = 1.5 N_g, \; N_{min} = 0.5 N_g; \quad q \le 2: \; N_{max} = N_{min} = N_g",
            r"V_{Rdc} = (v_{Rdc} + 0.15 \sigma_{cp}) b_w d, \quad \sigma_{cp} = \frac{N_{min}}{l_w b_w} \le 0.2 f_{cd}",
            r"v_{Rdc} = \max\left[0.12 k (100 \rho_l f_{ck})^{1/3}, 0.035 k^{1.5} \sqrt{f_{ck}}\right], \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"l_e = \max\left(b_w, \frac{3 b_w \sigma_{cm}}{f_{cd}}\right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"s_t = \min(100 \text{ mm}, 8 \varphi), \quad \varphi_t = \max\left(6 \text{ mm}, \frac{\varphi}{3}\right)",
            r"\varphi_{min} = 12 \text{ mm (lowest storey)}, \; 10 \text{ mm (above)}",
            r"b_{min} = \max\left(150 \text{ mm}, \frac{h_s}{20}\right), \quad w_s = \min(0.25 l_w, 4 b_w)",
        ],
    },
    "mechanical/R-5504": {
        "group": "concrete-walls",
        "slug": "r-5504-aci-wall",
        "featured_case": "R-5504-V1",
        "guidance": (
            "Use this for a wall that carries floors and also holds the building against side loads. The "
            "bearing formula needs the load near the middle of the wall. This is the 1995 edition: use it to "
            "check old calculations."
        ),
        "formulas_latex": [
            r"\varphi P_{nw} = 0.70 \cdot 0.55 f_{ck} l_w h k_s, \quad k_s = 1 - \left( \frac{k l_c}{32 h} \right)^2",
            r"k = 0.8, 1.0 \text{ or } 2.0, \quad h_{min} = \frac{\min (l_c, l_w)}{25} \ge 4 \text{ in}, \quad e \le \frac{h}{6}",
            r"\varphi V_n = \varphi V_c + \varphi V_s \le 0.85 \cdot 10 \sqrt{f_{ck}} h d, \quad d = 0.8 l_w, \quad \text{in psi}",
            r"\text{Short: } \varphi V_c = 0.85 \cdot 2 \sqrt{f_{ck}} h d",
            r"\text{Detailed: } \varphi V_c = 0.85 \left( 3.3 \sqrt{f_{ck}} h d + \frac{P_u d}{4 l_w} \right)",
            r"\text{or if smaller } 0.85 \left[ 0.6 \sqrt{f_{ck}} + \frac{l_w \left( 1.25 \sqrt{f_{ck}} + 0.2 \frac{P_u}{l_w h} \right)}{\frac{M_u}{V_u} - \frac{l_w}{2}} \right] h d",
            r"\varphi V_s = \frac{0.85 A_v f_{yv} d}{s_2}, \quad a_h = \frac{V_u / 0.85 - V_c}{f_{yv} d}",
            r"z_c = \frac{\min (l_w, h_w)}{2}, \quad s_{max} = \min \left( \frac{l_w}{5}, \; 3 h, \; 18 \text{ in} \right)",
            r"V_u < \frac{\varphi V_c}{2}: \; \rho_h = 0.20 \text{ or } 0.25 \%, \quad \rho_n = 0.12 \text{ or } 0.15 \%",
            r"\text{else } \rho_h = 0.25 \%, \; \rho_n = 0.25 \% + 0.5 \left( 2.5 - \frac{h_w}{l_w} \right) (\rho - 0.25 \%) \ge 0.25 \%, \; \text{not above the needed } \rho",
        ],
    },
    "mechanical/R-5505": {
        "group": "concrete-walls",
        "slug": "r-5505-aci-special-wall",
        "featured_case": "R-5505-V1",
        "guidance": (
            "Use this for a concrete wall that holds a building in a strong earthquake. It gives the shear "
            "strength and tells you if the ends of the wall need boundary elements with close ties. This is "
            "the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"\varphi V_n = \varphi\, l_w t\left(\alpha_c\sqrt{f_{ck}} + \rho_n f_{yk}\right) \text{ (psi)}, \quad \varphi = 0.60 \text{ or } 0.85",
            r"\alpha_c = 3 \text{ for } \frac{h_w}{l_w} \le 1.5, \quad 2 \text{ for } \frac{h_w}{l_w} \ge 2, \text{ in line between}",
            r"\varphi V_n \le \varphi\, 8\sqrt{f_{ck}}\, l_w t, \quad 10\sqrt{f_{ck}} \text{ for one pier of several}",
            r"\rho_r = \frac{V_u/(\varphi\, l_w t) - \alpha_c\sqrt{f_{ck}}}{f_{yk}}",
            r"V_u > \sqrt{f_{ck}}\, l_w t: \; \rho_{h1} = \rho_{v1} = 0.25\,\%, \text{ else 14.3}",
            r"\rho_v \ge \rho_n \text{ for } h_w \le 2 l_w, \quad \text{two layers for } V_u > 2\sqrt{f_{ck}}\, l_w t",
            r"\sigma_e = \frac{P_u}{l_w t} + \frac{6 M_u}{t l_w^2}, \quad \sigma_b = 0.2 f_{ck}, \quad \sigma_o = 0.15 f_{ck}",
            r"P_b = P_u + \frac{M_u}{l_w - l_{be}}",
        ],
    },
    "mechanical/R-5506": {
        "group": "concrete-walls",
        "slug": "r-5506-wall-is-456",
        "featured_case": "R-5506-V2",
        "guidance": (
            "Use this for walls of braced buildings to the Indian code. Leave the shear out for a wall that "
            "carries only vertical load. The method gives the strength for each metre of wall, so spread a "
            "heavy point load first. For walls that resist earthquakes go on with mechanical/R-5507."
        ),
        "formulas_latex": [
            r"P_{uw} = 0.3 (t - 1.2 e_u - 2 e_a) f_{ck}, \quad \eta = \frac{P_u}{P_{uw}}",
            r"e_u = \max(e, \; 0.05 t), \quad e_a = \frac{H_{we}^2}{2500 t}",
            r"H_{we} = \min(H_w, L_1), \quad \text{fixed ends: } 0.75 H_{we}, \quad \lambda = \frac{H_{we}}{t} \le 30",
            r"\tau_{vw} = \frac{V_u}{t \cdot 0.8 L_w}, \quad \tau_{max} = 0.17 f_{ck}",
            r"\frac{H_w}{L_w} \le 1: \quad \tau_{cw} = \left( 3 - \frac{H_w}{L_w} \right) 0.2 \sqrt{f_{ck}}",
            r"\frac{H_w}{L_w} > 1: \quad \tau_{cw} \le 0.045 \sqrt{f_{ck}} \, \frac{H_w / L_w + 1}{H_w / L_w - 1}, \quad \tau_{cw} \ge 0.15 \sqrt{f_{ck}}",
            r"a_h = \max \left[ \frac{(\tau_{vw} - \tau_{cw}) t}{0.87 f_y}, \; a_1 \right], \quad f_y = \min(f_{yk}, 415 \text{ MPa})",
            r"H_w \le L_w: \quad a_v = \max \left[ \frac{(\tau_{vw} - \tau_{cw}) t}{0.87 f_y}, \; a_2 \right]",
            r"a_1 = 0.0020 t, \; a_2 = 0.0012 t, \quad \text{other bars: } 0.0025 t, \; 0.0015 t",
            r"s_{max} = \min(3 t, \; 450 \text{ mm})",
        ],
    },
    "mechanical/R-5507": {
        "group": "concrete-walls",
        "slug": "r-5507-special-wall-is-13920",
        "featured_case": "R-5507-V1",
        "guidance": (
            "Use this for shear walls that resist earthquakes in India. It gives the horizontal bars, and "
            "tells you from the stress at the edge if the ends of the wall need boundary elements. The stress "
            "is only a sign for this, not a check of strength. Check bending with the axial force apart from "
            "this."
        ),
        "formulas_latex": [
            r"\tau_v = \frac{V_u}{t_w \cdot 0.8 L_w}, \quad \tau_{max} \text{ from Table 20 of IS 456}",
            r"\tau_c = \frac{0.85 \sqrt{0.8 f_{ck}} \left( \sqrt{1 + 5 \beta} - 1 \right)}{6 \beta}, \quad \beta = \max \left( \frac{0.8 f_{ck}}{6.89 \rho_v}, 1 \right), \quad f_{ck} \le 40 \text{ MPa}",
            r"\rho_h = \max \left( \frac{\tau_v - \tau_c}{0.87 f_y}, \; 0.0025 \right), \quad f_y = \min(f_{yk}, 415 \text{ MPa}), \quad a_h = \rho_h t_w",
            r"k_w = 1 \; \left( \frac{h_w}{L_w} < 1 \right), \quad 2 \; \left( 1 \le \frac{h_w}{L_w} \le 2 \right), \quad 3 \; \left( \frac{h_w}{L_w} > 2 \right)",
            r"\sigma_e = \frac{P_u}{t_w L_w} + \frac{6 M_u}{t_w L_w^2}",
            r"\sigma_1 = 0.2 f_{ck}, \quad \sigma_2 = 0.15 f_{ck}",
            r"A_{sh} = 0.05 s_v h \frac{f_{ck}}{f_{yk}}",
            r"t_{min} = 150 \text{ mm}, \; \text{coupled walls: } 300 \text{ mm}, \quad d_{max} = \frac{t_w}{10}",
            r"s_{max} = \min \left( \frac{L_w}{5}, \; 3 t_w, \; 450 \text{ mm} \right)",
        ],
    },
    "mechanical/R-5601": {
        "group": "concrete-walls",
        "slug": "r-5601-steel-plate-wall",
        "featured_case": "R-5601-V1",
        "guidance": (
            "Use this for the core of a very tall building, where a plain concrete wall would get too thick "
            "for its shear. The plate takes a large part of the force."
        ),
        "formulas_latex": [
            r"\lambda_u = \lambda \text{ from 1.5 to 2.2}, \quad A_{sp} = t_{sp} l_{sp}, \quad N \le 0.2 f_c b_w h_w",
            r"\text{permanent: } V_u = \frac{0.5 f_t b_w h_{w0} + 0.13 N k_A}{\lambda_u - 0.5} + f_{yv} \frac{A_{sh}}{s} h_{w0} + \frac{0.3 f_a A_{a1}}{\lambda_u} + \frac{0.6 f_{sp} A_{sp}}{\lambda_u - 0.5}",
            r"\text{seismic: } V_u = \frac{1}{\gamma_{RE}} \left(\frac{0.4 f_t b_w h_{w0} + 0.1 N k_A}{\lambda_u - 0.5} + 0.8 f_{yv} \frac{A_{sh}}{s} h_{w0} + \frac{0.25 f_a A_{a1}}{\lambda_u} + \frac{0.5 f_{sp} A_{sp}}{\lambda_u - 0.5}\right), \; \gamma_{RE} = 0.85",
            r"V_{cw} = V - V_a - V_p",
            r"\text{permanent: } V_{max} = 0.25 f_c b_w h_{w0}",
            r"\text{seismic: } V_{max} = \frac{0.20 f_c b_w h_{w0}}{\gamma_{RE}} \; (\lambda > 2.5), \quad \frac{0.15 f_c b_w h_{w0}}{\gamma_{RE}} \; (\lambda \le 2.5)",
            r"\rho_{sh} = \frac{A_{sh}}{b_w s}",
            r"\mu_N = \frac{N}{f_c (b_w h_w - A_a - A_{sp}) + f_a A_a + f_{sp} A_{sp}}",
        ],
    },
    "mechanical/R-5602": {
        "group": "concrete-columns",
        "slug": "r-5602-encased-tube",
        "featured_case": "R-5602-V1",
        "guidance": (
            "Use this for a column with a filled steel tube in its core and ordinary concrete around it. It "
            "gives the strength in compression, tension and shear."
        ),
        "formulas_latex": [
            r"\alpha_s = \frac{A_s}{A_c}, \quad \xi = \frac{A_s f_y}{A_c f_{ck}}",
            r"f_{sc} = \frac{(1.14 + 1.02 \xi) f_{ck}}{\gamma_{sc}}",
            r"N_{cfst} = f_{sc} (A_s + A_c)",
            r"N_0 = 0.9 (f_c A_{oc} + f_l' A_l + N_{cfst})",
            r"N_t = f_l A_l + (1.1 - 0.4 \alpha_s) A_s f",
            r"V_{rc} = 0.45 A_{oc} \sqrt{(2 + 60 \rho) \sqrt{f_{cu}} \, \rho_{sv} f_{yv}}",
            r"f_{sv} = (0.422 + 0.313 \alpha_s^{2.33}) \xi^{0.134} f_{sc}, \quad V_{cfst} = 0.9 (0.97 + 0.2 \ln\xi) (A_s + A_c) f_{sv}",
            r"V_u = V_{rc} + V_{cfst}",
        ],
    },
    "mechanical/R-6001": {
        "group": "concrete-joints",
        "slug": "r-6001-joint-shear-force",
        "featured_case": "R-6001-V1",
        "guidance": (
            "Use this for frame joints in regions with earthquakes. Give the moments at both beam ends for "
            "one direction of sway: in most cases one is positive and the other negative. The beam bars on "
            "both sides push the joint the same way, and the column shear takes a part of it off. Then check "
            "the strength with mechanical/R-6002."
        ),
        "formulas_latex": [
            r"V_j = T_b - V_c, \quad T_b = \frac{\eta_{jb} M_s}{z_b}, \quad z_b = h_{b0} - a'_s",
            r"V_c = \frac{\eta_{jb} M_s}{H_c - h_b}, \quad \text{top floor: } V_c = 0",
            r"M_s = |M_l - M_r|, \quad \text{grade one, both negative: } M_s = \max(|M_l|, |M_r|)",
            r"\eta_{jb} = 1.50, \; 1.35, \; 1.20 \text{ (frames alone)}, \quad 1.35, \; 1.20, \; 1.10 \text{ (beside walls)}",
            r"\text{grade one, frames alone or intensity 9: } \eta_{jb} = 1.15, \quad M_s = M_{bua}",
        ],
    },
    "mechanical/R-6002": {
        "group": "concrete-joints",
        "slug": "r-6002-joint-shear-strength",
        "featured_case": "R-6002-V1",
        "guidance": (
            "Use this after mechanical/R-6001. If the shear force is above the section limit, more ties do "
            "not help, and the column must grow. Beams on all four sides hold the joint together and raise "
            "its strength. Leave the spacing out to get the one that is needed."
        ),
        "formulas_latex": [
            r"V_u = \min(V_{cj} + V_N + V_s, V_{max}), \quad \eta = \frac{V_j}{V_u}, \quad \gamma_{RE} = 0.85",
            r"V_{max} = \frac{0.3 \eta_j \beta_c f_c b_j h_c}{\gamma_{RE}}",
            r"V_{cj} = \frac{1.1 \eta_j f_t b_j h_c}{\gamma_{RE}}, \quad V_N = \frac{0.05 \eta_j N}{\gamma_{RE}} \frac{b_j}{b_c}, \quad N \le 0.5 f_c b_c h_c",
            r"\text{intensity 9: } V_{cj} = \frac{0.9 \eta_j f_t b_j h_c}{\gamma_{RE}}, \quad V_N = 0",
            r"V_s = \frac{f_{yv} A_v (h_{b0} - a'_s)}{s \gamma_{RE}}, \quad A_v = n \frac{\pi d_v^2}{4}",
            r"b_b \ge \frac{b_c}{2}: \; b_j = b_c, \quad \text{else } b_j = \min(b_b + 0.5 h_c, b_c)",
            r"e_0 > 0: \quad b_j = \min(b_b + 0.5 h_c, \; 0.5 b_b + 0.5 b_c + 0.25 h_c - e_0, \; b_c)",
            r"\eta_j = 1.50 \; (1.25 \text{ at intensity 9}) \text{ for beams on four sides, else } 1.0",
            r"a_n = \frac{\max(\gamma_{RE} (V_j - V_{cj} - V_N), 0)}{f_{yv} (h_{b0} - a'_s)}, \quad s_n = \frac{A_v}{a_n}",
        ],
    },
    "mechanical/R-6003": {
        "group": "concrete-joints",
        "slug": "r-6003-wide-beam-round-column",
        "featured_case": "R-6003-V1",
        "guidance": (
            "Use this when the beams are wider than the columns or when the columns are round. For ordinary "
            "joints use mechanical/R-6002. A flat beam joint has two parts: the core inside the column and "
            "the strips beside it."
        ),
        "formulas_latex": [
            r"\text{Flat beam: } b_j = \frac{b_b + b_c}{2}, \quad A_j = b_j h_c, \quad V_{max} = \frac{0.30 \beta_c f_c A_j}{\gamma_{RE}}",
            r"V_i = p_1 V_j, \quad V_o = (1 - p_1) V_j",
            r"V_{ui} = \frac{1}{\gamma_{RE}} \left( 1.1 \eta_j f_t b_c h_c + 0.05 \eta_j N + f_{yv} n \frac{\pi d_v^2}{4} \cdot \frac{z}{s} \right)",
            r"V_{uo} = \frac{1}{\gamma_{RE}} \left( 1.1 f_t (b_j - b_c) h_c + f_{yv} n_o \frac{\pi d_v^2}{4} \cdot \frac{z}{s} \right)",
            r"\text{Round column: } A_j = 0.8 b_c^2 \text{ for } b_b \ge \frac{b_c}{2}, \text{ else } 0.8 b_c \left( b_b + \frac{b_c}{2} \right)",
            r"V_{max} = \frac{0.30 \eta_j \beta_c f_c A_j}{\gamma_{RE}}",
            r"V_u = \frac{1}{\gamma_{RE}} \left( 1.5 \eta_j f_t A_j + 0.05 \eta_j \frac{N A_j}{b_c^2} + \left( 1.57 f_{yv} \frac{\pi d_h^2}{4} + f_{yv} n \frac{\pi d_v^2}{4} \right) \frac{z}{s} \right) \le V_{max}",
            r"\text{Intensity 9: } 0.9 \text{ for } 1.1, \; 1.2 \text{ for } 1.5, \text{ no part of } N",
            r"z = h_{b0} - a'_s, \quad \gamma_{RE} = 0.85, \quad \eta = \frac{V_j}{V_u}",
            r"\text{Flat beam: } \eta = \max \left( \frac{V_i}{V_{ui}}, \; \frac{V_o}{V_{uo}}, \; \frac{V_j}{V_{max}} \right), \quad V_u = \frac{V_j}{\eta}",
        ],
    },
    "mechanical/R-6004": {
        "group": "concrete-joints",
        "slug": "r-6004-joint-core-ties",
        "featured_case": "R-6004-V1",
        "guidance": (
            "Use this for the ties inside a joint. They are easy to forget on site, yet a joint without them "
            "falls apart in an earthquake. The spacing must meet this rule and the shear check of "
            "mechanical/R-6002, so take the smaller one."
        ),
        "formulas_latex": [
            r"s_{max} = \min(s_t, \; s \text{ at which } \rho_r = \rho_v)",
            r"s_t = \min(6 d, 100 \text{ mm}), \; \min(8 d, 100 \text{ mm}), \; \min(8 d, 150 \text{ mm}) \text{ for grade one, two, three and four}",
            r"d_{min} = 10 \text{ mm for grade one, else } 8 \text{ mm}",
            r"\rho_v = \max(\rho_1, \rho_2), \quad \rho_1 = \lambda_v \frac{f_c}{f_{yv}}, \quad f_c \ge 16.7 \text{ MPa (C35)}",
            r"\lambda_v = 0.12, \; 0.10, \; 0.08, \quad \rho_2 = 0.6, \; 0.5, \; 0.4 \, \%",
            r"\lambda \le 2: \quad \rho_v \ge \rho_c",
            r"\rho_r = \frac{A_v (n_1 b_{cor} + n_2 h_{cor})}{b_{cor} h_{cor} s}, \quad A_v = \frac{\pi d_v^2}{4}",
        ],
    },
    "mechanical/R-6005": {
        "group": "concrete-joints",
        "slug": "r-6005-bars-in-joints",
        "featured_case": "R-6005-V2",
        "guidance": (
            "Use this to detail the bars where beams and columns of a frame meet. Choose the place of the bar "
            "first. In most edge joints a straight bar does not fit, so it gets a hook or a head. If even the "
            "hook does not fit, use thinner bars. In earthquakes a thick bar can slip through a middle joint, "
            "so its diameter has a limit."
        ),
        "formulas_latex": [
            r"l_{abE} = \zeta_{aE} \, 0.14 \frac{f_y}{f_t} d",
            r"\zeta_{aE} = 1.15 \text{ for grades one and two}, \; 1.05 \text{ for three, else } 1.00",
            r"l_s = \max(\zeta_a l_{abE}, \; \zeta_{aE} \, 200 \text{ mm}), \quad \text{at the edge also } l_s \ge \frac{h_c}{2} + 5 d",
            r"\text{beam bars: } l_h = 0.4 l_{abE}, \; l_t = 15 d, \quad \text{column bars at the top: } l_h = 0.5 l_{abE}, \; l_t = 12 d",
            r"\text{top corner: } l_1 = 1.5 l_{abE}, \; l_2 = 1.7 l_{abE}, \; l_t = 8 d, \; l_c = 20 d, \; r = 6 d \text{ or } 8 d",
            r"A_{max} = \frac{0.35 \beta_c f_c b_b h_0}{f_y}",
            r"\text{through a joint: } d_{max} = \frac{h_c}{25} \text{ or } \frac{h_c}{20}",
        ],
    },
    "mechanical/R-6006": {
        "group": "concrete-joints",
        "slug": "r-6006-joint-eurocode-8",
        "featured_case": "R-6006-V1",
        "guidance": (
            "Use this for joints of frames that are designed for earthquakes to Eurocode 8. Class high asks "
            "for all of these checks. For class medium only the ties of the column ends and the limit of the "
            "beam bars count. If the concrete would crush, more hoops do not help, and the column must grow."
        ),
        "formulas_latex": [
            r"V_j = 1.2 (A_1 + A_2) f_{yd} - V_C, \quad \text{exterior: } V_j = 1.2 A_1 f_{yd} - V_C",
            r"V_{max} = k f_{cd} \sqrt{1 - \frac{\nu_d}{k}} \, b_j h_{jc} \; (\text{exterior: } 80 \, \%), \quad k = 0.6 \left( 1 - \frac{f_{ck}}{250} \right), \quad \eta_j = \frac{V_j}{V_{max}}",
            r"\nu_d = \frac{N_{Ed}}{b_c h_c f_{cd}}",
            r"b_c > b_w: \; b_j = \min(b_c, b_w + 0.5 h_c), \quad \text{else } b_j = \min(b_w, b_c + 0.5 h_c)",
            r"A_{sh} = \min(A_{h1}, A_{h2})",
            r"A_{h1} = \left[ \frac{ \left( \frac{V_j}{b_j h_{jc}} \right)^2 }{f_{ctd} + \nu_d f_{cd}} - f_{ctd} \right] \frac{b_j h_{jw}}{f_{ywd}}",
            r"A_{h2} = 1.2 (A_1 + A_2) \frac{f_{yd}}{f_{ywd}} (1 - 0.8 \nu_d), \quad \text{exterior: with } A_2 \text{ alone}",
            r"A_{sv} = \frac{2}{3} A_{sh} \frac{h_{jc}}{h_{jw}}",
            r"\text{interior: } d_{max} = h_c \frac{7.5 f_{ctm}}{\gamma_{Rd} f_{yd}} \cdot \frac{1 + 0.8 \nu_d}{1 + 0.75 k_D \rho_r}",
            r"\text{exterior: } d_{max} = h_c \frac{7.5 f_{ctm}}{\gamma_{Rd} f_{yd}} (1 + 0.8 \nu_d)",
            r"\gamma_{Rd} = 1.2, \; k_D = 1 \text{ (high)}, \quad \gamma_{Rd} = 1.0, \; k_D = \tfrac{2}{3} \text{ (medium)}",
        ],
    },
    "mechanical/R-6007": {
        "group": "concrete-joints",
        "slug": "r-6007-joint-is-13920",
        "featured_case": "R-6007-V3",
        "guidance": (
            "Use this for joints of special moment frames in India. The strength depends only on the "
            "concrete, the size of the joint and the number of faces that beams hold. If it is not enough, "
            "make the column larger or use stronger concrete. Check each direction of the earthquake."
        ),
        "formulas_latex": [
            r"V_j = T - V_k, \quad T = 1.25 f_{yk} (A_1 + A_2)",
            r"V_k = V_c \quad \text{or} \quad V_k = 1.4 \frac{\Sigma M}{h_{st}}",
            r"\tau_j = \frac{V_j}{A_{ej}}, \quad A_{ej} = b_j h_c, \quad b_j = \min(b_c, \; b_b + 0.5 h_c)",
            r"\tau_c = 1.5 \sqrt{f_{ck}} \text{ (four faces)}, \; 1.2 \sqrt{f_{ck}} \text{ (three)}, \; 1.0 \sqrt{f_{ck}} \text{ (others)}",
            r"V_u = \tau_c A_{ej}, \quad \eta = \frac{V_j}{V_u}",
            r"h_{min} = 20 d_b",
        ],
    },
    "mechanical/R-6008": {
        "group": "concrete-joints",
        "slug": "r-6008-aci-special-frame-joint",
        "featured_case": "R-6008-V1",
        "guidance": (
            "Use this for the joint of beams and a column in a frame that must bend back and forth in a "
            "strong earthquake. It checks the shear in the joint and the anchorage of the beam bars. This is "
            "the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"T_b = 1.25 f_{yk}(A_s + A_{s2}), \quad V_u = T_b - V_{col}",
            r"\varphi V_n = 0.85\, k\sqrt{f_{ck}}\, A_j \text{ (psi)}, \quad k = 20,\; 15 \text{ or } 12",
            r"A_j = b_j h, \quad b_j = \min(b_w + h,\; 2x) \text{ for a narrow beam}, \text{ else } b_j = b",
            r"\text{light concrete: } 0.75\, \varphi V_n",
            r"h_{min} = 20 d_b \text{ for bars through the joint}, \; 26 d_b \text{ in light concrete}",
            r"l_a = \max\left(\frac{f_{yk} d_b}{65\sqrt{f_{ck}}},\; 8 d_b,\; 6 \text{ in}\right) \text{ for a hook (psi), times 1.25 in light concrete}",
            r"\text{straight bars: } 2.5 \text{ times this}, \; 3.5 \text{ times with more than 12 in of concrete below}",
        ],
    },
    "mechanical/R-6010": {
        "group": "concrete-joints",
        "slug": "r-6010-aci-column-through-floor",
        "featured_case": "R-6010-V1",
        "guidance": (
            "Use this when the columns are made of stronger concrete than the floors. If the difference is "
            "small, or the slab holds the joint on all sides, the floor concrete can be enough. This is the "
            "1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"r = \frac{f_{cc}}{f_{cs}}, \quad f_j = f_{cc} \text{ for } r \le 1.4",
            r"r > 1.4: \; f_j = f_{cs}, \quad \text{or } 0.75 f_{cc} + 0.35 f_{cs} \text{ if held on four sides}",
            r"\varphi P_j = 0.70 \cdot 0.80 [0.85 f_j (A_g - A_{st}) + f_{yk} A_{st}] \text{ (ties)}, \quad 0.75 \cdot 0.85 \text{ (spiral)}",
            r"\varphi P_c \text{ is the same with } f_{cc}",
            r"A_d = \frac{P_u / \varphi_1 - 0.85 f_j (A_g - A_{st}) - f_{yk} A_{st}}{f_{yk} - 0.85 f_j}, \quad \varphi_1 = 0.70 \cdot 0.80 \text{ or } 0.75 \cdot 0.85",
            r"b_s = 2 \text{ ft from the face of the column}",
        ],
    },
    "mechanical/R-6101": {
        "group": "concrete-punching",
        "slug": "r-6101-seismic-punching-force",
        "featured_case": "R-6101-V1",
        "guidance": (
            "Use this first for a flat slab in an earthquake zone. The sway of the building turns the joint "
            "and adds shear stress on one side of the column. Then take the result as the force in "
            "mechanical/R-6102."
        ),
        "formulas_latex": [
            r"F_{eq} = F_l + F_M",
            r"F_M = k_E \tau u_m h_0, \quad k_E = 1.7, \; 1.5, \; 1.3 \text{ for grade one, two, three}",
            r"\tau = \frac{\alpha_0 M_{unb} a}{I_c} \text{, both directions added}",
            r"M_{unb} = M - F_l e_g",
            r"\alpha_0 = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{a_t / a_m}}",
            r"F_{max} = \frac{1.2 f_t \eta_p u_m h_0}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
            r"\eta = \frac{F_{eq}}{F_{max}}",
        ],
    },
    "mechanical/R-6102": {
        "group": "concrete-punching",
        "slug": "r-6102-seismic-punching-steel",
        "featured_case": "R-6102-V1",
        "guidance": (
            "Use this for flat slabs with stirrups or studs around the column. The steel must reach so far "
            "out that the bare slab is strong enough beyond it. Studs hold better than stirrups in a thin "
            "slab."
        ),
        "formulas_latex": [
            r"F_{max} = \frac{1.2 f_t \eta_p u_m h_0}{\gamma_{RE}}, \quad \gamma_{RE} = 0.85",
            r"F_c = \frac{(0.3 f_t + 0.15 \sigma_{pc}) \eta_p u_m h_0}{\gamma_{RE}}",
            r"F_u = F_c + \frac{0.8 f_{yv} A_{sv}}{\gamma_{RE}} \le F_{max}",
            r"A_{req} = \frac{\gamma_{RE} (F_{eq} - F_c)}{0.8 f_{yv}}",
            r"F_o = \frac{(0.42 f_t + 0.15 \sigma_{pc}) \eta_p u_o h_0}{\gamma_{RE}}, \quad \eta_p \text{ with } u_o",
            r"u_m \text{ at } \frac{h_0}{2} \text{ from the column}, \quad u_o \text{ at } \frac{h_0}{2} \text{ from the last row of steel}",
            r"\eta_p = \min \left( 0.4 + \frac{1.2}{\beta_s}, \; 0.5 + \frac{\alpha_s h_0}{4 u} \right)",
            r"\eta = \frac{F_{eq}}{F_u}, \quad \eta_o = \frac{F_{eq}}{F_o}",
        ],
    },
    "mechanical/R-6103": {
        "group": "concrete-punching",
        "slug": "r-6103-hidden-beam",
        "featured_case": "R-6103-V1",
        "guidance": (
            "Use this for flat slabs without column heads. The denser bars and stirrups above the columns "
            "keep the slab tied to them when the building sways to and fro."
        ),
        "formulas_latex": [
            r"b_{max} = b_c + 2 \cdot 1.5 h",
            r"A_{tmin} = \frac{A_{cs}}{2}, \quad \eta = \frac{A_{tmin}}{A_t}",
            r"A_{bmin} = \frac{A_t}{2}, \quad \eta_b = \frac{A_{bmin}}{A_b}",
            r"l_d = 3 h, \quad s_d = 100 \text{ mm}",
            r"n_d = \frac{b_h - 2 c}{250 \text{ mm}} + 1 \text{, rounded up}",
            r"s = \frac{3 h}{4}, \quad n = \frac{b_h - 2 c}{2 h} + 1 \text{, rounded up}",
            r"d_{min} = 8 \text{ mm}",
        ],
    },
    "mechanical/R-6201": {
        "group": "concrete-joints",
        "slug": "r-6201-column-corbel",
        "featured_case": "R-6201-V1",
        "guidance": (
            "Use this for a short bracket on a column that carries a crane beam or a precast beam. The size "
            "follows from the crack limit under service loads, the bars from the design loads. If the load "
            "stands further out than the corbel is deep, design a cantilever beam instead."
        ),
        "formulas_latex": [
            r"F_u = \beta \left( 1 - 0.5 \frac{F_{hk}}{F_{vk}} \right) \frac{f_{tk} b h_0}{0.5 + \lambda}, \quad \beta = 0.65 \text{ (crane beam) or } 0.80, \quad \eta_c = \frac{F_{vk}}{F_u}",
            r"h_0 = h_1 - a_s + c \min(\tan \alpha, 1), \quad \tan \alpha = \frac{h - h_1}{c}",
            r"a = \max(a_1 + 20 \text{ mm}, 0), \quad \lambda = \frac{a}{h_0} \le 1",
            r"A_n = \max(A_v, A_{min}) + A_h, \quad A_v = \frac{F_v \max(a, 0.3 h_0)}{0.85 f_y h_0}, \quad A_h = 1.2 \frac{F_h}{f_y}",
            r"A_{min} = \max \left( 0.20 \, \%, 0.45 \frac{f_t}{f_y} \right) b h",
            r"A_t = \frac{\max(A_v, A_{min})}{2} \text{ within } h_t = \frac{2 h_0}{3}",
            r"\lambda \ge 0.3: \quad A_b = \max \left( \frac{A_v}{2}, \frac{A_{min}}{2}, 2 \frac{\pi (12 \text{ mm})^2}{4} \right)",
            r"\sigma_l = \frac{F_{vk}}{A_l} \le \sigma_{max} = 0.75 f_c, \quad \eta_s = \frac{A_n}{A_s}",
            r"h_n: \quad F_u(h_n) = F_{vk}",
        ],
    },
    "mechanical/R-6202": {
        "group": "concrete-joints",
        "slug": "r-6202-corbel-strut-tie",
        "featured_case": "R-6202-V1",
        "guidance": (
            "Use this for a short bracket on a column when the load stands closer to the column than the "
            "bracket is deep. Add a horizontal force of about a tenth to a fifth of the vertical one if the "
            "beam can shrink and pull on it. The result gives the main bars and the links. Then check that "
            "both ends of the main bars have enough anchorage."
        ),
        "formulas_latex": [
            r"A_s = \frac{F_t}{f_{yd}}, \quad F_t = \frac{F_{Ed} a + H_{Ed} (h_c - d)}{z_0} + H_{Ed}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"a = a_c + \frac{F_{Ed}}{2 b \sigma_1}, \quad \sigma_1 = \left( 1 - \frac{f_{ck}}{250} \right) f_{cd}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"z_0 = \frac{1}{2} \left[ d + \sqrt{ d^2 - \frac{2 (F_{Ed} a + H_{Ed} (h_c - d))}{b \sigma_1} } \right] \le 2.5 a",
            r"F_c = \frac{F_{Ed}}{\sin \theta}, \quad \tan \theta = \frac{z_0}{a}, \quad 1.0 \le \tan \theta \le 2.5",
            r"\sigma_n = \max \left( \frac{F_{Ed}}{b l_p}, \frac{F_c}{b w} \right), \quad w = l_p \sin \theta + 2 (h_c - d) \cos \theta",
            r"\sigma_2 = 0.85 \sigma_1, \quad \eta = \frac{\sigma_n}{\sigma_2}",
            r"a_c \le 0.5 h_c: \quad A_h = 0.25 A_s",
            r"a_c > 0.5 h_c, \; F_{Ed} > V_{Rdc}: \quad A_v = \frac{0.5 F_{Ed}}{f_{yd}}",
            r"V_{Rdc} = v_{Rdc} b d",
        ],
    },
    "mechanical/R-6203": {
        "group": "concrete-joints",
        "slug": "r-6203-half-joint",
        "featured_case": "R-6203-V1",
        "guidance": (
            "Use this for beam ends that are cut out at the bottom, so that the beam sits lower on its "
            "support. The inner corner cracks first. Hanger bars next to the notch and level bars above the "
            "bearing hold it together."
        ),
        "formulas_latex": [
            r"F_v = (1 - p_s) F_{Ed}, \quad M = F_v a_h + H_{Ed} e_h",
            r"M = b x \nu' f_{cd} z, \quad z = d_n - \frac{x}{2}, \quad \nu' = 1 - \frac{f_{ck}}{250}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"T_l = \frac{M}{z} + H_{Ed}, \quad A_l = \frac{T_l}{f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"A_h = \frac{F_v}{f_{yd}}, \quad A_i = \frac{p_s F_{Ed}}{f_{yd} \sin \alpha}",
            r"\tan \theta = \frac{z}{a_h}",
            r"\sigma_{Ed} = \frac{F_{Ed}}{b_b l_b} \le \sigma_{Rd} = 0.85 \nu' f_{cd}",
        ],
    },
    "mechanical/R-6204": {
        "group": "concrete-joints",
        "slug": "r-6204-aci-corbel",
        "featured_case": "R-6204-V1",
        "guidance": (
            "Use this for a short bracket on a column that carries a beam. The load must be close to the "
            "column, not further away than the effective depth. This is the 1995 edition: use it to check old "
            "calculations."
        ),
        "formulas_latex": [
            r"\varphi V_n = 0.85 \min (0.2 f_{ck}, \; 800 \text{ psi}) b d",
            r"\text{Lightweight: } \varphi V_n = 0.85 \min [(0.2 - 0.07 r) f_{ck}, \; 800 - 280 r] b d, \quad r = \frac{a}{d} \le 1",
            r"A_{vf} = \frac{V_u}{0.85 \mu f_{yk}}, \quad \mu = 1.4, 1.0 \text{ or } 0.6, \; \text{times } 0.85 \text{ or } 0.75 \text{ for lightweight concrete}",
            r"M_u = V_u a + N_{uc} (h - d), \quad N_{uc} \ge 0.2 V_u",
            r"M_u = 0.85 A_f f_{yk} \left( d - \frac{x}{2} \right), \quad x = \frac{A_f f_{yk}}{0.85 f_{ck} b}",
            r"A_n = \frac{N_{uc}}{0.85 f_{yk}}",
            r"A_s = \max \left( A_f + A_n, \; \frac{2 A_{vf}}{3} + A_n, \; A_{min} \right), \quad A_{min} = \frac{0.04 f_{ck}}{f_{yk}} b d",
            r"A_h = 0.5 (A_s - A_n), \quad z_t = \frac{2 d}{3}, \quad h_m = \frac{d}{2}",
        ],
    },
    "mechanical/R-6205": {
        "group": "concrete-joints",
        "slug": "r-6205-is456-corbel",
        "featured_case": "R-6205-V1",
        "guidance": (
            "Use this for a short bracket on a column that carries a beam or a crane rail. The main bars at "
            "the top pull, and level links below them hold the crack closed. Also enter the level pull from "
            "movement of the beam."
        ),
        "formulas_latex": [
            r"F_u a_v + H_u e_h = 0.36 f_{ck} b x z, \quad z = d - 0.42 x",
            r"T_m = \frac{F_u a_v + H_u e_h}{z}, \quad T = \max \left( T_m, \; \frac{F_u}{2} \right) + H_u, \quad A_s = \frac{T}{0.87 f_y}",
            r"\tau_v = \frac{F_u}{b d} \le \tau_{cmax}, \quad \tau_e = \min \left( \frac{2 d \tau_c}{a_v}, \; \tau_{cmax} \right)",
            r"A_v = \frac{a_v b (\tau_v - \tau_e)}{0.87 f_{yv}}",
            r"A_h = \max \left( \frac{A_s}{2}, \; A_v, \; \frac{0.4 a_v b}{0.87 f_{yv}} \right), \quad l_w = \frac{2 d}{3}",
        ],
    },
    "mechanical/R-6301": {
        "group": "concrete-joints",
        "slug": "r-6301-strut-tie-node",
        "featured_case": "R-6301-V1",
        "guidance": (
            "Use this after you have drawn a strut-and-tie model and know its forces. Pick the kind of strut "
            "or node, and get the stress that it may take. Leave the sizes out to see how large it must be. "
            "Pick cracked_strut if you are not sure whether tension crosses the strut."
        ),
        "formulas_latex": [
            r"f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}, \quad \nu' = 1 - \frac{f_{ck}}{250}",
            r"\text{free strut: } \sigma_{Rd} = f_{cd}",
            r"\text{cracked strut: } \sigma_{Rd} = 0.6 \nu' f_{cd}",
            r"\text{nodes: } \sigma_{Rd} = 1.0, \; 0.85, \; 0.75 \cdot \nu' f_{cd}, \quad \text{favourable: } \times 1.1",
            r"\text{squeezed node: } \sigma_{Rd} = 3.0 \nu' f_{cd}",
            r"\sigma_{Ed} = \frac{F_c}{w t}, \quad \eta = \frac{\sigma_{Ed}}{\sigma_{Rd}}, \quad A_c = \frac{F_c}{\sigma_{Rd}}",
            r"A_s = \frac{F_t}{f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
        ],
    },
    "mechanical/R-6302": {
        "group": "concrete-joints",
        "slug": "r-6302-bursting-tension",
        "featured_case": "R-6302-V1",
        "guidance": (
            "Use this where a load on a small area spreads into a wall, a pile cap or the end block of a "
            "beam. The strut is wider in the middle than at its ends, and this pulls the concrete apart. Put "
            "the steel across the strut near both ends, where it widens."
        ),
        "formulas_latex": [
            r"b \le \frac{H}{2}: \quad T = \frac{b - a}{4 b} F, \quad b_{ef} = b",
            r"b > \frac{H}{2}: \quad T = \frac{1}{4} \left( 1 - 0.7 \frac{a}{h} \right) F, \quad h = \frac{H}{2}, \quad b_{ef} = 0.5 H + 0.65 a \le b",
            r"A_s = \frac{T}{f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"\tau = \frac{T}{F}",
            r"\sigma_a = \frac{F}{a t}, \quad \sigma_m = \frac{F}{b_{ef} t}",
        ],
    },
    "mechanical/R-6303": {
        "group": "concrete-joints",
        "slug": "r-6303-strut-tie-deep-beam",
        "featured_case": "R-6303-V1",
        "guidance": (
            "Use this for high, short beams, such as a wall that carries a column. The load goes to the "
            "supports in struts, so the bottom bars need their full force right up to the supports. Anchor "
            "them well there."
        ),
        "formulas_latex": [
            r"R = \frac{F_{Ed}}{2}, \; a = \frac{l}{2} \text{ (one load)}, \quad R = F_{Ed}, \; a = a_F \text{ (two loads)}, \quad R = \frac{q l}{2}, \; a = \frac{l}{4} \text{ (even load)}",
            r"R a = b x \nu' f_{cd} z, \quad z = d - \frac{x}{2}, \quad \nu' = 1 - \frac{f_{ck}}{250}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"T = \frac{R a}{z}, \quad A_s = \frac{T}{f_{yd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"\tan \theta = \frac{z}{a}, \quad C = \frac{R}{\sin \theta}, \quad w = l_b \sin \theta + 2 (h - d) \cos \theta",
            r"\sigma_b = \frac{R}{b l_b} \le \sigma_n = 0.85 \nu' f_{cd}, \quad \sigma_c = \frac{C}{b w} \le \sigma_s = 0.6 \nu' f_{cd}",
            r"\sigma_p = \frac{F_{Ed}}{b l_p} \le \nu' f_{cd}",
            r"a_m = \max \left( 0.001 b, \; 150 \text{ mm}^2/\text{m} \right), \quad s_m = \min (2 b, \; 300 \text{ mm})",
        ],
    },
    "mechanical/R-6401": {
        "group": "concrete-joints",
        "slug": "r-6401-anchorage-factors",
        "featured_case": "R-6401-V2",
        "guidance": (
            "Use this when the basic length does not fit and you want to count what helps: cover, links, a "
            "hook, a welded cross bar or pressure from a support. Each bonus is left out unless you give its "
            "data. For laps, or to compare codes, use mechanical/C-1412."
        ),
        "formulas_latex": [
            r"l_{bd} = \max(\alpha_1 \alpha_4 \alpha_p l_b, \; l_{min}), \quad \alpha_p = \max(\alpha_2 \alpha_3 \alpha_5, \; 0.7)",
            r"l_b = \frac{\varphi}{4} \frac{\sigma_{sd}}{f_{bd}}, \quad \sigma_{sd} \le \frac{f_{yk}}{1.15}",
            r"f_{bd} = 2.25 \eta_1 \eta_2 f_{ctd}, \quad \eta_1 = 1.0 \text{ (good)}, \; 0.7 \text{ (poor)}, \quad \eta_2 = \min \left( 1, \frac{132 - \varphi}{100} \right)",
            r"f_{ctd} = \frac{0.7 f_{ctm}}{\gamma_c}, \quad f_{ck} \le 60 \text{ MPa}",
            r"l_{min} = \max(0.3 l_b, \; 10 \varphi, \; 100 \text{ mm}), \quad \text{compression: } 0.6 l_b",
            r"\alpha_1 = 0.7 \text{ (bent, } c_d > 3 \varphi), \text{ else } 1.0",
            r"\alpha_2 = 1 - 0.15 \frac{c_d - \varphi}{\varphi} \text{ (straight)}, \quad 1 - 0.15 \frac{c_d - 3 \varphi}{\varphi} \text{ (bent)}, \quad 0.7 \le \alpha_2 \le 1",
            r"\alpha_3 = 1 - K \left( \frac{\Sigma A_{st}}{A_s} - k \right), \quad K = 0.1, \; 0.05, \; 0, \quad k = 0.25 \text{ (beam)}, \; 0 \text{ (slab)}, \quad 0.7 \le \alpha_3 \le 1",
            r"\alpha_4 = 0.7 \text{ with a welded cross bar}",
            r"\alpha_5 = 1 - 0.04 p, \quad 0.7 \le \alpha_5 \le 1",
            r"\text{compression: } \alpha_1 = \alpha_2 = \alpha_3 = \alpha_5 = 1.0",
        ],
    },
    "mechanical/R-6402": {
        "group": "concrete-joints",
        "slug": "r-6402-lap-zone-bars",
        "featured_case": "R-6402-V1",
        "guidance": (
            "Use this after you have the lap length. It tells how far apart the laps must be and which bars "
            "must cross them. Thick bars that lap at the same place split the concrete if nothing crosses "
            "them."
        ),
        "formulas_latex": [
            r"l_u = l_0 + c_l \text{ if } c_l > \min (4 \phi, \; 50 \text{ mm}), \text{ else } l_0",
            r"l_{min} = \max (15 \phi, \; 200 \text{ mm})",
            r"g_l = 0.3 l_u, \quad s_l = 1.3 l_u, \quad a_{min} = \max (2 \phi, \; 20 \text{ mm})",
            r"\phi \ge 20 \text{ mm and } \rho_1 \ge 25 \, \%: \; A_{st} = \frac{\pi \phi^2}{4}, \quad l_e = \frac{l_u}{3}",
            r"n_e = \max \left( \frac{2 A_{st}}{\pi \phi_t^2}, \; \frac{l_e}{150 \text{ mm}} + 1 \right) \text{ (tension)}, \quad \frac{l_e}{150 \text{ mm}} \text{ without the 1 (compression)}",
            r"\text{Links or U-bars: } \rho_1 > 50 \, \% \text{ and } a \le 10 \phi",
            r"e_o = 4 \phi",
            r"\alpha_6 = \sqrt{\frac{\rho_1}{25}}, \quad 1 \le \alpha_6 \le 1.5",
        ],
    },
    "mechanical/R-6403": {
        "group": "concrete-joints",
        "slug": "r-6403-seismic-anchorage-lap",
        "featured_case": "R-6403-V1",
        "guidance": (
            "Use this for bars in members that must resist earthquakes: beams, columns and walls with a "
            "seismic grade. The lengths are up to 15 % longer than without an earthquake. For hooks and bars "
            "in joints go on with mechanical/R-6005."
        ),
        "formulas_latex": [
            r"l_{aE} = \zeta_{aE} l_a, \quad l_{abE} = \zeta_{aE} l_{ab}, \quad l_{lE} = \max(\zeta_l l_{aE}, 300 \text{ mm})",
            r"\zeta_{aE} = 1.15 \text{ for grades one and two}, \; 1.05 \text{ for three}, \; 1.00 \text{ for four}",
            r"l_a = \max(\zeta_a l_{ab}, 200 \text{ mm}), \quad l_{ab} = \alpha \frac{f_y}{f_t} d, \quad \alpha = 0.14 \text{ (plain bars } 0.16)",
            r"\zeta_a = \text{product of } 1.10 \; (d > 25 \text{ mm}), \; 1.25 \text{ (epoxy)}, \; 1.10 \text{ (disturbed)}, \; 0.80 \text{ to } 0.70 \; (c = 3 d \text{ to } 5 d), \text{ at least } 0.6",
            r"\zeta_l = 1.2, \; 1.4, \; 1.6 \text{ for } p_l \le 25, \; 50, \; 100 \, \%",
            r"l_z = 1.3 l_{lE}, \quad s_l = \min(5 d, 100 \text{ mm})",
        ],
    },
    "mechanical/R-6404": {
        "group": "concrete-joints",
        "slug": "r-6404-lap-stirrups-bundles",
        "featured_case": "R-6404-V1",
        "guidance": (
            "Use this to place stirrups where bars overlap. The two bars push the concrete apart, and close "
            "stirrups hold it together. Bars in a bundle count as one thicker bar."
        ),
        "formulas_latex": [
            r"d_{eq} = \sqrt{n} \, d",
            r"d_v = \frac{d_{eq}}{4}",
            r"s = \min (5 d_{eq1}, \; 100 \text{ mm}) \text{ (beams, columns)}, \quad \min (10 d_{eq1}, \; 100 \text{ mm}) \text{ (slabs, walls)}, \quad d_{eq1} = \sqrt{n} \, d_1",
            r"n_v = \left\lceil \frac{l_l}{s} \right\rceil + 1",
            r"n_e = 4 \text{ for pressed bars with } d_{eq} > 25 \text{ mm}",
        ],
    },
    "mechanical/R-6405": {
        "group": "concrete-joints",
        "slug": "r-6405-headed-bars",
        "featured_case": "R-6405-V1",
        "guidance": (
            "Use this when a hooked bar does not fit into a joint and you put a steel head on its end. It "
            "gives the shortest length in the concrete, and the size of the head."
        ),
        "formulas_latex": [
            r"l_{ab} = 0.14 \frac{f_y}{f_t} d, \quad f_t \le f_{t,C60}",
            r"l_{abE} = 1.15 l_{ab} \text{ (grades one, two)}, \quad 1.05 l_{ab} \text{ (three)}, \quad l_{ab} \text{ (four)}",
            r"l_{ah} = 0.4 l_{abE} \text{ (general)}, \quad 0.5 l_{abE} \text{ (column bars, top joint)}, \quad 0.45 l_{ab} \text{ (deep beam)}",
            r"l_{ah} = 0.3 l_{ab} \quad \text{(force without change of sign, } c \ge 2 d)",
            r"l_{ah} = 6 d \text{ (HRB400)}, \quad 7 d \text{ (HRB500)} \quad \text{(end support of a beam)}",
            r"A_b = 4.5 \frac{\pi d^2}{4} \text{ (partial head)}, \quad 9 \frac{\pi d^2}{4} \text{ (full head)}, \quad t_h = d",
            r"D_h = \sqrt{\frac{4 (A_b + \pi d^2 / 4)}{\pi}}",
            r"s_v = \min (5 d, \; 100 \text{ mm}), \quad d_v = 0.25 d",
        ],
    },
    "mechanical/R-6406": {
        "group": "concrete-precast",
        "slug": "r-6406-grouted-sleeve-layout",
        "featured_case": "R-6406-V1",
        "guidance": (
            "Use this to place grouted sleeves in a precast column or wall. Sleeves are thicker than bars, so "
            "fewer fit side by side and the effective depth is smaller."
        ),
        "formulas_latex": [
            r"a_s = c + d_v + \frac{D}{2}, \quad h_0 = h - a_s",
            r"s = \frac{b - 2 a_s}{n - 1}, \quad s_n = s - D \ge 25 \text{ mm}",
            r"n_{max} = \left\lfloor \frac{b - 2 a_s}{D + 25 \text{ mm}} \right\rfloor + 1",
            r"b_{min} = (n - 1)(D + 25 \text{ mm}) + 2 a_s",
            r"l_p = l_s + t_j + \Delta_l",
            r"c \ge 20 \text{ mm (columns)}, \quad 15 \text{ mm (walls)}",
        ],
    },
    "mechanical/R-6407": {
        "group": "concrete-joints",
        "slug": "r-6407-bend-diameter",
        "featured_case": "R-6407-V1",
        "guidance": (
            "Use this before you order bent bars. A bend that is too tight damages the bar or crushes the "
            "concrete inside the bend. Bars close together or near a face need a wider bend."
        ),
        "formulas_latex": [
            r"D_s = 4 \phi \; (\phi \le 16 \text{ mm}), \; 7 \phi \; (\phi > 16 \text{ mm}); \quad \text{bent after welding: } 5 \phi, \; 20 \phi \text{ (welds near the bend)}",
            r"F_{bt} = \frac{\sigma_{sd} \pi \phi^2}{4}, \quad a_b = \min \left( \frac{s}{2}, \; c_1 + \frac{\phi}{2} \right)",
            r"D_c = \frac{F_{bt}}{f_{cd}} \left( \frac{1}{a_b} + \frac{1}{2 \phi} \right), \quad f_{cd} = \frac{\alpha_{cc} \min (f_{ck}, \; 55)}{\gamma_c}",
            r"D_{min} = \max (D_s, \; D_c)",
            r"\text{No check of the concrete: } D_{min} = D_s \text{ (short tail, or a cross bar inside a bend away from a face)}",
            r"\sigma_{lim} = \frac{4 D_g f_{cd}}{\pi \phi^2 \left( \dfrac{1}{a_b} + \dfrac{1}{2 \phi} \right)}",
        ],
    },
    "mechanical/R-6408": {
        "group": "concrete-joints",
        "slug": "r-6408-aci-hooks-compression-laps",
        "featured_case": "R-6408-V1",
        "guidance": (
            "Use this for the length of a standard hook, and for bars in compression: how long they must be "
            "anchored and how long a lap must be. This is the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"l_{dh} = k_h l_{hb} \ge \max(8 d_b,\; 6 \text{ in}), \quad l_{hb} = \frac{1200 d_b}{\sqrt{f_{ck}}} \text{ (psi)}",
            r"k_h = \frac{f_{yk}}{60000}\, p, \text{ times } 0.7 \text{ (cover)}, \; 0.8 \text{ (ties)}, \; 1.3 \text{ (light concrete)}, \; 1.2 \text{ (epoxy)}",
            r"D = 6 d_b \text{ up to No. 8}, \quad 8 d_b \text{ up to No. 11}, \quad 10 d_b \text{ above}",
            r"l_{90} = 12 d_b, \quad l_{180} = 4 d_b \ge 2.5 \text{ in}",
            r"l_{dc} = \max\left(\frac{0.02 f_{yk}}{\sqrt{f_{ck}}},\; 0.0003 f_{yk}\right) d_b\, p \ge 8 \text{ in}, \text{ times 0.75 in dense ties}",
            r"l_s = 0.0005 f_{yk} d_b, \quad (0.0009 f_{yk} - 24)\, d_b \text{ above } 60000 \text{ psi}",
            r"l_s \text{ times } \tfrac{4}{3} \text{ for } f_{ck} < 3000 \text{ psi}, \; 0.83 \text{ for ties}, \; 0.75 \text{ for a spiral}, \quad l_s \ge 12 \text{ in}",
            r"\text{bundles: } l_{dc} \text{ and } l_s \text{ times } 1.2 \text{ for three bars}, \; 1.33 \text{ for four}",
        ],
    },
    "mechanical/R-6409": {
        "group": "concrete-joints",
        "slug": "r-6409-bar-bundles",
        "featured_case": "R-6409-V1",
        "guidance": (
            "Use this when single bars do not fit into a beam and you tie two or three of them together, or "
            "when you use bars above 32 mm."
        ),
        "formulas_latex": [
            r"A_b = \frac{\pi}{4} \left(n_b \varphi^2 + n_2 \varphi_2^2\right)",
            r"\varphi_n = \sqrt{\frac{4 A_b}{\pi}} \le 55 \text{ mm}, \quad \varphi_n = \varphi \sqrt{n_b} \text{ for one size}",
            r"s_c = \max(\varphi_n, d_g + 5 \text{ mm}, 20 \text{ mm}), \quad c_b = \varphi_n",
            r"\varphi_n > 32 \text{ mm: } A_{sh} = 0.25 A_b n_l, \quad A_{sv} = 0.25 A_b n_r",
            r"s_x = 5 \max(\varphi, \varphi_2)",
            r"A_{s1} = 0.01 A_{ct}, \quad A_{s2} = 0.02 A_{ct}",
        ],
    },
    "mechanical/R-6501": {
        "group": "concrete-joints",
        "slug": "r-6501-bent-anchor-plate",
        "featured_case": "R-6501-V1",
        "guidance": (
            "Use this when straight anchor bars alone cannot carry the shear force of a bracket or a stair "
            "support. Bent bars take the force as a pull. Set earthquake to yes for load cases with an "
            "earthquake."
        ),
        "formulas_latex": [
            r"A_{sb} = \frac{1.4 k V}{f_y} - 1.25 \alpha_v A_s, \quad k = 1.25 \text{ in an earthquake, else } 1",
            r"\alpha_v = (4.0 - 0.08 d) \sqrt{\frac{f_c}{f_y}} \le 0.7",
            r"A_s = \frac{n \pi d^2}{4}",
            r"V_u = \frac{f_y (A_b + 1.25 \alpha_v A_s)}{1.4 k}, \quad \eta = \frac{V}{V_u}, \quad \beta_s = \frac{1.25 \alpha_v A_s f_y}{1.4 k V}",
            r"l_a = k_l \max \left( \alpha_b \frac{f_{y0}}{f_t} d_b, \; 200 \text{ mm} \right), \quad l_s = 15 k_l d, \quad k_l = 1.10 \text{ in an earthquake, else } 1",
        ],
    },
    "mechanical/R-6502": {
        "group": "concrete-joints",
        "slug": "r-6502-precast-bearing-length",
        "featured_case": "R-6502-V1",
        "guidance": (
            "Use this for precast floors and beams that rest on a wall or beam. The needed length is more "
            "than the pressure asks for, because the edges break off and nothing is built exactly. Plan the "
            "result, not the net length."
        ),
        "formulas_latex": [
            r"a_{nom} = a_1 + a_2 + a_3 + \Delta a, \quad \Delta a = \sqrt{\Delta a_2^2 + \Delta a_3^2}, \quad + 20 \text{ mm for an isolated member}",
            r"a_1 = \max (a_F, \; \text{least value}), \quad a_F = \frac{F_{Ed}}{b_1 f_{Rd}}",
            r"f_{Rd} = 0.4 f_{cd} \text{ (dry)}, \quad f_{bed} \le 0.85 f_{cd} \text{ (bedding)}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"\text{Least } a_1: \; \text{line } 25, 30, 40; \; \text{ribs } 55, 70, 80; \; \text{point } 90, 110, 140 \text{ mm for } \sigma_r \le 0.15, \; \le 0.4, \; > 0.4",
            r"\Delta a_2 = \frac{l_n}{1200} \text{ (10 to 30 mm)}, \quad \frac{l_n}{1200} + 5 \text{ mm (15 to 40 mm, brickwork or concrete cast on site)}",
            r"\Delta a_3 = \frac{l_n}{2500}",
            r"a_3 = 0 \text{ (continuous)}, \; 5 \text{ mm or } \max (15 \text{ mm}, \; c_e) \text{ (straight)}, \; 5 \text{ or } 15 \text{ mm (exposed)}, \; 15 \text{ mm or } c_e + r_i \text{ (loops)}",
        ],
    },
    "mechanical/R-6503": {
        "group": "concrete-joints",
        "slug": "r-6503-interface-shear",
        "featured_case": "R-6503-V1",
        "guidance": (
            "Use this where new concrete is cast on old: a topping on precast slabs, a slab on a precast "
            "beam, or a joint between two casts. Make the old face rough if you can, since that doubles the "
            "share of the concrete. Leave the steel out to see how much is needed."
        ),
        "formulas_latex": [
            r"v_{Ed} = \frac{\beta V_{Ed}}{z b_i}",
            r"v_{Rd} = v_c + v_p + v_s \le v_{max}, \quad \eta = \frac{v_{Ed}}{v_{Rd}}",
            r"v_c = c f_{ctd}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{\gamma_c}, \quad \sigma_n < 0: \; v_c = 0",
            r"v_p = \mu \sigma_n, \quad \sigma_n \le 0.6 f_{cd}",
            r"v_s = \rho f_{yd} (\mu \sin \alpha + \cos \alpha), \quad \rho = \frac{a_s}{b_i}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"v_{max} = 0.5 \nu f_{cd}, \quad \nu = 0.6 \left( 1 - \frac{f_{ck}}{250} \right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"c = 0.025, \; 0.20, \; 0.40, \; 0.50, \quad \mu = 0.5, \; 0.6, \; 0.7, \; 0.9",
            r"\text{dynamic loads: } \frac{c}{2}",
            r"a_n = \frac{\max(v_{Ed} - v_c - v_p, 0) \, b_i}{f_{yd} (\mu \sin \alpha + \cos \alpha)}",
        ],
    },
    "mechanical/R-6601": {
        "group": "concrete-joints",
        "slug": "r-6601-bar-area-mass",
        "featured_case": "R-6601-V1",
        "guidance": (
            "Use this in place of a table of bar areas. Give the number of bars for a beam or the spacing for "
            "a slab. Give a needed area instead, and it returns how many bars or what spacing you need."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi d^2}{4}, \quad u = \pi d",
            r"m_1 = 7850 \, \tfrac{\text{kg}}{\text{m}^3} \, A_1",
            r"A_s = n A_1, \quad m_n = n m_1",
            r"a_s = \frac{A_1}{s}, \quad m_a = \frac{m_1}{s}",
            r"n_r = \left\lceil \frac{A_r}{A_1} \right\rceil, \quad s_r = \frac{A_1}{a_r}",
            r"m_t = n m_1 L",
        ],
    },
    "mechanical/R-6602": {
        "group": "concrete-joints",
        "slug": "r-6602-bar-cut-length",
        "featured_case": "R-6602-V1",
        "guidance": (
            "Use this to make a cutting list. Enter the outer sizes of the bent bar, as they stand on the "
            "drawing. The result is the length of the straight bar before bending, and its weight."
        ),
        "formulas_latex": [
            r"r_m = \frac{D_u + d}{2}, \quad r_o = \frac{D_u}{2} + d",
            r"\delta_{90} = 2 r_o - \frac{\pi}{2} r_m",
            r"\text{Stirrup: } L = 2 (l_1 + l_2) - 3 \delta_{90} + 2 l_h, \quad l_h = \theta_h r_m + l_t - r_o",
            r"l_t = 5 d, \quad \text{with earthquakes } \theta_h = 135^\circ, \; l_t = \max (10 d, \; 75 \text{ mm})",
            r"\text{Bends: } L = \sum l_i - n_b \delta_{90}",
            r"\text{Crank: } L = l_1 + n_c \left[ l_s - \frac{h_c - d}{\tan \theta} - 2 \delta_c \right], \quad l_s = \frac{h_c - d}{\sin \theta}",
            r"\delta_c = 2 r_m \tan \frac{\theta}{2} - \theta r_m",
            r"\text{Hooks of 180}^\circ: \; L + 2 l_h, \quad l_h = \pi r_m + 3 d - r_o",
            r"D_u \ge 2.5 d \text{ (HPB300)}, \; 4 d \text{ (HRB400)}, \; 6 d \text{ or } 7 d \text{ (HRB500)}, \; 12 d \text{ or } 16 d \text{ (frame corners)}",
            r"m_1 = 7850 \text{ kg/m}^3 \cdot \frac{\pi d^2}{4} L",
        ],
    },
    "mechanical/R-6603": {
        "group": "concrete-joints",
        "slug": "r-6603-bar-substitution",
        "featured_case": "R-6603-V3",
        "guidance": (
            "Use this when the planned bars are not on site and others must take their place. The new bars "
            "need at least the same strength. Fewer or stronger bars can still give wider cracks, so give the "
            "data of the beam to compare them. Then check that the bars fit side by side and that their "
            "anchorage is long enough."
        ),
        "formulas_latex": [
            r"n_r = \max(n_s, n_w)",
            r"n_s = \left\lceil \frac{A_1 f_{y1}}{\frac{\pi d_2^2}{4} f_{y2}} \right\rceil",
            r"A_1 = n_1 \frac{\pi d_1^2}{4}, \quad A_2 = n \frac{\pi d_2^2}{4}, \quad n = n_2 \text{ or } n_r",
            r"T_1 = A_1 f_{y1}, \quad k_f = \frac{A_2 f_{y2}}{T_1}",
            r"w = 1.9 \psi \frac{\sigma_s}{E_s} \left( 1.9 c_s + 0.08 \frac{d}{\nu \rho_{te}} \right), \quad \nu = 1.0 \text{ (plain bars } 0.7)",
            r"\sigma_s = \frac{M_q}{0.87 h_0 A}, \quad \rho_{te} = \frac{A}{0.5 b h} \ge 0.01, \quad \psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma_s}, \; 0.2 \le \psi \le 1.0",
            r"n_w: \text{ the least number with } w_2 \le \max(w_1, w_{lim})",
            r"A_{min} = \max \left( 0.20 \, \%, 0.45 \frac{f_t}{f_{y2}} \right) b h",
        ],
    },
    "mechanical/R-7001": {
        "group": "concrete-prestress",
        "slug": "r-7001-jacking-stress-limits",
        "featured_case": "R-7001-V1",
        "guidance": (
            "Use this first, before you work out the losses. A higher stress saves steel, but the tendon must "
            "stay well below its breaking strength while it is stressed. The raised limit is for tendons that "
            "are stressed more to make up for losses, or that help during construction."
        ),
        "formulas_latex": [
            r"\sigma_{max} = 0.75 f_k \text{ (strands, wires)}, \; 0.70 f_k \text{ (medium wires)}, \; 0.85 f_k \text{ (threaded bars)}, \quad \text{raised: } + 0.05 f_k",
            r"\sigma_{min} = 0.40 f_k, \quad \text{threaded bars: } 0.50 f_k",
            r"\sigma_{site} = 0.80 f_k, \; 0.75 f_k, \; 0.90 f_k \text{ in the same order}",
            r"P_{max} = \sigma_{max} A_p, \quad P_{con} = \sigma_{con} A_p",
            r"r = \frac{\sigma_{con}}{f_k}, \quad \eta = \frac{\sigma_{con}}{\sigma_{max}}",
        ],
    },
    "mechanical/R-7002": {
        "group": "concrete-prestress",
        "slug": "r-7002-anchor-slip-loss",
        "featured_case": "R-7002-V2",
        "guidance": (
            "Use this for the section that you check, not only at the jack. In a curved tendon the slip is "
            "only felt near the anchor, up to the reach. In a short or straight tendon it goes all the way, "
            "and then the loss is large. Take the slip from the test of your anchor if you have it."
        ),
        "formulas_latex": [
            r"\text{Straight: } \sigma_{l1} = \frac{a E_p}{l}",
            r"\text{Curve: } i_1 = \sigma_{con} \left( \frac{\mu}{r_c} + \kappa \right), \quad l_f = \sqrt{\frac{a E_p}{i_1}}, \quad \sigma_{l1} = 2 i_1 (l_f - x)",
            r"\text{Curve with } l_f > l: \; \sigma_{l1} = \frac{a E_p}{l} + i_1 l - 2 i_1 x",
            r"\text{Two curves: } i_1 = \sigma_{con} \left( \kappa + \frac{\mu}{r_c} \right), \; i_2 = [\sigma_{con} - i_1 (l_1 - l_0)] \left( \kappa + \frac{\mu}{r_{c2}} \right), \; l_f = \sqrt{\frac{a E_p}{i_2} - \frac{i_1 (l_1^2 - l_0^2)}{i_2} + l_1^2}",
            r"\text{Bent: } i_1 = \sigma_{con} (1 - \mu \theta) \kappa, \quad i_2 = \sigma_{con} [1 - \kappa (l_1 - l_0)] (1 - \mu \theta)^2 \kappa",
            r"\text{Bent: } \sigma_1 = \sigma_{con} \mu \theta, \quad \sigma_2 = \sigma_{con} [1 - \kappa (l_1 - l_0)] (1 - \mu \theta) \mu \theta",
            r"\text{Bent: } l_f = \sqrt{\frac{a E_p}{i_2} - \frac{i_1 (l_1 - l_0)^2 + 2 i_1 l_0 (l_1 - l_0) + 2 \sigma_1 l_0 + 2 \sigma_2 l_1}{i_2} + l_1^2}",
            r"x \le l_0: \; \sigma_{l1} = 2 \sigma_1 + 2 i_1 (l_1 - l_0) + 2 \sigma_2 + 2 i_2 (l_f - l_1), \quad \sigma_1 = \sigma_2 = 0 \text{ for two curves}",
            r"l_0 < x \le l_1: \; \sigma_{l1} = 2 i_1 (l_1 - x) + 2 \sigma_2 + 2 i_2 (l_f - l_1)",
            r"l_1 < x \le l_f: \; \sigma_{l1} = 2 i_2 (l_f - x)",
            r"\sigma_x = \sigma_{con} \text{ minus the friction up to } x, \text{ minus } \sigma_{l1}",
        ],
    },
    "mechanical/R-7003": {
        "group": "concrete-prestress",
        "slug": "r-7003-duct-friction-loss",
        "featured_case": "R-7003-V1",
        "guidance": (
            "Use this to get the stress of a tendon at any section while the jack still holds it. Count every "
            "bend between the jack and the section. If the loss at the far end is large, stress the tendon "
            "from both ends, or choose a plastic duct."
        ),
        "formulas_latex": [
            r"\sigma_{l2} = (\sigma_{con} - \sigma_m) \left( 1 - e^{-k} \right)",
            r"k = \kappa_u x + \mu_u \theta, \quad \theta \text{ in radians}",
            r"\theta = \sqrt{\alpha_v^2 + \alpha_h^2}",
            r"k \le 0.3: \; \sigma_{l2s} = (\sigma_{con} - \sigma_m) k",
            r"\sigma_x = \sigma_{con} - \sigma_m - \sigma_{l2}, \quad p_l = \frac{\sigma_{l2}}{\sigma_{con} - \sigma_m}",
            r"\kappa = 0.0015, \; 0.0015, \; 0.0010, \; 0.0014, \; 0.0040 \text{ per metre in the order of the ducts}",
            r"\mu = 0.25, \; 0.15, \; 0.30, \; 0.55, \; 0.09; \quad \text{threaded bars } 0.50 \text{ in metal sheaths}, \; 0.60 \text{ in pulled cores}",
        ],
    },
    "mechanical/R-7004": {
        "group": "concrete-prestress",
        "slug": "r-7004-relaxation-loss",
        "featured_case": "R-7004-V1",
        "guidance": (
            "Use this for the loss that comes because stressed steel slowly gives way at a constant length. "
            "Steel with low relaxation is the usual choice today. Enter the days since stressing if you need "
            "the loss at an earlier time."
        ),
        "formulas_latex": [
            r"r = \frac{\sigma_{con}}{f_{ptk}}",
            r"\text{Normal relaxation: } \sigma_{l4} = 0.4 (r - 0.5) \sigma_{con}",
            r"\text{Low relaxation: } \sigma_{l4} = \begin{cases} 0.125 (r - 0.5) \sigma_{con} & r \le 0.7 \\ 0.2 (r - 0.575) \sigma_{con} & 0.7 < r \le 0.8 \end{cases}",
            r"r \le 0.5: \; \sigma_{l4} = 0",
            r"\text{Medium wires: } \sigma_{l4} = 0.08 \sigma_{con}, \quad \text{threaded bars: } \sigma_{l4} = 0.03 \sigma_{con}",
            r"p_l = \frac{\sigma_{l4}}{\sigma_{con}}, \quad \sigma_4 = \sigma_{con} - \sigma_{l4}",
            r"\beta_t = 0.50, \; 0.77, \; 0.88, \; 0.95, \; 1.00 \text{ after } 2, \; 10, \; 20, \; 30, \; 40 \text{ days}",
            r"\sigma_{4t} = \beta_t \sigma_{l4}, \quad \sigma_{4r} = (1 - \beta_t) \sigma_{l4}",
        ],
    },
    "mechanical/R-7005": {
        "group": "concrete-prestress",
        "slug": "r-7005-creep-shrinkage-loss",
        "featured_case": "R-7005-V1",
        "guidance": (
            "Use this for the largest of the slow losses. Take the concrete stress at the tendons after the "
            "first losses, with the own weight if it helps in your case. For important structures enter creep "
            "and shrinkage values too, and you get the detailed formula beside the simple one."
        ),
        "formulas_latex": [
            r"\text{Pretensioned: } \sigma_{l5s} = \frac{60 + 340 \, \sigma_{pc} / f_{cur}}{1 + 15 \rho}",
            r"\text{Post-tensioned: } \sigma_{l5s} = \frac{55 + 300 \, \sigma_{pc} / f_{cur}}{1 + 15 \rho}",
            r"\text{Detailed: } \sigma_{l5} = \frac{0.9 \alpha_p \sigma_{pc} \varphi_c + E_p \varepsilon_s}{1 + 15 \rho}, \quad \alpha_p = \frac{E_p}{E_c}",
            r"\text{Pressed zone in the same way with } \sigma_{pc2} \ge 0 \text{ and } \rho_2",
            r"\text{Mean humidity below } 40 \, \%: \; 1.3 \text{ times the loss}",
            r"\sigma_{pc} \le 0.5 f_{cur}",
            r"\beta_t = 0.33, \; 0.37, \; 0.40, \; 0.43, \; 0.50, \; 0.60, \; 0.75, \; 0.85, \; 1.00 \text{ after } 10, \; 20, \; 30, \; 40, \; 60, \; 90, \; 180, \; 365, \; 1095 \text{ days}",
            r"\sigma_{5t} = \beta_t \sigma_{l5}, \quad \sigma_{5r} = (1 - \beta_t) \sigma_{l5}",
        ],
    },
    "mechanical/R-7006": {
        "group": "concrete-prestress",
        "slug": "r-7006-batch-tensioning-loss",
        "featured_case": "R-7006-V1",
        "guidance": (
            "Use this when a beam has several tendons and the jack stresses one after the other. Each later "
            "tendon shortens the concrete, so the earlier ones get looser. Raise their jack stress, or count "
            "the mean loss."
        ),
        "formulas_latex": [
            r"N_1 = (\sigma_{con} - \sigma_l) A_{p1}",
            r"\sigma_{pc1} = N_1 \left( \frac{1}{A_n} + \frac{e^2}{I_n} \right)",
            r"\Delta \sigma = \alpha_E \sigma_{pc1} (m - i), \quad \alpha_E = \frac{E_p}{E_c}",
            r"\sigma_i = \sigma_{con} + \Delta \sigma",
            r"\sigma_m = \frac{\alpha_E \sigma_{pc1} (m - 1)}{2}, \quad \delta = \frac{\sigma_m}{\sigma_{con}}",
            r"\sigma_{l6} = 30 \text{ MPa for } D \le 3 \text{ m, else } 0",
        ],
    },
    "mechanical/R-7007": {
        "group": "concrete-prestress",
        "slug": "r-7007-total-prestress-loss",
        "featured_case": "R-7007-V1",
        "guidance": (
            "Use this to add up the losses of one section. The first losses count for checks during "
            "construction, all of them for checks in service. The code sets a smallest total, so very low "
            "sums are raised."
        ),
        "formulas_latex": [
            r"\text{Pretensioned: } \sigma_{lI} = \sigma_{l1} + \sigma_{l2} + \sigma_{l3} + p_4 \sigma_{l4}, \quad \sigma_{lII} = \sigma_{l5} + (1 - p_4) \sigma_{l4}",
            r"\text{Post-tensioned: } \sigma_{lI} = \sigma_{l1} + \sigma_{l2}, \quad \sigma_{lII} = \sigma_{l4} + \sigma_{l5} + \sigma_{l6}",
            r"\sigma_{l3} = 2 \Delta t \text{ in MPa}, \; \Delta t \text{ in °C}",
            r"\sigma_{l6} = 30 \text{ MPa for rings with } d_r \le 3 \text{ m, else } 0",
            r"\sigma_{sum} = \sigma_{lI} + \sigma_{lII}, \quad \sigma_l = \max(\sigma_{sum}, \; \sigma_{lmin})",
            r"\sigma_{lmin} = 100 \text{ MPa for pretensioned}, \; 80 \text{ MPa for post-tensioned members}",
            r"\sigma_I = \sigma_{con} - \sigma_{lI}, \quad \sigma_{II} = \sigma_{con} - \sigma_l, \quad p_l = \frac{\sigma_l}{\sigma_{con}}",
        ],
    },
    "mechanical/R-7008": {
        "group": "concrete-prestress",
        "slug": "r-7008-prestress-losses-en1992",
        "featured_case": "R-7008-V1",
        "guidance": (
            "Use this for the stress of a tendon at one section, right after anchoring and at the end of the "
            "life. Friction, wobble and slip come from the papers of the prestressing system. Run it again "
            "for each section that you check."
        ),
        "formulas_latex": [
            r"\Delta\sigma_\mu = \sigma_{max} \left( 1 - e^{-\mu (\theta' + k) x} \right)",
            r"l_{sl} = \sqrt{\frac{w E_p}{p}}, \quad p = \sigma_{max} \mu (\theta' + k), \quad \Delta\sigma_{sl} = 2 p (l_{sl} - x) \text{ for } l_{sl} \le L",
            r"\text{Pre-tensioned: } \Delta\sigma_\mu = 0, \quad \Delta\sigma_{sl} = \frac{w E_p}{L}",
            r"\Delta\sigma_{el} = j \frac{E_p}{E_{c0}} \sigma_{c0}, \quad j = \frac{n - 1}{2 n} \text{ or } 1 \text{ if pre-tensioned}",
            r"\sigma_{pm0} = \sigma_{max} - \Delta\sigma_\mu - \Delta\sigma_{sl} - \Delta\sigma_{el}",
            r"\text{Class 1: } \frac{\Delta\sigma_{pr}}{\sigma_{pi}} = 5.39 \, \rho_{1000} \, e^{6.7 m} \left( \frac{t}{1000} \right)^{0.75 (1 - m)} 10^{-5}, \quad m = \frac{\sigma_{pi}}{f_{pk}}",
            r"\text{Class 2: } 0.66 \text{ and } 9.1, \quad \text{class 3: } 1.98 \text{ and } 8.0",
            r"\Delta\sigma_{csr} = \frac{\varepsilon_{cs} E_p + 0.8 \Delta\sigma_{pr} + \frac{E_p}{E_{cm}} \varphi_c \sigma_{cQ}}{1 + \frac{E_p}{E_{cm}} \frac{A_p}{A_c} \left( 1 + \frac{A_c}{I_c} z_p^2 \right) (1 + 0.8 \varphi_c)}",
            r"\sigma_{pm} = \sigma_{pm0} - \Delta\sigma_{csr}, \quad P_{m0} = \sigma_{pm0} A_p, \quad P_{mt} = \sigma_{pm} A_p",
            r"\eta = \frac{\sigma_{max} - \sigma_{pm}}{\sigma_{max}}",
        ],
    },
    "mechanical/R-7009": {
        "group": "concrete-prestress",
        "slug": "r-7009-is1343-prestress-losses",
        "featured_case": "R-7009-V1",
        "guidance": (
            "Use this to find how much of the jack force is left after many years, to Indian practice. Work "
            "it out at the section with the largest moment, and once more near the ends of long tendons."
        ),
        "formulas_latex": [
            r"\Delta f_1 = f_{pj} \left[ 1 - e^{-(\mu \alpha + k x)} \right]",
            r"\Delta f_2 = \frac{\Delta_s E_p}{l_s}, \quad f_0 = f_{pj} - \Delta f_1 - \Delta f_2",
            r"g = \frac{1}{A} + \frac{e^2}{I}, \quad m = \frac{E_p}{5000 \sqrt{f_{ci}}}",
            r"\Delta f_3 = \frac{m (f_0 A_p g - M_o e / I)}{1 + m A_p g} \text{ (pre)}, \quad \Delta f_3 = \frac{m}{2} \left( f_0 A_p g - \frac{M_o e}{I} \right) \text{ (post)}",
            r"f_{pi} = f_0 - \Delta f_3, \quad f_c = f_{pi} A_p g - \frac{M_g e}{I}, \quad \Delta f_4 = \frac{\varphi f_c E_p}{5000 \sqrt{f_{ck}}}",
            r"\Delta f_5 = \varepsilon E_p, \quad \varepsilon = \varepsilon_{ca} + k_h \varepsilon_{cd}",
            r"\Delta f_6 = 3 r f_{pi}",
        ],
    },
    "mechanical/R-7011": {
        "group": "concrete-prestress",
        "slug": "r-7011-aci-tendon-losses",
        "featured_case": "R-7011-V1",
        "guidance": (
            "Use this for a post-tensioned tendon. It gives the stress after friction and after the wedges "
            "slip, and compares it with the limits of the code. Enter the later losses as one sum. This is "
            "the 1995 edition: use it to check old calculations."
        ),
        "formulas_latex": [
            r"\kappa = K l_x + \mu\alpha, \quad f_x = f_{pj} e^{-\kappa}, \quad f_{fr} = f_{pj} - f_x",
            r"\kappa \le 0.3, \text{ linear: } f_x = \frac{f_{pj}}{1 + \kappa}",
            r"m = \frac{f_{fr}}{l_x}, \quad l_s = \sqrt{\frac{\Delta_s E_p}{m}}, \quad f_{sl} = 2 m l_s",
            r"f_a = f_{pj} - f_{sl}, \quad f_m = f_{pj} - m l_s, \quad f_i = \min(f_x,\; f_a + m l_x)",
            r"f_{se} = f_i - \Delta_f, \quad p = \frac{f_{pj} - f_{se}}{f_{pj}}",
            r"f_{j1} = \min(0.94 f_{py},\; 0.80 f_{pu}), \quad f_{a1} = 0.70 f_{pu}, \quad f_{m1} = \min(0.82 f_{py},\; 0.74 f_{pu})",
        ],
    },
    "mechanical/R-7012": {
        "group": "concrete-prestress",
        "slug": "r-7012-tendon-elongation",
        "featured_case": "R-7012-V3",
        "guidance": (
            "Use this before the work on site, to know what the crew should measure, and after it, to check "
            "the record. Divide a tendon into parts where its curve changes. If the measured value is too "
            "small, look for a blocked duct. If it is too large, look for a slip or a broken wire."
        ),
        "formulas_latex": [
            r"\sigma_{pt} = \sigma_{con} (1 - p_m)",
            r"\text{Part } i: \; \Delta L_{pi} = \frac{\sigma_i \left[ 1 + e^{-(\mu \theta_i + \kappa l_i)} \right] l_i}{2 E_p}, \quad \sigma_1 = \sigma_{pt}",
            r"\text{Next part: } \sigma_{i+1} = \sigma_i e^{-(\mu \theta_i + \kappa l_i)}, \quad \sigma_{end} \text{ after the last part}",
            r"\Delta L_p = \Delta L_{p1} + \Delta L_{p2} + \Delta L_{p3}",
            r"\Delta L_{min} = 0.94 \Delta L_p, \quad \Delta L_{max} = 1.06 \Delta L_p",
            r"\Delta L_2 = \frac{p_0}{1 - p_0} \Delta L_1",
            r"\Delta L = \Delta L_1 + \Delta L_2 - \Delta L_d",
            r"e = \frac{\Delta L - \Delta L_p}{\Delta L_p}",
        ],
    },
    "mechanical/R-7013": {
        "group": "concrete-prestress",
        "slug": "r-7013-tendon-profile",
        "featured_case": "R-7013-V1",
        "guidance": (
            "Use this to choose the shape of a tendon. A parabola lifts an even load, and a bend lifts a "
            "single load, so let the tendon follow the moment line of your loads. The angle goes into the "
            "friction loss, and the radius into the check of the duct."
        ),
        "formulas_latex": [
            r"\text{Parabola: } q_e = \frac{8 N_p f}{l^2}, \quad r_c = \frac{l^2}{8 f}, \quad \theta = \frac{8 f}{l}, \quad M_e = \frac{q_e l^2}{8}",
            r"\text{One bend at } \alpha l: \; F_e = N_p \theta, \quad \theta = \frac{f}{\alpha l} + \frac{f}{(1 - \alpha) l}",
            r"\text{Two bends at } \alpha l \text{ from each end: } F_e = \frac{N_p f}{\alpha l}, \quad \theta = \frac{2 f}{\alpha l}",
            r"\text{Bends: } M_e = N_p f \min \left( \frac{0.5}{\alpha}, \; \frac{0.5}{\alpha_r}, \; 1 \right), \quad \alpha_r = 1 - \alpha \text{ for one bend}, \; \alpha \text{ for two}",
            r"s_1 = f_1 + \frac{e_2 - e_1}{l}, \quad s_2 = f_2 - \frac{e_2 - e_1}{l}, \quad f_1, f_2: \text{ slopes against the line between the ends}",
            r"M_1 = - N_p e_1, \quad M_2 = - N_p e_2",
            r"\text{Parabola: } e_x = e_1 + (e_2 - e_1) \frac{x}{l} + \frac{4 f x (l - x)}{l^2}",
            r"\text{Bends: } e_x = e_1 + (e_2 - e_1) \frac{x}{l} + f \min \left( \frac{x}{\alpha l}, \; \frac{l - x}{\alpha_r l}, \; 1 \right)",
            r"L_t: \text{ length along the curve or the straight parts}",
            r"p_b = \frac{q_e}{q}",
        ],
    },
    "mechanical/R-7101": {
        "group": "concrete-prestress",
        "slug": "r-7101-prestressed-bending-strength",
        "featured_case": "R-7101-V2",
        "guidance": (
            "Use this for beams and slabs with bonded tendons. Take the stress σ_p0 from mechanical/R-7201 "
            "with all losses. Add plain bars near the edge, because they hold the cracks small and give the "
            "beam warning before it breaks."
        ),
        "formulas_latex": [
            r"\alpha_1 f_c A_c(x) = f_y A_s - f_y A_{s2} + F_p + F_2, \quad A_c = b'_f x \text{ up to the flange, then } b x + (b'_f - b) h'_f",
            r"M_u = \alpha_1 f_c S_c(x) + f_y A_{s2} (h_0 - a_{s2}) - F_2 (h_0 - a_{p2})",
            r"F_p = f_{py} A_p, \quad F_2 = (\sigma_{p02} - f'_{py}) A_{p2}",
            r"h_0 = h - \frac{f_y A_s a_s + f_{py} A_p a_p}{f_y A_s + f_{py} A_p}",
            r"\text{Tendons: } \xi_b = \frac{\beta_1}{1 + \frac{0.002}{\varepsilon_{cu}} + \frac{f_{py} - \sigma_{p0}}{E_p \varepsilon_{cu}}}",
            r"\text{Bars: } \xi_b = \frac{\beta_1}{1 + \frac{f_y}{E_s \varepsilon_{cu}}}, \text{ the smaller one counts}",
            r"\xi = \frac{x}{h_0} \le \xi_b, \text{ else } M_u \text{ at } x = \xi_b h_0",
            r"x < 2 a_2: \; M_u = f_{py} A_p (h - a_p - a_{s2}) + f_y A_s (h - a_s - a_{s2}) + F_2 (a_{p2} - a_{s2})",
            r"\eta = \frac{M}{M_u}",
        ],
    },
    "mechanical/R-7102": {
        "group": "concrete-prestress",
        "slug": "r-7102-unbonded-tendon-strength",
        "featured_case": "R-7102-V1",
        "guidance": (
            "Use this for slabs and beams with greased and sheathed strands. The tendon can slide, so its "
            "stress grows only a little before the member breaks, and it does not reach its full strength. "
            "That is why some plain bars are always needed."
        ),
        "formulas_latex": [
            r"\xi_p = \frac{\sigma_{pe} A_p + f_y A_s}{f_c b h_p}, \quad h_p = h - a_p",
            r"\text{Pressed zone below the flange: } \xi_p = \frac{\sigma_{pe} A_p + f_y A_s - f_c (b'_f - b) h'_f}{f_c b h_p}",
            r"\Delta \sigma_p = (240 - 335 \xi_p) \left( 0.45 + 5.5 \frac{h}{l_0} \right) \frac{l_2}{l_1}",
            r"\Delta \sigma_p \ge 50 \text{ MPa with three or more spans, else } \ge 0",
            r"\sigma_{pu} = \sigma_{pe} + \Delta \sigma_p \le f_{py}",
            r"\alpha_1 f_c A_c(x) = f_y A_s + \sigma_{pu} A_p, \quad \xi = \frac{x}{h_0} \le \xi_b = \frac{\beta_1}{1 + f_y / (E_s \varepsilon_{cu})}",
            r"M_u = \alpha_1 f_c S_c(x)",
            r"\text{Slab: } A_{smin} = 0.002 b h",
            r"\text{Beam: } A_{smin} = \max \left( \frac{\sigma_{pu} h_p A_p}{3 f_y h_s}, \; 0.003 b h \right), \quad h_s = h - a_s",
            r"\eta = \frac{M}{M_u}",
        ],
    },
    "mechanical/R-7103": {
        "group": "concrete-prestress",
        "slug": "r-7103-prestressed-shear-strength",
        "featured_case": "R-7103-V3",
        "guidance": (
            "Use this at the support and where the stirrups or the web change. The prestress presses slanted "
            "cracks together and adds a little strength. Leave this share out where the prestress bends the "
            "beam the same way as the load, and for continuous beams."
        ),
        "formulas_latex": [
            r"V_u = \min (V_c + V_s + V_p + V_b, \; V_{max})",
            r"V_c = \alpha_{cv} f_t b h_0, \quad \alpha_{cv} = 0.7 \text{ or } \frac{1.75}{\lambda + 1}, \quad \lambda = \frac{a}{h_0}, \; 1.5 \le \lambda \le 3",
            r"V_s = f_{yv} \frac{A_{sv}}{s} h_0, \quad f_{yv} \le 360 \text{ MPa}",
            r"V_p = 0.05 \min (N_{p0}, \; 0.3 f_c A_0)",
            r"V_b = 0.8 f_y A_{sb} \sin \alpha_s + 0.8 f_{py} A_{pb} \sin \alpha_p",
            r"V_{max} = k \beta_c f_c b h_0, \quad k = 0.25 \text{ for } h_w / b \le 4, \; 0.20 \text{ for } h_w / b \ge 6",
            r"V_0 = V_c + V_p",
            r"a_{sv} = \frac{V - V_c - V_p - V_b}{f_{yv} h_0}, \quad \eta = \frac{V}{V_u}",
        ],
    },
    "mechanical/R-7104": {
        "group": "concrete-prestress",
        "slug": "r-7104-prestressed-beam-torsion",
        "featured_case": "R-7104-V1",
        "guidance": (
            "Use this for a prestressed beam that is twisted, such as an edge beam with a slab on one side. "
            "The prestress helps only if it acts near the middle of the section and there are enough long "
            "bars."
        ),
        "formulas_latex": [
            r"W_t = \frac{b^2 (3 h - b)}{6}, \quad N_p = \min (N_{p0}, \; 0.3 f_c A_0)",
            r"T_c = \beta_t \left( 0.35 f_t + 0.05 \frac{N_p}{A_0} \right) W_t, \quad \text{without } N_p \text{ for } \zeta < 1.7 \text{ or } e_{p0} > \frac{h}{6}",
            r"a_t = \frac{T - T_c}{1.2 \sqrt{\zeta_1} f_{yv} A_{cor}}, \quad \zeta_1 = \min (\zeta, 1.7), \quad A_{cor} = (b - 2 c_k)(h - 2 c_k)",
            r"A_{stl} = \frac{\zeta f_{yv} a_t u_{cor}}{f_y}, \quad u_{cor} = 2 (b + h - 4 c_k)",
            r"V_c = (1.5 - \beta_t)(\alpha_{cv} f_t b h_0 + 0.05 N_p), \quad a_v = \frac{V - V_c}{f_{yv} h_0}",
            r"\beta_t = \frac{1.5}{1 + 0.5 \frac{V W_t}{T b h_0}}, \quad 0.5 \le \beta_t \le 1",
            r"\text{Point loads: } \alpha_{cv} = \frac{1.75}{\lambda + 1}, \; 0.2 (\lambda + 1) \text{ for } 0.5 \text{ in } \beta_t; \quad \text{else } \alpha_{cv} = 0.7",
            r"a_o = \max \left( a_t + \frac{a_v}{n}, \; a_{min} \right), \quad a_{min} = \frac{0.14 f_t b}{f_{yv}}",
            r"\eta_l = \frac{V / (b h_0) + T / (0.8 W_t)}{k \beta_c f_c}, \quad k = 0.25 \text{ to } 0.20",
            r"\eta_0 = \frac{V / (b h_0) + T / W_t}{0.7 f_t + 0.05 N_p / (b h_0)}",
        ],
    },
    "mechanical/R-7105": {
        "group": "concrete-prestress",
        "slug": "r-7105-prestressed-axial-members",
        "featured_case": "R-7105-V3",
        "guidance": (
            "Use this for ties of trusses, for prestressed columns and for piles or walls with tendons. "
            "Choose the kind of force first. For an eccentric push, enter the moment that already holds the "
            "effect of the slenderness."
        ),
        "formulas_latex": [
            r"N_u = f_y A_s + f_{py} A_p \quad \text{(tension)}",
            r"N_u = 0.9 \varphi (f_c A + f'_y A_s) \quad \text{(central push)}",
            r"N_u = \alpha_1 f_c b x + f'_y A'_s - \sigma_s A_s - (\sigma_{p0} - f'_{py}) A'_p - \sigma_p A_p",
            r"N_u e = \alpha_1 f_c b x \left( h_0 - \frac{x}{2} \right) + f'_y A'_s (h_0 - a') - (\sigma_{p0} - f'_{py}) A'_p (h_0 - a')",
            r"e = e_i + \frac{h}{2} - a, \quad e_i = \frac{M}{N} + e_a, \quad e_a = \max \left( 20 \text{ mm}, \frac{h}{30} \right)",
            r"\xi > \xi_b: \; \sigma_s = f_y \frac{\xi - \beta_1}{\xi_b - \beta_1}, \quad \sigma_p = (f_{py} - \sigma_{p0}) \frac{\xi - \beta_1}{\xi_b - \beta_1} + \sigma_{p0}",
            r"x < 2 a': \; N_u = \frac{(f_y A_s + f_{py} A_p)(h - a - a')}{e_i - h/2 + a'}",
            r"N_f = \frac{f_c b h (h/2 - a') + f'_y A_s (h - a - a') - (\sigma_{p0} - f'_{py}) A_p (h - a - a')}{h/2 - a' - (M/N - e_a)}",
        ],
    },
    "mechanical/R-7107": {
        "group": "concrete-prestress",
        "slug": "r-7107-anchor-local-pressure",
        "featured_case": "R-7107-V1",
        "guidance": (
            "Use this for each anchor of a post-tensioned member. The concrete is at its weakest when the "
            "tendon is stressed, so enter its strength on that day. If the first limit fails, use a larger "
            "plate or more distance to the edge. If the second one fails, use a stronger spiral."
        ),
        "formulas_latex": [
            r"F_l = 1.2 \sigma_{con} A_p, \quad \text{unbonded: } F_l \ge f_{ptk} A_p",
            r"d_l = \min (D + 2 t, \; a_1), \quad A_l = \frac{\pi d_l^2}{4}, \quad A_{ln} = A_l - \frac{\pi d_d^2}{4}",
            r"A_b = \frac{\pi (d_l + 2 r)^2}{4}, \quad r = \min \left( d_l, \; c - \frac{d_l}{2}, \; \frac{s_a - d_l}{2} \right), \quad \beta_l = \sqrt{\frac{A_b}{A_l}}",
            r"F_{max} = 1.35 \beta_c \beta_l f_{cr} A_{ln}",
            r"F_s = 0.9 (\beta_c \beta_l f_{cr} + 2 \alpha \rho_v \beta_{cor} f_{yv}) A_{ln}",
            r"\text{Spiral: } \rho_v = \frac{4 A_v}{d_c s}, \quad \text{mesh: } \rho_v = \frac{2 n A_v}{d_c s}, \quad A_v = \frac{\pi d_v^2}{4}",
            r"\beta_{cor} = \sqrt{\frac{A_{cor}}{A_l}}, \; A_{cor} \le A_b, \quad \beta_{cor} = 1 \text{ for } A_{cor} \le 1.25 A_l",
            r"F_u = \min (F_{max}, \; F_s), \quad \eta = \frac{F_l}{F_u}",
            r"\rho_{req} = \max \left( \frac{F_l / (0.9 A_{ln}) - \beta_c \beta_l f_{cr}}{2 \alpha \beta_{cor} f_{yv}}, \; 0.5 \% \right)",
            r"\beta_c = 1 \text{ to } 0.8, \; \alpha = 1 \text{ to } 0.85 \text{ for 50 to 80 MPa}, \quad h_c = d_c",
        ],
    },
    "mechanical/R-7108": {
        "group": "concrete-prestress",
        "slug": "r-7108-end-splitting-bars",
        "featured_case": "R-7108-V2",
        "guidance": (
            "Use this for the bars behind the spirals of a post-tensioned end. The force spreads from the "
            "plates over the height and pulls the concrete apart on its way. With tendons near one edge, the "
            "end face is pulled as well and needs its own bars."
        ),
        "formulas_latex": [
            r"A_{sb} = 0.18 \left( 1 - \frac{l_l}{l_b} \right) \frac{P}{f_{yv}}",
            r"l = \min (3 e, \; 1.2 h), \quad h_z = 2 e",
            r"T_s = \left( 0.25 - \frac{e}{h} \right) P \text{ for } e \le 0.2 h",
            r"A_{sv} = \frac{T_s}{f_{yv}}",
            r"l_e = 0.2 h",
            r"U_{min} = 0.5 \% \, b \, l \, h_z",
            r"\text{Tendons on both sides: the larger } A_{sb} \text{ and the larger } A_{sv} \text{ count}",
        ],
    },
    "mechanical/R-7109": {
        "group": "concrete-prestress",
        "slug": "r-7109-curved-tendon",
        "featured_case": "R-7109-V1",
        "guidance": (
            "Use this for tendons in curved webs, box girders and tanks. A curved tendon pushes toward the "
            "centre of its curve. If the cover there is thin, it can tear out."
        ),
        "formulas_latex": [
            r"P = 1.2 \sigma_{con} A_p, \quad P \ge f_{ptk} A_p \text{ (unbonded)}",
            r"r_c = \frac{P}{0.35 f_c d_p}, \quad r_{req} = \max (r_c, \; 4 \text{ m}), \quad \eta = \frac{r_{req}}{r_p}",
            r"p_r = \frac{P}{r_p}",
            r"r_t = \frac{P}{f_t (0.5 d_p + c_p)}",
            r"A_{sv1} = \frac{P s_v}{2 r_p f_{yv} k} \text{ if } r_p < r_t",
            r"k = \min \left( \frac{l_e}{15 d}, \; \frac{l_e}{200 \text{ mm}}, \; 1 \right)",
        ],
    },
    "mechanical/R-7110": {
        "group": "concrete-prestress",
        "slug": "r-7110-transfer-length",
        "featured_case": "R-7110-V1",
        "guidance": (
            "Use this for the ends of pretensioned slabs and beams. Near the end the prestress is not yet "
            "full, so shear and cracks need a lower value there. The full strength of the tendon needs an "
            "even longer way."
        ),
        "formulas_latex": [
            r"l_{tr} = \alpha \frac{\sigma_{pe}}{f_{tkr}} d",
            r"f_{tkr}: \text{ tensile strength that belongs to } f_{cur}, \text{ by straight lines between the grades}",
            r"l_{ab} = \alpha \frac{f_{py}}{f_t} d, \quad f_t \text{ of at most C60}",
            r"l_a = \max(\zeta_a l_{ab}, \; 0.6 l_{ab}, \; 200 \text{ mm})",
            r"\alpha = 0.16, \; 0.13, \; 0.16, \; 0.17 \text{ for plain wire, ribbed wire, three-wire and seven-wire strands}",
            r"\text{Plain wire with sudden release: } x_0 = \frac{l_{tr}}{4}, \text{ else } x_0 = 0",
            r"x_{tr} = x_0 + l_{tr}, \quad x_a = x_0 + l_a",
            r"\sigma_{px} = \sigma_{pe} \min \left( \frac{x - x_0}{l_{tr}}, \; 1 \right), \quad f_{px} = f_{py} \min \left( \frac{x - x_0}{l_a}, \; 1 \right)",
        ],
    },
    "mechanical/R-7111": {
        "group": "concrete-prestress",
        "slug": "r-7111-secondary-moment",
        "featured_case": "R-7111-V1",
        "guidance": (
            "Use this for beams over several supports. The tendon tries to bend the beam, the supports hold "
            "it back, and their forces cause extra moments. Get the total moments first, by putting the loads "
            "of the tendon on the whole beam in a frame program."
        ),
        "formulas_latex": [
            r"M_{11} = - N_p e_1, \quad M_{12} = - N_p e_2",
            r"M_{21} = M_{r1} - M_{11}, \quad M_{22} = M_{r2} - M_{12}",
            r"V_2 = \frac{M_{22} - M_{21}}{l}",
            r"M_{2x} = M_{21} + V_2 x",
            r"M_{el} = M_{GQ} + M_{22}",
            r"\beta = 0.2 (1 - 2.5 \xi), \quad 0.1 \le \xi \le 0.3",
            r"M_B = (1 - \beta) M_{el}",
        ],
    },
    "mechanical/R-7112": {
        "group": "concrete-prestress",
        "slug": "r-7112-prestressed-least-steel",
        "featured_case": "R-7112-V1",
        "guidance": (
            "Use this as the last check of a prestressed beam. A beam with much prestress and little steel "
            "can break at the moment when it cracks, without any warning. Unbonded beams also need ordinary "
            "bars."
        ),
        "formulas_latex": [
            r"M_{cr} = (\sigma_{pc} + \gamma f_{tk}) W_0, \quad \eta = \frac{M_{cr}}{M_u} \le 100 \, \%",
            r"\gamma = \left( 0.7 + \frac{120}{h} \right) \gamma_m, \quad 400 \le h \le 1600 \text{ mm}",
            r"\text{Unbonded slab: } A_{min} = 0.002 b h",
            r"\text{Unbonded beam: } A_{min} = \max (A_1, \; 0.003 b h), \quad A_1 = \frac{1}{3} \cdot \frac{\sigma_{pu} h_p}{f_y h_s} A_p",
        ],
    },
    "mechanical/R-7201": {
        "group": "concrete-prestress",
        "slug": "r-7201-stress-from-prestress",
        "featured_case": "R-7201-V2",
        "guidance": (
            "Use this to see how the prestress alone presses the section. Run it once with the first losses "
            "for the time of construction, and once with all losses for service. Then add the stresses of the "
            "loads to check cracks."
        ),
        "formulas_latex": [
            r"\sigma_1 = \sigma_{con} - \sigma_l, \quad \sigma_2 = \sigma_{con2} - \sigma_{l2}",
            r"N_p = \sigma_1 A_p + \sigma_2 A_{p2} - \sigma_{l5} A_s - \sigma_{l5t} A_{s2}",
            r"e_p = \frac{\sigma_1 A_p y_p - \sigma_2 A_{p2} y_{p2} - \sigma_{l5} A_s y_s + \sigma_{l5t} A_{s2} y_{s2}}{N_p}",
            r"\sigma_{pc}(y) = \frac{N_p}{A} + \frac{(N_p e_p - M_2) \, y}{I}, \quad y \text{ positive downwards}",
            r"\sigma_{pcb} = \sigma_{pc}(y_b), \quad \sigma_{pct} = \sigma_{pc}(y_b - h)",
            r"\text{Pretensioned: } \sigma_{pe} = \sigma_1 - \alpha_E \sigma_{pc}, \quad \sigma_{p0} = \sigma_1",
            r"\text{Post-tensioned: } \sigma_{pe} = \sigma_1, \quad \sigma_{p0} = \sigma_1 + \alpha_E \sigma_{pc}",
            r"\text{Upper tendons in the same way with } \sigma_2",
        ],
    },
    "mechanical/R-7202": {
        "group": "concrete-prestress",
        "slug": "r-7202-prestressed-crack-control",
        "featured_case": "R-7202-V1",
        "guidance": (
            "Use this for members that must stay closed or may be pulled only a little. Which class you need "
            "depends on the environment: class one lets no tension in, class two allows tension up to the "
            "strength of the concrete. Members of class three need the crack width instead."
        ),
        "formulas_latex": [
            r"\sigma_{ck} = \frac{M_k}{W_0} + \frac{N_k}{A_0}",
            r"\sigma_{net} = \sigma_{ck} - \sigma_{pc} \le \sigma_{lim}",
            r"\text{Class one: } \sigma_{lim} = 0, \quad \text{class two and three\_2a: } \sigma_{lim} = f_{tk}",
            r"\eta = \frac{\sigma_{ck}}{\sigma_{pc} + \sigma_{lim}}",
            r"\sigma_{req} = \sigma_{ck} - \sigma_{lim}",
            r"M_0 = \left( \sigma_{pc} - \frac{N_k}{A_0} \right) W_0",
        ],
    },
    "mechanical/R-7203": {
        "group": "concrete-prestress",
        "slug": "r-7203-principal-stresses",
        "featured_case": "R-7203-V1",
        "guidance": (
            "Use this for prestressed beams that must not get inclined cracks. Check the web at the centroid "
            "and next to both flanges. More prestress lowers the pull, and a wider web lowers the shear "
            "stress."
        ),
        "formulas_latex": [
            r"\sigma_x = -\sigma_{pc} + \frac{M_k y_0}{I_0}",
            r"\tau = \frac{(V_k - V_p) S_0}{I_0 b}, \quad V_p = \sigma_{pe} A_{pb} \sin \alpha_p",
            r"\sigma_{tp} = \frac{\sigma_x - \sigma_y}{2} + \sqrt{\left( \frac{\sigma_x + \sigma_y}{2} \right)^2 + \tau^2}",
            r"\sigma_{cp} = -\frac{\sigma_x - \sigma_y}{2} + \sqrt{\left( \frac{\sigma_x + \sigma_y}{2} \right)^2 + \tau^2}",
            r"\sigma_t = 0.85 f_{tk} \text{ (class one)}, \; 0.95 f_{tk} \text{ (class two)}, \quad \sigma_c = 0.60 f_{ck}",
            r"\tan 2 \theta = \frac{2 \tau}{-\sigma_x - \sigma_y}",
        ],
    },
    "mechanical/R-7204": {
        "group": "concrete-prestress",
        "slug": "r-7204-prestressed-crack-width",
        "featured_case": "R-7204-V1",
        "guidance": (
            "Use this for prestressed members that may crack. Take the force N_p0 and its place from "
            "mechanical/R-7201. Strands hold the cracks less well than ribbed bars, so a few plain bars near "
            "the edge help a lot."
        ),
        "formulas_latex": [
            r"w_{max} = \alpha_{cr} \psi \frac{\sigma_{sk}}{E_s} \left( 1.9 c_s + 0.08 \frac{d_{eq}}{\rho_{te}} \right), \quad \alpha_{cr} = 1.5 \text{ in bending}, \; 2.2 \text{ in tension}",
            r"\text{Bending: } \sigma_{sk} = \frac{M_k - N_{p0} (z - e_p)}{(\alpha_1 A_p + A_s) z}, \quad \alpha_1 = 1 \text{, or } 0.3 \text{ if unbonded}",
            r"z = \left[ 0.87 - 0.12 (1 - \gamma'_f) \left( \frac{h_0}{e} \right)^2 \right] h_0, \quad e = e_p + \frac{M_k}{N_{p0}}, \quad e_p = y_{ps} - e_{p0}",
            r"y_{ps} = y_b - a, \quad h_0 = h - a, \quad a = \frac{\alpha_1 A_p a_p + A_s a_s}{\alpha_1 A_p + A_s}",
            r"\gamma'_f = \frac{(b'_f - b) h'_f}{b h_0}, \quad h'_f \le 0.2 h_0",
            r"\text{Tension: } \sigma_{sk} = \frac{N_k - N_{p0}}{A_p + A_s}",
            r"\psi = 1.1 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_{sk}}, \quad 0.2 \le \psi \le 1",
            r"\rho_{te} = \frac{A_s + A_p}{A_{te}} \ge 0.01, \quad \text{bending: } A_{te} = 0.5 b h + (b_f - b) h_f",
            r"d_{eq} = \frac{n_s d_s^2 + n_p d_b^2}{\nu_s n_s d_s + \nu_p n_p d_b}, \quad d_b = \sqrt{n_1} \, d_p",
            r"\nu_s = 1.0 \text{ ribbed}, \; 0.7 \text{ plain}; \quad \nu_p = 1.0, \; 0.8, \; 0.6 \text{ pretensioned}, \; 0.8, \; 0.5, \; 0.4 \text{ grouted}",
            r"\eta = \frac{w_{max}}{w_{lim}}, \quad A_s = n_s \frac{\pi d_s^2}{4}",
        ],
    },
    "mechanical/R-7205": {
        "group": "concrete-prestress",
        "slug": "r-7205-prestressed-deflection-camber",
        "featured_case": "R-7205-V2",
        "guidance": (
            "Use this for the long-term deflection of a prestressed beam. The prestress bends the beam up, "
            "and this camber grows over the years, too. Look at the net deflection, but also at the camber "
            "alone: a beam with much prestress and little load may stay bent up."
        ),
        "formulas_latex": [
            r"\text{No cracks: } B_s = 0.85 E_c I_0",
            r"\text{Cracks allowed: } B_s = \frac{0.85 E_c I_0}{\kappa_{cr} + (1 - \kappa_{cr}) \omega}, \quad \kappa_{cr} = \frac{M_{cr}}{M_k} \le 1",
            r"\omega = \left( 1 + \frac{0.21}{\alpha_E \rho} \right) (1 + 0.45 \gamma_f) - 0.7, \quad \alpha_E = \frac{E_s}{E_c}, \quad \gamma_f = \frac{(b_f - b) h_f}{b h_0}",
            r"\rho = \frac{\alpha_1 A_p + A_s}{b h_0}, \quad \alpha_1 = 1 \text{, or } 0.3 \text{ if unbonded}",
            r"M_{cr} = (\sigma_{pc} + \gamma f_{tk}) W_0, \quad \gamma = \left( 0.7 + \frac{120}{h} \right) \gamma_m, \quad 400 \le h \le 1600 \text{ mm}",
            r"\gamma_m = 1.55, \; 1.50, \; 1.45, \; 1.35, \; 1.50, \; 1.40 \text{ in the order of the shapes}",
            r"B = \frac{M_k}{M_q (\theta - 1) + M_k} B_s, \quad \theta = 2",
            r"f_l = S \frac{M_k l^2}{B}",
            r"f_{p1} = \frac{N_p l^2}{E_c I_0} \left[ \frac{5 (e_m - e_a)}{48} + \frac{e_a}{8} \right], \quad f_p = 2 f_{p1}",
            r"f_n = f_l - f_p, \quad \eta = \frac{f_n}{f_{lim}}",
            r"\text{Top cracked during construction: } 0.9 B_s",
        ],
    },
    "mechanical/R-7206": {
        "group": "concrete-prestress",
        "slug": "r-7206-stress-during-construction",
        "featured_case": "R-7206-V1",
        "guidance": (
            "Use this for the moment of stressing, and again for lifting and transport. The prestress is at "
            "its largest then, the concrete is still young, and only the own weight works against it. Check "
            "the middle, the ends and the lifting points."
        ),
        "formulas_latex": [
            r"\sigma_b = \sigma_{pcb} + k_d \left( \frac{N_k}{A_0} - \frac{M_k}{W_b} \right)",
            r"\sigma_t = \sigma_{pct} + k_d \left( \frac{N_k}{A_0} + \frac{M_k}{W_t} \right)",
            r"\sigma_{cc} = \max(\sigma_b, \; \sigma_t, \; 0), \quad \sigma_{ct} = \max(- \sigma_b, \; - \sigma_t, \; 0)",
            r"\sigma_{cl} = 0.8 f_{ckr}, \quad \eta_c = \frac{\sigma_{cc}}{\sigma_{cl}}",
            r"\sigma_{tl} = f_{tkr}, \text{ or } 1.2 f_{tkr} \text{ in the end parts of a simple member}, \quad \eta_t = \frac{\sigma_{ct}}{\sigma_{tl}}",
            r"f_{ckr}, f_{tkr}: \text{ strengths that belong to } f_{cur}, \text{ by straight lines between the grades}",
            r"\sigma_{ct} > 0: \; A_{emin} = 0.0015 A_0",
        ],
    },
    "mechanical/R-7207": {
        "group": "concrete-prestress",
        "slug": "r-7207-prestressed-fatigue",
        "featured_case": "R-7207-V1",
        "guidance": (
            "Use this for prestressed crane girders and other beams with a load that comes and goes millions "
            "of times. Enter the moments with characteristic loads."
        ),
        "formulas_latex": [
            r"\sigma_1 = -\sigma_{pc1} + \frac{M y_1}{I_0}, \quad \sigma_2 = -\sigma_{pc2} - \frac{M y_2}{I_0}, \quad M = M_{min}, M_{max}",
            r"\text{pressed: } \gamma_\rho f_c; \quad \text{pulled: } \gamma_\rho f_t; \quad \text{both in turn: } 0.6 f_c, \; 0.6 f_t",
            r"\gamma_\rho \text{ from Tables 4.1.6-1 and 4.1.6-2}",
            r"\alpha_p = \frac{E_p}{E_c}, \quad \sigma_p = \sigma_{pe} + \alpha_p \frac{M y_p}{I_0}",
            r"\Delta \sigma_p = \alpha_p \frac{(M_{max} - M_{min}) y_p}{I_0}, \quad \rho_p = \frac{\sigma_{p,min}}{\sigma_{p,max}}",
            r"\sigma_s = -\sigma_{s0} + \frac{E_s}{E_c} \cdot \frac{M y_s}{I_0}, \quad \Delta \sigma_s = \sigma_{s,max} - \sigma_{s,min}",
            r"\eta_p = \frac{\Delta \sigma_p}{\Delta f_p}, \quad \eta_s = \frac{\Delta \sigma_s}{\Delta f_s}",
            r"\eta_t = \frac{\sigma_{tp}}{\gamma_\rho f_t}",
        ],
    },
    "mechanical/R-7208": {
        "group": "concrete-prestress",
        "slug": "r-7208-tendon-number-estimate",
        "featured_case": "R-7208-V1",
        "guidance": (
            "Use this at the start of a design, before you know the losses. It gives the force that keeps the "
            "pull at the edge below your limit, and the number of strands for it. Then work out the losses "
            "and check strength, cracks and deflection with that number."
        ),
        "formulas_latex": [
            r"N_{pk} = \frac{\beta M_k / W - \sigma_{lim}}{1 / A + e_p / W}",
            r"N_{pq} = \frac{\beta M_q / W - \sigma_{ctq}}{1 / A + e_p / W}",
            r"N_{pe} = \max (N_{pk}, \; N_{pq}, \; 0), \quad A_p = \frac{N_{pe}}{\sigma_{pe}}",
            r"\sigma_{pe} = (1 - p_l) \sigma_{con}, \quad p_l = 20 \% \text{ for slabs}, \; 30 \% \text{ for beams}",
            r"\beta = 1.0 \text{ simple}, \; 0.9 \text{ over a support}, \; 1.2 \text{ in the span of a continuous member}",
            r"\sigma_{lim} = k_h \sigma_n + 3 p_s \le \frac{f_{cu,k}}{4}, \quad \sigma_n = 4.1, \; 4.5, \; 5.0 \text{ (C40)}, \; 4.8, \; 5.3, \; 5.8 \text{ (from C50)}",
            r"k_h = 1.0, \; 0.9, \; 0.8, \; 0.7 \text{ for } h = 400, \; 600, \; 800, \; 1000 \text{ mm}, \quad \text{else } \sigma_{lim} = \sigma_{ctk}",
            r"N_b = \frac{q_b l^2}{8 f}, \quad A_{pb} = \frac{N_b}{\sigma_{pe}}",
            r"n = \frac{A_p}{A_1} \text{ rounded up}, \quad \sigma_m = \frac{N_{pe}}{A}",
        ],
    },
    "mechanical/R-7301": {
        "group": "concrete-slabs",
        "slug": "r-7301-equivalent-column-stiffness",
        "featured_case": "R-7301-V1",
        "guidance": (
            "Use this before you calculate a flat slab as a frame. It gives the share of the column stiffness "
            "that is left when the slab strip beside the column twists. Put this share into R-3202."
        ),
        "formulas_latex": [
            r"k_t = \frac{\beta_b n \cdot 9 E_{cs} C}{l_2 (1 - c_2 / l_2)^3}, \quad n = 2 \text{ (inner frame)}, \; 1 \text{ (edge frame)}",
            r"C = \sum \left( 1 - 0.63 \frac{x}{y} \right) \frac{x^3 y}{3}",
            r"k_c = \frac{4 E_c I_c}{l} \left[ 1 + 3 \frac{h}{2 l} + 3 \left( \frac{h}{2 l} \right)^2 \right], \quad l = l_c - h, \quad I_c = \frac{c_2 c_1^3}{12}",
            r"k_{cs} = k_{c1} + k_{c2}, \quad k_{ec} = \frac{k_{cs}}{1 + k_{cs} / k_t}, \quad r_c = \frac{k_{ec}}{k_{cs}}, \quad I_{ec} = r_c I_c",
            r"b_y = \min \left( \frac{l_1 + b_d}{2}, \; \frac{3 l_2}{4} \right)",
            r"I_s = \frac{l_2 h^3}{12}, \quad I_{s1} = \frac{I_s}{(1 - c_2 / l_2)^2}",
        ],
    },
    "mechanical/R-7305": {
        "group": "concrete-prestress",
        "slug": "r-7305-retard-bonded-beam",
        "featured_case": "R-7305-V1",
        "guidance": (
            "Use this for a beam with tendons in slow resin. It checks the beam while the resin is still soft "
            "and again after it is hard."
        ),
        "formulas_latex": [
            r"\sigma_{l1} = \frac{a}{l} E_p \text{ for a straight tendon}",
            r"\sigma_{l2} = \sigma_{con} \left(1 - e^{-(\kappa x + \mu \theta)}\right)",
            r"\sigma_{l4} = 0.125 \left(\frac{\sigma_{con}}{f_{ptk}} - 0.5\right) \sigma_{con} \text{ up to } 0.7 f_{ptk}, \quad 0.2 \left(\frac{\sigma_{con}}{f_{ptk}} - 0.575\right) \sigma_{con} \text{ up to } 0.8 f_{ptk}",
            r"\sigma_{l5} = \frac{55 + 300 \sigma_{pc} / f_{cu}'}{1 + 15 \rho}, \quad \rho = \frac{A_p + A_s}{A_n}",
            r"\sigma_{pe} = \sigma_{con} - \max\left(\Sigma \sigma_l, 80 \text{ MPa}\right)",
            r"\xi_p = \frac{\sigma_{pe} A_p + f_y A_s}{f_c b h_p}",
            r"\Delta\sigma_p = (240 - 335 \xi_p) \left(0.45 + 5.5 \frac{h}{l_0}\right) \frac{l_2}{l_1}",
            r"\sigma_{pu} = \sigma_{pe} + \Delta\sigma_p \le f_{py}",
            r"M_{u1} \text{ with } \sigma_{pu} A_p, \; M_u \text{ with } f_{py} A_p: \quad \alpha_1 f_c b x_c = f_y A_s + \sigma A_p, \quad M = \alpha_1 f_c b x_c \left(h_0 - \frac{x_c}{2}\right)",
        ],
    },
    "mechanical/R-7306": {
        "group": "concrete-prestress",
        "slug": "r-7306-aci-unbonded-tendons",
        "featured_case": "R-7306-V1",
        "guidance": (
            "Use this for a beam, a one-way slab or a flat plate with tendons that slide in their sheath. It "
            "gives the bending strength and the bonded bars that the code asks for. This is the 1995 edition: "
            "use it to check old calculations."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l}{h} \le 35: \; f_{ps} = f_{se} + 10000 + \frac{f_{ck}}{100\rho_p} \le f_{se} + 60000 \text{ (psi)}",
            r"\lambda > 35: \; f_{ps} = f_{se} + 10000 + \frac{f_{ck}}{300\rho_p} \le f_{se} + 30000 \text{ (psi)}",
            r"f_{ps} \le f_{py}, \quad \rho_p = \frac{A_{ps}}{b d_p}",
            r"a = \frac{A_{ps} f_{ps} + A_s f_{yk}}{0.85 f_{ck} b}",
            r"\varphi M_n = 0.90\left[A_{ps} f_{ps}\left(d_p - \frac{a}{2}\right) + A_s f_{yk}\left(d - \frac{a}{2}\right)\right]",
            r"\omega = \frac{A_{ps} f_{ps} + A_s f_{yk}}{b d_p f_{ck}} \le 0.36 \beta_1",
            r"M_{cr} = \frac{b h^2}{6}\left(7.5\sqrt{f_{ck}} + f_{pc}\right) + A_{ps} f_{se}\left(d_p - \frac{h}{2}\right), \quad \varphi M_n \ge 1.2 M_{cr}",
            r"A_{min} = 0.004\,\frac{b h}{2} \text{ for a beam or one-way slab}",
            r"A_{min} = \frac{N_c}{0.5 f_{yk}} \text{ for } f_t > 2\sqrt{f_{ck}} \text{ (psi)}, \quad N_c = \frac{f_t^2 h b}{2(f_t + f_c)} \text{ (flat plate, span)}",
            r"f_t,\; f_c = \text{edge stresses from } M_s \text{ and the prestress}",
            r"A_{min} = 0.00075\, h l \text{ (flat plate, column)}",
            r"s_{max} = \min(8h,\; 5 \text{ ft}), \quad f_{pc} \ge 125 \text{ psi}",
        ],
    },
    "mechanical/R-7307": {
        "group": "concrete-precast",
        "slug": "r-7307-hollow-core-shear",
        "featured_case": "R-7307-V1",
        "guidance": (
            "Use this for a hollow core slab on two supports. Check a section close to the support, where the "
            "prestress is not yet complete, and one farther in, where bending cracks can start."
        ),
        "formulas_latex": [
            r"\alpha_l = \frac{l_x}{l_{pt2}} \le 1, \quad \sigma_{cp} = \frac{P}{A_c}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{\gamma_c}",
            r"M_{cr} = Z_b \left[ f_{ctd} + \alpha_l \sigma_{cp} \left( 1 + \frac{e A_c}{Z_b} \right) \right]",
            r"V_{Rc1} = \frac{I b_w}{S} \sqrt{f_{ctd}^2 + \alpha_l \sigma_{cp} f_{ctd}}",
            r"V_{Rc2} = (v_c + 0.15 \sigma_a) b_w d, \quad \sigma_a = \min \left( \alpha_l \sigma_{cp}, \; \frac{0.2 f_{ck}}{\gamma_c} \right)",
            r"v_c = \max \left[ \frac{0.18}{\gamma_c} k (100 \rho f_{ck})^{1/3}, \; 0.035 k^{1.5} \sqrt{f_{ck}} \right], \quad \rho = \frac{A_p}{b_w d} \le 0.02",
            r"v_{Ed} = \frac{q_{Ed} b_e}{3}",
            r"\tau_j = \frac{v_F}{h_j} \le \tau_{Rj}",
        ],
    },
    "mechanical/R-7401": {
        "group": "concrete-prestress",
        "slug": "r-7401-external-tendon-bending",
        "featured_case": "R-7401-V1",
        "guidance": (
            "Use this for a beam whose tendons run outside the concrete, for example when an old beam is made "
            "stronger. Enter the tendon stress after all losses."
        ),
        "formulas_latex": [
            r"\sigma_{pu} = \sigma_{pe} + 100 \text{ MPa (simple beam)}, \quad \sigma_{pe} + 50 \text{ MPa (continuous beam, cantilever)}, \quad \sigma_{pu} \le f_{py}",
            r"\sigma_{pv} = \sigma_{pe} + 50 \text{ MPa} \le f_{py}",
            r"\alpha_1 f_c A_c(x) = f_y A_s + \sigma_{pu} A_p - f'_y A'_s",
            r"\xi = \frac{x}{h_0} \le \xi_b",
            r"M_u = \alpha_1 f_c S_c(x) + f'_y A'_s (h_0 - a'_s)",
            r"x < 2 a'_s: \; M_u \text{ about the top bars}",
            r"0.40 \le r_{con} = \frac{\sigma_{con}}{f_{ptk}} \le 0.60 \; (0.65)",
        ],
    },
    "mechanical/R-7402": {
        "group": "concrete-prestress",
        "slug": "r-7402-deviator-forces",
        "featured_case": "R-7402-V1",
        "guidance": (
            "Use this when an external tendon bends at a deviator and ends in an anchor block. It gives the "
            "forces that both parts must carry."
        ),
        "formulas_latex": [
            r"\theta = \theta_1 + \theta_2",
            r"F_u = 2 f_{ptk} A_p \sin\frac{\theta}{2}",
            r"F_k = 2 \sigma_{con} A_p \sin\frac{\theta}{2}",
            r"F_v = f_{ptk} A_p (\sin\theta_1 + \sin\theta_2), \quad F_h = f_{ptk} A_p \left|\cos\theta_1 - \cos\theta_2\right|",
            r"F_1 = 1.2 \sigma_{con} A_p",
            r"F_l = \max(1.2 \sigma_{con} A_p, f_{ptk} A_p)",
            r"A_{sh} = \frac{F_v}{f_y}",
            r"p_l = \frac{f_{ptk} A_p}{R}, \quad l_b = \theta R, \quad \sigma_b = \frac{p_l}{b_s}",
        ],
    },
    "mechanical/R-7403": {
        "group": "concrete-prestress",
        "slug": "r-7403-external-tendon-vibration",
        "featured_case": "R-7403-V1",
        "guidance": (
            "Use this for tendons that run outside the concrete, for example in a box girder bridge. It tells "
            "how far apart the holders may be."
        ),
        "formulas_latex": [
            r"f_0 = \frac{1}{2 L} \sqrt{\frac{T}{m}}, \quad \xi = L \sqrt{\frac{T}{EI}}",
            r"\text{hinged: } f_1 = f_0 \sqrt{1 + \left(\frac{\pi}{\xi}\right)^2}, \quad f_2 = 2 f_0 \sqrt{1 + \left(\frac{2 \pi}{\xi}\right)^2}",
            r"\text{fixed: } f_{1, 2} = \frac{\alpha \beta}{2 \pi L^2} \sqrt{\frac{EI}{m}}, \quad \beta^2 = \alpha^2 + \xi^2",
            r"\text{fixed: } \tan\frac{\alpha_1}{2} = -\frac{\beta_1}{\alpha_1} \tanh\frac{\beta_1}{2}, \quad \tan\frac{\alpha_2}{2} = \frac{\alpha_2}{\beta_2} \tanh\frac{\beta_2}{2}",
            r"p_f = \left|\frac{f_1}{f_s} - 1\right|",
            r"L_f: \; f_1(L_f) = f_s (1 + p)",
            r"L_{max} = \min(L_f,\; 8 \text{ m or } 12 \text{ m})",
        ],
    },
    "mechanical/R-7404": {
        "group": "concrete-prestress",
        "slug": "r-7404-fibre-tendon-beam",
        "featured_case": "R-7404-V1",
        "guidance": (
            "Use this for a beam with carbon or aramid tendons in place of steel strands. The tendons do not "
            "rust, but they break without yielding."
        ),
        "formulas_latex": [
            r"f_{fpd} = \frac{f_{fpk}}{1.4\,\gamma_e}, \quad f_{fpc} = \frac{f_{fpk}}{\gamma_e \gamma_{fc}}, \quad \gamma_{fc} = 1.4 \text{ for carbon}, \; 2.0 \text{ for aramid}",
            r"x_{fb} = \frac{0.8 \cdot 0.0033}{0.0033 + \dfrac{f_{fpd} - \sigma_{fp0}}{E_{fp}}}\, h_{0p}",
            r"x \ge x_{fb}: \; \sigma_{fp} = \sigma_{fp0} + 0.0033\, E_{fp}\left(\frac{0.8\, h_{0p}}{x} - 1\right), \; \alpha_1 = 1",
            r"x < x_{fb}: \; \sigma_{fp} = f_{fpd}, \; x = \frac{\beta_1 h_{0p}\, \varepsilon_c}{\varepsilon_c + \dfrac{f_{fpd} - \sigma_{fp0}}{E_{fp}}}",
            r"\varepsilon_c \le 0.002: \; \beta_1 = \frac{0.008 - \varepsilon_c}{0.012 - 2\varepsilon_c}, \quad \alpha_1 \beta_1 = \frac{\varepsilon_c}{0.002} - \frac{\varepsilon_c^2}{3 \cdot 0.002^2}",
            r"\varepsilon_c > 0.002: \; \beta_1 = 2 - \frac{6 - k^2}{6 - 2k}, \quad \alpha_1 \beta_1 = 1 - \frac{k}{3}, \quad k = \frac{0.002}{\varepsilon_c}",
            r"\alpha_1 f_c \left(b x + (b_f - b) h_f\right) + f_y A_{s2} = f_y A_s + \sigma_{fp} A_{fp}, \quad b_f x \text{ for } x < h_f",
            r"M_u = f_y A_s h_0 + \sigma_{fp} A_{fp} h_{0p} - f_y A_{s2} a_2 - M_{con}, \quad M_{con} \text{ of the concrete about the top face}",
        ],
    },
    "mechanical/R-7405": {
        "group": "concrete-prestress",
        "slug": "r-7405-long-structure-temperature",
        "featured_case": "R-7405-V1",
        "guidance": (
            "Use this for a long floor or basement without expansion joints. It turns season and shrinkage "
            "into one drop of temperature and gives the pull in the concrete. You need the restraint of the "
            "structure from a frame analysis or from R-1106."
        ),
        "formulas_latex": [
            r"\Delta T_h = T_{max} - T_{0min}, \quad \Delta T_c = T_{0max} - T_{min}",
            r"\text{More than 10 m below the ground: } T_{max} = T_{min} = T_{avg}",
            r"\Delta T_s = \frac{\varepsilon_{sh}}{\alpha_c}, \quad \Delta T_{st} = \Delta T_c + \Delta T_s",
            r"\sigma_t = E_c \alpha_c \Delta T_{st} R k_c, \quad \sigma_c = E_c \alpha_c \Delta T_h R k_c",
            r"\sigma_n = \sigma_t - \sigma_{pc}",
            r"\sigma_{p1} = \sigma_t - f_{tk} \ge 0, \quad \sigma_{p2} = \sigma_t",
            r"\varepsilon_f = \alpha_c \Delta T_{st}, \quad \Delta_L = \varepsilon_f L",
        ],
    },
    "mechanical/R-7406": {
        "group": "concrete-prestress",
        "slug": "r-7406-steel-encased-beam",
        "featured_case": "R-7406-V1",
        "guidance": (
            "Use this for a prestressed beam with a steel I-section inside. It gives the bending and shear strength."
        ),
        "formulas_latex": [
            r"h_0 = h - \frac{f_a A_{af} a_a + f_y A_s a_s + f_{py} A_p a_p}{f_a A_{af} + f_y A_s + f_{py} A_p}",
            r"\alpha_1 f_c b x = f_y A_s + f_{py} A_p + f_a A_{af} - f_y A_s' - f_a A_{af}' - N_{aw}",
            r"N_{aw} = [2.5 \xi - (\delta_1 + \delta_2)] t_w h_0 f_a, \quad \xi = \frac{x}{h_0}",
            r"M_{aw} = \left[0.5 (\delta_1^2 + \delta_2^2) - (\delta_1 + \delta_2) + 2.5 \xi - (1.25 \xi)^2\right] t_w h_0^2 f_a",
            r"x_s = \frac{\beta_1 h_s}{1 + \dfrac{f_y}{E_s \varepsilon_{cu}}}, \quad x_a = \frac{\beta_1 h_a}{1 + \dfrac{f_a}{E_a \varepsilon_{cu}}}",
            r"x_p = \frac{\beta_1 h_p}{1 + \dfrac{0.002}{\varepsilon_{cu}} + \dfrac{f_{py} - \sigma_{p0}}{E_p \varepsilon_{cu}}}",
            r"M_{u0} = \alpha_1 f_c b x \left(h_0 - \frac{x}{2}\right) + f_y A_s' (h_0 - a_s') + f_a A_{af}' (h_0 - a_a') + M_{aw}",
            r"M_u = M_{u0} - f_a A_{af} (a_a - a_0) - f_{py} A_p (a_p - a_0), \quad a_0 = h - h_0",
            r"V_u = \alpha_{cv} f_t b h_0 + f_{yv} \frac{A_{sv}}{s} h_0 + 0.58 f_a t_w h_w",
        ],
    },
    "mechanical/R-7501": {
        "group": "concrete-prestress",
        "slug": "r-7501-prestressed-seismic-beam",
        "featured_case": "R-7501-V1",
        "guidance": (
            "Use this for the end of a prestressed frame beam in an earthquake zone. It checks how much of "
            "the pull the tendons take, how deep the pressed zone is, and how many bars the bottom needs."
        ),
        "formulas_latex": [
            r"\lambda = \frac{f_{py} A_p h_p}{f_{py} A_p h_p + f_y A_s h_s}, \quad h_p = h - a_p, \quad h_s = h - a_s",
            r"\lambda \le 0.75 \text{ (grade one)}, \quad 0.80 \text{ (two to four)}, \quad 0.50 \text{ (unbonded fibre tendons)}",
            r"x = \frac{f_y A_s + f_{py} A_p - f'_y A'_s}{\alpha_1 f_c b}, \quad \xi = \frac{x}{h_0}",
            r"\xi \le 0.25 \text{ (grade one)}, \quad 0.35 \text{ (two and three)}",
            r"\rho = \frac{f_{py} A_p / f_y + A_s}{b h_0} \le 2.5 \%, \quad \text{at most } 2.75 \%",
            r"A'_{smin} = k \left( 1 + \frac{f_{py} A_p}{f_y A_s} \right) A_s, \quad k = 0.5 \text{ (one)}, \; 0.3 \text{ (two and three)}",
            r"A'_{smin} \ge 0.0025 b h, \quad \rho > 2.5 \%: \; A'_{smin} \ge 0.5 \left( \frac{f_{py} A_p}{f_y} + A_s \right)",
        ],
    },
    "mechanical/R-7502": {
        "group": "concrete-prestress",
        "slug": "r-7502-prestressed-seismic-column",
        "featured_case": "R-7502-V1",
        "guidance": (
            "Use this for a frame column with tendons, often the edge column under a long roof beam. The "
            "prestress counts as part of the axial force. Leave the tendon data out if you only need the "
            "axial ratio."
        ),
        "formulas_latex": [
            r"\lambda_{Np} = \frac{N + 1.2 N_{pe}}{f_c b h}, \quad \eta = \frac{\lambda_{Np}}{\lambda_l}, \quad N_l = \lambda_l f_c b h - 1.2 N_{pe}",
            r"\text{Frames alone: } \lambda_l = 0.60, 0.70, 0.80, 0.85 \text{ for grades one to four}",
            r"\text{With walls or a core: } \lambda_l = 0.75, 0.85, 0.90, 0.95",
            r"\text{C65 and C70: } 0.05 \text{ less}, \quad \text{dense ties: } 0.10 \text{ more}",
            r"M_c = \eta_c M_b, \quad \text{grade one in a frame structure: also } M_c \ge 1.2 M_{bua}",
            r"\eta_c = 1.7, 1.7, 1.5, 1.3 \text{ (frame structures)}, \quad 1.4, 1.4, 1.2, 1.1 \text{ (others)}",
            r"\lambda = \frac{A_p f_{py} h_p}{A_p f_{py} h_p + A_s f_y h_s} \le 0.5",
            r"\rho = \frac{A_{sa} + A_p f_{py} / f_y}{b h} \le 5 \%",
        ],
    },
    "mechanical/R-7503": {
        "group": "concrete-prestress",
        "slug": "r-7503-prestressed-frame-joint",
        "featured_case": "R-7503-V1",
        "guidance": (
            "Use this for the joint where prestressed beams cross a column in an earthquake zone. The tendons "
            "only help in an inner joint and when they pass through its middle third."
        ),
        "formulas_latex": [
            r"V_u = \min (V_c + V_N + V_p + V_s, \; V_{max}), \quad \eta = \frac{V_j}{V_u}, \quad \gamma_{RE} = 0.85",
            r"V_{max} = \frac{0.30 \beta_c \eta_j f_c b_j h_c}{\gamma_{RE}}",
            r"V_c = \frac{1.1 \eta_j f_t b_j h_c}{\gamma_{RE}}, \quad V_N = \frac{0.05 \eta_j N}{\gamma_{RE}} \frac{b_j}{b_c}, \quad N \le 0.5 f_c b_c h_c",
            r"V_p = \frac{0.4 N_{pe}}{\gamma_{RE}} \text{ (inner joint, tendons in the middle third)}, \quad \text{else } 0",
            r"V_s = \frac{f_{yv} A_{svj} (h_{b0} - a'_s)}{s \gamma_{RE}}",
            r"b_j = b_c \; (b_b \ge b_c / 2), \quad \text{else } \min (b_b + 0.5 h_c, \; b_c), \quad \text{less } b_d",
            r"a_n = \frac{\max [\gamma_{RE} V_j - \gamma_{RE} (V_c + V_N + V_p), \; 0]}{f_{yv} (h_{b0} - a'_s)}",
        ],
    },
    "mechanical/R-7504": {
        "group": "concrete-prestress",
        "slug": "r-7504-unbonded-precast-joint",
        "featured_case": "R-7504-V1",
        "guidance": (
            "Use this for a precast frame that is pressed together by long tendons. In an earthquake the beam "
            "opens at the column and closes again. The bars in the ducts take up energy and must not break."
        ),
        "formulas_latex": [
            r"M_u = M_s + M_p, \quad M_p = \frac{A_p \sigma_p (h - x)}{2}, \quad \sigma_p = \sigma_{pe} + 100 \text{ MPa}",
            r"M_s = A_s f_y \left( h_0 - \frac{x}{2} \right) - A'_s f_y \left( a'_s - \frac{x}{2} \right)",
            r"x = \frac{A_p \sigma_p + A_s f_y - A'_s f_y}{\alpha_1 f_c b} \ge 2 a'_s",
            r"V_u = \mu \psi A_p \sigma_{pe}, \quad V_{uE} = \mu \psi (A_s f_y - A'_s f_y + A_p \sigma_p), \quad \mu = 0.6, \; \psi = 0.75",
            r"\varepsilon_s = \frac{\theta (h_0 - x_0)}{L_u + \alpha_b d_b}, \quad \alpha_b = 4 \text{ (HRB400)}, \; 5 \text{ (HRB500)}",
            r"\varepsilon_p = \frac{\sigma_{pe}}{E_p} + \frac{m \theta (h / 2 - x_0)}{L_{ups}}, \quad \theta = 0.035",
            r"x_0 = \frac{A_p \sigma_p (\varepsilon_p) + A_s \sigma_s (\varepsilon_s) - 1.25 A'_s f_y}{\alpha_1 \beta_1 b f_c}",
            r"\sigma_{pmax} = 0.90 f_{ptk} - \frac{E_p m \theta (h / 2 - x_0)}{L_{ups}}, \quad \theta = 0.02",
            r"A_{smin} = \frac{V_k}{0.85 f_{yk}}, \quad \eta_M = \frac{\gamma_1 M}{M_u}, \quad \eta_V = \frac{\gamma_2 V}{V_{uE}}",
        ],
    },
    "mechanical/R-7601": {
        "group": "concrete-prestress",
        "slug": "r-7601-prestressed-beam-en1992",
        "featured_case": "R-7601-V1",
        "guidance": (
            "Use this for a prestressed beam or slab in its final state. Work out the stress of the tendons "
            "after all losses first. Use the uncracked shear strength only where the bending moment does not "
            "crack the section."
        ),
        "formulas_latex": [
            r"\sigma_p = \sigma_{pm} + E_p \varepsilon_{cu} \frac{d_p - x}{x} \le \frac{f_{p01}}{1.15}, \quad \text{unbonded: } \sigma_p = \sigma_{pm} + 100 \text{ MPa}",
            r"\sigma_s = E_s \varepsilon_{cu} \frac{d_s - x}{x}, \quad | \sigma_s | \le \frac{f_{yk}}{1.15}",
            r"F_c (x) = \sigma_p A_p + \sigma_s A_s",
            r"M_{Rd} = \sigma_p A_p d_p + \sigma_s A_s d_s - F_c y_c",
            r"V_{Rc} = (v_c + 0.15 \sigma_c) \, b_w d, \quad \sigma_c = \min (\sigma_{cp}, \; 0.2 f_{cd}), \quad \sigma_{cp} = \frac{\sigma_{pm} A_p}{A_c}",
            r"v_c = \max \left( 0.12 k (100 \rho_l f_{ck})^{1/3}, \; 0.035 k^{1.5} \sqrt{f_{ck}} \right), \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"\rho_l = \frac{A_s + A_p}{b_w d} \le 0.02",
            r"V_{Ru} = \frac{I b_w}{S} \sqrt{f_{ctd}^2 + \alpha_l \sigma_{cp} f_{ctd}}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{1.5}",
            r"\eta_M = \frac{M_{Ed}}{M_{Rd}}, \quad \eta_V = \frac{V_{Ed}}{V_{Rc}}",
        ],
    },
    "mechanical/R-7602": {
        "group": "concrete-prestress",
        "slug": "r-7602-transfer-length-en1992",
        "featured_case": "R-7602-V1",
        "guidance": (
            "Use this for the ends of pre-tensioned beams and slabs. Take the short transfer length for the "
            "stresses right after the release, and the long one for shear and for the anchorage in the final "
            "state."
        ),
        "formulas_latex": [
            r"f_{bpt} = \eta_{p1} \eta_1 f_{ctd0}, \quad f_{ctd0} = \frac{0.7 f_{ctm0}}{1.5}",
            r"l_{pt} = \alpha_1 \alpha_2 \varphi \frac{\sigma_{pm0}}{f_{bpt}}, \quad \alpha_1 = 1 \text{ gradual, } 1.25 \text{ sudden}",
            r"\text{Strand: } \alpha_2 = 0.19, \; \eta_{p1} = 3.2, \; \eta_{p2} = 1.2. \quad \text{Wire: } 0.25, \; 2.7, \; 1.4",
            r"l_{pt1} = 0.8 \, l_{pt}, \quad l_{pt2} = 1.2 \, l_{pt}",
            r"l_{disp} = \sqrt{l_{pt}^2 + d^2}",
            r"f_{bpd} = \eta_{p2} \eta_1 f_{ctd}, \quad f_{ck} \le 60 \text{ MPa}",
            r"l_{bpd} = l_{pt2} + \alpha_2 \varphi \frac{\sigma_{pd} - \sigma_{pm}}{f_{bpd}}",
            r"\sigma_x = \sigma_{pm} \frac{x}{l_{pt2}} \text{ up to } l_{pt2}, \text{ then } \sigma_{pm} + \frac{(x - l_{pt2}) f_{bpd}}{\alpha_2 \varphi}",
        ],
    },
    "mechanical/R-7603": {
        "group": "concrete-prestress",
        "slug": "r-7603-eurocode-prestress-service",
        "featured_case": "R-7603-V1",
        "guidance": (
            "Use this to check a prestressed beam under everyday loads. First see if the bottom cracks at "
            "all. In dry rooms fine cracks are allowed, but in wet or salty places the concrete around the "
            "tendons must stay pressed."
        ),
        "formulas_latex": [
            r"\sigma_c = \frac{P}{A_c} + \frac{(P e - M)(y - y_c)}{I}, \quad P = \sigma_{pm} A_p",
            r"-\sigma_{b1} \le f_{ctm}, \quad M_0 = P e + \frac{P I}{A_c (h - y_c)}",
            r"\sigma_c = k (x - y), \quad \sigma_s = \alpha_e k (d - x), \quad \sigma_p = \sigma_{p0} + \alpha_p k (d_p - x)",
            r"\sigma_{p0} = \sigma_{pm} + \alpha_p \sigma_c (d_p, M_3)",
            r"\sigma_{c1} \le 0.6 f_{ck}, \quad \sigma_{c3} \le 0.45 f_{ck}, \quad \sigma_{p1} \le 0.75 f_{pk}, \quad \sigma_{s1} \le 0.8 f_{yk}",
            r"\sigma_e \ge 0 \text{ at } d_p + \frac{\phi_d}{2} + 25 \text{ mm}",
            r"\rho_e = \frac{A_s + \xi_1^2 A_p}{b h_e}, \quad h_e = \min \left( 2.5 (h - d), \; \frac{h - x}{3}, \; \frac{h}{2} \right)",
            r"s_r = 3.4 c + \frac{0.17 \phi_s}{\rho_e} \;\; \text{or} \;\; 1.3 (h - x)",
            r"w_k = \frac{s_r}{E_s} \max \left[ \sigma_s - \frac{0.4 f_{ctm}}{\rho_e} (1 + \alpha_e \rho_e), \; 0.6 \sigma_s \right] \le 0.2 \text{ mm}",
        ],
    },
    "mechanical/R-7604": {
        "group": "concrete-prestress",
        "slug": "r-7604-prestressed-beam-is1343",
        "featured_case": "R-7604-V2",
        "guidance": (
            "Use this for a prestressed beam to the Indian standard. Enter factored moments and shear forces. "
            "Where the moment does not crack the section, the uncracked shear strength counts alone."
        ),
        "formulas_latex": [
            r"\omega = \frac{A_p f_{pu}}{b d f_{ck}} \le 0.40",
            r"f_{pb} = k_1 \cdot 0.87 f_{pu}, \quad x_u = k_2 d",
            r"M_{uR} = f_{pb} A_p (d - 0.42 x_u)",
            r"V_{co} = 0.67 b_w D \sqrt{f_t^2 + 0.8 f_{cp} f_t} + V_p, \quad f_t = 0.24 \sqrt{f_{ck}}",
            r"V_{cr} = \left( 1 - 0.55 \frac{f_{pe}}{f_{pu}} \right) \zeta_c b_w d + M_0 \frac{V_u}{M_u} \ge 0.1 b_w d \sqrt{f_{ck}}",
            r"V_c = \min (V_{co}, \; V_{cr})",
            r"V_{max} = \tau_{max} b_w d",
            r"A_{sv} = \frac{1}{0.87 f_{yv}} \max \left( 0.4 b_w, \; \frac{V_u - V_c}{d_t} \right)",
            r"s_{max} = 0.75 d_t, \quad 0.5 d_t \text{ if } V_u > 1.8 V_c, \quad \text{with a flange also } 4 b_w",
            r"\eta_M = \frac{M_u}{M_{uR}}, \quad \eta_V = \frac{V_u}{V_{max}}",
        ],
    },
    "mechanical/R-7605": {
        "group": "concrete-prestress",
        "slug": "r-7605-is1343-stress-limits",
        "featured_case": "R-7605-V1",
        "guidance": (
            "Use this for the first size of a prestressed beam to Indian practice. It checks two moments in "
            "the life of the beam: when the tendons are released and when all loads act."
        ),
        "formulas_latex": [
            r"f_{top} = \frac{P}{A} - \frac{P e}{Z_t} + \frac{M}{Z_t}, \quad f_{bottom} = \frac{P}{A} + \frac{P e}{Z_b} - \frac{M}{Z_b}",
            r"f_{ct} = k_t f_{ci}, \quad k_t = 0.54 - 0.17 \frac{f_{ck} - 30}{30}",
            r"f_{c1} = 12.3 + 8.7 \frac{f_{ck} - 30}{30}",
            r"f_{c2} = 10.2 + 6.0 \frac{f_{ck} - 30}{30}",
            r"\frac{P}{A} \le 0.8 f_{ct}, \quad \frac{P}{A} \le 0.8 f_{c2}",
            r"f_t = 0, \; 3 \text{ or } 4.5 \text{ MPa}",
        ],
    },
    "mechanical/R-7606": {
        "group": "concrete-prestress",
        "slug": "r-7606-aci-prestressed-beam",
        "featured_case": "R-7606-V1",
        "guidance": (
            "Use this to check one section of a prestressed beam with bonded tendons: the stresses at "
            "transfer and in use, the bending strength and the shear strength. This is the 1995 edition: use "
            "it to check old calculations."
        ),
        "formulas_latex": [
            r"\sigma = \frac{P}{A} \pm \frac{(M - P e) y}{I}, \quad P = A_{ps} f_{pi} \text{ or } A_{ps} f_{se}, \quad \text{whole concrete section}",
            r"\text{Transfer: } 0.60 f_{ci}, \quad \sigma_{ti} = 3 \sqrt{f_{ci}}, \quad 6 \sqrt{f_{ci}} \text{ at simple ends}, \quad \text{in psi}",
            r"\text{In use: } 0.45 f_{ck} \text{ (lasting)}, \; 0.60 f_{ck} \text{ (all loads)}, \; \sigma_{ts} = 6 \sqrt{f_{ck}} \text{ or } 12 \sqrt{f_{ck}}, \quad \text{in psi}",
            r"f_{ps} = f_{pu} \left\{ 1 - \frac{\gamma_p}{\beta_1} \left[ \frac{A_{ps}}{b_f d_p} \frac{f_{pu}}{f_{ck}} + \frac{d}{d_p} \frac{A_s f_{yk}}{b_f d f_{ck}} \right] \right\} \le f_{py}",
            r"\gamma_p = 0.55, 0.40, 0.28 \text{ for } \frac{f_{py}}{f_{pu}} \ge 0.80, 0.85, 0.90",
            r"T = A_{ps} f_{ps} + A_s f_{yk}, \quad a = \frac{T}{0.85 f_{ck} b_f}, \quad \text{or in the web below the flange}",
            r"\varphi M_n = 0.90 \left[ C_w \left( d_t - \frac{a}{2} \right) + C_f \left( d_t - \frac{h_f}{2} \right) \right], \quad d_t \text{: level of } T",
            r"\omega = \frac{T}{b_f d_p f_{ck}}, \quad \text{web alone for } a > h_f, \quad \omega_{max} = 0.36 \beta_1",
            r"M_{cr} = \frac{I}{y_b} (7.5 \sqrt{f_{ck}} + \sigma_{pe}), \quad \varphi M_n \ge 1.2 M_{cr}",
            r"\varphi V_c = 0.85 \left( 0.6 \sqrt{f_{ck}} + 700 \frac{V_u d_p}{M_v} \right) b_w d_v, \quad \text{between 2 and } 5 \sqrt{f_{ck}}, \quad \text{in psi}",
            r"\frac{V_u d_p}{M_v} \le 1, \quad d_v = \max (d_p, 0.8 h), \quad \varphi V_n = \varphi V_c + \frac{0.85 A_v f_{yv} d_v}{s}",
            r"a_{min} = \min \left( \frac{50 b_w}{f_{yv}}, \; \frac{A_{ps} f_{pu}}{80 f_{yv} d_v} \sqrt{\frac{d_v}{b_w}} \right), \quad s_{max} = 0.75 h \le 24 \text{ in}",
        ],
    },
    "mechanical/R-8001": {
        "group": "concrete-precast",
        "slug": "r-8001-topped-beam-stages",
        "featured_case": "R-8001-V1",
        "guidance": (
            "Use this when a precast beam or slab carries wet concrete without props. The bottom steel "
            "already works hard before the topping hardens, so its stress in use is higher than in a beam "
            "cast in one piece. If the steel stress decides, props are often cheaper than more steel."
        ),
        "formulas_latex": [
            r"M_1 = \gamma_G M_{1G} + \gamma_Q M_{1Q} \le M_{1u}",
            r"M = \gamma_G (M_{1G} + M_{2G}) + \gamma_Q M_{2Q} \le M_u",
            r"M_u = \alpha_1 f_c b x \left( h_0 - \frac{x}{2} \right), \quad \alpha_1 f_c b x = f_y A_s, \quad x \le \xi_b h_0",
            r"\sigma_{s1} = \frac{M_{1G}}{0.87 A_s h_{01}}",
            r"\sigma_{s2} = k_2 \frac{M_{2G} + \psi_q M_{2Q}}{0.87 A_s h_0}",
            r"k_2 = 0.5 \left( 1 + \frac{h_1}{h} \right), \quad k_2 = 1 \text{ if } M_{1G} < 0.35 M_{1u}",
            r"\sigma_{sq} = \sigma_{s1} + \sigma_{s2} \le 0.9 f_y",
        ],
    },
    "mechanical/R-8002": {
        "group": "concrete-precast",
        "slug": "r-8002-topping-joint-shear",
        "featured_case": "R-8002-V1",
        "guidance": (
            "Use this together with the shear check of the beam. The stirrups must satisfy both. A slab "
            "without stirrups relies only on its rough top, so keep that surface clean and rough."
        ),
        "formulas_latex": [
            r"V \le V_u = 1.2 f_t b h_0 + 0.85 f_{yv} \frac{A_{sv}}{s} h_0, \quad V_c = 1.2 f_t b h_0",
            r"\text{Slab: } \frac{V}{b h_0} \le 0.4 \text{ MPa}",
            r"a_v = \frac{V - V_c}{0.85 f_{yv} h_0}, \quad a_{min} = 0.24 \frac{f_t}{f_{yv}} b",
            r"a_n = \max (a_v, \; a_{min}), \quad \tau = \frac{V}{b h_0}",
        ],
    },
    "mechanical/R-8003": {
        "group": "concrete-precast",
        "slug": "r-8003-topped-beam-cracks",
        "featured_case": "R-8003-V1",
        "guidance": (
            "Use this for precast beams that carry wet concrete without props. Their bars already have a high "
            "stress before the topping works, so the cracks get wider than in a beam cast in one piece."
        ),
        "formulas_latex": [
            r"\sigma_{sq} = \sigma_{s1k} + \sigma_{s2q} \le 0.9 f_y",
            r"\sigma_{s1k} = \frac{M_{1Gk}}{0.87 A_s h_{01}}, \quad \sigma_{s2q} = \frac{k M_{2q}}{0.87 A_s h_0}",
            r"k = 0.5 \left( 1 + \frac{h_1}{h} \right), \quad k = 1 \text{ if } M_{1Gk} < 0.35 M_{1u}",
            r"\rho_{te1} = \frac{A_s}{0.5 b h_1} \ge 0.01, \quad \rho_{te} = \frac{A_s}{0.5 b h} \ge 0.01",
            r"\psi = 1.1 - \frac{0.65 f_{tk1}}{\rho_{te1} \sigma_{s1k} + \rho_{te} \sigma_{s2q}}, \quad 0.2 \le \psi \le 1",
            r"w_{max} = \frac{2 \psi \sigma_{sq}}{E_s} \left( 1.9 c + \frac{0.08 d}{\nu \rho_{te1}} \right)",
        ],
    },
    "mechanical/R-8004": {
        "group": "concrete-precast",
        "slug": "r-8004-topped-beam-deflection",
        "featured_case": "R-8004-V1",
        "guidance": (
            "Use this for precast beams and slabs with a topping. The part from the first stage bends the "
            "thin precast beam alone, so it counts more than its share of the load."
        ),
        "formulas_latex": [
            r"B_{s1} = \frac{E_s A_s h_{01}^2}{1.15 \psi + 0.2 + 6 \alpha_{E1} \rho_1}, \quad \rho_1 = \frac{A_s}{b h_{01}}, \quad \alpha_{E1} = \frac{E_s}{E_{c1}}",
            r"B_{s2} = \frac{E_s A_s h_0^2}{0.7 + 0.6 \frac{h_1}{h} + \frac{45 \alpha_E \rho}{1 + 3.5 \gamma'_f}}, \quad \rho = \frac{A_s}{b h_0}, \quad \alpha_E = \frac{E_s}{E_{c2}}",
            r"M_q = M_{1Gk} + M_{2Gk} + \psi_q M_{2Qk}",
            r"B = \frac{M_q B_{s2}}{\left( \frac{B_{s2}}{B_{s1}} - 1 \right) M_{1Gk} + \theta M_q}",
            r"\theta = 2.0 - 0.4 \frac{A'_s}{A_s} \ge 1.6",
            r"\gamma'_f = \frac{(b'_f - b) h'_f}{b h_0}, \quad h'_f = h - h_1 \le 0.2 h_0",
            r"f = \frac{S M_q l^2}{B}",
        ],
    },
    "mechanical/R-8005": {
        "group": "concrete-precast",
        "slug": "r-8005-truss-plank",
        "featured_case": "R-8005-V1",
        "guidance": (
            "Use this to choose the distance of the props, and to check the plank when it leaves the mould "
            "and when a crane lifts it."
        ),
        "formulas_latex": [
            r"w = \max(1.2 G + 1.5,\; 1.5 G) \text{ out of the mould}, \; 1.5 G \text{ for lifting}, \; G + G_2 + q \text{ with the wet topping}, \; G = \gamma h_1",
            r"M_c = \frac{w b c^2}{2}, \quad M = \frac{w b l^2}{8} - M_c",
            r"y_0,\; I \text{ from } b h_1, \; (n - 1) A_s \text{ and } \frac{n \pi d_t^2}{4}, \quad n = \frac{E_s}{E_c}",
            r"\sigma_{ct} = \frac{\max(M y_0,\; M_c (h_1 - y_0))}{I} \le f_{tk}",
            r"\sigma_{cc} \le 0.8 f_{ck}",
            r"\sigma_s = \frac{n M (a_s + h_g - y_0)}{I} \le \varphi f_y, \quad \varphi \text{ for the slenderness } \frac{4 l_p}{d_t}",
            r"\sigma_r = \frac{M}{A_s h_g} \le 0.7 f_{yk}",
            r"f = \frac{5 w b l^4}{384 \cdot 0.85 E_c I} \le \frac{l}{400}",
        ],
    },
    "mechanical/R-8006": {
        "group": "concrete-precast",
        "slug": "r-8006-ribbed-plank",
        "featured_case": "R-8006-V1",
        "guidance": (
            "Use this for floors made of thin prestressed planks with a rib. It follows the stresses from the "
            "wet topping to the finished floor."
        ),
        "formulas_latex": [
            r"\sigma_{ck} - \sigma_{pc} \le f_{tk}, \quad \sigma_{ck} = \frac{M_1}{W_1} + \frac{M_2}{W_0}",
            r"M_1 = \frac{\gamma h b l_p^2}{8}, \quad l_p = l_0 \text{ without props}",
            r"M_2 = \frac{(g_2 + q_2) b l_0^2}{8} + \frac{\gamma h b (l_0^2 - l_p^2)}{8}",
            r"\sigma_{pc} = \frac{N_p}{A} + \frac{N_p (y_1 - a_p)}{W_1}",
            r"\text{on the site: } \frac{(\gamma h + q_1) b l_p^2}{8} \text{ with the prestress, tension } \le f'_{tk}, \text{ compression } \le 0.8 f'_{ck}",
            r"W_0 = \frac{b h^2}{6}",
        ],
    },
    "mechanical/R-8007": {
        "group": "concrete-precast",
        "slug": "r-8007-eurocode-interface-shear",
        "featured_case": "R-8007-V1",
        "guidance": (
            "Use this where fresh concrete is placed on old or precast concrete and both must work together. "
            "A rough surface helps most. Bars across the joint add strength."
        ),
        "formulas_latex": [
            r"v_{Ed} = \frac{\beta V_{Ed}}{z b_i}",
            r"v_1 = c f_{ctd}, \quad f_{ctd} = \frac{0.7 f_{ctm}}{\gamma_c}",
            r"v_2 = \mu \sigma_n, \quad \sigma_n \le 0.6 f_{cd}",
            r"v_3 = \frac{A_s}{b_i s} \frac{f_{yk}}{1.15} (\mu \sin \alpha + \cos \alpha)",
            r"v_{max} = 0.5 \nu f_{cd}, \quad \nu = 0.6 \left( 1 - \frac{f_{ck}}{250} \right), \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
            r"v_{Rd} = \min (v_1 + v_2 + v_3, \; v_{max})",
            r"\sigma_n < 0 \;\Rightarrow\; c = 0",
        ],
    },
    "mechanical/R-8104": {
        "group": "concrete-precast",
        "slug": "r-8104-shear-keys",
        "featured_case": "R-8104-V1",
        "guidance": (
            "Use this to draw the shear keys at the end of a precast beam, at the foot of a column or at the "
            "side of a wall. It counts the keys and checks their sizes. For the strength of the joint use the "
            "shear calculation of the joint."
        ),
        "formulas_latex": [
            r"t_{min} = 30 \text{ mm (beam end, column foot)}, \quad 20 \text{ mm (side of a wall)}",
            r"w_{min} = 3 t, \quad w_{max} = 10 t, \quad s_k = w, \quad \alpha \le 30^\circ, \quad e_k \ge 50 \text{ mm}",
            r"n_k = \left\lfloor \frac{L - 2 e_k + s_k}{w + s_k} \right\rfloor",
            r"w_b = w - 2 t \tan \alpha, \quad L_k = n_k w, \quad r_k = \frac{L_k}{L}, \quad A_k = L_k b_k",
            r"t_{rmin} = 4 \text{ mm (slabs)}, \quad 6 \text{ mm (ends of beams, columns, walls)}",
            r"A_{rmin} = 80 \%",
        ],
    },
    "mechanical/R-8105": {
        "group": "concrete-precast",
        "slug": "r-8105-keyed-joint",
        "featured_case": "R-8105-V1",
        "guidance": (
            "Use this for frames of precast prestressed beams whose ends have a key. It gives the length of "
            "the key and the U-shaped bars that pass through the column."
        ),
        "formulas_latex": [
            r"L_j = \max(0.5\, l_l + 50 \text{ mm},\; 350 \text{ mm}), \quad 400 \text{ mm with earthquake}",
            r"L_u = \max(0.5\, l_l,\; 300 \text{ mm}), \quad 350 \text{ mm with earthquake}",
            r"A_n = 0.55 A_{st} \text{ for grade 1}, \; 0.4 A_{st} \text{ for grades 2 and 3}",
            r"A_u = \frac{n \pi d^2}{4}, \quad \eta = \frac{A_n}{A_u}",
            r"l_p = 210 \text{ mm}",
        ],
    },
    "mechanical/R-8106": {
        "group": "concrete-precast",
        "slug": "r-8106-precast-seat",
        "featured_case": "R-8106-V1",
        "guidance": (
            "Use this to size the ledge, corbel or wall top that a precast floor or beam sits on. Most of the "
            "length often goes into tolerances and edges, not into bearing stress."
        ),
        "formulas_latex": [
            r"\text{dry: } f_{Rd} = 0.4 f_{cd}; \quad \text{bedded: } f_{Rd} = \min(f_{bed}, 0.85 f_{cd}); \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"a_1 = \max\left(\frac{F_{Ed}}{b_1 f_{Rd}}, a_{1,min}\right), \quad b_1 \le 600 \text{ mm without a pad}",
            r"a_{1,min}, a_2, a_3 \text{ from Tables 10.2, 10.3 and 10.4}",
            r"\Delta a_2 = \frac{l}{1200} \text{ (10 to 30 mm)}, \text{ or } \frac{l}{1200} + 5 \text{ mm (15 to 40 mm)}",
            r"\Delta a_3 = \frac{l_n}{2500}",
            r"a = a_1 + a_2 + a_3 + \sqrt{\Delta a_2^2 + \Delta a_3^2} \quad (+ 20 \text{ mm if isolated})",
            r"A_{sb} = 0.25 \frac{t}{b_1} \frac{F_{Ed}}{f_{yd}}, \quad A_{sa} = 0.25 \frac{t}{a_1} \frac{F_{Ed}}{f_{yd}}",
        ],
    },
    "mechanical/R-8107": {
        "group": "concrete-precast",
        "slug": "r-8107-precast-connection",
        "featured_case": "R-8107-V1",
        "guidance": (
            "Use this to choose where to join precast beams in an earthquake region. A joint near the point "
            "of zero moment gets a small force. A joint at the column must be stronger than the beam."
        ),
        "formulas_latex": [
            r"\text{away: } \gamma_{Rd} = 1.1 \text{ or } 1.2; \quad \text{overdesigned: } \gamma_{Rd} = 1.2 \text{ or } 1.35 \quad \text{(medium, high)}",
            r"V_1 = \frac{\gamma_{Rd} k (M_{R1} + M_{R2})}{l_{cl}} + \frac{w l_{cl}}{2}, \quad k = \min(1, k_c)",
            r"V_{Ed} = \max\left(|V_1 - w x|, |V_1 - w l_{cl} + w x|\right)",
            r"M_x = \gamma_{Rd} k M_{R1} - V_1 x + \frac{w x^2}{2}",
            r"\text{away: } M_{Ed} = \max(M_a, 0.5 \gamma_{Rd} M_{R1})",
            r"\text{overdesigned: } M_{Ed} = \max(|M_x|, M_a)",
            r"l_{cr} = h_w \text{ (medium)}, \; 1.5 h_w \text{ (high)}, \quad x_{min} = l_{cr} + \max(h_w, b_w)",
        ],
    },
    "mechanical/R-8203": {
        "group": "concrete-precast",
        "slug": "r-8203-facade-panel-loads",
        "featured_case": "R-8203-V1",
        "guidance": (
            "Use this for a precast panel that hangs in front of the frame. It gives the forces for the "
            "design of the panel and for each fixing. Take the wind pressure of the panel from GB 50009."
        ),
        "formulas_latex": [
            r"G_k = \gamma t (b_p h_p - A_o) + G_e, \quad W_k = w_k b_p h_p",
            r"F_{Ehk} = 5 \alpha_{max} G_k, \quad F_{Evk} = 0.65 F_{Ehk}",
            r"Q = \gamma_w W_k \text{ or } \gamma_E F_{Ehk} + 0.2 \gamma_w W_k, \quad q_d = \frac{Q}{b_p h_p}",
            r"V = \gamma_G G_k \text{ or } \gamma_G G_k + \gamma_{E2} F_{Evk} \text{ or } \gamma_G G_k + \gamma_E F_{Evk}",
            r"2 H_2 = \frac{\max \left| \pm Q (y_c - y_1) + V e \right|}{y_2 - y_1}",
            r"2 H_1 = \text{the rest of } Q",
            r"V_1 = \frac{V_d}{2}, \quad V_1 = V_d \text{ if one bearing carries all}",
            r"H_{1x} = \frac{\gamma_E F_{Ehk}}{2}, \quad V_{1x} = \frac{V_d}{2} + \gamma_E F_{Ehk} \frac{y_c - y_1}{s_b}",
            r"M_e = V_d e",
        ],
    },
    "mechanical/R-8204": {
        "group": "concrete-precast",
        "slug": "r-8204-sandwich-ties",
        "featured_case": "R-8204-V1",
        "guidance": (
            "Use this to see if simple pins can hold the outer layer of an insulated wall panel. The sag and "
            "the temperature often decide, not the strength."
        ),
        "formulas_latex": [
            r"G = \gamma_G \gamma_c t_o B H, \quad W = \gamma_w w_k B H",
            r"s_c = t_i + 2 e_x, \quad F_h = \frac{G (t_i + t_o)}{2 h_r}",
            r"N_t = \frac{W}{n} + \frac{F_h}{n_t}",
            r"u = \alpha_c \left|\Delta T\right| r_m",
            r"M_t = \frac{G s_c}{2 n} + \frac{6 E_t I u}{s_c^2}, \quad I = \frac{\pi d^4}{64}",
            r"V_t = \frac{G}{n} + \frac{12 E_t I u}{s_c^3}",
            r"s = \frac{G s_c^3}{12 n E_t I}",
            r"\sigma = \frac{4 N_t}{\pi d^2} + \frac{M_t d}{2 I}, \quad \eta = \frac{\sigma}{f_d}",
            r"\eta_k = \frac{F_h / n_t}{\pi^2 E_t I / s_c^2}",
            r"p_A = \frac{n \pi d^2}{4 B H}, \quad \eta_a = \frac{N_t}{N_{Rd}}",
        ],
    },
    "mechanical/R-8205": {
        "group": "concrete-precast",
        "slug": "r-8205-wall-floor-joints",
        "featured_case": "R-8205-V1",
        "guidance": (
            "Use this for buildings of precast walls and hollow core floors. It checks the wall on the floor "
            "joint, the key between two floor units and the floor as a stiff plate for wind."
        ),
        "formulas_latex": [
            r"n_w = \frac{N_{Ed}}{h f_{cd}}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{1.5}",
            r"N_1 = 0.5 h f_{cd}, \quad N_2 = 0.6 h f_{cd}",
            r"s = \min(h, 200 \text{ mm})",
            r"v_{Ed} = \frac{q_{Ed} b_e}{3}",
            r"v_j = \frac{V_j}{l_j h_j}",
            r"v_1 = 0.10 \text{ MPa (very smooth)}, \; 0.15 \text{ MPa (smooth or rough)}",
        ],
    },
    "mechanical/R-8206": {
        "group": "concrete-precast",
        "slug": "r-8206-aerated-panel",
        "featured_case": "R-8206-V1",
        "guidance": (
            "Use this for floor and roof panels of aerated concrete with bars. It checks bending, shear, "
            "cracks and sag in one step."
        ),
        "formulas_latex": [
            r"M_u = 0.75 f_c b x \left(h_0 - \frac{x}{2}\right), \quad f_c b x = f_y A_s, \quad x \le 0.5 h_0",
            r"V_u = 0.45 f_t b h_0",
            r"M = \frac{(\gamma_G g_k + \gamma_Q q_k) b l_0^2}{8}, \quad V = \frac{(\gamma_G g_k + \gamma_Q q_k) b l_0}{2}",
            r"\sigma_t = \frac{M_k}{W} \le f_{tk}, \quad M_k = \frac{(g_k + q_k) b l_0^2}{8}",
            r"B = \frac{M_k}{M_q(\theta - 1) + M_k} \cdot 0.85 E_c I_0, \quad M_q = \frac{(g_k + \psi_q q_k) b l_0^2}{8}",
            r"f = \frac{5 (g_k + q_k) b l_0^4}{384 B} \le \frac{l_0}{200}",
            r"A_{max} = \frac{0.5 h_0 f_c b}{f_y}",
        ],
    },
    "mechanical/R-8301": {
        "group": "concrete-precast",
        "slug": "r-8301-precast-lifting-loads",
        "featured_case": "R-8301-V1",
        "guidance": (
            "Use this first, before you place lifting inserts in a precast member. Thin panels often see "
            "their largest load when they leave the mould, because the mould sucks them back. The concrete is "
            "also at its youngest then."
        ),
        "formulas_latex": [
            r"G_1 = \max (k_1 G + q_s A_m, \; 1.5 G)",
            r"G_2 = k_2 G, \quad G_3 = k_3 G, \quad G_m = \max (G_1, \; G_2, \; G_3), \quad k_m = \frac{G_m}{G}",
            r"F_v = \frac{G_m}{n}, \quad F_s = \frac{F_v}{\sin \beta}, \quad F_h = \frac{F_v}{\tan \beta}",
            r"R_n = K_c F_s \le R_c, \quad K_c = 4 \text{ or } 5",
        ],
    },
    "mechanical/R-8302": {
        "group": "concrete-precast",
        "slug": "r-8302-precast-lifting-points",
        "featured_case": "R-8302-V1",
        "guidance": (
            "Use this to place the lifting points of a beam, column, wall or slab strip. With equal steel on "
            "both faces the best place makes the moments over the points and in the middle equal."
        ),
        "formulas_latex": [
            r"M_a = \frac{q a^2}{2}",
            r"\text{Two points: } M_f = q \left( \frac{l^2}{8} - \frac{l a}{2} \right), \quad F_v = \frac{q l}{2}, \quad a_b = \frac{\sqrt{2} - 1}{2} l, \quad M_b = 0.0214 q l^2",
            r"\text{Tilted: } F_g = q l \frac{l / 2 - a}{l - a}, \quad M_f = \frac{F_g^2}{2 q}, \quad F_v = q l - F_g",
            r"\text{Tilted: } a_b = \left( 1 - \frac{1}{\sqrt{2}} \right) l, \quad M_b = 0.0429 q l^2",
            r"N_h = \frac{F_v}{\tan \beta}",
        ],
    },
    "mechanical/R-8303": {
        "group": "concrete-precast",
        "slug": "r-8303-precast-handling-stress",
        "featured_case": "R-8303-V2",
        "guidance": (
            "Use this for each step of a precast member: out of the mould, on the truck, on the hook and "
            "under wet concrete. Take the strength that the concrete has on that day, not its final grade."
        ),
        "formulas_latex": [
            r"\sigma_b = \frac{N_p}{A} + \frac{N_p e_p - M_k}{W_b}",
            r"\sigma_t = \frac{N_p}{A} - \frac{N_p e_p - M_k}{W_t}",
            r"\sigma_{cc} \le 0.8 f'_{ck}",
            r"\sigma_{ct} \le f'_{tk} \text{, or } 1.2 f'_{tk} \text{ at the end of a prestressed member}",
            r"\text{With cracks: } \sigma_s = \frac{M_k}{0.87 h_0 A_s} \le 0.7 f_{yk}",
        ],
    },
    "mechanical/R-8304": {
        "group": "concrete-precast",
        "slug": "r-8304-precast-wall-braces",
        "featured_case": "R-8304-V1",
        "guidance": (
            "Use this for the braces that hold a precast wall or column before its joint is cast. Fix them at "
            "two thirds of the height, and check the anchors in the young floor with the forces given here."
        ),
        "formulas_latex": [
            r"F = \gamma_Q (w_k b H + k_s G)",
            r"N = \frac{F H}{2 h_b n \cos \alpha}, \quad R_f = F - \frac{F H}{2 h_b}",
            r"N_v = N \sin \alpha, \quad N_h = N \cos \alpha",
            r"k_h = \frac{h_b}{H} \ge \frac{1}{2}, \quad n \ge 2",
            r"\eta = \frac{N}{\varphi A f}, \quad \lambda = \frac{l_b}{i} \le 200, \quad l_b = \frac{h_b}{\sin \alpha}",
            r"M_t = \frac{F}{H} \cdot \frac{(H - h_b)^2}{2}",
        ],
    },
    "mechanical/R-8401": {
        "group": "concrete-fire",
        "slug": "r-8401-column-fire-method-a",
        "featured_case": "R-8401-V1",
        "guidance": (
            "Use this for a quick check of a column in a braced building. A larger axis distance of the bars "
            "helps most. If the result is too short, use a larger section, more cover or a lower load."
        ),
        "formulas_latex": [
            r"R = 120 \left( \frac{R_{\eta fi} + R_a + R_l + R_b + R_n}{120} \right)^{1.8} \text{ min}",
            r"R_{\eta fi} = 83 \left( 1 - \mu_{fi} \frac{1 + \omega}{0.85 / \alpha_{cc} + \omega} \right), \quad \mu_{fi} = \frac{N_{Ed}}{N_{Rd}}",
            r"R_a = 1.60 (a - 30), \quad a \le 80 \text{ mm}",
            r"R_l = 9.60 (5 - l_0), \quad l_0 \ge 2 \text{ m}",
            r"R_b = 0.09 b', \quad b' = \frac{2 b h}{b + h} \le 450 \text{ mm}",
            r"R_n = 0 \text{ for 4 bars, } 12 \text{ for more}",
            r"\omega = \frac{A_s f_{yd}}{A_c f_{cd}}, \quad f_{yd} = \frac{f_{yk}}{1.15}, \quad f_{cd} = \alpha_{cc} \frac{f_{ck}}{1.5}",
            r"\eta = \frac{R_{req}}{R}",
        ],
    },
    "mechanical/R-8404": {
        "group": "concrete-fire",
        "slug": "r-8404-strength-in-fire",
        "featured_case": "R-8404-V2",
        "guidance": (
            "Use this when you know how hot the concrete and the bars get. The temperatures come from charts, "
            "tests or a heat flow program. The stresses at a strain are for step-by-step models of a section."
        ),
        "formulas_latex": [
            r"f_{c\theta} = k_c f_{ck}, \quad f_{sy\theta} = k_s f_{yk}",
            r"k_{ct} = 1 - \frac{\theta_c - 100}{500}, \quad 0 \le k_{ct} \le 1",
            r"\varepsilon \le \varepsilon_{c1}: \; \sigma_c = \frac{3 \varepsilon f_{c\theta}}{\varepsilon_{c1} \left[ 2 + (\varepsilon / \varepsilon_{c1})^3 \right]}",
            r"\varepsilon \le \frac{f_{sp\theta}}{E_{s\theta}}: \; \sigma_s = \varepsilon E_{s\theta}",
            r"\varepsilon \le 0.02: \; \sigma_s = f_{sp\theta} - c + \frac{b}{a} \sqrt{a^2 - (0.02 - \varepsilon)^2}",
            r"0.02 \le \varepsilon \le 0.15: \; \sigma_s = f_{sy\theta}",
        ],
    },
    "mechanical/R-8405": {
        "group": "concrete-fire",
        "slug": "r-8405-concrete-thermal-properties",
        "featured_case": "R-8405-V1",
        "guidance": (
            "Use this for the input of a heat flow program or for a hand check of its material data. The "
            "moisture gives the specific heat a high peak just above 100 °C."
        ),
        "formulas_latex": [
            r"c_p = 900, \quad 900 + (\theta - 100), \quad 1000 + \frac{\theta - 200}{2}, \quad 1100 \; \frac{\text{J}}{\text{kg K}}",
            r"c_{p,peak} = 900, \; 1470, \; 2020 \quad \text{at } u = 0, \; 1.5, \; 3 \, \%",
            r"\frac{\rho_\theta}{\rho} = 1, \; 0.98, \; 0.95, \; 0.88 \quad \text{at } 115, \; 200, \; 400, \; 1200 \text{ °C}",
            r"\lambda_{low} = 1.36 - 0.136 \frac{\theta}{100} + 0.0057 \left( \frac{\theta}{100} \right)^2",
            r"\lambda_{up} = 2 - 0.2451 \frac{\theta}{100} + 0.0107 \left( \frac{\theta}{100} \right)^2",
            r"\text{Siliceous: } \varepsilon_{c\theta} = -1.8 \cdot 10^{-4} + 9 \cdot 10^{-6} \theta + 2.3 \cdot 10^{-11} \theta^3 \le 0.014",
            r"\text{Calcareous: } \varepsilon_{c\theta} = -1.2 \cdot 10^{-4} + 6 \cdot 10^{-6} \theta + 1.4 \cdot 10^{-11} \theta^3 \le 0.012",
            r"\text{Bars: } \varepsilon_{s\theta} = -2.416 \cdot 10^{-4} + 1.2 \cdot 10^{-5} \theta + 0.4 \cdot 10^{-8} \theta^2",
            r"\text{Tendons: } \varepsilon_{p\theta} = -2.016 \cdot 10^{-4} + 10^{-5} \theta + 0.4 \cdot 10^{-8} \theta^2",
            r"c_v = c_p \rho_\theta, \quad a_\theta = \frac{\lambda_{low}}{c_v}",
        ],
    },
    "mechanical/R-8406": {
        "group": "concrete-fire",
        "slug": "r-8406-isotherm-500",
        "featured_case": "R-8406-V1",
        "guidance": (
            "Use this for beams and slabs in the standard fire. Read the depth of the 500 °C line and the "
            "temperature of the bars from charts or a heat flow program. If the bars have different "
            "temperatures, enter the mean of their strength factors as one temperature."
        ),
        "formulas_latex": [
            r"\text{Fire on the tensile side: } b_{fi} = b - 2 a_{500}, \quad d_{fi} = d",
            r"\text{Fire on the pressed side: } b_{fi} = b - 2 a_{500}, \quad d_{fi} = d - a_{500}",
            r"\text{Slab from below: } b_{fi} = b, \quad d_{fi} = d",
            r"f_{sd} = k_s f_{yk}",
            r"0.8 x b_{fi} f_{ck} = A_s f_{sd}, \quad x \le \frac{0.0035 \, d_{fi}}{0.0035 + f_{sd} / E_{s\theta}}",
            r"M_{Rd} = 0.8 x b_{fi} f_{ck} z, \quad z = d_{fi} - 0.4 x",
            r"\eta = \frac{M_{Ed}}{M_{Rd}}",
        ],
    },
    "mechanical/R-8407": {
        "group": "concrete-fire",
        "slug": "r-8407-fire-zone-method",
        "featured_case": "R-8407-V1",
        "guidance": (
            "Use this when you know the temperatures inside a beam, wall or column in a fire. It takes the "
            "damaged outer concrete away and works with the smaller section that is left."
        ),
        "formulas_latex": [
            r"w = \frac{b}{2} \text{ (two hot sides)}, \quad w = b \text{ (one)}",
            r"k_c (\theta) = \frac{f_{c\theta}}{f_{ck}}",
            r"k_{cm} = \frac{1 - 0.2 / n}{n} \sum_{i=1}^{n} k_c (\theta_i)",
            r"a_z = w \left( 1 - \frac{k_{cm}}{k_{cM}} \right) \;\; \text{or} \;\; w \left[ 1 - \left( \frac{k_{cm}}{k_{cM}} \right)^{1.3} \right] \text{ (columns, walls)}",
            r"b_r = b - 2 a_z, \quad f_{cM} = k_{cM} f_{ck}",
            r"x_b = \frac{A_s k_s f_{yk}}{b_r f_{cM}}, \quad M_R = A_s k_s f_{yk} \left( d - \frac{x_b}{2} \right)",
            r"N_c = b_r h_r f_{cM}, \quad h_r = h - 2 a_z",
        ],
    },
    "mechanical/R-8409": {
        "group": "concrete-fire",
        "slug": "r-8409-simple-fire-check",
        "featured_case": "R-8409-V1",
        "guidance": (
            "Use this when the bars of a beam or slab have less cover than the fire tables ask for. It shows "
            "if the cooler bars over the supports, or spare bars in the span, make up for it."
        ),
        "formulas_latex": [
            r"M_{fi} = \frac{w_{fi} l^2}{8}",
            r"k_s = 1.0 \; (350\,^\circ\text{C}), \; 0.6 \; (500\,^\circ\text{C}), \; 0.1 \; (700\,^\circ\text{C}), \; 0 \; (1200\,^\circ\text{C})",
            r"M_{Rs} = \frac{\gamma_s}{\gamma_{sfi}} k_s M_{Ed} \min (r_s, \; 1.3)",
            r"M_{R1} = \frac{\gamma_s}{\gamma_{sfi}} M_1 \min (r_1, \; 1.3) \frac{d - a}{d}",
            r"w_R = \frac{2}{l^2} \left( \sqrt{M_{Rs} + M_{R1}} + \sqrt{M_{Rs} + M_{R2}} \right)^2",
            r"r_l = \frac{\gamma_s}{\gamma_{sfi}} \frac{\gamma_{cfi}}{\gamma_c}",
        ],
    },
    "mechanical/R-8410": {
        "group": "concrete-fire",
        "slug": "r-8410-fire-shear",
        "featured_case": "R-8410-V1",
        "guidance": (
            "Use this when a fire design by R-8406 or R-8407 covers bending, and you also want to know what "
            "the hot links can carry."
        ),
        "formulas_latex": [
            r"k_c(\theta_M), \; k_s(\theta_P) \text{ from Tables 3.1 and 3.2a}",
            r"k_{ct} = 1 - \frac{\theta - 100}{500} \le 1",
            r"z = 0.9 d, \quad \nu = 0.6 \left(1 - \frac{f_{ck}}{250}\right)",
            r"V_{Rmax} = \frac{b_{fi} z \nu k_c f_{ck}}{\cot\theta + \tan\theta}",
            r"V_{Rs} = \frac{A_{sw}}{s} z k_s f_{yk} \cot\theta, \quad V_R = \min(V_{Rs}, V_{Rmax})",
            r"V_{Rc} = k_{ct} \max\left[0.18 k (\rho_l f_{ck})^{1/3}, 0.035 k^{1.5} \sqrt{f_{ck}}\right] b_{fi} d, \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"T_R = \min\left(\frac{2 \nu k_c f_{ck} A_k t_{ef}}{\cot\theta + \tan\theta}, 2 A_k \frac{A_{st}}{s} k_s f_{yk} \cot\theta\right)",
            r"\eta = \max\left(\frac{V_{fi}}{V_R}, \frac{T_{fi}}{T_{Rmax}} + \frac{V_{fi}}{V_{Rmax}}, \frac{T_{fi}}{T_{Rs}} + \frac{V_{fi}}{V_{Rs}}\right)",
            r"f_b = 2.25 \eta_1 \eta_2 k_{ct}(\theta_b) \cdot 0.7 f_{ctm}, \quad l_b = \frac{\varphi}{4} \frac{\sigma_s}{f_b}",
        ],
    },
    "mechanical/R-8413": {
        "group": "concrete-fire",
        "slug": "r-8413-fire-spalling",
        "featured_case": "R-8413-V1",
        "guidance": (
            "Use this for concrete that stays damp, such as in garages, tunnels and new buildings. It shows "
            "how much strength is left if the fire blows the cover off one bar."
        ),
        "formulas_latex": [
            r"\eta_u = \frac{u}{k_u}",
            r"a \ge 70 \text{ mm: } s_m = 100 \text{ mm}, \; \varphi_m = 4 \text{ mm}",
            r"M = F \left(d - \frac{F}{2 b f_{ck}}\right)",
            r"M_0: \; F = n A_1 k_s(\theta_s) f_{yk}",
            r"M_1: \; F = A_1 f_{yk} \left[(n - 1) k_s(\theta_s) + k_s(\theta_1)\right]",
            r"r_M = \frac{M_1}{M_0}, \quad \eta = \frac{M_{fi}}{M_1}",
        ],
    },
    "mechanical/R-8501": {
        "group": "concrete-strengthening",
        "slug": "r-8501-enlarged-beam-bending",
        "featured_case": "R-8501-V1",
        "guidance": (
            "Use this when an old beam or slab may become deeper. The new bars start without stress while the "
            "old bars already carry the load of that day. Take as much load off as you can before the work."
        ),
        "formulas_latex": [
            r"f_{c0} b x = \sigma_{s0} A_{s0} + 0.9 f_y A_s - f_{y0} A_{s2}",
            r"M_u = 0.9 f_y A_s \left( h_0 - \frac{x}{2} \right) + \sigma_{s0} A_{s0} \left( h_{01} - \frac{x}{2} \right) + f_{y0} A_{s2} \left( \frac{x}{2} - a_2 \right)",
            r"\sigma_{s0} = \left( \frac{0.8 h_{01}}{x} - 1 \right) 0.0033 E_{s0} \le f_{y0}",
            r"\xi_b = \frac{0.8}{1 + \frac{0.9 f_y}{0.0033 E_s} + \frac{\varepsilon_{s1}}{0.0033}}, \quad x \le \xi_b h_0",
            r"\varepsilon_{s1} = \left( 1.6 \frac{h_0}{h_{01}} - 0.6 \right) \varepsilon_{s0}, \quad \varepsilon_{s0} = \frac{M_{0k}}{0.85 h_{01} A_{s0} E_{s0}}",
        ],
    },
    "mechanical/R-8502": {
        "group": "concrete-strengthening",
        "slug": "r-8502-enlarged-beam-shear",
        "featured_case": "R-8502-V1",
        "guidance": (
            "Use this when a beam gets a new layer below or a jacket, and its shear strength must grow too. "
            "If the section governs, more stirrups do not help and the jacket must be thicker."
        ),
        "formulas_latex": [
            r"V_{cs} = \alpha_{cv} (f_{t0} b h_{01} + 0.7 f_t A_c) + f_{yv0} \frac{A_{sv0}}{s_0} h_0, \quad A_c = b (h_0 - h_{01}) \quad \text{(tension layer)}",
            r"V_{cs} = \alpha_{cv} (f_{t0} b h_{01} + 0.7 f_t A_c) + V_s + f_{yv0} \frac{A_{sv0}}{s_0} h_{01}, \quad A_c = b_1 h_0 - b h_{01} \quad \text{(jacket)}",
            r"V_s = 0.9 f_{yv} \frac{A_{sv}}{s} h_0",
            r"\alpha_{cv} = 0.7 \;\; \text{or} \;\; \frac{1.75}{\lambda + 1}, \quad 1.5 \le \lambda \le 3",
            r"V_{max} = k \min (f_{c0}, \; f_c) b_1 h_0, \quad 0.20 \le k \le 0.25",
            r"V_u = \min (V_{cs}, \; V_{max}), \quad g = \frac{V_u}{V_{u0}} - 1",
        ],
    },
    "mechanical/R-8503": {
        "group": "concrete-strengthening",
        "slug": "r-8503-jacketed-column",
        "featured_case": "R-8503-V2",
        "guidance": (
            "Use this for a column that gets a new ring of concrete and bars. It checks the axial force alone "
            "and the axial force with a moment. A jacket also makes the column stiffer, so work out the "
            "forces of the frame again."
        ),
        "formulas_latex": [
            r"N_u = 0.9 \varphi \left[ f_{c0} b_0 h_1 + 2 f_{y0} A_{s0} + 0.8 \left( f_c (b h - b_0 h_1) + 2 f_y A_s \right) \right]",
            r"N = \alpha_1 f_{cc} b x + \sigma_2 A_s + \sigma_{20} A_{s0} - \sigma_s A_s - \sigma_{s0} A_{s0}, \quad f_{cc} = \frac{f_{c0} + 0.9 f_c}{2}",
            r"N e \le \alpha_1 f_{cc} b x \left( h_0 - \frac{x}{2} \right) + \sigma_2 A_s (h_0 - a_s) + \sigma_{20} A_{s0} (h_0 - a_{s0}) - \sigma_{s0} A_{s0} (a_{s0} - a_s)",
            r"\sigma_s = \left( \frac{0.8 h_0}{x} - 1 \right) 0.0033 E_s \le f_y, \quad \sigma_{s0} = \left( \frac{0.8 h_{01}}{x} - 1 \right) 0.0033 E_{s0} \le f_{y0}",
            r"\sigma_2 = 0.0033 E_s \left( 1 - \frac{0.8 a_s}{x} \right) \le 0.9 f_y, \quad \sigma_{20} = 0.0033 E_{s0} \left( 1 - \frac{0.8 a_{s0}}{x} \right) \le f_{y0}",
            r"e = \frac{M_d}{N} + e_a + \frac{h}{2} - a_s, \quad e_a = \max \left( 20 \text{ mm}, \; \frac{h}{30} \right), \quad M_d = 1.2 M",
            r"h_{01} = h_1 - a_{s0} + \frac{h - h_1}{2}",
        ],
    },
    "mechanical/R-8504": {
        "group": "concrete-strengthening",
        "slug": "r-8504-replaced-concrete",
        "featured_case": "R-8504-V1",
        "guidance": (
            "Use this when tests show weak concrete in the compression zone and new concrete takes its place. "
            "The load must be propped away while the old concrete is cut out."
        ),
        "formulas_latex": [
            r"\text{beam: } f_c b h_n + f_{c0} b (x_n - h_n) = f_{y0} A_{s0} - f_{y0} A_{s2}",
            r"M_u = f_c b h_n \left(h_0 - \frac{h_n}{2}\right) + f_{c0} b (x_n - h_n)\left(h_0 - \frac{x_n + h_n}{2}\right) + f_{y0} A_{s2} (h_0 - a_2)",
            r"h_n \ge x_n: \text{ the new concrete alone carries the push } f_c b x_n",
            r"N_c = 0.9 \varphi \left(f_{c0} b (h - h_n) + \alpha_c f_c b h_n + f_{y0}(A_{s0} + A_{s2})\right), \quad \alpha_c = 0.8, \; 1 \text{ with props}",
            r"N_e = f_c b h_n + f_{c0} b (x_n - h_n) + f_{y0} A_{s2} - \sigma_{s0} A_{s0}, \quad N_e e = M_u, \quad e = e_i + \frac{h}{2} - (h - h_0)",
            r"e_i = \frac{M}{N} + \max\left(20 \text{ mm},\; \frac{h}{30}\right)",
            r"\sigma_{s0} = 0.0033 E_s \left(\frac{0.8 h_0}{x_n} - 1\right), \quad -f_{y0} \le \sigma_{s0} \le f_{y0}",
            r"N_u = \min(N_c,\; N_e)",
        ],
    },
    "mechanical/R-8505": {
        "group": "concrete-strengthening",
        "slug": "r-8505-angle-jacketed-column",
        "featured_case": "R-8505-V1",
        "guidance": (
            "Use this when a column needs much more strength but may hardly grow in size. Enter a moment too "
            "if the force does not act in the middle. The angles must run through the floors."
        ),
        "formulas_latex": [
            r"N_c = 0.9 \varphi (\psi_{sc} f_{c0} b h + 2 f_{y0} A_{s0} + 2 \alpha_a f_a A_a)",
            r"\psi_{sc} = 1.1 \text{ for } \frac{h}{b} \le 1.5 \text{ and } h \le 600 \text{ mm, otherwise } 1",
            r"N_e = f_{c0} b x + f_{y0} A_{s0} - \sigma_{s0} A_{s0} + \alpha_a f_a A_a - \sigma_a A_a",
            r"N_e e = f_{c0} b x \left( h_0 - \frac{x}{2} \right) + f_{y0} A_{s0} (h_0 - a_{s0}) - \sigma_{s0} A_{s0} (a_{s0} - a_a) + \alpha_a f_a A_a (h_0 - a_a)",
            r"\sigma_{s0} = 0.0033 E_s \left( \frac{0.8 (h - a_{s0})}{x} - 1 \right), \quad \sigma_a = 0.0033 E_a \left( \frac{0.8 h_0}{x} - 1 \right)",
            r"e = e_i + \frac{h}{2} - a_a, \quad e_i = \psi \frac{M}{N} + e_a",
            r"N_u = \min (N_c, \; N_e)",
        ],
    },
    "mechanical/R-8506": {
        "group": "concrete-strengthening",
        "slug": "r-8506-added-support",
        "featured_case": "R-8506-V1",
        "guidance": (
            "Use this when an old beam gets a new column, wall or strut under it. It gives the force on the "
            "prop and the new moments of the beam."
        ),
        "formulas_latex": [
            r"R = P + \frac{\Delta_q}{\delta + \dfrac{1}{k}}, \quad \frac{1}{k} = 0 \text{ for a rigid prop}",
            r"\delta = \frac{a^2 (l_0 - a)^2}{3 B l_0}",
            r"\Delta_q = \frac{q_2 a (l_0^3 - 2 l_0 a^2 + a^3)}{24 B}",
            r"R_l = \frac{(q_1 + q_2) l_0}{2} - \frac{R (l_0 - a)}{l_0}, \quad R_r = \frac{(q_1 + q_2) l_0}{2} - \frac{R a}{l_0}",
            r"M_p = R_l a - \frac{(q_1 + q_2) a^2}{2}",
            r"M_s = \frac{R_l^2}{2 (q_1 + q_2)}, \text{ the same with } R_r, \text{ or } M_p, \text{ the largest}",
            r"M_h = \max\left(-M_p,\; -\left(\frac{q_1 a (l_0 - a)}{2} - \frac{P a (l_0 - a)}{l_0}\right)\right)",
            r"\frac{1}{k_n} = \frac{\Delta_q}{R_n - P} - \delta",
            r"M_0 = \frac{(q_1 + q_2) l_0^2}{8}",
        ],
    },
    "mechanical/R-8507": {
        "group": "concrete-strengthening",
        "slug": "r-8507-wire-rope-mesh",
        "featured_case": "R-8507-V1",
        "guidance": (
            "Use this for a beam that gets a thin layer of polymer mortar with wire ropes in it. The ropes "
            "help in bending, and with links also in shear."
        ),
        "formulas_latex": [
            r"f_{c0} b x = f_{y0} A_{s0} + \eta_{r1} \psi_{rw} f_{rw} A_{rw} - f_{y0} A_{s2}",
            r"M_s = f_{c0} b x \left(h - \frac{x}{2}\right) + f_{y0} A_{s2} (h - a_2) - f_{y0} A_{s0} (h - h_0)",
            r"\psi_{rw} = \frac{0.8 \cdot 0.0033\, h / x - 0.0033 - \varepsilon_{rw0}}{f_{rw} / E_{rw}} \le 1",
            r"\varepsilon_{rw0} = \frac{\alpha_{rw} M_{0k}}{E_s A_{s0} h_0}, \quad \alpha_{rw} \text{ from table 13.2.4}",
            r"x \le x_b = 0.85\, \xi_b h_0, \quad M_u = \min(M_s,\; 1.3 M_{u0})",
            r"V_{br} = \psi_{vb} k_V f_{rw} A_{rwv} \frac{h_{rw}}{s_{rw}}, \quad k_V = 0.5, \; 0.25 \text{ for frame beams and cantilevers}",
            r"\psi_{vb} = 1.00,\; 0.80 \text{ for even load or } \lambda \ge 3; \quad 0.65,\; 0.50 \text{ for } \lambda \le 1.5",
            r"V_u = \min(V_{b0} + V_{br},\; V_{max}), \quad V_{max} = k f_{c0} b h_0, \quad k = 0.25 \text{ for } \frac{h_0}{b} \le 4, \; 0.20 \text{ from 6 on}",
            r"\sigma_p = 0.3 f_{rw}",
        ],
    },
    "mechanical/R-8508": {
        "group": "concrete-strengthening",
        "slug": "r-8508-glued-in-bars",
        "featured_case": "R-8508-V1",
        "guidance": (
            "Use this to find how deep a hole must be so that a glued-in bar reaches its full strength in "
            "strengthening work. Keep the bars well apart and away from the edges, because then the adhesive "
            "counts more."
        ),
        "formulas_latex": [
            r"l_d = \psi_N \psi_{ae} l_s, \quad \psi_N = \psi_{br} \psi_w \psi_T, \quad n_d = \frac{l_d}{d}",
            r"l_s = \frac{0.2 \alpha_{spt} d f_y}{f_{bd}}",
            r"N_t = f_y \frac{\pi d^2}{4}",
            r"\psi_{br} = 1.5 \text{ (cantilever)}, \; 1.15 \text{ (important)}, \; 1 \text{ (other)}",
            r"\psi_{ae} = 1.1 \text{ or } 1.25 \text{ up to C30}, \; 1 \text{ above}",
            r"l_1 = \max (0.3 l_s, \; 10 d, \; 100 \text{ mm}), \quad l_2 = \max (0.6 l_s, \; 10 d, \; 100 \text{ mm})",
        ],
    },
    "mechanical/R-8601": {
        "group": "concrete-strengthening",
        "slug": "r-8601-glued-plate-bending",
        "featured_case": "R-8601-V2",
        "guidance": (
            "Use this when a beam needs more bending strength but must keep its size. The plate only helps "
            "with load that comes after it is glued on. Keep it dry and protect it from fire, because the "
            "glue gets soft when it is hot."
        ),
        "formulas_latex": [
            r"f_{c0} b x = \psi_{sp} f_{sp} A_{sp} + f_{y0} A_{s0} - f_{y0} A_{s2} - f_{sp} A_{sp2}, \quad A_{sp} = b_{sp} t_{sp}",
            r"M_s = f_{c0} b x \left( h - \frac{x}{2} \right) + f_{y0} A_{s2} (h - a_2) + f_{sp} A_{sp2} h - f_{y0} A_{s0} (h - h_0)",
            r"\psi_{sp} = \frac{0.8 \cdot 0.0033 h / x - 0.0033 - \varepsilon_{sp,0}}{f_{sp} / E_{sp}} \le 1",
            r"\varepsilon_{sp,0} = \frac{\alpha_{sp} M_{0k}}{E_s A_{s0} h_0}",
            r"x \le x_b = 0.85 \xi_b h_0",
            r"M_u = \min (M_s, \; M_{max}), \quad M_{max} = 1.4 M_{u0}",
            r"l_{sp} = \frac{f_{sp} t_{sp}}{f_{bd}} + 200 \text{ mm}, \quad f_{bd} = 0.5 f_{t0}",
        ],
    },
    "mechanical/R-8602": {
        "group": "concrete-strengthening",
        "slug": "r-8602-external-tendons",
        "featured_case": "R-8602-V1",
        "guidance": (
            "Use this when a beam must carry more and its deflection should shrink too. First find the "
            "tendons that the moment needs, then enter your choice to check it. For steel ties fill in their "
            "strength as well."
        ),
        "formulas_latex": [
            r"M = f_{c0} b x \left( h_p - \frac{x}{2} \right) + f_{y0} A_{s2} (h_p - a_2) - f_{y0} A_{s0} (h_p - h_0)",
            r"A_{pn} = \frac{f_{c0} b x - f_{y0} A_{s0} + f_{y0} A_{s2}}{\sigma_p}",
            r"2 a_2 \le x \le x_b = 0.85 \xi_b h_0",
            r"V_{bp} = 0.8 \sigma_p A_p \sin \alpha",
            r"A_g = \frac{M - M_{u0}}{0.8 f_{py} h_p}",
            r"\sigma_t = \sigma_p + \frac{\Delta N}{A_p} < 0.8 f_{py}",
            r"\Delta H \le \frac{L_2}{2} \sqrt{\frac{2 \sigma_p}{E_s}}",
        ],
    },
    "mechanical/R-8603": {
        "group": "concrete-strengthening",
        "slug": "r-8603-prestressed-struts",
        "featured_case": "R-8603-V1",
        "guidance": (
            "Use this when an old column needs help at once and its load cannot be taken off. The pressed "
            "struts take their share from the first day."
        ),
        "formulas_latex": [
            r"N_0 = 0.9 \varphi (f_{c0} b h + f_{y0} A_{s0}), \quad N_1 = N - N_0",
            r"A_n = \max\left(\frac{N_1}{\varphi \cdot 0.9 f_{py}},\; \frac{N_1}{0.9 \varphi \cdot 0.75 f_{py}}\right)",
            r"N_u = 0.9 \varphi (f_{c0} b h + f_{y0} A_{s0} + 0.75 f_{py} A_p)",
            r"\sigma_{max} = \varphi_1 \cdot 0.75 f_{py}, \quad \sigma_u = \sigma_p \text{ or } \sigma_{max}",
            r"\Delta L = \frac{L \sigma_u}{0.9 E_a} + a_1",
            r"\Delta H = \frac{L}{2}\sqrt{\frac{2.2 \sigma_u}{E_a}} + a_2",
        ],
    },
    "mechanical/R-8604": {
        "group": "concrete-strengthening",
        "slug": "r-8604-glued-steel-strip-shear",
        "featured_case": "R-8604-V1",
        "guidance": (
            "Use this when a beam is too weak in shear and steel strips are glued to its sides. Closed strips "
            "with anchors work best. If the section itself is too small, make it larger first."
        ),
        "formulas_latex": [
            r"V_u = \min (V_{b0} + V_{sp}, \; V_{max})",
            r"V_{sp} = \frac{\psi_{vb} f_{sp} A_{sp} h_{sp}}{s_{sp}}, \quad A_{sp} = 2 b_{sp} t_{sp}",
            r"\psi_{vb} = 1.00, \, 0.92, \, 0.85 \; (\lambda \ge 3); \quad 0.68, \, 0.63, \, 0.58 \; (\lambda \le 1.5)",
            r"V_{max} = k f_{c0} b h_0, \quad 0.20 \le k \le 0.25",
            r"s_n = \frac{\psi_{vb} f_{sp} A_{sp} h_{sp}}{V - V_{b0}}",
        ],
    },
    "mechanical/R-8605": {
        "group": "concrete-strengthening",
        "slug": "r-8605-plate-column-tension",
        "featured_case": "R-8605-V1",
        "guidance": (
            "Use this for a column that bends so much that one side is pulled, or for a tie. The glued plate "
            "works with the old bars on the pulled side."
        ),
        "formulas_latex": [
            r"\text{column: } N_u = f_{c0} b x + f_{y0} A_{s2} - f_{y0} A_{s0} - T_{sp}, \quad T_{sp} = f_{sp} A_{sp}",
            r"N_u e = f_{c0} b x \left(h_0 - \frac{x}{2}\right) + f_{y0} A_{s2} (h_0 - a_2) + T_{sp} (h - h_0)",
            r"e = e_i + \frac{h}{2} - a, \quad e_i = \frac{M}{N} + \max\left(20 \text{ mm},\; \frac{h}{30}\right)",
            r"a = \frac{f_{y0} A_{s0} (h - h_0)}{f_{y0} A_{s0} + T_{sp}}",
            r"x \le x_b = \xi_b h_0",
            r"x < 2 a_2: \; N_u \left(e_i - \frac{h}{2} + a_2\right) = f_{y0} A_{s0} (h_0 - a_2) + T_{sp} (h - a_2)",
            r"\text{tie: } N_u = f_{y0} A_{s0} + T_{sp}, \quad A_n = \frac{N - f_{y0} A_{s0}}{f_{sp}}",
        ],
    },
    "mechanical/R-8606": {
        "group": "concrete-strengthening",
        "slug": "r-8606-fibre-sheet-bending",
        "featured_case": "R-8606-V2",
        "guidance": (
            "Use this when a beam or slab needs somewhat more bending strength and no extra weight. Fibre "
            "reaches its strength only at a large strain. With much steel or a load that stays on, only a "
            "part of it is used."
        ),
        "formulas_latex": [
            r"f_{c0} b x = \psi_f f_f k_m A_f + f_{y0} A_{s0} - f_{y0} A_{s2}, \quad A_f = n_f t_f b_f",
            r"M_s = f_{c0} b x \left( h - \frac{x}{2} \right) + f_{y0} A_{s2} (h - a_2) - f_{y0} A_{s0} (h - h_0)",
            r"\psi_f = \frac{0.8 \cdot 0.0033 h / x - 0.0033 - \varepsilon_{f0}}{\varepsilon_f} \le 1",
            r"\text{Sheets: } k_m = 1.16 - \frac{n_f E_f t_f}{308000} \le 0.90, \quad \text{strips: } k_m = 1",
            r"\varepsilon_{f0} = \frac{\alpha_f M_{0k}}{E_s A_{s0} h_0}",
            r"x \le x_b = 0.85 \xi_b h_0",
            r"M_u = \min (M_s, \; M_{max}), \quad M_{max} = 1.4 M_{u0}",
            r"l_c = \frac{f_f A_f}{f_{f,v} b_f} + 200 \text{ mm}, \quad f_{f,v} = 0.4 f_{t0}",
        ],
    },
    "mechanical/R-8607": {
        "group": "concrete-strengthening",
        "slug": "r-8607-fibre-strip-shear",
        "featured_case": "R-8607-V1",
        "guidance": (
            "Use this when the shear strength of an old beam is too low, or when new bending strength would "
            "make shear the weak point. A closed ring works best. A U needs good anchors at its top ends."
        ),
        "formulas_latex": [
            r"V_u = \min (V_{b0} + V_{bf}, \; V_{max})",
            r"V_{bf} = \psi_{vb} f_f A_f \frac{h_f}{s_f}, \quad A_f = 2 n_f b_f t_f",
            r"f_f = 0.56 f_{f0} \text{, or } 0.28 f_{f0} \text{ for frame beams and cantilevers}",
            r"V_{max} = k f_{c0} b h_0, \quad k = 0.25 \text{ for } \frac{h_w}{b} \le 4, \quad 0.20 \text{ for } \frac{h_w}{b} \ge 6",
            r"\psi_{vb} = 0.50 \text{ to } 1.00",
        ],
    },
    "mechanical/R-8608": {
        "group": "concrete-strengthening",
        "slug": "r-8608-fibre-wrapped-column",
        "featured_case": "R-8608-V1",
        "guidance": (
            "Use this for columns that get a jacket of carbon fibre. Round columns gain most. Add the shear "
            "force or the old stirrup ratio if the column must also resist shear or an earthquake better."
        ),
        "formulas_latex": [
            r"N_u = 0.9 \left[ (f_{c0} + 4 \sigma_l) A_{cor} + f_{y0} A_{s0} \right]",
            r"\sigma_l = 0.5 k_c \rho_f E_f \varepsilon_{fe}, \quad \varepsilon_{fe} = 0.0035 \text{ or } 0.0045",
            r"k_c = 0.95, \quad \rho_f = \frac{4 n_f t_f}{b}, \quad A_{cor} = \frac{\pi b^2}{4} \quad \text{(round)}",
            r"k_c = 1 - \frac{(b - 2 r)^2 + (h - 2 r)^2}{3 A_{cor} (1 - \rho_s)}, \quad \rho_f = \frac{2 n_f t_f (b + h)}{A_{cor}}, \quad A_{cor} = b h - (4 - \pi) r^2",
            r"V_u = V_{c0} + V_{cf}, \quad V_{cf} = \psi_{vc} \cdot 0.5 f_{f0} \cdot 2 n_f t_f \frac{b_f}{s_f} h",
            r"\psi_{vc} = \psi_{vc} (n, \lambda_c), \quad n = \frac{N}{f_{c0} A}",
            r"\rho_v = \rho_{v0} + \rho_{vf}, \quad \rho_{vf} = \frac{k \rho_f b_f f_{f0}}{s_f f_{yv0}}",
        ],
    },
    "mechanical/R-8609": {
        "group": "concrete-strengthening",
        "slug": "r-8609-prestressed-fibre-plate",
        "featured_case": "R-8609-V1",
        "guidance": (
            "Use this for a beam that gets a carbon fibre plate that is stretched before it is fixed. It "
            "gives the lost prestress and the new bending strength."
        ),
        "formulas_latex": [
            r"\sigma_{l1} = \frac{a}{l} E_f, \quad a = 2 \text{ mm for flat and } 1 \text{ mm for wave clamps}",
            r"\sigma_{l2} = 0.022\, \sigma_{con}",
            r"\sigma_{l3} = \frac{55 + 300\, \sigma_{pc} / f_{cu}}{1 + 15 \rho}, \quad \rho = \frac{b_f t_f E_f / E_s + A_{s0}}{b h_0}",
            r"\sigma_{pc} = \frac{4 b_f t_f (\sigma_{con} - \sigma_{l1})}{b h}",
            r"\sigma_{l4} = \Delta T \cdot 9 \cdot 10^{-6} E_f",
            r"\sigma_l = \sigma_{l1} + \sigma_{l2} + \sigma_{l3} + \sigma_{l4}, \quad \sigma_{pe} = \sigma_{con} - \sigma_l",
            r"f_{c0} b x = \sigma_f b_f t_f + f_{y0} A_{s0} - f_{y0} A_{s2}",
            r"M_u = f_{c0} b x \left(h - \frac{x}{2}\right) + f_{y0} A_{s2} (h - a_2) - f_{y0} A_{s0} (h - h_0)",
            r"\sigma_f = \sigma_{pe} + 0.0033 E_f \left(\frac{0.8 h}{x} - 1\right) \le f_f",
            r"x \le x_b = 0.85\, \xi_b h_0, \quad g = \frac{M_u}{M_{u0}} - 1",
        ],
    },
    "mechanical/R-8610": {
        "group": "concrete-strengthening",
        "slug": "r-8610-wire-wrapped-column",
        "featured_case": "R-8610-V1",
        "guidance": (
            "Use this for a column that has too few stirrups. Wire wound tightly around it counts as extra stirrups."
        ),
        "formulas_latex": [
            r"\rho_v = \rho_{ve} + \rho_{vs}",
            r"\rho_{vs} = \psi_{vs}\, \frac{A_{ss} l_{ss}}{s_s A_{cor}} \cdot \frac{f_{ys}}{f_{yv}}",
            r"\psi_{vs} = 0.75 \text{ round}, \; 0.55 \text{ square}, \; 0.35 \text{ rectangular}",
            r"A_{cor} = b h - (4 - \pi) r^2, \; l_{ss} = 2(b + h) - (8 - 2\pi) r; \quad \text{round: } A_{cor} = \frac{\pi b^2}{4}, \; l_{ss} = \pi b",
            r"s_n = \psi_{vs}\, \frac{A_{ss} l_{ss}}{(\rho_n - \rho_{ve}) A_{cor}} \cdot \frac{f_{ys}}{f_{yv}}",
            r"\eta = \frac{\rho_n}{\rho_v}",
        ],
    },
    "mechanical/R-8702": {
        "group": "concrete-seismic",
        "slug": "r-8702-storey-seismic-index",
        "featured_case": "R-8702-V1",
        "guidance": (
            "Use this for a quick check of an old frame building for earthquakes, one storey at a time. An "
            "index of at least 1 passes the second level of the check. Find the elastic shear force of the "
            "storey first."
        ),
        "formulas_latex": [
            r"\beta = \psi_1 \psi_2 \xi_y, \quad \xi_y = \frac{V_y}{V_e}, \quad V_n = \frac{V_e}{\psi_1 \psi_2}",
            r"\psi_1 = (1.4, \; 1.25, \; 1.0 \text{ or } 0.8) \psi_d",
            r"V_y = n_c V_{cy} + 0.7 V_{my} + 0.7 V_{wy}",
            r"V_{cy} = \min (V_{cm}, V_{cv}), \quad V_{cm} = \frac{2 M_u}{H_n}",
            r"V_{cv} = \frac{0.16 f_{ck} b h_0}{\lambda + 1.5} + \frac{f_{yvk} A_{sv} h_0}{s} + 0.056 N, \quad \lambda = \frac{H_n}{2 h_0}, \quad N \le 0.3 f_{ck} b h",
            r"M_u = f_{yk} A_s (h_0 - a_s) + 0.5 N h \left( 1 - \frac{N}{f_{cmk} b h} \right), \quad N \le \xi_{bk} f_{cmk} b h_0",
            r"\text{else } M_u = f_{yk} A_s (h_0 - a_s) + \xi (1 - 0.5 \xi) f_{cmk} b h_0^2 - N (0.5 h - a_s)",
            r"\xi = \frac{(\xi_{bk} - 0.8) N - \xi_{bk} f_{yk} A_s}{(\xi_{bk} - 0.8) f_{cmk} b h_0 - f_{yk} A_s}",
            r"\xi_{bk} = 0.60 \text{ (HPB235)}, \quad 0.55 \text{ (HRB335, HRB400)}",
        ],
    },
    "mechanical/R-8703": {
        "group": "concrete-strengthening",
        "slug": "r-8703-steel-cage-seismic",
        "featured_case": "R-8703-V1",
        "guidance": (
            "Use this for an old frame column that is too weak for earthquakes. The cage gives it more "
            "strength and only a little more stiffness."
        ),
        "formulas_latex": [
            r"K = K_0 + 0.5 E_a I_a",
            r"M_y = M_{y0} + 0.7 A_a f_{ay} h, \quad A_a = 2 A_1",
            r"V_y = V_{y0} + 0.7 f_{ay} \frac{A_v}{s} h, \quad A_v = 2 b_v t_v",
            r"I_a = 4\left(I_1 + A_1 \left(\frac{h}{2} + t - z\right)^2\right), \quad z \text{ from the back of the angle to its centre}",
            r"A_1 = t (2c - t)",
            r"s_{max} = \min(40\, i_{min},\; 400 \text{ mm})",
            r"\eta_M = \frac{M}{M_y}, \quad \eta_V = \frac{V}{V_y}",
        ],
    },
    "mechanical/R-8705": {
        "group": "concrete-strengthening",
        "slug": "r-8705-existing-member",
        "featured_case": "R-8705-V1",
        "guidance": (
            "Use this to judge an old column, beam or wall in an earthquake. It takes account of short laps, "
            "smooth bars and links that are too wide apart, which are common in old buildings."
        ),
        "formulas_latex": [
            r"f_c = \frac{f_{cm}}{CF}, \quad f_y = \frac{f_{ym}}{CF}, \quad f_{yw} = \frac{f_{ywm}}{CF}; \quad \nu = \frac{N}{b h f_c}, \; \omega = \frac{A_s f_y}{b d f_c}, \; \omega' = \frac{A_s' f_y}{b d f_c}",
            r"\alpha = \left(1 - \frac{s_h}{2 b_0}\right) \left(1 - \frac{s_h}{2 h_0}\right) \left(1 - \frac{\Sigma b_i^2}{6 h_0 b_0}\right), \quad \rho_{sx} = \frac{A_{sx}}{b s_h}",
            r"\theta_1 = \frac{k_1}{\gamma_1} \cdot 0.016 \cdot 0.3^\nu \left[\frac{\max(0.01, \omega')}{\max(0.01, \omega)} f_c\right]^{0.225} \min\left(9, \frac{L_V}{h}\right)^{0.35} 25^{\alpha \rho_{sx} f_{yw} / f_c} \, 1.25^{100 \rho_d}, \quad \gamma_1 = 1.5 \text{ or } 1.0",
            r"\theta_2 = \theta_y + \frac{k_2}{\gamma_2} \cdot 0.0145 \cdot 0.25^\nu \left[\frac{\max(0.01, \omega')}{\max(0.01, \omega)}\right]^{0.3} f_c^{0.2} \min\left(9, \frac{L_V}{h}\right)^{0.35} 25^{\alpha \rho_{sx} f_{yw} / f_c} \, 1.275^{100 \rho_d}, \quad \gamma_2 = 1.8 \text{ or } 1.0",
            r"k_1, k_2 \text{: wall } 0.58, 0.6; \text{ cold worked } \tfrac{1}{1.6}, \tfrac{1}{2}; \text{ old links } \tfrac{1}{1.2}, \tfrac{1}{1.2}; \text{ smooth bars } 0.8, 0.75; \text{ lap } 1, \min\left(1, \tfrac{l_o}{l_{ou}}\right)",
            r"l_{ou} = \frac{d_{bL} f_y}{(1.05 + 14.5 \alpha_l \rho_{sx} f_{yw} / f_c) \sqrt{f_c}}, \quad \alpha_l = \left(1 - \frac{s_h}{2 b_0}\right) \left(1 - \frac{s_h}{2 h_0}\right) n_r",
            r"\theta_y = \varphi_y \frac{L_V + a_V z}{3} + 0.0014 \left(1 + 1.5 \frac{h}{L_V}\right) + \frac{\varphi_y d_{bL} f_y}{8 \sqrt{f_c}}; \quad \text{walls: second part } 0.0013",
            r"\theta_u = \min(\theta_1, \theta_2), \quad \theta_{SD} = 0.75 \theta_u",
            r"V_R = \frac{1}{\gamma_{el}} \left\{\frac{h - x}{2 L_V} \min(N, 0.55 A_c f_c) + (1 - 0.05 \mu_{pl}) \left[0.16 \max(0.5, 100 \rho_{tot}) \left(1 - 0.16 \min\left(5, \frac{L_V}{h}\right)\right) \sqrt{f_c} A_c + \frac{A_{sx}}{s_h} z f_{yw}\right]\right\}",
            r"\text{walls: } V_{max} = \frac{0.85}{\gamma_{el}} (1 - 0.06 \mu_{pl}) \left[1 + 1.8 \min\left(0.15, \frac{N}{A_c f_c}\right)\right] [1 + 0.25 \max(1.75, 100 \rho_{tot})] \left[1 - 0.2 \min\left(2, \frac{L_V}{h}\right)\right] \sqrt{f_c} b z",
            r"\frac{L_V}{h} \le 2: \; V_{max} = \frac{4/7}{\gamma_{el}} (1 - 0.02 \mu_{pl}) \left(1 + 1.35 \frac{N}{A_c f_c}\right) (1 + 0.45 \cdot 100 \rho_{tot}) \sqrt{\min(40, f_c)} \, b z \sin 2\delta, \quad \tan\delta = \frac{h}{2 L_V}",
            r"\mu_{pl} = \min\left(5, \frac{\theta_E}{\theta_y} - 1\right), \quad A_c = b d, \quad \gamma_{el} = 1.15 \text{ or } 1.0; \quad \text{primary: } \frac{f_c}{1.5}, \frac{f_{yw}}{1.15} \text{ for the shear}",
        ],
    },
    "mechanical/R-8706": {
        "group": "concrete-strengthening",
        "slug": "r-8706-member-jackets",
        "featured_case": "R-8706-V1",
        "guidance": (
            "Use this after R-8705 shows that an old beam or column is too weak in shear or cannot rotate far "
            "enough. Compare a concrete jacket, a steel jacket and glued fibre sheets."
        ),
        "formulas_latex": [
            r"\text{concrete: } V_n = 0.9 V_R, \; M_n = M_y, \; \theta_{yn} = 1.05 \theta_y, \; \theta_{un} = \theta_u",
            r"\text{steel: } V_j = 0.5 h \frac{2 t_j w_f}{s_f} f_{yj} (\cot\theta + \cot\beta) \sin\beta",
            r"z = 0.9 d, \quad k = 1 - \frac{2}{\pi}, \quad k_b = \sqrt{\frac{1.5 (2 - w_f / s_f)}{1 + w_f / 100 \text{ mm}}}",
            r"f_{fdd} = \frac{1}{\gamma_{fd}} \sqrt{\frac{0.6 E_f f_{ctm} k_b}{t_j}}, \quad L_e = \sqrt{\frac{E_f t_j}{\sqrt{4 \tau_m}}}, \quad \tau_m = 1.8 f_{ctm} k_b",
            r"\text{wrap: } f_{fe} = f_{fdd} \left(1 - k \frac{L_e \sin\beta}{2 z}\right) + \frac{1}{2} (f_R - f_{fdd}) \left(1 - \frac{L_e \sin\beta}{z}\right), \quad f_R = \max\left[f_{fdd}, \left(0.2 + 1.6 \frac{R}{b_w}\right) f_{fu}\right]",
            r"\text{U shape: } f_{fe} = f_{fdd} \left(1 - k \frac{L_e \sin\beta}{z}\right)",
            r"\text{sides: } f_{fe} = f_{fdd} \frac{z_r}{z} \left(1 - \sqrt{\frac{k L_q}{z_r}}\right)^2, \quad L_q = \frac{k_b}{3} \cdot \frac{E_f}{f_{fdd}} \sin\beta, \quad z_r = z - L_e \sin\beta + L_q",
            r"\text{wrap, U shape: } V_j = 0.9 d f_{fe} \cdot 2 t_j \left(\frac{w_f}{s_f}\right)^2 (\cot\theta + \cot\beta) \sin\beta",
            r"\text{sides: } V_j = 0.9 d f_{fe} \cdot 2 t_j \frac{\sin\beta}{\sin\theta} \cdot \frac{w_f}{s_f}",
            r"V_n = V_R + V_j \le V_{max}",
            r"\text{sheet without gaps: } w_f = s_f = 0.9 d \frac{\sin(\theta + \beta)}{\sin\theta}",
            r"\text{wrap without gaps: } k_f = 25^{\alpha_f \rho_f f_h / f_c}, \quad \rho_f = \frac{2 t_j}{b_w}, \quad f_h = f_m \left(1 - 0.7 f_m \frac{\rho_f}{f_c}\right), \quad f_m = \min(f_{fu}, \varepsilon_{uf} E_f)",
            r"\alpha_f = 1 - \frac{(b_w - 2 R)^2 + (h - 2 R)^2}{3 b_w h}, \quad \varepsilon_{uf} = 0.015 \text{ (carbon, aramid) or } 0.02 \text{ (glass)}",
        ],
    },
    "mechanical/R-9001": {
        "group": "concrete-shells",
        "slug": "r-9001-silo-hoop-bars",
        "featured_case": "R-9001-V1",
        "guidance": (
            "Use this level by level for the wall of a round silo. Take the pressure from R-9004. The cracks "
            "often need more steel than the strength."
        ),
        "formulas_latex": [
            r"N_k = \frac{p_h d_n}{2}, \quad N_d = \gamma_Q N_k",
            r"A_n = \max \left( \frac{N_d}{f_y}, \; \rho_{min} t \right)",
            r"w_{max} = 2.7 \psi \frac{\sigma_s}{E_s} \left( 1.9 c + 0.08 \frac{d}{\nu \rho_{te}} \right), \quad 20 \le c \le 65 \text{ mm}, \quad \nu = 1, \text{ plain bars } 0.7",
            r"\sigma_s = \frac{\psi_q N_k}{A_s}, \quad \rho_{te} = \frac{A_s}{t} \ge 0.01",
            r"\psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma_s}, \quad 0.2 \le \psi \le 1",
            r"t_a = \frac{d_n}{100} + 100 \text{ mm}, \quad \text{from } 30 \text{ m on } \frac{d_n}{100} + 50 \text{ mm}",
        ],
    },
    "mechanical/R-9002": {
        "group": "concrete-shells",
        "slug": "r-9002-silo-cone-hopper",
        "featured_case": "R-9002-V1",
        "guidance": (
            "Use this for the cone below a round silo. The bars along the slope must be anchored in the ring "
            "beam or the wall above, because the whole hopper hangs from them."
        ),
        "formulas_latex": [
            r"N_p = (\gamma_Q \xi p_v + \gamma_G \gamma_c t \cos \alpha) \, l \cot \alpha",
            r"N_m = \gamma_Q \left[ \frac{p_v l \cot \alpha}{2} + \frac{\gamma \cos \alpha}{6} \left( l^2 - \frac{l_1^3}{l} \right) \right] + \frac{\gamma_G \gamma_c t}{2 \sin \alpha} \left( l - \frac{l_1^2}{l} \right)",
            r"\xi = \cos^2 \alpha + k \sin^2 \alpha, \quad k = \tan^2 \left( 45^\circ - \frac{\varphi}{2} \right)",
            r"p_v = p_{v1} + (p_{v2} - p_{v1}) \frac{l - l_1}{l_2 - l_1}, \quad l = \frac{d}{2 \cos \alpha}",
            r"A_p = \frac{N_p}{f_y}, \quad A_m = \frac{N_m}{f_y}, \quad n_h = N_m \cos \alpha",
        ],
    },
    "mechanical/R-9003": {
        "group": "concrete-shells",
        "slug": "r-9003-pyramid-hopper",
        "featured_case": "R-9003-V1",
        "guidance": (
            "Use this for coal bunkers and other rectangular silos with a steep pyramid at the bottom. It "
            "gives the pulls in the walls and in the sloping plates."
        ),
        "formulas_latex": [
            r"S_a = \frac{p_b b_{nh} \sin\alpha_a}{2}, \quad S_b = \frac{p_a a_{nh} \sin\alpha_b}{2}",
            r"p_a = \gamma_Q p_v \left(\cos^2\alpha_a + k \sin^2\alpha_a\right) + \gamma_G \gamma_c t \cos\alpha_a, \quad p_b \text{ with } \alpha_b",
            r"k = \tan^2\left(45^\circ - \frac{\varphi}{2}\right)",
            r"N_{inca} = \frac{G_2}{2 (a_h + b_h) \sin\alpha_a}, \quad a_h = a_{nh} + \frac{t}{\sin\alpha_b}, \; b_h = b_{nh} + \frac{t}{\sin\alpha_a}",
            r"N_v = \frac{G_1}{2 (a + b)}, \quad a = a_n + t, \; b = b_n + t",
            r"N_{ha} = \frac{\gamma_Q p_h b_n}{2}, \quad N_{hb} = \frac{\gamma_Q p_h a_n}{2}",
            r"N_t = \frac{c}{2} \left(\frac{a N_v}{\sin\alpha_a} + \frac{b N_v}{\sin\alpha_b}\right)",
            r"A_{s1} = \frac{\max(S_a, S_b)}{f_y}, \quad A_{s2} = \frac{\max(N_{inca}, N_{incb})}{f_y}",
        ],
    },
    "mechanical/R-9004": {
        "group": "concrete-shells",
        "slug": "r-9004-silo-pressures",
        "featured_case": "R-9004-V1",
        "guidance": (
            "Use this for the loads on the wall and the bottom of a silo. Run it at several depths. The "
            "values are characteristic ones and already hold the factors for emptying, so add only the "
            "partial factor 1.3."
        ),
        "formulas_latex": [
            r"p_h = C_h \frac{\gamma \rho}{\mu} \left( 1 - e^{-\mu k s / \rho} \right), \quad k = \tan^2 \left( 45^\circ - \frac{\varphi}{2} \right) \quad \left( \frac{h_n}{d_n} \ge 1.5 \right)",
            r"p_v = C_v \frac{\gamma \rho}{\mu k} \left( 1 - e^{-\mu k h_n / \rho} \right) \le \gamma h_n",
            r"p_f = \rho \left[ \gamma s - \frac{\gamma \rho}{\mu k} \left( 1 - e^{-\mu k s / \rho} \right) \right]",
            r"p_h = k \gamma s, \quad p_v = \gamma h_n \quad \text{(low silo; between both take the larger } p_h)",
            r"C_h = 1 + \min \left( \frac{3 s}{h_n}, \; 1 \right); \quad \times 1.1 \text{ for } \frac{h_n}{d_n} > 3; \quad \times 0.9 \text{ for poor flow}",
            r"\rho = \frac{d_n}{4} \quad \text{or} \quad \frac{a_n b_n}{2 (a_n + b_n)}",
            r"p_n = (\cos^2 \alpha + k \sin^2 \alpha) \, p_v",
            r"p_h = \lambda_k \gamma s \quad \text{(heap above the wall, } \lambda_k \text{ from C.2.1 or C.2.4)}",
        ],
    },
    "mechanical/R-9005": {
        "group": "concrete-shells",
        "slug": "r-9005-side-discharge",
        "featured_case": "R-9005-V1",
        "guidance": (
            "Use this when the outlet of a silo lies near its wall. The goods then flow down one side, and "
            "the wall is pressed unevenly."
        ),
        "formulas_latex": [
            r"p_{ha} = 2 p_{hf} - p_{hc}",
            r"p_{hc} = K \gamma z_{oc} \left(1 - e^{-z / z_{oc}}\right), \quad z_{oc} = \frac{A_c}{K (U_w \mu + U_s \tan\varphi)}",
            r"p_{hf} = \frac{\gamma \rho}{\mu} \left(1 - e^{-\mu K z / \rho}\right), \quad \rho = \frac{d_n}{4}",
            r"e_c = r \left(\eta (1 - n) + (1 - \eta) \sqrt{1 - n}\right), \quad \eta = \frac{\mu}{\tan\varphi}, \; n = \frac{r_c}{r}",
            r"\cos\theta_c = \frac{r^2 + e_c^2 - r_c^2}{2 r e_c}, \quad \sin\psi = \frac{r \sin\theta_c}{r_c}",
            r"U_w = 2 \theta_c r, \quad U_s = 2 r_c (\pi - \psi)",
            r"A_c = (\pi - \psi) r_c^2 + \theta_c r^2 - r r_c \sin(\psi - \theta_c)",
            r"p_{wf} = \mu p_{hf}, \quad p_{wc} = \mu p_{hc}, \quad p_{wa} = \mu p_{ha}",
        ],
    },
    "mechanical/R-9006": {
        "group": "concrete-shells",
        "slug": "r-9006-silo-wall-temperature",
        "featured_case": "R-9006-V1",
        "guidance": (
            "Use this for silos with hot cement or clinker, and for grain silos in the sun. It gives the "
            "moment that bends the wall in both directions."
        ),
        "formulas_latex": [
            r"T_D = \frac{T_s - T_a}{R_0} \cdot \frac{h}{\lambda_2}",
            r"R_0 = \frac{1}{\alpha_i} + \frac{h_1}{\lambda_1} + \frac{h}{\lambda_2} + \frac{1}{\alpha_k}",
            r"t_\varphi = 0.5\, \Delta T_a \cos\varphi",
            r"\sigma_{max} = \frac{k_1 \alpha_t \Delta T E}{2 (1 - \mu_c)}",
            r"M_z = \frac{\sigma_{max} h^2}{6} \text{ in both directions}",
            r"p_c = k_2 \alpha_t \Delta T_m E h",
            r"\eta = \frac{\sigma_{max}}{f_{tk}}",
        ],
    },
    "mechanical/R-9007": {
        "group": "concrete-shells",
        "slug": "r-9007-prestressed-silo-wall",
        "featured_case": "R-9007-V1",
        "guidance": (
            "Use this for large cement or coal silos with tendons around the wall. It checks the strength and "
            "the tension that is left in the concrete."
        ),
        "formulas_latex": [
            r"N_k = \frac{p_h d_n}{2}, \quad N_d = \gamma_Q N_k",
            r"N_u = f_{py} A_p + f_y A_s, \quad \eta = \frac{N_d}{N_u}",
            r"\lambda = \frac{f_{py} A_p}{f_{py} A_p + f_y A_s}",
            r"\sigma_{ck} = \frac{N_k}{A_0}, \quad A_0 = A_n + \frac{E_p}{E_c} A_p, \quad A_n = t - A_s - A_p + \frac{E_s}{E_c} A_s",
            r"\sigma_{pc} = \frac{\sigma_{pe} A_p}{A_n}",
            r"\sigma_n = \sigma_{ck} - \sigma_{pc} \le 0 \text{ (full)}, \; \le f_{tk} \text{ (limited)}",
            r"A_{p1} = \frac{N_d - f_y A_s}{f_{py}}, \quad A_{p2} = \frac{(\sigma_{ck} - \sigma_{lim}) A_n}{\sigma_{pe}}, \quad \sigma_{lim} = 0 \text{ or } f_{tk}",
        ],
    },
    "mechanical/R-9008": {
        "group": "concrete-shells",
        "slug": "r-9008-star-silo",
        "featured_case": "R-9008-V1",
        "guidance": (
            "Use this when the space between a group of round silos is also filled with goods. The walls then "
            "bend the wrong way."
        ),
        "formulas_latex": [
            r"\text{two rows: } M_A = \frac{p (d_n + 2t)(d_n + t) \sin\theta}{4} \left(1 - \frac{\sin\theta}{\theta}\right), \; M_B, M_C \text{ with } \cos\theta, \cos\alpha_1 \text{ for } 1",
            r"\text{two rows: } F_A = \frac{p (d_n + 2t)}{2} (1 - \sin\theta), \; F_B = \frac{p (d_n + 2t)}{2} (1 - \sin\theta \cos\theta)",
            r"\text{three rows: } M_A = -0.0352\, p (d_n + t)^2, \quad M_D = 0.0683\, p (d_n + t)^2",
            r"\text{three rows: } M_B = (0.3183 - 0.3535 \cos\theta)\, p (d_n + t)^2",
            r"\text{three rows: } F_A = -0.7071\, p (d_n + t), \quad F_B = F_A \cos\theta, \quad F_D = -0.5\, p (d_n + t)",
            r"\text{three rows: } V_B = 0.7071\, p (d_n + t) \sin\theta, \quad V_D = 0.5\, p (d_n + t)",
            r"p = \gamma_Q p_h, \quad A_s = \frac{f_c h_0}{f_y} \left(1 - \sqrt{1 - \frac{2 M_{max}}{f_c h_0^2}}\right), \quad h_0 = t - a_s",
        ],
    },
    "mechanical/R-9101": {
        "group": "concrete-tanks",
        "slug": "r-9101-round-tank-wall",
        "featured_case": "R-9101-V1",
        "guidance": (
            "Use this for round water tanks, digesters and silos for liquids. Run it with a fixed and with a "
            "hinged base, since a real footing lies between the two. The hoop pull sets the ring bars, the "
            "moment at the base sets the upright bars on the wet face."
        ),
        "formulas_latex": [
            r"\frac{d^4 N}{dx^4} + 4 \lambda^4 N = 4 \lambda^4 \gamma (H - x) r, \quad \lambda^4 = \frac{3 (1 - \nu^2)}{(r t)^2}",
            r"M = - \frac{1}{4 \lambda^4 r} \frac{d^2 N}{dx^2}, \quad V = \frac{dM}{dx}",
            r"\text{At } x = 0 \text{, fixed: } N = \frac{dN}{dx} = 0, \quad \text{hinged: } N = M = 0, \quad \text{sliding: } M = V = 0",
            r"\text{Top: } M = V = 0",
            r"N_f = \gamma H r, \quad \sigma_t = \frac{N}{t}, \quad k = \frac{H^2}{2 r t}",
        ],
    },
    "mechanical/R-9102": {
        "group": "concrete-tanks",
        "slug": "r-9102-flat-tank-wall",
        "featured_case": "R-9102-V2",
        "guidance": (
            "Use this for the walls of open rectangular tanks and for basement walls without a slab at the "
            "top. The largest moments stand at the base and at the sides, with tension on the wet face. A "
            "long wall bends almost like a cantilever in its middle."
        ),
        "formulas_latex": [
            r"\nabla^4 w = \frac{q}{D_p}, \quad D_p = \frac{E_c t^3}{12 (1 - \nu^2)}, \quad q = q_b + (q_t - q_b) \frac{z}{H}",
            r"w = \sum c_{ij} (1 - s^2)^2 P_{2i} (s) \left( \frac{z}{H} \right)^2 P_j \left( \frac{2 z}{H} - 1 \right), \quad s = \frac{2 y}{L}",
            r"M_h, M_s = - D_p \left( \frac{\partial^2 w}{\partial y^2} + \nu \frac{\partial^2 w}{\partial z^2} \right), \quad M_b, M_v = - D_p \left( \frac{\partial^2 w}{\partial z^2} + \nu \frac{\partial^2 w}{\partial y^2} \right)",
            r"M_c = \frac{(2 q_t + q_b) H^2}{6}",
        ],
    },
    "mechanical/R-9103": {
        "group": "concrete-tanks",
        "slug": "r-9103-tank-wall-temperature",
        "featured_case": "R-9103-V1",
        "guidance": (
            "Use this for a tank wall that is warm on one side and cold on the other, or wet on one side and "
            "dry on the other. Add the result to the moments from water and soil."
        ),
        "formulas_latex": [
            r"\Delta t = \frac{h / \lambda}{1 / \beta + h / \lambda} (T_m - T_a), \quad \text{or } 10 \text{ °C for moisture}",
            r"M = \frac{E \alpha_c \Delta t h^2}{12 (1 - \nu)}, \quad \alpha_c = 10^{-5} / \text{°C}, \quad E = k_c E_c",
            r"\sigma = \frac{6 M}{h^2}",
            r"\mu_e = \frac{[3 (1 - \nu^2)]^{0.25}}{\sqrt{r h}}, \quad D_e = \frac{E h^3}{12 (1 - \nu^2)}",
            r"w_e = \frac{M}{2 \mu_e^2 D_e}, \quad N_\theta = \frac{E h w_e}{r}",
            r"M_\theta = (1 - \nu) M, \quad \sigma_e = \frac{N_\theta}{h} + \frac{6 M_\theta}{h^2}, \quad l_e = \frac{\pi}{\mu_e}",
        ],
    },
    "mechanical/R-9104": {
        "group": "concrete-tanks",
        "slug": "r-9104-ring-prestress",
        "featured_case": "R-9104-V1",
        "guidance": (
            "Use this to place the ring tendons of a round concrete tank. It also finds the moments in the "
            "wall when the tank is empty."
        ),
        "formulas_latex": [
            r"T(x) = \gamma (H - x) r + \sigma_r t",
            r"P_1 = A_1 \sigma_{pe}, \quad s = \frac{P_1}{T}, \quad n = \frac{\int T \, dx}{P_1}",
            r"\text{tendons press on the wall with } p(x) = \frac{T(x)}{r}",
            r"N'''' + 4 \lambda^4 N = 4 \lambda^4 p r, \quad \lambda^4 = \frac{3 (1 - \nu^2)}{r^2 t^2}",
            r"M = \frac{N''}{4 \lambda^4 r}",
            r"\text{full: } p = \frac{\sigma_r t}{r}, \quad \text{empty: } p = \gamma (H - x) + \frac{\sigma_r t}{r}",
        ],
    },
    "mechanical/R-9106": {
        "group": "concrete-tanks",
        "slug": "r-9106-tank-tightness-class",
        "featured_case": "R-9106-V1",
        "guidance": (
            "Use this at the start of a tank design. Class 1 is usual for water tanks: small leaks and damp "
            "spots are allowed. Narrow cracks close on their own when the water stands still and the strain "
            "changes little."
        ),
        "formulas_latex": [
            r"\psi = \frac{h_D}{h}",
            r"w_{k1} = 0.2 \text{ mm for } \psi \le 5, \quad 0.05 \text{ mm for } \psi \ge 35",
            r"x_{min} = \min (50 \text{ mm}, \; 0.2 h)",
            r"x < x_{min}: \; w_{lim} = w_{k1} \text{ in class 1}",
            r"x \ge x_{min}: \; w_{lim} = 0.4 \text{ or } 0.3 \text{ mm}",
            r"\eta = \frac{w_k}{w_{lim}}",
        ],
    },
    "mechanical/R-9107": {
        "group": "concrete-tanks",
        "slug": "r-9107-restrained-crack-width",
        "featured_case": "R-9107-V1",
        "guidance": (
            "Use this for a wall that is cast on an older base or between older parts. It cools and shrinks "
            "but cannot shorten. Thin bars close together give narrow cracks."
        ),
        "formulas_latex": [
            r"\varepsilon_{free} = \alpha_T \Delta T + \varepsilon_{cs}, \quad \varepsilon_r = R_{ax} \varepsilon_{free}",
            r"\sigma_{ct} = \frac{\varepsilon_r E_{cm}}{1 + \varphi_c}",
            r"\text{Held along one edge: } \varepsilon_{cr} = \varepsilon_r",
            r"\text{Held at both ends: } \varepsilon_{cr} = \frac{0.5 \, \alpha_e k f_{ctm}}{E_s} \left( 1 + \frac{1}{\alpha_e \rho} \right), \quad \sigma_s = \frac{k f_{ctm}}{\rho}",
            r"w_k = s_r \varepsilon_{cr}",
            r"s_r = 3.4 c + 0.34 \frac{\varphi}{\rho_{eff}}, \quad \rho_{eff} = \frac{A_s}{h_c}, \quad h_c = \min \left( 2.5 \left( c + \frac{\varphi}{2} \right), \; \frac{h}{2} \right)",
            r"A_s = \frac{\pi \varphi^2}{4 s}, \quad \rho = \frac{2 A_s}{h}, \quad \alpha_e = \frac{E_s}{E_{cm}}",
            r"A_{min} = \frac{0.5 k f_{ctm} h}{f_{yk}}",
            r"\eta = \frac{w_k}{w_{lim}}",
        ],
    },
    "mechanical/R-9110": {
        "group": "concrete-tanks",
        "slug": "r-9110-pool-earthquake",
        "featured_case": "R-9110-V1",
        "guidance": (
            "Use this to find how hard the water in a rectangular pool pushes on the walls in an earthquake, "
            "and how high it sloshes."
        ),
        "formulas_latex": [
            r"l = \frac{L}{2}, \quad a = \sqrt{3} \frac{l}{h}, \quad b = \sqrt{2.5} \frac{h}{l}",
            r"\frac{W_0}{W} = \frac{\tanh a}{a}, \quad \frac{W_1}{W} = \frac{5}{6} \cdot \frac{\tanh b}{b}",
            r"\omega^2 = \sqrt{2.5} \frac{g}{l} \tanh b, \quad T_1 = \frac{2 \pi}{\omega}",
            r"h_0 = 0.375 h, \quad h_1 = h \left(1 - \frac{\cosh b - 1}{b \sinh b}\right)",
            r"P_0 = \frac{k_0 W_0}{2 B}, \; P_1 = \frac{k_1 W_1}{2 B}, \; P = \sqrt{P_0^2 + P_1^2}, \; M_w = \sqrt{(P_0 h_0)^2 + (P_1 h_1)^2}",
            r"p_0 = k_0 \gamma h \frac{\sqrt{3}}{2} \tanh a",
            r"h_0' = 0.375 h \left[1 + \frac{4}{3} \left(\frac{W}{W_0} - 1\right)\right], \quad h_1' = h \left(1 - \frac{\cosh b - 2}{b \sinh b}\right)",
            r"F = \sqrt{(k_0 W_0)^2 + (k_1 W_1)^2}, \quad M_g = \sqrt{(k_0 W_0 h_0')^2 + (k_1 W_1 h_1')^2}",
            r"d = \frac{5}{6} \cdot \frac{l k_1}{1 - \sqrt{2.5} \, k_1 \tanh b}",
        ],
    },
    "mechanical/R-9201": {
        "group": "concrete-tall",
        "slug": "r-9201-tower-shaft-section",
        "featured_case": "R-9201-V1",
        "guidance": (
            "Use this for the round shaft of a television tower at the level of a door or a window. It finds "
            "the largest moment that the ring can carry together with its axial force."
        ),
        "formulas_latex": [
            r"\varepsilon (y) = \varphi (x - y_t + y), \quad y_t = r_2 \cos \frac{\theta_h}{2} \text{ (opening on the pressed side)}, \quad \text{else } r_2",
            r"\varphi = \min \left( \frac{0.0035}{x}, \; \frac{0.005}{y_t - y_b - x} \right), \quad y_b \text{: lowest bar}",
            r"\sigma_c = f_c \left[ \frac{2 \varepsilon}{0.002} - \left( \frac{\varepsilon}{0.002} \right)^2 \right] \text{ up to } 0.002, \quad \text{then } f_c",
            r"-f_y \le \sigma_s = E_s \varepsilon \le f_y",
            r"N = \int \sigma_c \, dA + \sum \sigma_s A_{si}",
            r"M_R = \int \sigma_c y \, dA + \sum \sigma_s A_{si} y",
            r"\text{One opening: } M_R = \min (M_1, M_2)",
            r"\eta = \frac{M}{M_R}",
        ],
    },
    "mechanical/R-9202": {
        "group": "concrete-tall",
        "slug": "r-9202-tower-shaft-lean",
        "featured_case": "R-9202-V1",
        "guidance": (
            "Use this for the concrete shaft of a television or water tower. Wind, sun and a tilted "
            "foundation move the top, and the weight then bends the shaft further."
        ),
        "formulas_latex": [
            r"B = 0.65 E_c I, \text{ or } 0.85 E_c I \text{ for a prestressed shaft}",
            r"u_t = \int_0^H (H - z) \frac{10^{-5} \, \Delta t}{d(z)} dz",
            r"u_w = \int_0^H (H - z) \frac{M_w(z)}{B(z)} dz",
            r"u_l = u_s + i_b H",
            r"\Delta M_i = \Sigma G_j (Y_j - Y_i)",
            r"u = u_w + u_t + u_l + \int_0^H (H - z) \frac{\Delta M(z)}{B(z)} dz",
            r"M = M_w + \Delta M",
            r"a = \frac{4 \pi^2}{T_j^2} Y_j",
        ],
    },
    "mechanical/R-9205": {
        "group": "concrete-tall",
        "slug": "r-9205-tower-gusts",
        "featured_case": "R-9205-V1",
        "guidance": (
            "Use this for a slender concrete tower in the wind. It gives the period, the extra moment from "
            "gusts and the movement of the top."
        ),
        "formulas_latex": [
            r"B = 0.85 E_c I",
            r"\omega^2 m Y = (B Y'')'', \quad T = \frac{2 \pi}{\omega}",
            r"V_0 = \sqrt{1600 w_0}, \quad \varepsilon = \frac{T V_0}{1200}",
            r"\xi \text{ from Table 5.2.6 and } \nu \text{ from Table 5.2.7, by straight lines between the values}",
            r"\eta = \frac{\Sigma Y_i w_i m_i}{\Sigma M_i Y_i^2}",
            r"F_i = M_i Y_i \nu \xi \eta",
            r"M = M_s + \Sigma F_i z_i, \quad \beta = \frac{M}{M_s}",
            r"a_t = \nu \xi \eta, \quad Y_d = \frac{a_t}{\omega^2}",
        ],
    },
    "mechanical/R-9301": {
        "group": "concrete-shells",
        "slug": "r-9301-concrete-dome",
        "featured_case": "R-9301-V1",
        "guidance": (
            "Use this for the first design of a concrete dome on a wall or a ring beam. The middle of the "
            "dome only needs least bars. Near the edge put bars at both faces, and design the ring beam for "
            "the tension given here."
        ),
        "formulas_latex": [
            r"r_s = \frac{r_a^2 + f^2}{2 f}, \quad C_a = 0.76 \sqrt{t r_s} < \frac{r_s \varphi_a}{3}",
            r"n_\varphi = -r_s \left( \frac{g}{1 + \cos \varphi_a} + \frac{p}{2} \right), \quad n_\theta = -r_s \left( g \cos \varphi_a + p \cos^2 \varphi_a + \frac{n_\varphi}{r_s} \right)",
            r"m(s) = m_a \eta_3 - C_a n \sin \varphi_a \, \eta_2, \quad \eta_2 = e^{-s/C_a} \sin \frac{s}{C_a}, \quad \eta_3 = \eta_2 + e^{-s/C_a} \cos \frac{s}{C_a}",
            r"-12 C_a m_a + 6 C_a^2 \sin \varphi_a \, n = E_c t^3 \cdot \text{turn of the support}",
            r"6 C_a^2 \sin \varphi_a \, m_a - 6 C_a^3 \sin^2 \varphi_a \, n + n_\theta r_s t^2 \sin \varphi_a = E_c t^3 \cdot \text{shift of the support}",
            r"\text{Ring: shift } \frac{r_a^2}{E_c A_a} \left( n_h - \frac{P_a}{r_a} \right), \; \text{turn } \frac{r_a^2}{E_c I_a} m_a, \quad N_{ba} = n_h r_a",
            r"n_h = -n_\varphi \cos \varphi_a + n",
        ],
    },
    "mechanical/R-9302": {
        "group": "concrete-shells",
        "slug": "r-9302-dome-point-load",
        "featured_case": "R-9302-V1",
        "guidance": (
            "Use this for a lantern, a hanging load or equipment on a thin dome. The bending stays close to "
            "the load. Add the forces from the own weight of the dome with R-9301."
        ),
        "formulas_latex": [
            r"C = \frac{\sqrt{2} \sqrt{r_s t}}{12^{0.25}} = 0.76 \sqrt{r_s t}, \quad \gamma = \frac{\sqrt{2} r}{C}, \quad a_1 = \frac{\sqrt{2} r_F}{C}",
            r"G = (\text{ber} \, \gamma + i \, \text{bei} \, \gamma)(\text{ker} \, a_1 + i \, \text{kei} \, a_1), \quad \gamma \le a_1",
            r"\text{patch: mean of } G \text{ over the loaded circle}",
            r"m_\varphi = \frac{F_n}{2 \pi} \text{Im} (G''), \quad m_\theta = \frac{F_n}{2 \pi} \frac{\text{Im} (G')}{\gamma}",
            r"n_\varphi = -\frac{\sqrt{12} F_n}{2 \pi t} \left[ \frac{\text{Re} (G')}{\gamma} + \frac{e_0}{\gamma^2} \right]",
            r"n_\theta = -\frac{\sqrt{12} F_n}{2 \pi t} \left[ \text{Re} (G'') - \frac{e_0}{\gamma^2} \right]",
            r"e_0 \text{: part of the load inside } r",
            r"w = -\frac{\sqrt{12} F_n r_s}{2 \pi k_c E_c t^2} \text{Im} (G)",
            r"\sigma_t = \max \left( \frac{n}{t} + \frac{6 |m|}{t^2} \right), \quad r_{min} = 3 C",
        ],
    },
    "mechanical/R-9303": {
        "group": "concrete-shells",
        "slug": "r-9303-shell-buckling",
        "featured_case": "R-9303-V1",
        "guidance": (
            "Use this to choose the thickness of a dome or another shell of revolution. If a plain shell gets "
            "too thick, add ribs in both directions. They raise the allowed load with little extra concrete."
        ),
        "formulas_latex": [
            r"q_n \le 0.06 E_c \left( \frac{t}{r_s} \right)^2 \quad \text{(plain shell)}",
            r"q_n \le 0.06 E_c \left( \frac{t_I}{r_s} \right)^2 \sqrt{\frac{t_A}{t_I}} \quad \text{(shell with ribs)}",
            r"t_I = \left[ \frac{t_{\theta I}^3 + 2 t^3 + t_{\varphi I}^3}{4} \right]^{1/3}, \quad t_A = \frac{4}{\frac{1}{t_{\theta A}} + \frac{2}{t} + \frac{1}{t_{\varphi A}}}",
            r"t_{\theta I} = \left( \frac{12 I_1}{l_1} \right)^{1/3}, \quad t_{\theta A} = \frac{A_1}{l_1}, \quad t_{\varphi I}, \; t_{\varphi A} \text{ with } l'_1",
        ],
    },
    "mechanical/R-9304": {
        "group": "concrete-shells",
        "slug": "r-9304-ring-beam-columns",
        "featured_case": "R-9304-V1",
        "guidance": (
            "Use this for a ring beam below a dome, a tank or a water tower that stands on columns. Design it "
            "for bending, shear and twist together, and add the tension from the push of the dome."
        ),
        "formulas_latex": [
            r"M_{bc} = p_L r_a^2 \left( \frac{\theta_c}{\sin \theta_c} - 1 \right), \quad \theta_c = \frac{\pi}{n}",
            r"M_{bs} = p_L r_a^2 \left( \frac{\theta_c}{\tan \theta_c} - 1 \right)",
            r"M_{bx} = p_L r_a^2 \left( \frac{\theta_c \cos \theta_x}{\sin \theta_c} - 1 \right), \quad T_{bx} = p_L r_a^2 \left( \frac{\theta_c \sin \theta_x}{\sin \theta_c} - \theta_x \right)",
            r"T_{max} \text{ at } \cos \theta_m = \frac{\sin \theta_c}{\theta_c}",
            r"V = \frac{p_L r_a \pi}{n}, \quad R = 2 V, \quad N_{ba} = n_h r_a",
        ],
    },
    "mechanical/R-9305": {
        "group": "concrete-shells",
        "slug": "r-9305-double-curved-shell",
        "featured_case": "R-9305-V1",
        "guidance": (
            "Use this for a wide roof that is curved in both directions, for example over a hall. It gives "
            "the forces that decide its thickness, its edge bars and its corner bars."
        ),
        "formulas_latex": [
            r"\kappa_1 = \frac{8 f_a}{a^2}, \quad \kappa_2 = \frac{8 f_b}{b^2}",
            r"\kappa_1 n_1 + \kappa_2 n_2 = -q_z, \quad n_1 = \phi_{yy}, \; n_2 = \phi_{xx}, \; v = -\phi_{xy}, \quad \phi = 0 \text{ on all edges}",
            r"C_1 = 0.76 \sqrt{\frac{t}{\kappa_2}}, \quad C_2 = 0.76 \sqrt{\frac{t}{\kappa_1}}, \quad \frac{a}{C_1}, \frac{b}{C_2} \ge 9",
            r"m_1 = \frac{q_z C_1^2}{2} e^{-\xi} \sin\xi, \; \xi = \frac{\pi}{4}, \quad m_2 \text{ with } C_2",
            r"v_{v1} = \frac{q_z C_1}{2}, \quad v_{v2} = \frac{q_z C_2}{2}",
            r"v_{ct} = \frac{2 q_z}{\pi \kappa_1 \kappa_2} \left[\frac{\kappa_1 + \kappa_2}{2} \left(\ln\sqrt{\frac{8 t}{\sqrt{3 \kappa_1 \kappa_2}\, (a^2 + b^2)}} - 0.5772\right) + \frac{\kappa_1 - \kappa_2}{2} \cdot \frac{a^2 - b^2}{a^2 + b^2}\right]",
            r"m_t = \frac{q_z t}{4 \sqrt{3 \kappa_1 \kappa_2}}",
            r"N_b = \int_0^{b/2} v\, dy \text{ at } x = 0, \quad N_a = \int_0^{a/2} v\, dx \text{ at } y = \frac{b}{2}",
        ],
    },
    "mechanical/R-9306": {
        "group": "concrete-shells",
        "slug": "r-9306-barrel-shell",
        "featured_case": "R-9306-V1",
        "guidance": (
            "Use this for a first design of long barrel roofs. The curved plate and its edge beams work "
            "together like one large beam."
        ),
        "formulas_latex": [
            r"r_s = \frac{B^2 / 4 + f^2}{2 f}, \quad \sin\varphi_c = \frac{B}{2 r_s}, \quad c = r_s \cos\varphi_c",
            r"A = 2 r_s t \varphi_c + 2 b_e h_e",
            r"A z_0 = 2 r_s^2 t \sin\varphi_c - 2 r_s t \varphi_c c - b_e h_e^2",
            r"I = r_s^3 t \left(\varphi_c + \frac{\sin 2\varphi_c}{2}\right) - 4 c r_s^2 t \sin\varphi_c + 2 r_s t \varphi_c c^2 + \frac{2 b_e h_e^3}{3} - A z_0^2",
            r"M = \frac{q l^2}{8}, \quad V = \frac{q l}{2}",
            r"\sigma = \frac{M (f - z_0)}{I} \le \frac{0.075 E_c t}{r_s}, \quad \sigma_t = \frac{M (z_0 + h_e)}{I}",
            r"T = \frac{M S}{I}, \quad S = 2 r_s t \left(r_s \sin\varphi_0 - (z_0 + c) \varphi_0\right), \quad \cos\varphi_0 = \frac{z_0 + c}{r_s}",
            r"A_s = \frac{T}{f_y}, \quad v = \frac{V S}{2 I}, \quad \tau = \frac{v}{t}",
            r"w = \frac{5 k_q q l^4}{384 E_c I}",
        ],
    },
    "mechanical/R-9307": {
        "group": "concrete-shells",
        "slug": "r-9307-shell-temperature",
        "featured_case": "R-9307-V1",
        "guidance": (
            "Use this for shell roofs in places with hot summers and cold winters. It shows how much the "
            "supports hold the edge, and what that costs in bars."
        ),
        "formulas_latex": [
            r"T_1 = \pm 0.6 (T_s - T_w), \quad T_2 = T_e - T_i",
            r"m = \frac{D \alpha_c T_2}{t}, \quad D = \frac{E_c t^3}{12 (1 - \nu^2)}",
            r"n_{max} = c_t E_c t \alpha_c T_1",
            r"m_{max} = c_t \frac{\sqrt{3}}{18} E_c t^2 \alpha_c T_1 \text{ (hinged edge)}, \quad c_t \frac{\sqrt{3}}{6} E_c t^2 \alpha_c T_1 \text{ (fixed edge)}",
            r"c_t = \frac{0.7}{1 + \dfrac{2 H^3 A}{3 I l}} \text{ for a straight edge on columns}",
            r"c_t = \frac{0.7}{1 + \dfrac{2 \pi H^3 A}{3 n I r_r}} \text{ for a ring on columns}",
            r"c_t = 0 \text{ sliding}, \; 0.35 \text{ masonry}, \; 0.7 \text{ foundation}",
            r"C = 0.76 \sqrt{r_s t}, \quad s_e = 3 C",
        ],
    },
    "mechanical/R-9308": {
        "group": "concrete-shells",
        "slug": "r-9308-hypar-shell",
        "featured_case": "R-9308-V1",
        "guidance": (
            "Use this for umbrella roofs and hipped roofs made of hypar units. The whole shell has one shear "
            "force, so the check is short."
        ),
        "formulas_latex": [
            r"z = \frac{f x y}{a b}, \quad c = \frac{f}{a b}",
            r"v = \frac{q}{2 c} = \frac{q a b}{2 f}",
            r"\sigma = \frac{v}{t}, \quad \eta = \frac{\sigma}{f_c}, \quad \eta_t = \frac{\sigma}{f_t}",
            r"N_a = m_e v \sqrt{a^2 + f^2}, \quad N_b = m_e v \sqrt{b^2 + f^2}, \quad m_e = 1 \text{ outer}, \; 2 \text{ shared}",
            r"A_x = A_d = \frac{v}{f_y}, \quad A_e = \frac{\max(N_a, N_b)}{f_y}",
            r"Q = q a b",
        ],
    },
    "mechanical/R-9401": {
        "group": "concrete-columns",
        "slug": "r-9401-lift-slab-columns",
        "featured_case": "R-9401-V1",
        "guidance": (
            "Use this while slabs are lifted along the columns. It checks that all columns together do not "
            "buckle, and gives the moment for each column."
        ),
        "formulas_latex": [
            r"l_0 = 2 H_{nl}, \quad H_{nl} = H_j \text{ while lifting, else the height of the highest parked slab}",
            r"\beta = x - \frac{\sin(\pi x)}{\pi}, \quad x = \frac{H_{il}}{H_{nl}}",
            r"\gamma_1 = 1 - \frac{0.75 \cos^2(\pi x_1 / 2)}{1 - x_1}, \quad x_1 = \frac{H_l}{H_{nl}}",
            r"G_{0c} = 0.315 g_{01} H_c \left(\frac{H_c}{H_{nl}}\right)^2",
            r"F_c = \Sigma G_{0i} \beta_i + G_{01} \gamma_1 + G_{0c} + G_0",
            r"M = \Sigma W_i H_{il} + \frac{w H_c^2}{2} + \frac{\Sigma G_{0i} H_{il}}{1000}",
            r"e_0 = \frac{M}{N}, \quad \alpha_s \text{ from Table 4.2.9}",
            r"F_{cr} = \frac{\pi^2 \alpha_s \xi E I}{l_0^2}",
            r"\eta = \frac{1}{1 - 1.10 F_c / F_{cr}} \le 3",
            r"M_d = \eta M",
        ],
    },
    "mechanical/R-9402": {
        "group": "concrete-analysis",
        "slug": "r-9402-box-culvert-frame",
        "featured_case": "R-9402-V1",
        "guidance": (
            "Use this for a culvert, a small underpass or a duct with one cell. It gives the moments and "
            "forces for one metre along the box. Run it with the largest and the smallest side pressure, "
            "because each can be worse for some part."
        ),
        "formulas_latex": [
            r"q_1 = q_t + \gamma_G \gamma t_1, \quad q_3 = q_1 + \frac{2 G_w}{L}, \quad G_w = \gamma_G \gamma t_2 \left( H - \frac{t_1 + t_3}{2} \right)",
            r"k_1 = \frac{t_1^3}{L}, \quad k_2 = \frac{t_2^3}{H}, \quad k_3 = \frac{t_3^3}{L}",
            r"M_1 = \frac{q_1 L^2}{12} - 2 k_1 \varphi_1 = H^2 \left( \frac{p_1}{20} + \frac{p_2}{30} \right) + k_2 (4 \varphi_1 - 2 \varphi_2)",
            r"M_2 = \frac{q_3 L^2}{12} - 2 k_3 \varphi_2 = H^2 \left( \frac{p_1}{30} + \frac{p_2}{20} \right) + k_2 (4 \varphi_2 - 2 \varphi_1)",
            r"M_3 = \frac{q_1 L^2}{8} - M_1, \quad M_4 = \frac{q_3 L^2}{8} - M_2",
            r"N_1 = \frac{H (2 p_1 + p_2)}{6} + \frac{M_1 - M_2}{H}, \quad N_2 = \frac{H (p_1 + p_2)}{2} - N_1, \quad N_3 = \frac{q_3 L}{2}",
            r"M_5 = \max_y \left[ N_1 y - \frac{p_1 y^2}{2} - \frac{(p_2 - p_1) y^3}{6 H} - M_1 \right]",
            r"M_{1f} = M_1 - \frac{q_1 L t_2}{4} + \frac{q_1 t_2^2}{8}",
            r"V_1 = \frac{q_1 (L - t_2)}{2}, \quad V_2 = \frac{q_3 (L - t_2)}{2}",
        ],
    },
    "mechanical/R-9403": {
        "group": "concrete-bending",
        "slug": "r-9403-pipe-rack-beam",
        "featured_case": "R-9403-V1",
        "guidance": (
            "Use this for the cross beam of a pipe rack. Pipes press down on it, and they also rub and pull "
            "sideways when they get warm. Enter design loads for the worst case."
        ),
        "formulas_latex": [
            r"\text{Hinged: } M_v = \frac{q_v l_0^2}{8} + \frac{P_v l_0}{4}, \quad M_h \text{ with } q_h, P_h",
            r"\text{Fixed: } M_{ve} = \frac{q_v l_0^2}{12} + \frac{P_v l_0}{8}, \quad M_v = \frac{q_v l_0^2}{24} + \frac{P_v l_0}{8}",
            r"V_v = \frac{q_v l_0 + P_v}{2}, \quad V_h = \frac{q_h l_0 + P_h}{2}",
            r"\text{Pressed corner at } 0.0033, \; \text{block of } \alpha_1 f_c \text{ over } \beta_1 x_c",
            r"-f_y \le \sigma_s = E_s \varepsilon_s \le f_y, \quad \sum \sigma_s A_{si} + \alpha_1 f_c A_c = 0",
            r"\theta \text{ so that } \frac{M_{uh}}{M_{uv}} = \frac{M_h}{M_v}",
            r"M_u = \sqrt{M_{uv}^2 + M_{uh}^2}, \quad \eta_m = \frac{\sqrt{M_v^2 + M_h^2}}{M_u}, \quad \eta = \max (\eta_m, \eta_e)",
        ],
    },
    "mechanical/R-9404": {
        "group": "concrete-tall",
        "slug": "r-9404-concrete-pole",
        "featured_case": "R-9404-V1",
        "guidance": (
            "Use this for a round concrete pole that carries a lamp or a line. It gives the moment at the "
            "ground, with the part that comes from bending over."
        ),
        "formulas_latex": [
            r"w(z) = \gamma_w w_k \mu_s d(z)",
            r"F = \gamma_w F_w + \gamma_z F_z",
            r"M_1 = F H + \int w(z) z \, dz, \quad V = F + \int w(z) \, dz",
            r"B = k E_c I(z), \quad \Delta M = \Sigma \gamma_G G_j Y_j \text{ with the full movement } Y \text{, repeated until it stands still}",
            r"N = \gamma_G \left(G_t + \int \gamma A(z) \, dz\right)",
            r"M = M_1 + \Delta M",
            r"M_u \text{ from GB/T 50010, E.0.3, for a ring with } N",
        ],
    },
    "mechanical/R-9405": {
        "group": "concrete-walls",
        "slug": "r-9405-roof-parapet",
        "featured_case": "R-9405-V1",
        "guidance": (
            "Use this for the parapet at the edge of a roof. It finds the bars at its foot for wind, people "
            "leaning on it and an earthquake."
        ),
        "formulas_latex": [
            r"k_E = \gamma \eta_c \zeta_1 \zeta_2 \alpha_{max}",
            r"F_E = k_E (G_w + G_c), \quad G_w = \gamma_c t h",
            r"M_1 = \gamma_G G_c e_c + \gamma_w w_k \frac{h^2}{2}",
            r"M_2 = \gamma_G G_c e_c + \gamma_Q q_r h + 0.6 \gamma_w w_k \frac{h^2}{2}",
            r"M_3 = \gamma_G G_c e_c + \gamma_{Eh} k_E \left(G_w \frac{h}{2} + G_c h\right) + 0.2 \gamma_w w_k \frac{h^2}{2}",
            r"M = \max(M_1, M_2, M_3) = f_y A_{sm} \left(h_0 - \frac{x}{2}\right), \quad x = \frac{f_y A_{sm}}{\alpha_1 f_c b}",
            r"A_{smin} = \max\left(0.2\%, 0.45 \frac{f_t}{f_y}\right) b t",
            r"\eta_v = \frac{V}{0.7 f_t b h_0}",
        ],
    },
    "mechanical/R-9501": {
        "group": "concrete-tall",
        "slug": "r-9501-storey-drift-limit",
        "featured_case": "R-9501-V1",
        "guidance": (
            "Use this after an elastic analysis under wind and under the frequent earthquake. Check every "
            "storey in both directions. The storey with the largest ratio is often in the middle of the "
            "height."
        ),
        "formulas_latex": [
            r"\theta = \frac{\Delta u}{h} \le \theta_l",
            r"H \le 150 \text{ m}: \; \theta_l = \frac{1}{550}, \; \frac{1}{800}, \; \frac{1}{1000}",
            r"H \ge 250 \text{ m}: \; \theta_l = \frac{1}{500} \text{, straight line in between}",
            r"\mu = \frac{\Delta u}{\Delta_a}, \quad \mu \le 1.2 \text{ wanted}",
            r"\mu_l = 1.5 \text{ (class a)}, \; 1.4 \text{ (class b)}, \; 1.6 \text{ if } \theta \le 0.4 \theta_l",
        ],
    },
    "mechanical/R-9502": {
        "group": "concrete-tall",
        "slug": "r-9502-stiffness-weight-ratio",
        "featured_case": "R-9502-V2",
        "guidance": (
            "Use this early, when only the size of the walls and frames is known. A building that is soft for "
            "its weight needs a second-order analysis. If the ratio is below the limit for stability, more "
            "stiffness is the only answer."
        ),
        "formulas_latex": [
            r"\text{Walls: } r = \frac{EJ_d}{H^2 G}, \quad r_1 = 1.4, \quad r_2 = 2.7",
            r"EJ_d = \frac{11 q H^4}{120 u}",
            r"\text{Frame: } r = \frac{D_i h_i}{G}, \quad D_i = \frac{V_i}{\Delta_i}, \quad r_1 = 10, \quad r_2 = 20",
            r"\text{Walls: } F_1 = \frac{1}{1 - 0.14 / r}, \quad F_2 = \frac{1}{1 - 0.28 / r}",
            r"\text{Frame: } F_1 = \frac{1}{1 - 1 / r}, \quad F_2 = \frac{1}{1 - 2 / r}",
        ],
    },
    "mechanical/R-9503": {
        "group": "concrete-tall",
        "slug": "r-9503-soft-storey",
        "featured_case": "R-9503-V1",
        "guidance": (
            "Use this for every pair of storeys, first of all for a high ground floor. In an earthquake a "
            "soft storey takes most of the movement and can fail alone. Take shear forces and drifts from the "
            "same earthquake analysis."
        ),
        "formulas_latex": [
            r"K = \frac{V}{\Delta}",
            r"\text{Frame: } \gamma = \frac{K_i}{K_1} \ge 0.7, \quad \gamma_3 = \frac{3 K_i}{K_1 + K_2 + K_3} \ge 0.8",
            r"\text{Walls: } \gamma = \frac{K_i}{K_1} \frac{h_i}{h_1} \ge 0.9",
            r"\text{Walls: } \gamma \ge 1.1 \text{ if } h_i > 1.5 h_1, \quad \gamma \ge 1.5 \text{ on a fixed base}",
            r"k = 1.25 \text{ or } 1, \quad V_d = k V_i",
        ],
    },
    "mechanical/R-9504": {
        "group": "concrete-tall",
        "slug": "r-9504-weak-storey",
        "featured_case": "R-9504-V1",
        "guidance": (
            "Use this when columns become smaller, walls end or a storey is higher than the next one. The "
            "strength counts with the bars as built, not with the bars that the analysis asks for."
        ),
        "formulas_latex": [
            r"Q_i = \frac{M_t + M_b}{H_n} + Q_w",
            r"\xi = \frac{Q_i}{Q_1}",
            r"\text{Class a: } \xi_1 = 0.80, \quad \xi_2 = 0.65",
            r"\text{Class b: } \xi_1 = \xi_2 = 0.75",
            r"k = 1.25 \text{ if } \xi < \xi_1, \quad V_d = k V_i",
        ],
    },
    "mechanical/R-9505": {
        "group": "concrete-tall",
        "slug": "r-9505-torsion-period-ratio",
        "featured_case": "R-9505-V1",
        "guidance": (
            "Use this to see if a building twists too easily. A stiff core in the middle with soft edges "
            "gives a long period of twisting. Walls or deep beams along the edges help most."
        ),
        "formulas_latex": [
            r"r_T = \frac{T_t}{T_1} \le r_l, \quad r_l = 0.90 \text{ or } 0.85",
            r"\mu = \frac{\max (\delta_1, \; \delta_2)}{\delta_a}, \quad \delta_a = \frac{\delta_1 + \delta_2}{2}",
            r"\mu \le 1.2 \text{ wanted}, \quad \mu \le \mu_l = 1.5 \text{ or } 1.4",
            r"\mu_l = 1.6 \text{ for a small drift}",
            r"\varphi = \frac{| \delta_1 - \delta_2 |}{B}",
        ],
    },
    "mechanical/R-9507": {
        "group": "concrete-tall",
        "slug": "r-9507-wind-comfort",
        "featured_case": "R-9507-V1",
        "guidance": (
            "Use this at the end of the design of a tall concrete building, with the accelerations from the "
            "load code or from a wind tunnel. People in homes notice the sway sooner than people in offices."
        ),
        "formulas_latex": [
            r"a_x, \; a_y \le a_{lim} = 0.15 \text{ m/s}^2 \text{ (homes)}, \; 0.25 \text{ m/s}^2 \text{ (offices, hotels)}",
            r"a_g = \frac{\max (a_x, \; a_y)}{9.81}",
            r"u = \max (a_x, \; a_y) \left( \frac{T_1}{2 \pi} \right)^2",
        ],
    },
    "mechanical/R-9508": {
        "group": "concrete-tall",
        "slug": "r-9508-base-zero-stress",
        "featured_case": "R-9508-V1",
        "guidance": (
            "Use this for the short direction of a tower, where side loads tip it most. A slender tower must "
            "press on the ground with its whole base. A lower one may lose contact under a small part."
        ),
        "formulas_latex": [
            r"M_o = M + V d, \quad e = \frac{M_o}{N} + e_0",
            r"e \le \frac{B}{6}: \; p = \frac{N}{B L} \left( 1 \pm \frac{6 e}{B} \right), \quad B_c = B",
            r"e > \frac{B}{6}: \; B_c = 3 \left( \frac{B}{2} - e \right), \quad p_{max} = \frac{2 N}{L B_c}",
            r"\zeta = 1 - \frac{B_c}{B} \le \zeta_l",
            r"\lambda = \frac{H}{B_b} > 4: \; \zeta_l = 0, \; e_l = \frac{B}{6}, \quad \text{else } \zeta_l = 15 \%, \; e_l = 0.217 B",
            r"S = \frac{N (B / 2 - e_0)}{M_o}",
        ],
    },
    "mechanical/R-9510": {
        "group": "concrete-tall",
        "slug": "r-9510-column-shortening",
        "featured_case": "R-9510-V1",
        "guidance": (
            "Use this for a tall building where highly pressed columns stand near a core that is pressed "
            "less. The floors between them end up sloping, and the beams there get extra moments."
        ),
        "formulas_latex": [
            r"E_c = 22000 \left(\frac{f_{ck} + 8}{10}\right)^{0.3} \text{ MPa}, \quad E_e = \frac{E_c}{1 + \varphi}",
            r"S_0 = E_c A_c + E_s A_s, \quad S = E_e A_c + E_s A_s, \quad \varepsilon_d = \frac{\varepsilon_{cs} E_e A_c}{S}",
            r"\text{levelled: } \delta(k) = h_s \left[\frac{k (n - k + 1) p}{S} + \frac{k (k - 1)}{2} p \left(\frac{1}{S} - \frac{1}{S_0}\right) + k \varepsilon_d\right]",
            r"\text{not levelled: } \delta(k) = h_s \sum_{i=1}^{k} \left[\frac{(n - i + 1) p}{S} + \varepsilon_d\right]",
            r"\Delta(k) = \delta_1(k) - \delta_2(k), \quad \Delta \text{ is the largest over all floors}",
            r"M_b = \frac{6 E_c}{1 + \varphi_b} \cdot \frac{I_b |\Delta|}{l_b^2}",
        ],
    },
    "mechanical/R-9601": {
        "group": "concrete-tall",
        "slug": "r-9601-seismic-performance-level",
        "featured_case": "R-9601-V1",
        "guidance": (
            "Use this when a tall building is designed for a chosen seismic performance level. Choose the "
            "level and the kind of member, and enter the forces of the design or the rare earthquake."
        ),
        "formulas_latex": [
            r"\gamma_G S_{GE} + 1.4 S_{Eh} + 0.5 S_{Ev} \le \frac{R_d}{\gamma_{RE}}, \quad \gamma_G = 1.3 \text{ or } 1 \quad (e = 1)",
            r"S_{GE} + S_{Eh} + 0.4 S_{Ev} \le R_k \quad (e = 2)",
            r"S_{GE} + 0.4 S_{Eh} + S_{Ev} \le R_k \quad \text{(long cantilever or span)}",
            r"V_{GE} + V_{Eh} \le 0.15 f_{ck} b h_0 \quad (e = 4)",
            r"V_{GE} + V_{Eh} - (0.25 f_{ak} A_a + 0.5 f_{spk} A_{sp}) \le 0.15 f_{ck} b h_0 \quad (e = 5)",
            r"\text{key: } (e_M, e_V) = (1,1), (1,1), (2,1), (2,2), (2,2) \text{ for } n = 1 \ldots 5",
            r"\text{vertical: } (1,1), (1,1), (2,1), (0,4), (0,4)",
            r"\text{energy: } (1,1), (2,1), (0,2), (0,0), (0,0)",
        ],
    },
    "mechanical/R-9603": {
        "group": "concrete-seismic",
        "slug": "r-9603-plastic-hinge",
        "featured_case": "R-9603-V1",
        "guidance": (
            "Use this when you have the curvatures of a section and want to know how far the whole member can "
            "rotate, for example for the hinges of a pushover model."
        ),
        "formulas_latex": [
            r"f_c = \frac{f_{cm}}{CF}, \quad f_y = \frac{f_{ym}}{CF}, \quad f_{yw} = \frac{f_{ywm}}{CF}, \quad CF = 1.35, 1.20 \text{ or } 1.00",
            r"\alpha = \left(1 - \frac{s_h}{2 b_0}\right) \left(1 - \frac{s_h}{2 h_0}\right) \left(1 - \frac{\Sigma b_i^2}{6 h_0 b_0}\right), \quad \sigma_2 = \frac{\alpha A_{sx} f_{yw}}{b s_h}",
            r"\text{cyclic: } f_{cc} = f_c \left[1 + 3.7 \left(\frac{\sigma_2}{f_c}\right)^{0.86}\right], \; \varepsilon_{cc} = 0.002 \left[1 + 5 \left(\frac{f_{cc}}{f_c} - 1\right)\right], \; \varepsilon_{cu} = 0.004 + 0.5 \frac{\sigma_2}{f_{cc}}",
            r"\text{cyclic: } L_{pl} = \frac{L_V}{30} + 0.2 h + 0.11 \frac{d_{bL} f_y}{\sqrt{f_c}}",
            r"\text{EN 1992-1-1: } f_{cc} = f_c + 5 \sigma_2 \text{ or } 1.125 f_c + 2.5 \sigma_2, \; \varepsilon_{cc} = 0.002 \left(\frac{f_{cc}}{f_c}\right)^2, \; \varepsilon_{cu} = 0.0035 + 0.2 \frac{\sigma_2}{f_c}",
            r"\text{EN 1992-1-1: } L_{pl} = 0.1 L_V + 0.17 h + 0.24 \frac{d_{bL} f_y}{\sqrt{f_c}}",
            r"\theta_y = \varphi_y \frac{L_V + a_V z}{3} + 0.0014 \left(1 + 1.5 \frac{h}{L_V}\right) + \frac{\varphi_y d_{bL} f_y}{8 \sqrt{f_c}}, \quad z = d - d'",
            r"\theta_m = \theta_y + (\varphi_u - \varphi_y) L_{pl} \left(1 - \frac{0.5 L_{pl}}{L_V}\right)",
            r"\theta_u = \frac{\theta_m}{\gamma_{el}}, \quad \gamma_{el} = 1.0 \text{ (secondary)}, \; 1.7 \text{ (cyclic)}, \; 2.0 \text{ (EN 1992-1-1)}",
            r"\theta_{SD} = 0.75 \theta_u",
        ],
    },
    "mechanical/R-9605": {
        "group": "concrete-seismic",
        "slug": "r-9605-moment-rotation-curve",
        "featured_case": "R-9605-V1",
        "guidance": (
            "Use this to get the hinge data and the stiffness of a column or beam for an earthquake analysis "
            "of an existing building. It needs only the section, the bars and the axial force."
        ),
        "formulas_latex": [
            r"f_c = \frac{f_{cm}}{CF}, \quad f_y = \frac{f_{ym}}{CF}, \quad f_{yw} = \frac{f_{ywm}}{CF}, \quad E_c = 22000 \left(\frac{f_c}{10}\right)^{0.3} \text{ MPa}",
            r"N = \int \sigma_c b \, dy + A_s' \sigma_s' - A_s f_y, \quad \varphi_y = \frac{f_y}{E_s (d - x)}, \quad \sigma_s' = E_s \varphi_y (x - d') \le f_y",
            r"\sigma_c = f_c \left[\frac{2 \varepsilon}{0.002} - \left(\frac{\varepsilon}{0.002}\right)^2\right], \quad \sigma_c = f_c \text{ above } 0.002; \quad \varepsilon = \varphi_y y; \quad \varepsilon_c = \varphi_y x \le 0.0035",
            r"M_y = \int \sigma_c b \left(\frac{h}{2} - x + y\right) dy + A_s' \sigma_s' \left(\frac{h}{2} - d'\right) + A_s f_y \left(d - \frac{h}{2}\right)",
            r"\theta_y = \varphi_y \frac{L_V + a_V z}{3} + 0.0014 \left(1 + 1.5 \frac{h}{L_V}\right) \frac{M_y}{M_{y0}} + \frac{\varphi_y d_{bL} f_y}{8 \sqrt{f_c}}, \quad z = d - d'",
            r"\theta_m = \theta_y + k \cdot 0.0145 \cdot 0.25^\nu \left[\frac{\max(0.01, \omega')}{\max(0.01, \omega)}\right]^{0.3} f_c^{0.2} \min\left(9, \frac{L_V}{h}\right)^{0.35} 25^{\alpha \rho_{sx} f_{yw} / f_c}",
            r"\theta_u = \theta_y + \frac{\theta_m - \theta_y}{\gamma_{el}}, \quad \gamma_{el} = 1.8 \text{ (primary) or } 1.0; \quad \theta_{SD} = 0.75 \theta_u",
            r"\text{laps: } A_s', \omega' \text{ count twice}; \; f_y \min\left[1, \frac{l_o}{0.3 d_{bL} f_y / \sqrt{f_c}}\right] \text{ in } \varphi_y, M_y; \; k = \min\left(1, \frac{l_o}{l_{ou}}\right)",
            r"l_{ou} = \frac{d_{bL} f_y}{(1.05 + 14.5 \alpha_l \rho_{sx} f_{yw} / f_c) \sqrt{f_c}}, \quad \alpha_l = \left(1 - \frac{s_h}{2 b_0}\right) \left(1 - \frac{s_h}{2 h_0}\right) n_r",
            r"K_e = \frac{M_y L_V}{3 \theta_y}",
        ],
    },
    "mechanical/R-9701": {
        "group": "concrete-formwork",
        "slug": "r-9701-formwork-panel-ties",
        "featured_case": "R-9701-V1",
        "guidance": (
            "Use this to space the joists, walers and ties of formwork for walls, columns and slabs. Get the "
            "pressure of the fresh concrete first. Often the deflection of the panel decides the spacing of "
            "the joists."
        ),
        "formulas_latex": [
            r"p = \gamma_0 \gamma_R (1.35 \alpha G_k + 1.4 \psi_c Q_k), \quad \alpha = 0.9 \text{ or } 1",
            r"M = 0.1 q l^2 \text{ or } 0.125 q l^2, \quad \sigma = \frac{M}{W}",
            r"w = \frac{0.0069 g l^4}{E I} \text{ or } \frac{5 g l^4}{384 E I}",
            r"\text{Panel: } q = p, \; l = l_1. \quad \text{Joist: } q = p l_1, \; l = l_2. \quad \text{Waler: } q = p l_2, \; l = l_3",
            r"F = p l_2 l_3",
        ],
    },
    "mechanical/R-9702": {
        "group": "concrete-formwork",
        "slug": "r-9702-shoring-post",
        "featured_case": "R-9702-V1",
        "guidance": (
            "Use this for the posts below slab and beam formwork. A coupler hangs the load on the side of the "
            "post, which bends it, so it carries much less than an adjustable head. Failures of shoring "
            "towers kill people. Let a qualified engineer check the whole tower."
        ),
        "formulas_latex": [
            r"N = \gamma_0 \gamma_R (1.35 N_G + 1.4 \psi_c N_Q)",
            r"M = N e + \gamma_0 \gamma_R 1.4 \psi_c M_w, \quad e \ge 50 \text{ or } 100 \text{ mm with couplers}",
            r"\eta_1 = \frac{N}{A f} + \frac{M}{1.15 W f} \le 1",
            r"\eta_2 = \frac{N}{\varphi A f} + \frac{M}{1.15 W f \left( 1 - 0.8 \frac{N}{N_E} \right)} \le 1, \quad N_E = \frac{\pi^2 E A}{1.1 \lambda^2}",
            r"\lambda = \frac{l_0}{i} \le 180",
            r"N_G + N_Q \le N_c = 12 \text{ kN or } 10 \text{ kN with couplers}",
        ],
    },
    "mechanical/R-9703": {
        "group": "concrete-formwork",
        "slug": "r-9703-shoring-overturning",
        "featured_case": "R-9703-V1",
        "guidance": (
            "Use this for tall and narrow shoring towers. The time before casting is often the worst, because "
            "the light tower has little weight to hold it in the wind."
        ),
        "formulas_latex": [
            r"\gamma_0 M_o \le M_r",
            r"M_{o1} = 1.4 \gamma_0 F_w z_w, \quad M_{r1} = 0.9 G_1 \frac{B}{2}",
            r"M_{o2} = 1.4 \gamma_0 \max (Q_3 H, \; F_w z_w), \quad M_{r2} = 0.9 (G_1 + G_2) \frac{B}{2}",
            r"Q_3 = 0.02 (G_1 + G_2)",
            r"\lambda = \frac{H}{B} \le 3",
            r"F_t = \frac{\max (M_o - M_r)}{H}",
        ],
    },
    "mechanical/R-9704": {
        "group": "concrete-formwork",
        "slug": "r-9704-shored-floor-loads",
        "featured_case": "R-9704-V1",
        "guidance": (
            "Use this to plan how many levels of shores stay in place and when they may go. The largest load "
            "often hits a floor that is only two or three cycles old, and it is about twice its own weight."
        ),
        "formulas_latex": [
            r"k_r = 50 \%, \; 75 \% \text{ or } 100 \%",
            r"f_{min} = k_r f_{cu,k}",
            r"\Delta q = \frac{g + g_f}{m} \quad \text{(new floor)}",
            r"\Delta q = \frac{P - g_f}{m} \quad \text{(lowest shores out)}",
            r"q_{max} = k_{max} g + q_w, \quad \eta_f = \frac{q_{max}}{k_s q_R}",
            r"q_g = m (g + g_f) + q_w",
        ],
    },
    "mechanical/R-9705": {
        "group": "concrete-formwork",
        "slug": "r-9705-equivalent-age",
        "featured_case": "R-9705-V1",
        "guidance": (
            "Use this to decide when forms can be struck or tendons stressed in cold or warm weather. Enter "
            "the measured temperature of the concrete, not of the air. Confirm the result with cubes that "
            "were kept beside the member."
        ),
        "formulas_latex": [
            r"t_T = \sum r_i t_i, \quad r_i = \exp \left( 13.65 - \frac{4000}{273 + T_i} \right)",
            r"\beta_{cc} = \exp \left[ s \left( 1 - \sqrt{\frac{28}{t_T}} \right) \right], \quad s = 0.38, \; 0.25, \; 0.20",
            r"f_{cmt} = \beta_{cc} (f_{ck} + 8 \text{ MPa})",
            r"f_{ckt} = f_{cmt} - 8 \text{ MPa} \le f_{ck}, \quad t_T > 3 \text{ days}",
            r"t_n = \frac{28}{\left[ 1 - \ln (f_n / (f_{ck} + 8 \text{ MPa})) / s \right]^2}",
            r"t_w = \frac{t_n - t_T}{r_T} \ge 0",
        ],
    },
    "mechanical/R-9802": {
        "group": "concrete-mix",
        "slug": "r-9802-core-strength-batch",
        "featured_case": "R-9802-V1",
        "guidance": (
            "Use this when you doubt the strength of concrete that is already in place. Drill cores from the "
            "whole batch, test them, and enter their mean and their standard deviation. The upper limit is "
            "the strength of the batch."
        ),
        "formulas_latex": [
            r"f_{e1} = f_m - k_1 s_{cu}, \quad f_{e2} = f_m - k_2 s_{cu}",
            r"P(T \le k_1 \sqrt{n}) = 0.05, \quad P(T \le k_2 \sqrt{n}) = 0.95 \text{ (small cores } 0.90)",
            r"T: \text{ noncentral } t, \; n - 1 \text{ degrees of freedom}, \; \text{shift } 1.645 \sqrt{n}",
            r"\Delta_f = f_{e1} - f_{e2} \le \Delta_a = \max (5 \text{ MPa}, \; 0.10 f_m)",
            r"v_c = \frac{s_{cu}}{f_m}",
        ],
    },
    "mechanical/R-9803": {
        "group": "concrete-mix",
        "slug": "r-9803-site-test-interval",
        "featured_case": "R-9803-V1",
        "guidance": (
            "Use this when you tested the concrete of a building at many places and need one strength for all "
            "of it. If the interval is too wide, take more tests or split the batch."
        ),
        "formulas_latex": [
            r"x_u = m_x - k_u s_x, \quad x_l = m_x - k_l s_x",
            r"P(T \le k_u \sqrt{n}) = 0.05, \quad P(T \le k_l \sqrt{n}) = 0.95 \; \text{or } 0.90",
            r"T \text{: noncentral t distribution, } n - 1 \text{ degrees of freedom, shift } 1.645 \sqrt{n}",
            r"\mu_u = m_x + k_m s_x, \quad k_m = \frac{t_{0.95}}{\sqrt{n}}",
            r"\mu_l = m_x - k_m s_x \quad (t_{0.90} \text{ for the confidence } 0.85)",
            r"\Delta_x = x_u - x_l \le \Delta_a = \max [5 \text{ MPa}, \; 0.05 (x_u + x_l)]",
        ],
    },
    "mechanical/R-9804": {
        "group": "concrete-analysis",
        "slug": "r-9804-member-load-test",
        "featured_case": "R-9804-V1",
        "guidance": (
            "Use this to plan a load test of a beam or slab and to judge the result. It gives the weights to "
            "put on, the largest deflection and the largest crack. The weights exclude the own weight of the "
            "member."
        ),
        "formulas_latex": [
            r"a_a = \frac{a_f}{\theta} \quad \text{(reinforced)}",
            r"a_a = \frac{a_f M_k}{M_q (\theta - 1) + M_k} \quad \text{(prestressed)}",
            r"a_a \le 1.2 a_c \quad \text{(if the design asks for it)}",
            r"a_s = v_m - \frac{v_l + v_r}{2} + a_g, \quad \eta = \frac{a_s}{a_a}",
            r"w_a = 0.07, 0.15, 0.20, 0.25 \text{ mm for a design limit of } 0.10, 0.20, 0.30, 0.40 \text{ mm}",
            r"Q_s = q_q - q_g \text{ (reinforced)}, \quad Q_s = q_k - q_g \text{ (prestressed)}",
            r"k_u = \gamma_0 \gamma_u \eta_s, \quad \gamma_0 = 1.1, 1.0, 0.9 \text{ for the classes one, two, three}",
            r"Q_u = k_u q_d - q_g, \quad Q_{max} = 1.60 \gamma_0 q_d - q_g",
            r"\gamma_{cr} = \frac{0.95 (\sigma_{pc} + \gamma_p f_{tk})}{\sigma_{sc}}, \quad Q_{cr} = \gamma_{cr} q_k - q_g",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
CONCRETE_SYMBOLS = {
    "A'_lf": r"A'_{lf}",
    "A'_smin": r"A'_{smin}",
    "A_60": r"A_{60}",
    "A_a1": r"A_{a1}",
    "A_b1": r"A_{b1}",
    "A_b2": r"A_{b2}",
    "A_bmin": r"A_{bmin}",
    "A_c1": r"A_{c1}",
    "A_c2": r"A_{c2}",
    "A_ch": r"A_{ch}",
    "A_co": r"A_{co}",
    "A_col": r"A_{col}",
    "A_cor": r"A_{cor}",
    "A_cs": r"A_{cs}",
    "A_ct": r"A_{ct}",
    "A_ej": r"A_{ej}",
    "A_emin": r"A_{emin}",
    "A_fp": r"A_{fp}",
    "A_h1": r"A_{h1}",
    "A_h2": r"A_{h2}",
    "A_half": r"A_{half}",
    "A_in": r"A_{in}",
    "A_lap": r"A_{lap}",
    "A_lb": r"A_{lb}",
    "A_lf": r"A_{lf}",
    "A_line": r"A_{line}",
    "A_lm": r"A_{lm}",
    "A_ln": r"A_{ln}",
    "A_lt": r"A_{lt}",
    "A_lw": r"A_{lw}",
    "A_max": r"A_{max}",
    "A_min": r"A_{min}",
    "A_p1": r"A_{p1}",
    "A_p2": r"A_{p2}",
    "A_pb": r"A_{pb}",
    "A_per": r"A_{per}",
    "A_pn": r"A_{pn}",
    "A_ps": r"A_{ps}",
    "A_px": r"A_{px}",
    "A_py": r"A_{py}",
    "A_rb": r"A_{rb}",
    "A_req": r"A_{req}",
    "A_rmin": r"A_{rmin}",
    "A_rt": r"A_{rt}",
    "A_rw": r"A_{rw}",
    "A_rwv": r"A_{rwv}",
    "A_s0": r"A_{s0}",
    "A_s1": r"A_{s1}",
    "A_s2": r"A_{s2}",
    "A_sM": r"A_{sM}",
    "A_sa": r"A_{sa}",
    "A_sb": r"A_{sb}",
    "A_sbn": r"A_{sbn}",
    "A_sc": r"A_{sc}",
    "A_sd": r"A_{sd}",
    "A_sf": r"A_{sf}",
    "A_sh": r"A_{sh}",
    "A_si": r"A_{si}",
    "A_side": r"A_{side}",
    "A_sk": r"A_{sk}",
    "A_skin": r"A_{skin}",
    "A_sl": r"A_{sl}",
    "A_sm": r"A_{sm}",
    "A_smin": r"A_{smin}",
    "A_sn": r"A_{sn}",
    "A_sp": r"A_{sp}",
    "A_sp2": r"A_{sp2}",
    "A_span": r"A_{span}",
    "A_ss": r"A_{ss}",
    "A_ss0": r"A_{ss0}",
    "A_st": r"A_{st}",
    "A_stl": r"A_{stl}",
    "A_sup": r"A_{sup}",
    "A_sv": r"A_{sv}",
    "A_sv0": r"A_{sv0}",
    "A_sv1": r"A_{sv1}",
    "A_svj": r"A_{svj}",
    "A_sw": r"A_{sw}",
    "A_sx": r"A_{sx}",
    "A_te": r"A_{te}",
    "A_tmin": r"A_{tmin}",
    "A_vf": r"A_{vf}",
    "A_vh": r"A_{vh}",
    "A_w1": r"A_{w1}",
    "A_w2": r"A_{w2}",
    "B_s1": r"B_{s1}",
    "B_s2": r"B_{s2}",
    "C_cr": r"C_{cr}",
    "C_min": r"C_{min}",
    "D_min": r"D_{min}",
    "D_φ": r"D_{\varphi}",
    "E_adj": r"E_{adj}",
    "E_c0": r"E_{c0}",
    "E_cd": r"E_{cd}",
    "E_ce": r"E_{ce}",
    "E_cm": r"E_{cm}",
    "E_cmt": r"E_{cmt}",
    "E_ef": r"E_{ef}",
    "E_eff": r"E_{eff}",
    "E_eq": r"E_{eq}",
    "E_fp": r"E_{fp}",
    "E_lcm": r"E_{lcm}",
    "E_lim": r"E_{lim}",
    "E_max": r"E_{max}",
    "E_rw": r"E_{rw}",
    "E_sp": r"E_{sp}",
    "E_sθ": r"E_{s\theta}",
    "F_2r": r"F_{2r}",
    "F_2s": r"F_{2s}",
    "F_BB": r"F_{BB}",
    "F_Ed": r"F_{Ed}",
    "F_Ehk": r"F_{Ehk}",
    "F_Evk": r"F_{Evk}",
    "F_VB": r"F_{VB}",
    "F_VEd": r"F_{VEd}",
    "F_bt": r"F_{bt}",
    "F_col": r"F_{col}",
    "F_cr": r"F_{cr}",
    "F_eq": r"F_{eq}",
    "F_hk": r"F_{hk}",
    "F_lim": r"F_{lim}",
    "F_line": r"F_{line}",
    "F_max": r"F_{max}",
    "F_per": r"F_{per}",
    "F_vk": r"F_{vk}",
    "G_01": r"G_{01}",
    "G_0c": r"G_{0c}",
    "G_0i": r"G_{0i}",
    "G_xy": r"G_{xy}",
    "H_1l": r"H_{1l}",
    "H_1x": r"H_{1x}",
    "H_Ed": r"H_{Ed}",
    "H_max": r"H_{max}",
    "H_we": r"H_{we}",
    "I_b0": r"I_{b0}",
    "I_cc": r"I_{cc}",
    "I_cr": r"I_{cr}",
    "I_ec": r"I_{ec}",
    "I_eff": r"I_{eff}",
    "I_ml": r"I_{ml}",
    "I_mu": r"I_{mu}",
    "I_req": r"I_{req}",
    "I_s1": r"I_{s1}",
    "I_se": r"I_{se}",
    "K_b1": r"K_{b1}",
    "K_b2": r"K_{b2}",
    "K_c1": r"K_{c1}",
    "K_c2": r"K_{c2}",
    "K_ec": r"K_{ec}",
    "K_φ": r"K_{\varphi}",
    "L_max": r"L_{max}",
    "L_pl": r"L_{pl}",
    "L_ups": r"L_{ups}",
    "M_00": r"M_{00}",
    "M_01": r"M_{01}",
    "M_02": r"M_{02}",
    "M_0Ed": r"M_{0Ed}",
    "M_0k": r"M_{0k}",
    "M_11": r"M_{11}",
    "M_12": r"M_{12}",
    "M_1G": r"M_{1G}",
    "M_1Gk": r"M_{1Gk}",
    "M_1Q": r"M_{1Q}",
    "M_1b": r"M_{1b}",
    "M_1c": r"M_{1c}",
    "M_1d": r"M_{1d}",
    "M_1f": r"M_{1f}",
    "M_1m": r"M_{1m}",
    "M_1s": r"M_{1s}",
    "M_1u": r"M_{1u}",
    "M_21": r"M_{21}",
    "M_22": r"M_{22}",
    "M_2G": r"M_{2G}",
    "M_2Gk": r"M_{2Gk}",
    "M_2Q": r"M_{2Q}",
    "M_2Qk": r"M_{2Qk}",
    "M_2b": r"M_{2b}",
    "M_2c": r"M_{2c}",
    "M_2d": r"M_{2d}",
    "M_2f": r"M_{2f}",
    "M_2m": r"M_{2m}",
    "M_2q": r"M_{2q}",
    "M_2s": r"M_{2s}",
    "M_2x": r"M_{2x}",
    "M_3b": r"M_{3b}",
    "M_3c": r"M_{3c}",
    "M_3m": r"M_{3m}",
    "M_4c": r"M_{4c}",
    "M_4m": r"M_{4m}",
    "M_5c": r"M_{5c}",
    "M_A0": r"M_{A0}",
    "M_A1": r"M_{A1}",
    "M_A2": r"M_{A2}",
    "M_B0": r"M_{B0}",
    "M_B1": r"M_{B1}",
    "M_B2": r"M_{B2}",
    "M_Bl": r"M_{Bl}",
    "M_Br": r"M_{Br}",
    "M_Cl": r"M_{Cl}",
    "M_Cr": r"M_{Cr}",
    "M_Ed": r"M_{Ed}",
    "M_Eh": r"M_{Eh}",
    "M_Ev": r"M_{Ev}",
    "M_GE": r"M_{GE}",
    "M_GQ": r"M_{GQ}",
    "M_M0": r"M_{M0}",
    "M_R1": r"M_{R1}",
    "M_R2": r"M_{R2}",
    "M_Rd": r"M_{Rd}",
    "M_Rk": r"M_{Rk}",
    "M_Rs": r"M_{Rs}",
    "M_Ry": r"M_{Ry}",
    "M_Rz": r"M_{Rz}",
    "M_aw": r"M_{aw}",
    "M_ax": r"M_{ax}",
    "M_ay": r"M_{ay}",
    "M_b1": r"M_{b1}",
    "M_b2": r"M_{b2}",
    "M_ba": r"M_{ba}",
    "M_bal": r"M_{bal}",
    "M_bc": r"M_{bc}",
    "M_bs": r"M_{bs}",
    "M_bua": r"M_{bua}",
    "M_bx": r"M_{bx}",
    "M_c1": r"M_{c1}",
    "M_c2": r"M_{c2}",
    "M_ca": r"M_{ca}",
    "M_col": r"M_{col}",
    "M_cr": r"M_{cr}",
    "M_de": r"M_{de}",
    "M_e1": r"M_{e1}",
    "M_e2": r"M_{e2}",
    "M_ec": r"M_{ec}",
    "M_el": r"M_{el}",
    "M_em": r"M_{em}",
    "M_ex": r"M_{ex}",
    "M_ext": r"M_{ext}",
    "M_ey": r"M_{ey}",
    "M_fi": r"M_{fi}",
    "M_h1": r"M_{h1}",
    "M_h2": r"M_{h2}",
    "M_he": r"M_{he}",
    "M_i1": r"M_{i1}",
    "M_i2": r"M_{i2}",
    "M_in": r"M_{in}",
    "M_ix": r"M_{ix}",
    "M_iy": r"M_{iy}",
    "M_lb": r"M_{lb}",
    "M_ld": r"M_{ld}",
    "M_lim": r"M_{lim}",
    "M_lt": r"M_{lt}",
    "M_m1": r"M_{m1}",
    "M_m2": r"M_{m2}",
    "M_max": r"M_{max}",
    "M_me": r"M_{me}",
    "M_min": r"M_{min}",
    "M_n1": r"M_{n1}",
    "M_n2": r"M_{n2}",
    "M_nc": r"M_{nc}",
    "M_neg": r"M_{neg}",
    "M_nm": r"M_{nm}",
    "M_nmax": r"M_{nmax}",
    "M_ns": r"M_{ns}",
    "M_o1": r"M_{o1}",
    "M_o2": r"M_{o2}",
    "M_ov": r"M_{ov}",
    "M_p1": r"M_{p1}",
    "M_p2": r"M_{p2}",
    "M_pc": r"M_{pc}",
    "M_pm": r"M_{pm}",
    "M_pos": r"M_{pos}",
    "M_pr1": r"M_{pr1}",
    "M_pr2": r"M_{pr2}",
    "M_qp": r"M_{qp}",
    "M_r1": r"M_{r1}",
    "M_r2": r"M_{r2}",
    "M_rb": r"M_{rb}",
    "M_req": r"M_{req}",
    "M_rt": r"M_{rt}",
    "M_s1": r"M_{s1}",
    "M_s2": r"M_{s2}",
    "M_t1": r"M_{t1}",
    "M_t2": r"M_{t2}",
    "M_tm": r"M_{tm}",
    "M_tua": r"M_{tua}",
    "M_u0": r"M_{u0}",
    "M_u1": r"M_{u1}",
    "M_uR": r"M_{uR}",
    "M_ua": r"M_{ua}",
    "M_ud": r"M_{ud}",
    "M_ue": r"M_{ue}",
    "M_uh": r"M_{uh}",
    "M_us": r"M_{us}",
    "M_ux": r"M_{ux}",
    "M_uy": r"M_{uy}",
    "M_ve": r"M_{ve}",
    "M_wu": r"M_{wu}",
    "M_x0": r"M_{x0}",
    "M_x1": r"M_{x1}",
    "M_x2": r"M_{x2}",
    "M_xd": r"M_{xd}",
    "M_y0": r"M_{y0}",
    "M_y1": r"M_{y1}",
    "M_y2": r"M_{y2}",
    "M_yd": r"M_{yd}",
    "M_θ": r"M_{\theta}",
    "N_0u": r"N_{0u}",
    "N_Ed": r"N_{Ed}",
    "N_Rd": r"N_{Rd}",
    "N_aw": r"N_{aw}",
    "N_ba": r"N_{ba}",
    "N_bal": r"N_{bal}",
    "N_cfst": r"N_{cfst}",
    "N_ha": r"N_{ha}",
    "N_hb": r"N_{hb}",
    "N_inca": r"N_{inca}",
    "N_incb": r"N_{incb}",
    "N_max": r"N_{max}",
    "N_min": r"N_{min}",
    "N_p0": r"N_{p0}",
    "N_p2": r"N_{p2}",
    "N_pe": r"N_{pe}",
    "N_pk": r"N_{pk}",
    "N_pq": r"N_{pq}",
    "N_s1": r"N_{s1}",
    "N_s2": r"N_{s2}",
    "N_sw": r"N_{sw}",
    "N_u0": r"N_{u0}",
    "N_uc": r"N_{uc}",
    "N_θ": r"N_{\theta}",
    "P_bx": r"P_{bx}",
    "P_by": r"P_{by}",
    "P_con": r"P_{con}",
    "P_m0": r"P_{m0}",
    "P_max": r"P_{max}",
    "P_mt": r"P_{mt}",
    "P_uw": r"P_{uw}",
    "P_uz": r"P_{uz}",
    "Q_cr": r"Q_{cr}",
    "Q_max": r"Q_{max}",
    "R_ax": r"R_{ax}",
    "R_class": r"R_{class}",
    "R_max": r"R_{max}",
    "R_min": r"R_{min}",
    "R_req": r"R_{req}",
    "R_ηfi": r"R_{\eta fi}",
    "S_Eh": r"S_{Eh}",
    "S_Ev": r"S_{Ev}",
    "S_GE": r"S_{GE}",
    "S_bua": r"S_{bua}",
    "T_0max": r"T_{0max}",
    "T_0min": r"T_{0min}",
    "T_Ed": r"T_{Ed}",
    "T_Rdc": r"T_{Rdc}",
    "T_avg": r"T_{avg}",
    "T_bx": r"T_{bx}",
    "T_fi": r"T_{fi}",
    "T_max": r"T_{max}",
    "T_min": r"T_{min}",
    "T_sp": r"T_{sp}",
    "T_tm": r"T_{tm}",
    "U_min": r"U_{min}",
    "V'_Ed": r"V'_{Ed}",
    "V_1x": r"V_{1x}",
    "V_45": r"V_{45}",
    "V_A0": r"V_{A0}",
    "V_B0": r"V_{B0}",
    "V_B1": r"V_{B1}",
    "V_B2": r"V_{B2}",
    "V_Ed": r"V_{Ed}",
    "V_Ef1": r"V_{Ef1}",
    "V_Eh": r"V_{Eh}",
    "V_Ev": r"V_{Ev}",
    "V_Ew": r"V_{Ew}",
    "V_Ew1": r"V_{Ew1}",
    "V_GE": r"V_{GE}",
    "V_Gb": r"V_{Gb}",
    "V_M0": r"V_{M0}",
    "V_Rc": r"V_{Rc}",
    "V_Rc1": r"V_{Rc1}",
    "V_Rc2": r"V_{Rc2}",
    "V_Rd": r"V_{Rd}",
    "V_Rdc": r"V_{Rdc}",
    "V_Rk": r"V_{Rk}",
    "V_Rmax": r"V_{Rmax}",
    "V_Rs": r"V_{Rs}",
    "V_Ru": r"V_{Ru}",
    "V_Ww": r"V_{Ww}",
    "V_Ww1": r"V_{Ww1}",
    "V_b0": r"V_{b0}",
    "V_bf": r"V_{bf}",
    "V_bp": r"V_{bp}",
    "V_br": r"V_{br}",
    "V_c0": r"V_{c0}",
    "V_c1": r"V_{c1}",
    "V_ca": r"V_{ca}",
    "V_cf": r"V_{cf}",
    "V_cfst": r"V_{cfst}",
    "V_cj": r"V_{cj}",
    "V_cm": r"V_{cm}",
    "V_co": r"V_{co}",
    "V_col": r"V_{col}",
    "V_cr": r"V_{cr}",
    "V_cs": r"V_{cs}",
    "V_cv": r"V_{cv}",
    "V_cw": r"V_{cw}",
    "V_cx": r"V_{cx}",
    "V_cy": r"V_{cy}",
    "V_f0": r"V_{f0}",
    "V_f1": r"V_{f1}",
    "V_fi": r"V_{fi}",
    "V_fil": r"V_{fil}",
    "V_fmax": r"V_{fmax}",
    "V_lRd,c": r"V_{lRd,c}",
    "V_lim": r"V_{lim}",
    "V_max": r"V_{max}",
    "V_max1": r"V_{max1}",
    "V_max2": r"V_{max2}",
    "V_min": r"V_{min}",
    "V_min1": r"V_{min1}",
    "V_min2": r"V_{min2}",
    "V_my": r"V_{my}",
    "V_rc": r"V_{rc}",
    "V_red": r"V_{red}",
    "V_s1": r"V_{s1}",
    "V_s2": r"V_{s2}",
    "V_sb": r"V_{sb}",
    "V_sp": r"V_{sp}",
    "V_sv": r"V_{sv}",
    "V_u0": r"V_{u0}",
    "V_uE": r"V_{uE}",
    "V_ua": r"V_{ua}",
    "V_ui": r"V_{ui}",
    "V_uo": r"V_{uo}",
    "V_ux": r"V_{ux}",
    "V_uy": r"V_{uy}",
    "V_wb": r"V_{wb}",
    "V_wj": r"V_{wj}",
    "V_wt": r"V_{wt}",
    "V_wy": r"V_{wy}",
    "V_y0": r"V_{y0}",
    "W'_tf": r"W'_{tf}",
    "W_tf": r"W_{tf}",
    "W_tw": r"W_{tw}",
    "a_1n": r"a_{1n}",
    "a_2max": r"a_{2max}",
    "a_2n": r"a_{2n}",
    "a_500": r"a_{500}",
    "a_cc": r"a_{cc}",
    "a_cr": r"a_{cr}",
    "a_cs": r"a_{cs}",
    "a_int": r"a_{int}",
    "a_lim": r"a_{lim}",
    "a_max": r"a_{max}",
    "a_min": r"a_{min}",
    "a_nh": r"a_{nh}",
    "a_nom": r"a_{nom}",
    "a_p2": r"a_{p2}",
    "a_req": r"a_{req}",
    "a_s0": r"a_{s0}",
    "a_s2": r"a_{s2}",
    "a_sb": r"a_{sb}",
    "a_sf": r"a_{sf}",
    "a_sg": r"a_{sg}",
    "a_sh": r"a_{sh}",
    "a_sj": r"a_{sj}",
    "a_sm": r"a_{sm}",
    "a_st": r"a_{st}",
    "a_st1": r"a_{st1}",
    "a_su": r"a_{su}",
    "a_sv": r"a_{sv}",
    "a_sw": r"a_{sw}",
    "a_vt": r"a_{vt}",
    "a_θ": r"a_{\theta}",
    "b'_af": r"b'_{af}",
    "b_af": r"b_{af}",
    "b_ce": r"b_{ce}",
    "b_col": r"b_{col}",
    "b_cor": r"b_{cor}",
    "b_ef": r"b_{ef}",
    "b_eff": r"b_{eff}",
    "b_fi": r"b_{fi}",
    "b_max": r"b_{max}",
    "b_min": r"b_{min}",
    "b_nh": r"b_{nh}",
    "b_req": r"b_{req}",
    "b_sp": r"b_{sp}",
    "c_AB": r"c_{AB}",
    "c_min": r"c_{min}",
    "cot θ": r"cot \theta",
    "d_bL": r"d_{bL}",
    "d_bM": r"d_{bM}",
    "d_bb": r"d_{bb}",
    "d_bw": r"d_{bw}",
    "d_cor": r"d_{cor}",
    "d_eq": r"d_{eq}",
    "d_fi": r"d_{fi}",
    "d_max": r"d_{max}",
    "d_min": r"d_{min}",
    "e_min": r"e_{min}",
    "e_p0": r"e_{p0}",
    "e_tot": r"e_{tot}",
    "f'_ck": r"f'_{ck}",
    "f'_cu": r"f'_{cu}",
    "f'_py": r"f'_{py}",
    "f'_tk": r"f'_{tk}",
    "f_Rd": r"f_{Rd}",
    "f_a1": r"f_{a1}",
    "f_ak": r"f_{ak}",
    "f_ay": r"f_{ay}",
    "f_bd": r"f_{bd}",
    "f_bed": r"f_{bed}",
    "f_bpd": r"f_{bpd}",
    "f_bpt": r"f_{bpt}",
    "f_c0": r"f_{c0}",
    "f_c1": r"f_{c1}",
    "f_c2": r"f_{c2}",
    "f_cM": r"f_{cM}",
    "f_cc": r"f_{cc}",
    "f_cd": r"f_{cd}",
    "f_cdc": r"f_{cdc}",
    "f_cdfat": r"f_{cdfat}",
    "f_ce": r"f_{ce}",
    "f_cf": r"f_{cf}",
    "f_ci": r"f_{ci}",
    "f_ck": r"f_{ck}",
    "f_ck0": r"f_{ck0}",
    "f_ckc": r"f_{ckc}",
    "f_ckt": r"f_{ckt}",
    "f_cm": r"f_{cm}",
    "f_cmt": r"f_{cmt}",
    "f_cp": r"f_{cp}",
    "f_cr": r"f_{cr}",
    "f_cs": r"f_{cs}",
    "f_ct": r"f_{ct}",
    "f_ctd": r"f_{ctd}",
    "f_ctk1": r"f_{ctk1}",
    "f_ctk2": r"f_{ctk2}",
    "f_ctm": r"f_{ctm}",
    "f_ctmt": r"f_{ctmt}",
    "f_cu": r"f_{cu}",
    "f_cu0": r"f_{cu0}",
    "f_cuk": r"f_{cuk}",
    "f_cur": r"f_{cur}",
    "f_cθ": r"f_{c\theta}",
    "f_e1": r"f_{e1}",
    "f_e2": r"f_{e2}",
    "f_ef": r"f_{ef}",
    "f_f0": r"f_{f0}",
    "f_fac": r"f_{fac}",
    "f_fdd": r"f_{fdd}",
    "f_fe": r"f_{fe}",
    "f_fl": r"f_{fl}",
    "f_fpc": r"f_{fpc}",
    "f_fpd": r"f_{fpd}",
    "f_fpk": r"f_{fpk}",
    "f_fr": r"f_{fr}",
    "f_ftk": r"f_{ftk}",
    "f_ftm": r"f_{ftm}",
    "f_fts": r"f_{fts}",
    "f_fu": r"f_{fu}",
    "f_fv": r"f_{fv}",
    "f_int": r"f_{int}",
    "f_j1": r"f_{j1}",
    "f_lcd": r"f_{lcd}",
    "f_lcm": r"f_{lcm}",
    "f_lctd": r"f_{lctd}",
    "f_lctm": r"f_{lctm}",
    "f_lim": r"f_{lim}",
    "f_m1": r"f_{m1}",
    "f_min": r"f_{min}",
    "f_p01": r"f_{p01}",
    "f_p1": r"f_{p1}",
    "f_pb": r"f_{pb}",
    "f_pc": r"f_{pc}",
    "f_pe": r"f_{pe}",
    "f_pi": r"f_{pi}",
    "f_pj": r"f_{pj}",
    "f_pk": r"f_{pk}",
    "f_pl": r"f_{pl}",
    "f_ps": r"f_{ps}",
    "f_ptk": r"f_{ptk}",
    "f_pu": r"f_{pu}",
    "f_px": r"f_{px}",
    "f_py": r"f_{py}",
    "f_rw": r"f_{rw}",
    "f_sc": r"f_{sc}",
    "f_sd": r"f_{sd}",
    "f_se": r"f_{se}",
    "f_sl": r"f_{sl}",
    "f_sp": r"f_{sp}",
    "f_spk": r"f_{spk}",
    "f_spθ": r"f_{sp\theta}",
    "f_st,r": r"f_{st,r}",
    "f_syθ": r"f_{sy\theta}",
    "f_t0": r"f_{t0}",
    "f_tf": r"f_{tf}",
    "f_tk": r"f_{tk}",
    "f_tkr": r"f_{tkr}",
    "f_tm": r"f_{tm}",
    "f_tr": r"f_{tr}",
    "f_y0": r"f_{y0}",
    "f_y1": r"f_{y1}",
    "f_yb": r"f_{yb}",
    "f_yh": r"f_{yh}",
    "f_yj": r"f_{yj}",
    "f_yk": r"f_{yk}",
    "f_ym": r"f_{ym}",
    "f_ys": r"f_{ys}",
    "f_yv": r"f_{yv}",
    "f_yv0": r"f_{yv0}",
    "f_ywk": r"f_{ywk}",
    "f_ywm": r"f_{ywm}",
    "h_01": r"h_{01}",
    "h_0i": r"h_{0i}",
    "h_0p": r"h_{0p}",
    "h_b0": r"h_{b0}",
    "h_c0": r"h_{c0}",
    "h_c1": r"h_{c1}",
    "h_c2": r"h_{c2}",
    "h_con": r"h_{con}",
    "h_cor": r"h_{cor}",
    "h_cr": r"h_{cr}",
    "h_ef": r"h_{ef}",
    "h_fmin": r"h_{fmin}",
    "h_jc": r"h_{jc}",
    "h_jw": r"h_{jw}",
    "h_min": r"h_{min}",
    "h_rw": r"h_{rw}",
    "h_sp": r"h_{sp}",
    "h_st": r"h_{st}",
    "h_w0": r"h_{w0}",
    "h_wmax": r"h_{wmax}",
    "h_δ": r"h_{\delta}",
    "i_min": r"i_{min}",
    "k_Ef": r"k_{Ef}",
    "k_Ew": r"k_{Ew}",
    "k_Ww": r"k_{Ww}",
    "k_cM": r"k_{cM}",
    "k_cm": r"k_{cm}",
    "k_cr": r"k_{cr}",
    "k_cs": r"k_{cs}",
    "k_ct": r"k_{ct}",
    "k_ec": r"k_{ec}",
    "k_lim": r"k_{lim}",
    "k_max": r"k_{max}",
    "k_λ": r"k_{\lambda}",
    "k_σ": r"k_{\sigma}",
    "l_0t": r"l_{0t}",
    "l_180": r"l_{180}",
    "l_90": r"l_{90}",
    "l_a1": r"l_{a1}",
    "l_a2": r"l_{a2}",
    "l_aE": r"l_{aE}",
    "l_ab": r"l_{ab}",
    "l_abE": r"l_{abE}",
    "l_ah": r"l_{ah}",
    "l_av": r"l_{av}",
    "l_bd": r"l_{bd}",
    "l_be": r"l_{be}",
    "l_bpd": r"l_{bpd}",
    "l_c1": r"l_{c1}",
    "l_c2": r"l_{c2}",
    "l_cl": r"l_{cl}",
    "l_cr": r"l_{cr}",
    "l_dc": r"l_{dc}",
    "l_dh": r"l_{dh}",
    "l_disp": r"l_{disp}",
    "l_ef": r"l_{ef}",
    "l_ex": r"l_{ex}",
    "l_ey": r"l_{ey}",
    "l_hb": r"l_{hb}",
    "l_lE": r"l_{lE}",
    "l_lim": r"l_{lim}",
    "l_max": r"l_{max}",
    "l_min": r"l_{min}",
    "l_n1": r"l_{n1}",
    "l_n2": r"l_{n2}",
    "l_nu": r"l_{nu}",
    "l_pt": r"l_{pt}",
    "l_pt1": r"l_{pt1}",
    "l_pt2": r"l_{pt2}",
    "l_sl": r"l_{sl}",
    "l_sp": r"l_{sp}",
    "l_ss": r"l_{ss}",
    "l_tr": r"l_{tr}",
    "l_y1": r"l_{y1}",
    "m_1e": r"m_{1e}",
    "m_2e": r"m_{2e}",
    "m_a0": r"m_{a0}",
    "m_b0": r"m_{b0}",
    "m_b1": r"m_{b1}",
    "m_c0": r"m_{c0}",
    "m_ca": r"m_{ca}",
    "m_cn": r"m_{cn}",
    "m_cp": r"m_{cp}",
    "m_f0": r"m_{f0}",
    "m_f1": r"m_{f1}",
    "m_g0": r"m_{g0}",
    "m_gs": r"m_{gs}",
    "m_max": r"m_{max}",
    "m_mn": r"m_{mn}",
    "m_mp": r"m_{mp}",
    "m_s0": r"m_{s0}",
    "m_sf": r"m_{sf}",
    "m_w0": r"m_{w0}",
    "m_w1": r"m_{w1}",
    "m_x1": r"m_{x1}",
    "m_x1s": r"m_{x1s}",
    "m_x2": r"m_{x2}",
    "m_x2s": r"m_{x2s}",
    "m_y1": r"m_{y1}",
    "m_y1s": r"m_{y1s}",
    "m_y2": r"m_{y2}",
    "m_y2s": r"m_{y2s}",
    "m_θ": r"m_{\theta}",
    "m_φ": r"m_{\varphi}",
    "n_max": r"n_{max}",
    "n_min": r"n_{min}",
    "n_Δ": r"n_{\Delta}",
    "n_θ": r"n_{\theta}",
    "n_θa": r"n_{\theta a}",
    "n_φ": r"n_{\varphi}",
    "p_1e": r"p_{1e}",
    "p_1m": r"p_{1m}",
    "p_2e": r"p_{2e}",
    "p_2m": r"p_{2m}",
    "p_ha": r"p_{ha}",
    "p_hc": r"p_{hc}",
    "p_hf": r"p_{hf}",
    "p_max": r"p_{max}",
    "p_min": r"p_{min}",
    "p_v1": r"p_{v1}",
    "p_v2": r"p_{v2}",
    "p_wa": r"p_{wa}",
    "p_wc": r"p_{wc}",
    "p_wf": r"p_{wf}",
    "p_Δ": r"p_{\Delta}",
    "q_Ed": r"q_{Ed}",
    "q_max": r"q_{max}",
    "r_c2": r"r_{c2}",
    "r_con": r"r_{con}",
    "r_ext": r"r_{ext}",
    "r_min": r"r_{min}",
    "r_out": r"r_{out}",
    "r_req": r"r_{req}",
    "r_α": r"r_{\alpha}",
    "r_λ": r"r_{\lambda}",
    "r_τ": r"r_{\tau}",
    "s_2m": r"s_{2m}",
    "s_Tmax": r"s_{Tmax}",
    "s_bm": r"s_{bm}",
    "s_cr": r"s_{cr}",
    "s_cu": r"s_{cu}",
    "s_end": r"s_{end}",
    "s_lim": r"s_{lim}",
    "s_max": r"s_{max}",
    "s_min": r"s_{min}",
    "s_rm": r"s_{rm}",
    "s_rw": r"s_{rw}",
    "s_sp": r"s_{sp}",
    "s_tm": r"s_{tm}",
    "s_un": r"s_{un}",
    "t_0c": r"t_{0c}",
    "t_cr": r"t_{cr}",
    "t_ef": r"t_{ef}",
    "t_min": r"t_{min}",
    "t_req": r"t_{req}",
    "t_rmin": r"t_{rmin}",
    "t_sp": r"t_{sp}",
    "t_φ": r"t_{\varphi}",
    "u_de": r"u_{de}",
    "u_ext": r"u_{ext}",
    "u_int": r"u_{int}",
    "u_out": r"u_{out}",
    "v_Ed": r"v_{Ed}",
    "v_Rcs": r"v_{Rcs}",
    "v_Rd": r"v_{Rd}",
    "v_Rdc": r"v_{Rdc}",
    "v_RdcH": r"v_{RdcH}",
    "v_ct": r"v_{ct}",
    "v_ext": r"v_{ext}",
    "v_int": r"v_{int}",
    "v_max": r"v_{max}",
    "v_v1": r"v_{v1}",
    "v_v2": r"v_{v2}",
    "w_Cl": r"w_{Cl}",
    "w_Clmax": r"w_{Clmax}",
    "w_amax": r"w_{amax}",
    "w_fi": r"w_{fi}",
    "w_k1": r"w_{k1}",
    "w_lim": r"w_{lim}",
    "w_max": r"w_{max}",
    "w_min": r"w_{min}",
    "x_cr": r"x_{cr}",
    "x_fb": r"x_{fb}",
    "x_lim": r"x_{lim}",
    "x_min": r"x_{min}",
    "x_tr": r"x_{tr}",
    "y_p2": r"y_{p2}",
    "y_s2": r"y_{s2}",
    "z_max": r"z_{max}",
    "z_oc": r"z_{oc}",
    "z_opt": r"z_{opt}",
    "Δ": r"\Delta",
    "Δ H": r"\Delta H",
    "Δ L": r"\Delta L",
    "Δ Q": r"\Delta Q",
    "Δ T": r"\Delta T",
    "Δ T_a": r"\Delta T_a",
    "Δ T_m": r"\Delta T_m",
    "Δ a_2": r"\Delta a_2",
    "Δ a_3": r"\Delta a_3",
    "Δ f_p": r"\Delta f_p",
    "Δ f_s": r"\Delta f_s",
    "Δ p": r"\Delta p",
    "Δ u": r"\Delta u",
    "Δ λ": r"\Delta \lambda",
    "Δ μ": r"\Delta \mu",
    "Δ ρ": r"\Delta \rho",
    "Δ σ_p": r"\Delta \sigma_p",
    "Δ σ_s": r"\Delta \sigma_s",
    "ΔF_d": r"\Delta F_d",
    "ΔF_td": r"\Delta F_{td}",
    "ΔH": r"\Delta H",
    "ΔL": r"\Delta L",
    "ΔL_1": r"\Delta L_1",
    "ΔL_2": r"\Delta L_2",
    "ΔL_d": r"\Delta L_d",
    "ΔL_max": r"\Delta L_{max}",
    "ΔL_min": r"\Delta L_{min}",
    "ΔL_p": r"\Delta L_p",
    "ΔL_p1": r"\Delta L_{p1}",
    "ΔL_p2": r"\Delta L_{p2}",
    "ΔL_p3": r"\Delta L_{p3}",
    "ΔM": r"\Delta M",
    "ΔN": r"\Delta N",
    "ΔT": r"\Delta T",
    "ΔT_c": r"\Delta T_c",
    "ΔT_h": r"\Delta T_h",
    "ΔT_s": r"\Delta T_s",
    "ΔT_st": r"\Delta T_{st}",
    "Δ_0": r"\Delta_0",
    "Δ_1": r"\Delta_1",
    "Δ_2": r"\Delta_2",
    "Δ_3": r"\Delta_3",
    "Δ_L": r"\Delta_L",
    "Δ_a": r"\Delta_a",
    "Δ_f": r"\Delta_f",
    "Δ_i": r"\Delta_i",
    "Δ_k": r"\Delta_k",
    "Δ_l": r"\Delta_l",
    "Δ_n": r"\Delta_n",
    "Δ_opt": r"\Delta_{opt}",
    "Δ_s": r"\Delta_s",
    "Δ_u": r"\Delta_u",
    "Δ_x": r"\Delta_x",
    "Δa": r"\Delta a",
    "Δa_2": r"\Delta a_2",
    "Δa_3": r"\Delta a_3",
    "Δf": r"\Delta f",
    "Δf_1": r"\Delta f_1",
    "Δf_2": r"\Delta f_2",
    "Δf_3": r"\Delta f_3",
    "Δf_4": r"\Delta f_4",
    "Δf_5": r"\Delta f_5",
    "Δf_6": r"\Delta f_6",
    "Δf_y": r"\Delta f_y",
    "Δf_yv": r"\Delta f_{yv}",
    "Δt": r"\Delta t",
    "Δu": r"\Delta u",
    "Δx": r"\Delta x",
    "Δε": r"\Delta \varepsilon",
    "Δσ": r"\Delta \sigma",
    "Δσ_1": r"\Delta \sigma_1",
    "Δσ_Rsk": r"\Delta \sigma_{Rsk}",
    "Δσ_csr": r"\Delta \sigma_{csr}",
    "Δσ_el": r"\Delta \sigma_{el}",
    "Δσ_lim": r"\Delta \sigma_{lim}",
    "Δσ_p": r"\Delta \sigma_p",
    "Δσ_pr": r"\Delta \sigma_{pr}",
    "Δσ_s": r"\Delta \sigma_s",
    "Δσ_sl": r"\Delta \sigma_{sl}",
    "Δσ_sv": r"\Delta \sigma_{sv}",
    "Δσ_μ": r"\Delta \sigma_{\mu}",
    "ΣA_st": r"\Sigma A_{st}",
    "ΣM": r"\Sigma M",
    "ΣM_e": r"\Sigma M_e",
    "ΣM_g": r"\Sigma M_g",
    "ΣP": r"\Sigma P",
    "ΣP_c": r"\Sigma P_c",
    "ΣP_u": r"\Sigma P_u",
    "Σb_i²": r"\Sigma b_{i²}",
    "Σy": r"\Sigma y",
    "α": r"\alpha",
    "α_0": r"\alpha_0",
    "α_0c": r"\alpha_{0c}",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
    "α_3": r"\alpha_3",
    "α_4": r"\alpha_4",
    "α_5": r"\alpha_5",
    "α_6": r"\alpha_6",
    "α_E": r"\alpha_E",
    "α_H": r"\alpha_H",
    "α_T": r"\alpha_T",
    "α_a": r"\alpha_a",
    "α_b": r"\alpha_b",
    "α_c": r"\alpha_c",
    "α_cc": r"\alpha_{cc}",
    "α_cv": r"\alpha_{cv}",
    "α_cw": r"\alpha_{cw}",
    "α_e": r"\alpha_e",
    "α_f": r"\alpha_f",
    "α_g": r"\alpha_g",
    "α_h": r"\alpha_h",
    "α_i": r"\alpha_i",
    "α_k": r"\alpha_k",
    "α_l": r"\alpha_l",
    "α_lcc": r"\alpha_{lcc}",
    "α_lct": r"\alpha_{lct}",
    "α_m": r"\alpha_m",
    "α_max": r"\alpha_{max}",
    "α_min": r"\alpha_{min}",
    "α_n": r"\alpha_n",
    "α_p": r"\alpha_p",
    "α_pl": r"\alpha_{pl}",
    "α_s": r"\alpha_s",
    "α_spt": r"\alpha_{spt}",
    "α_t": r"\alpha_t",
    "α_tm": r"\alpha_{tm}",
    "α_u": r"\alpha_u",
    "α_v": r"\alpha_v",
    "β": r"\beta",
    "β_1": r"\beta_1",
    "β_2": r"\beta_2",
    "β_a": r"\beta_a",
    "β_as": r"\beta_{as}",
    "β_b": r"\beta_b",
    "β_c": r"\beta_c",
    "β_cc": r"\beta_{cc}",
    "β_cor": r"\beta_{cor}",
    "β_d": r"\beta_d",
    "β_ds": r"\beta_{ds}",
    "β_f": r"\beta_f",
    "β_g": r"\beta_g",
    "β_h": r"\beta_h",
    "β_l": r"\beta_l",
    "β_lim": r"\beta_{lim}",
    "β_p": r"\beta_p",
    "β_s": r"\beta_s",
    "β_s0": r"\beta_{s0}",
    "β_t": r"\beta_t",
    "β_t0": r"\beta_{t0}",
    "β_u": r"\beta_u",
    "β_v": r"\beta_v",
    "γ": r"\gamma",
    "γ'_f": r"\gamma '_f",
    "γ_0": r"\gamma_0",
    "γ_1": r"\gamma_1",
    "γ_2": r"\gamma_2",
    "γ_3": r"\gamma_3",
    "γ_CE": r"\gamma_{CE}",
    "γ_D": r"\gamma_D",
    "γ_E": r"\gamma_E",
    "γ_E2": r"\gamma_{E2}",
    "γ_Eh": r"\gamma_{Eh}",
    "γ_Ev": r"\gamma_{Ev}",
    "γ_Ff": r"\gamma_{Ff}",
    "γ_G": r"\gamma_G",
    "γ_L": r"\gamma_L",
    "γ_Q": r"\gamma_Q",
    "γ_R": r"\gamma_R",
    "γ_RE": r"\gamma_{RE}",
    "γ_Rd": r"\gamma_{Rd}",
    "γ_Sf": r"\gamma_{Sf}",
    "γ_c": r"\gamma_c",
    "γ_cfi": r"\gamma_{cfi}",
    "γ_cr": r"\gamma_{cr}",
    "γ_ds": r"\gamma_{ds}",
    "γ_dv": r"\gamma_{dv}",
    "γ_e": r"\gamma_e",
    "γ_f": r"\gamma_f",
    "γ_fd": r"\gamma_{fd}",
    "γ_l": r"\gamma_l",
    "γ_min": r"\gamma_{min}",
    "γ_p": r"\gamma_p",
    "γ_s": r"\gamma_s",
    "γ_sc": r"\gamma_{sc}",
    "γ_sfi": r"\gamma_{sfi}",
    "γ_u": r"\gamma_u",
    "γ_w": r"\gamma_w",
    "γ_z": r"\gamma_z",
    "δ": r"\delta",
    "δ_1": r"\delta_1",
    "δ_1n": r"\delta_{1n}",
    "δ_2": r"\delta_2",
    "δ_2n": r"\delta_{2n}",
    "δ_90": r"\delta_{90}",
    "δ_M": r"\delta_M",
    "δ_c": r"\delta_c",
    "δ_cs": r"\delta_{cs}",
    "δ_cx": r"\delta_{cx}",
    "δ_cy": r"\delta_{cy}",
    "δ_lim": r"\delta_{lim}",
    "δ_min": r"\delta_{min}",
    "δ_mx": r"\delta_{mx}",
    "δ_my": r"\delta_{my}",
    "δ_ns": r"\delta_{ns}",
    "δ_s": r"\delta_s",
    "ε": r"\varepsilon",
    "ε_0": r"\varepsilon_0",
    "ε_1": r"\varepsilon_1",
    "ε_2": r"\varepsilon_2",
    "ε_a": r"\varepsilon_a",
    "ε_b": r"\varepsilon_b",
    "ε_c": r"\varepsilon_c",
    "ε_c1": r"\varepsilon_{c1}",
    "ε_c2": r"\varepsilon_{c2}",
    "ε_c2c": r"\varepsilon_{c2c}",
    "ε_c3": r"\varepsilon_{c3}",
    "ε_ca": r"\varepsilon_{ca}",
    "ε_cc": r"\varepsilon_{cc}",
    "ε_cd": r"\varepsilon_{cd}",
    "ε_cd0": r"\varepsilon_{cd0}",
    "ε_cr": r"\varepsilon_{cr}",
    "ε_crit": r"\varepsilon_{crit}",
    "ε_cs": r"\varepsilon_{cs}",
    "ε_cu": r"\varepsilon_{cu}",
    "ε_cu1": r"\varepsilon_{cu1}",
    "ε_cu2": r"\varepsilon_{cu2}",
    "ε_cu2c": r"\varepsilon_{cu2c}",
    "ε_cθ": r"\varepsilon_{c\theta}",
    "ε_el": r"\varepsilon_{el}",
    "ε_f": r"\varepsilon_f",
    "ε_f0": r"\varepsilon_{f0}",
    "ε_free": r"\varepsilon_{free}",
    "ε_inf": r"\varepsilon_{inf}",
    "ε_l": r"\varepsilon_l",
    "ε_lc1": r"\varepsilon_{lc1}",
    "ε_lc2": r"\varepsilon_{lc2}",
    "ε_lcu2": r"\varepsilon_{lcu2}",
    "ε_m": r"\varepsilon_m",
    "ε_p": r"\varepsilon_p",
    "ε_pθ": r"\varepsilon_{p\theta}",
    "ε_r": r"\varepsilon_r",
    "ε_rw0": r"\varepsilon_{rw0}",
    "ε_s": r"\varepsilon_s",
    "ε_s0": r"\varepsilon_{s0}",
    "ε_s1": r"\varepsilon_{s1}",
    "ε_sh": r"\varepsilon_{sh}",
    "ε_sp0": r"\varepsilon_{sp0}",
    "ε_su": r"\varepsilon_{su}",
    "ε_sθ": r"\varepsilon_{s\theta}",
    "ε_t": r"\varepsilon_t",
    "ε_tr": r"\varepsilon_{tr}",
    "ε_u": r"\varepsilon_u",
    "ε_uy": r"\varepsilon_{uy}",
    "ε_y": r"\varepsilon_y",
    "ε_Δ": r"\varepsilon_{\Delta}",
    "ζ": r"\zeta",
    "ζ_1": r"\zeta_1",
    "ζ_2": r"\zeta_2",
    "ζ_N": r"\zeta_N",
    "ζ_a": r"\zeta_a",
    "ζ_aE": r"\zeta_{aE}",
    "ζ_c": r"\zeta_c",
    "ζ_h": r"\zeta_h",
    "ζ_l": r"\zeta_l",
    "ζ_v": r"\zeta_v",
    "η": r"\eta",
    "η_0": r"\eta_0",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "η_3": r"\eta_3",
    "η_A": r"\eta_A",
    "η_C": r"\eta_C",
    "η_Cl": r"\eta_{Cl}",
    "η_E": r"\eta_E",
    "η_L": r"\eta_L",
    "η_M": r"\eta_M",
    "η_N": r"\eta_N",
    "η_P": r"\eta_P",
    "η_T": r"\eta_T",
    "η_V": r"\eta_V",
    "η_a": r"\eta_a",
    "η_b": r"\eta_b",
    "η_c": r"\eta_c",
    "η_cr": r"\eta_{cr}",
    "η_d": r"\eta_d",
    "η_e": r"\eta_e",
    "η_f": r"\eta_f",
    "η_g": r"\eta_g",
    "η_h": r"\eta_h",
    "η_i": r"\eta_i",
    "η_j": r"\eta_j",
    "η_jb": r"\eta_{jb}",
    "η_k": r"\eta_k",
    "η_l": r"\eta_l",
    "η_m": r"\eta_m",
    "η_max": r"\eta_{max}",
    "η_ns": r"\eta_{ns}",
    "η_o": r"\eta_o",
    "η_p": r"\eta_p",
    "η_r": r"\eta_r",
    "η_r1": r"\eta_{r1}",
    "η_s": r"\eta_s",
    "η_t": r"\eta_t",
    "η_u": r"\eta_u",
    "η_v": r"\eta_v",
    "η_vb": r"\eta_{vb}",
    "η_vc": r"\eta_{vc}",
    "η_w": r"\eta_w",
    "η_x": r"\eta_x",
    "η_y": r"\eta_y",
    "η_Δ": r"\eta_{\Delta}",
    "η_α": r"\eta_{\alpha}",
    "η_μ": r"\eta_{\mu}",
    "θ": r"\theta",
    "θ'": r"\theta '",
    "θ_0": r"\theta_0",
    "θ_1": r"\theta_1",
    "θ_2": r"\theta_2",
    "θ_3": r"\theta_3",
    "θ_4": r"\theta_4",
    "θ_5": r"\theta_5",
    "θ_6": r"\theta_6",
    "θ_E": r"\theta_E",
    "θ_M": r"\theta_M",
    "θ_P": r"\theta_P",
    "θ_R": r"\theta_R",
    "θ_SD": r"\theta_{SD}",
    "θ_b": r"\theta_b",
    "θ_c": r"\theta_c",
    "θ_f": r"\theta_f",
    "θ_h": r"\theta_h",
    "θ_i": r"\theta_i",
    "θ_l": r"\theta_l",
    "θ_m": r"\theta_m",
    "θ_max": r"\theta_{max}",
    "θ_pl": r"\theta_{pl}",
    "θ_s": r"\theta_s",
    "θ_t": r"\theta_t",
    "θ_u": r"\theta_u",
    "θ_un": r"\theta_{un}",
    "θ_x": r"\theta_x",
    "θ_y": r"\theta_y",
    "θ_yn": r"\theta_{yn}",
    "κ": r"\kappa",
    "κ_1": r"\kappa_1",
    "κ_2": r"\kappa_2",
    "κ_cr": r"\kappa_{cr}",
    "κ_u": r"\kappa_u",
    "λ": r"\lambda",
    "λ_0": r"\lambda_0",
    "λ_1": r"\lambda_1",
    "λ_2": r"\lambda_2",
    "λ_3": r"\lambda_3",
    "λ_Np": r"\lambda_{Np}",
    "λ_b": r"\lambda_b",
    "λ_c": r"\lambda_c",
    "λ_f": r"\lambda_f",
    "λ_h": r"\lambda_h",
    "λ_k": r"\lambda_k",
    "λ_l": r"\lambda_l",
    "λ_lim": r"\lambda_{lim}",
    "λ_low": r"\lambda_{low}",
    "λ_max": r"\lambda_{max}",
    "λ_r": r"\lambda_r",
    "λ_s": r"\lambda_s",
    "λ_t": r"\lambda_t",
    "λ_u": r"\lambda_u",
    "λ_up": r"\lambda_{up}",
    "λ_v": r"\lambda_v",
    "λ_x": r"\lambda_x",
    "λ_y": r"\lambda_y",
    "λ_z": r"\lambda_z",
    "λ_α": r"\lambda_{\alpha}",
    "μ": r"\mu",
    "μ_N": r"\mu_N",
    "μ_c": r"\mu_c",
    "μ_fi": r"\mu_{fi}",
    "μ_l": r"\mu_l",
    "μ_lim": r"\mu_{lim}",
    "μ_p": r"\mu_p",
    "μ_pl": r"\mu_{pl}",
    "μ_s": r"\mu_s",
    "μ_t": r"\mu_t",
    "μ_u": r"\mu_u",
    "μ_θ": r"\mu_{\theta}",
    "μ_φ": r"\mu_{\varphi}",
    "ν": r"\nu",
    "ν'": r"\nu '",
    "ν_1": r"\nu_1",
    "ν_d": r"\nu_d",
    "ν_max": r"\nu_{max}",
    "ν_y": r"\nu_y",
    "ξ": r"\xi",
    "ξ_1": r"\xi_1",
    "ξ_2": r"\xi_2",
    "ξ_b": r"\xi_b",
    "ξ_lim": r"\xi_{lim}",
    "ξ_max": r"\xi_{max}",
    "ξ_p": r"\xi_p",
    "ξ_pm": r"\xi_{pm}",
    "ξ_y": r"\xi_y",
    "ρ": r"\rho",
    "ρ'": r"\rho '",
    "ρ_0": r"\rho_0",
    "ρ_1": r"\rho_1",
    "ρ_1000": r"\rho_{1000}",
    "ρ_2": r"\rho_2",
    "ρ_a": r"\rho_a",
    "ρ_b": r"\rho_b",
    "ρ_c": r"\rho_c",
    "ρ_d": r"\rho_d",
    "ρ_e": r"\rho_e",
    "ρ_f": r"\rho_f",
    "ρ_g": r"\rho_g",
    "ρ_h": r"\rho_h",
    "ρ_h1": r"\rho_{h1}",
    "ρ_l": r"\rho_l",
    "ρ_ly": r"\rho_{ly}",
    "ρ_lz": r"\rho_{lz}",
    "ρ_m": r"\rho_m",
    "ρ_max": r"\rho_{max}",
    "ρ_min": r"\rho_{min}",
    "ρ_n": r"\rho_n",
    "ρ_o": r"\rho_o",
    "ρ_p": r"\rho_p",
    "ρ_r": r"\rho_r",
    "ρ_req": r"\rho_{req}",
    "ρ_s": r"\rho_s",
    "ρ_sh": r"\rho_{sh}",
    "ρ_sv": r"\rho_{sv}",
    "ρ_svm": r"\rho_{svm}",
    "ρ_sw": r"\rho_{sw}",
    "ρ_t": r"\rho_t",
    "ρ_te": r"\rho_{te}",
    "ρ_te1": r"\rho_{te1}",
    "ρ_v": r"\rho_v",
    "ρ_v0": r"\rho_{v0}",
    "ρ_v1": r"\rho_{v1}",
    "ρ_ve": r"\rho_{ve}",
    "ρ_vf": r"\rho_{vf}",
    "ρ_vmin": r"\rho_{vmin}",
    "ρ_void": r"\rho_{void}",
    "ρ_vs": r"\rho_{vs}",
    "ρ_w": r"\rho_w",
    "ρ_θ": r"\rho_{\theta}",
    "ρ_λ": r"\rho_{\lambda}",
    "σ": r"\sigma",
    "σ_0": r"\sigma_0",
    "σ_01": r"\sigma_{01}",
    "σ_02": r"\sigma_{02}",
    "σ_1": r"\sigma_1",
    "σ_1a": r"\sigma_{1a}",
    "σ_1b": r"\sigma_{1b}",
    "σ_2": r"\sigma_2",
    "σ_2a": r"\sigma_{2a}",
    "σ_2b": r"\sigma_{2b}",
    "σ_3": r"\sigma_3",
    "σ_4": r"\sigma_4",
    "σ_4r": r"\sigma_{4r}",
    "σ_4t": r"\sigma_{4t}",
    "σ_5": r"\sigma_5",
    "σ_5r": r"\sigma_{5r}",
    "σ_5t": r"\sigma_{5t}",
    "σ_Ed": r"\sigma_{Ed}",
    "σ_I": r"\sigma_I",
    "σ_II": r"\sigma_{II}",
    "σ_Rd": r"\sigma_{Rd}",
    "σ_a": r"\sigma_a",
    "σ_b": r"\sigma_b",
    "σ_b1": r"\sigma_{b1}",
    "σ_c": r"\sigma_c",
    "σ_c0": r"\sigma_{c0}",
    "σ_c1": r"\sigma_{c1}",
    "σ_c2": r"\sigma_{c2}",
    "σ_c3": r"\sigma_{c3}",
    "σ_cQ": r"\sigma_{cQ}",
    "σ_cc": r"\sigma_{cc}",
    "σ_ck": r"\sigma_{ck}",
    "σ_cl": r"\sigma_{cl}",
    "σ_cm": r"\sigma_{cm}",
    "σ_cmax": r"\sigma_{cmax}",
    "σ_cmin": r"\sigma_{cmin}",
    "σ_con": r"\sigma_{con}",
    "σ_con2": r"\sigma_{con2}",
    "σ_cp": r"\sigma_{cp}",
    "σ_ct": r"\sigma_{ct}",
    "σ_ctk": r"\sigma_{ctk}",
    "σ_ctq": r"\sigma_{ctq}",
    "σ_e": r"\sigma_e",
    "σ_end": r"\sigma_{end}",
    "σ_f": r"\sigma_f",
    "σ_fp": r"\sigma_{fp}",
    "σ_fp0": r"\sigma_{fp0}",
    "σ_fps": r"\sigma_{fps}",
    "σ_h": r"\sigma_h",
    "σ_i": r"\sigma_i",
    "σ_j": r"\sigma_j",
    "σ_l": r"\sigma_l",
    "σ_l1": r"\sigma_{l1}",
    "σ_l1s": r"\sigma_{l1s}",
    "σ_l2": r"\sigma_{l2}",
    "σ_l2s": r"\sigma_{l2s}",
    "σ_l3": r"\sigma_{l3}",
    "σ_l4": r"\sigma_{l4}",
    "σ_l5": r"\sigma_{l5}",
    "σ_l5s": r"\sigma_{l5s}",
    "σ_l5t": r"\sigma_{l5t}",
    "σ_l5u": r"\sigma_{l5u}",
    "σ_l6": r"\sigma_{l6}",
    "σ_lI": r"\sigma_{lI}",
    "σ_lII": r"\sigma_{lII}",
    "σ_lim": r"\sigma_{lim}",
    "σ_lmin": r"\sigma_{lmin}",
    "σ_m": r"\sigma_m",
    "σ_max": r"\sigma_{max}",
    "σ_min": r"\sigma_{min}",
    "σ_n": r"\sigma_n",
    "σ_net": r"\sigma_{net}",
    "σ_o": r"\sigma_o",
    "σ_p": r"\sigma_p",
    "σ_p0": r"\sigma_{p0}",
    "σ_p02": r"\sigma_{p02}",
    "σ_p1": r"\sigma_{p1}",
    "σ_p2": r"\sigma_{p2}",
    "σ_pc": r"\sigma_{pc}",
    "σ_pc1": r"\sigma_{pc1}",
    "σ_pc2": r"\sigma_{pc2}",
    "σ_pcb": r"\sigma_{pcb}",
    "σ_pcm": r"\sigma_{pcm}",
    "σ_pct": r"\sigma_{pct}",
    "σ_pd": r"\sigma_{pd}",
    "σ_pe": r"\sigma_{pe}",
    "σ_pe2": r"\sigma_{pe2}",
    "σ_pm": r"\sigma_{pm}",
    "σ_pm0": r"\sigma_{pm0}",
    "σ_pmax": r"\sigma_{pmax}",
    "σ_pt": r"\sigma_{pt}",
    "σ_pu": r"\sigma_{pu}",
    "σ_pv": r"\sigma_{pv}",
    "σ_px": r"\sigma_{px}",
    "σ_qp": r"\sigma_{qp}",
    "σ_r": r"\sigma_r",
    "σ_req": r"\sigma_{req}",
    "σ_s": r"\sigma_s",
    "σ_s0": r"\sigma_{s0}",
    "σ_s1": r"\sigma_{s1}",
    "σ_s1k": r"\sigma_{s1k}",
    "σ_s2": r"\sigma_{s2}",
    "σ_s2q": r"\sigma_{s2q}",
    "σ_sc": r"\sigma_{sc}",
    "σ_sd": r"\sigma_{sd}",
    "σ_site": r"\sigma_{site}",
    "σ_sk": r"\sigma_{sk}",
    "σ_sl": r"\sigma_{sl}",
    "σ_sp": r"\sigma_{sp}",
    "σ_sq": r"\sigma_{sq}",
    "σ_sum": r"\sigma_{sum}",
    "σ_t": r"\sigma_t",
    "σ_t1": r"\sigma_{t1}",
    "σ_ti": r"\sigma_{ti}",
    "σ_tl": r"\sigma_{tl}",
    "σ_tp": r"\sigma_{tp}",
    "σ_ts": r"\sigma_{ts}",
    "σ_u": r"\sigma_u",
    "σ_w": r"\sigma_w",
    "σ_x": r"\sigma_x",
    "σ_y": r"\sigma_y",
    "σ_φ": r"\sigma_{\varphi}",
    "τ": r"\tau",
    "τ_1": r"\tau_1",
    "τ_2": r"\tau_2",
    "τ_Rj": r"\tau_{Rj}",
    "τ_V": r"\tau_V",
    "τ_bd": r"\tau_{bd}",
    "τ_c": r"\tau_c",
    "τ_cmax": r"\tau_{cmax}",
    "τ_cr": r"\tau_{cr}",
    "τ_cw": r"\tau_{cw}",
    "τ_d": r"\tau_d",
    "τ_e": r"\tau_e",
    "τ_j": r"\tau_j",
    "τ_max": r"\tau_{max}",
    "τ_r": r"\tau_r",
    "τ_u": r"\tau_u",
    "τ_un": r"\tau_{un}",
    "τ_v": r"\tau_v",
    "τ_ve": r"\tau_{ve}",
    "τ_vw": r"\tau_{vw}",
    "φ": r"\varphi",
    "φM_b": r"\varphi M_b",
    "φM_n": r"\varphi M_n",
    "φM_n1": r"\varphi M_{n1}",
    "φM_n2": r"\varphi M_{n2}",
    "φP_b": r"\varphi P_b",
    "φP_c": r"\varphi P_c",
    "φP_j": r"\varphi P_j",
    "φP_max": r"\varphi P_{max}",
    "φP_nw": r"\varphi P_{nw}",
    "φV_c": r"\varphi V_c",
    "φV_n": r"\varphi V_n",
    "φV_s": r"\varphi V_s",
    "φ_0": r"\varphi_0",
    "φ_1": r"\varphi_1",
    "φ_2": r"\varphi_2",
    "φ_RH": r"\varphi_{RH}",
    "φ_a": r"\varphi_a",
    "φ_b": r"\varphi_b",
    "φ_c": r"\varphi_c",
    "φ_d": r"\varphi_d",
    "φ_ef": r"\varphi_{ef}",
    "φ_h": r"\varphi_h",
    "φ_m": r"\varphi_m",
    "φ_max": r"\varphi_{max}",
    "φ_min": r"\varphi_{min}",
    "φ_n": r"\varphi_n",
    "φ_p": r"\varphi_p",
    "φ_s": r"\varphi_s",
    "φ_t": r"\varphi_t",
    "φ_u": r"\varphi_u",
    "φ_w": r"\varphi_w",
    "φ_y": r"\varphi_y",
    "φv_c": r"\varphi v_c",
    "φv_n": r"\varphi v_n",
    "χ": r"\chi",
    "ψ": r"\psi",
    "ψ_1": r"\psi_1",
    "ψ_2": r"\psi_2",
    "ψ_T": r"\psi_T",
    "ψ_ae": r"\psi_{ae}",
    "ψ_br": r"\psi_{br}",
    "ψ_c": r"\psi_c",
    "ψ_d": r"\psi_d",
    "ψ_f": r"\psi_f",
    "ψ_q": r"\psi_q",
    "ψ_rw": r"\psi_{rw}",
    "ψ_sc": r"\psi_{sc}",
    "ψ_sp": r"\psi_{sp}",
    "ψ_vb": r"\psi_{vb}",
    "ψ_vc": r"\psi_{vc}",
    "ψ_vs": r"\psi_{vs}",
    "ψ_w": r"\psi_w",
    "ω": r"\omega",
    "ω_a": r"\omega_a",
    "ω_max": r"\omega_{max}",
    "ω_req": r"\omega_{req}",
    "ω_wd": r"\omega_{wd}",
}
