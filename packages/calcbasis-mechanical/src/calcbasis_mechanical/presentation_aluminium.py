"""Catalog presentation of the aluminium structure calculations (IDs A-1xxx to A-9xxx).

Kept apart from presentation.py, which merges it in, so that the aluminium batches do not collide
with edits to the other domains.
"""

ALUMINIUM_GROUPS = {
    "aluminium-basis": {
        "name": "Aluminium: strength, limits and heat-affected zones",
        "name_zh": "铝合金强度、限值与热影响区",
        "description": (
            "Design strengths of aluminium alloys, deflection, sway and slenderness limits, and the strength "
            "and width of the soft zone next to a weld."
        ),
    },
    "aluminium-plates": {
        "name": "Aluminium: local buckling of plates",
        "name_zh": "铝合金板件局部屈曲与有效厚度",
        "description": (
            "Width-to-thickness limits of plates and tubes, buckling factors for uneven stress, and the "
            "effective thickness of slender and of welded plates."
        ),
    },
    "aluminium-members": {
        "name": "Aluminium: tension and compression members",
        "name_zh": "铝合金轴心受力构件",
        "description": (
            "Net section strength, buckling factors, and columns with one or two axes of symmetry, with local "
            "buckling and welds."
        ),
    },
    "aluminium-beams": {
        "name": "Aluminium: beams",
        "name_zh": "铝合金受弯构件",
        "description": (
            "Bending and shear strength, elastic critical moment, lateral-torsional buckling and the free "
            "length that needs no check."
        ),
    },
    "aluminium-combined": {
        "name": "Aluminium: beam-columns and frames",
        "name_zh": "铝合金压弯构件与框架",
        "description": (
            "Members in compression and bending, equivalent moment factors, second-order effects and buckling "
            "lengths of columns in frames."
        ),
    },
    "aluminium-girders": {
        "name": "Aluminium: plate girders and flat panels",
        "name_zh": "铝合金板梁与平板",
        "description": (
            "Flat, ribbed and hollow aluminium panels under compression, bending and shear, and plate girders "
            "with slender webs and stiffeners."
        ),
    },
    "aluminium-joints": {
        "name": "Aluminium: bolts, rivets and welds",
        "name_zh": "铝合金连接",
        "description": (
            "Bolts and rivets in shear, bearing and tension, punching under bolt heads, butt and fillet "
            "welds, and the heat-affected zone beside them."
        ),
    },
    "aluminium-fatigue": {
        "name": "Aluminium: fatigue",
        "name_zh": "铝合金疲劳",
        "description": (
            "Fatigue categories of plain, welded, bolted, cast and glued aluminium, strength curves, stress "
            "ratio, few cycles, hot spot stress, and the check itself."
        ),
    },
    "aluminium-fire": {
        "name": "Aluminium: fire",
        "name_zh": "铝合金抗火",
        "description": (
            "Strength, stiffness and thermal properties of hot aluminium, heating of bare and insulated "
            "members, and the resistance of ties, beams and columns in a fire."
        ),
    },
    "aluminium-panels": {
        "name": "Aluminium: roof and wall panels",
        "name_zh": "铝合金屋面板与墙面板",
        "description": (
            "Thin aluminium panels: local buckling of flanges, bending with point loads, shear buckling and "
            "crushing of webs, combined checks at supports, and the clips of standing seam roofs."
        ),
    },
    "aluminium-shells": {
        "name": "Aluminium: shells and tanks",
        "name_zh": "铝合金壳体",
        "description": (
            "Buckling of aluminium cylinders, tanks and silos under axial compression, outside pressure and "
            "shear, and the tolerance class they need."
        ),
    },
    "aluminium-facades": {
        "name": "Aluminium: curtain walls and railings",
        "name_zh": "铝合金幕墙与栏杆",
        "description": (
            "Mullions and transoms of aluminium curtain walls, mullions over several spans, and railing posts "
            "with handrails."
        ),
    },
    "aluminium-formwork": {
        "name": "Aluminium: formwork and temporary structures",
        "name_zh": "铝合金模板与临时结构",
        "description": (
            "Aluminium formwork: panels, corner forms, walers, ties, deflection limits and overall stability, "
            "and trusses for stages and exhibitions."
        ),
    },
    "aluminium-decks": {
        "name": "Aluminium: bridges, decks and walkways",
        "name_zh": "铝合金桥梁、桥面与走道",
        "description": (
            "Aluminium footbridges, hollow deck panels, wheel loads, gratings, ladders and vibration from walking."
        ),
    },
}

ALUMINIUM = {
    "mechanical/A-6505": {
        "group": "aluminium-joints",
        "slug": "a-6505-hollow-section-joints",
        "guidance": (
            "Use this for lattice girders of square tubes with welded braces. The face of the chord bends "
            "under the brace, so a thicker chord helps most. A brace nearly as wide as the chord helps as "
            "well. It is part of the hosted service."
        ),
    },
    "mechanical/A-9408": {
        "group": "aluminium-facades",
        "slug": "a-9408-aluminium-sheet-panel",
        "guidance": (
            "Use this for solid aluminium sheets on a facade. Ribs split the sheet into fields, and each "
            "field is checked by itself. If the sheet bends too far, add a rib before you choose a thicker "
            "sheet. It is part of the hosted service."
        ),
    },
    "mechanical/A-9411": {
        "group": "aluminium-facades",
        "slug": "a-9411-composite-facade-panel",
        "guidance": (
            "Use this for composite, honeycomb or corrugated-core panels on a facade. The stiffness and "
            "strength per width come from the maker or from tests. For plain sheet use A-9408. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/A-9505": {
        "group": "aluminium-decks",
        "slug": "a-9505-aluminium-scaffold",
        "guidance": (
            "Use this for a first check of a facade scaffold built from this maker's aluminium parts. The "
            "working load covers the standard for the listed layouts only. Other layouts need the forces of "
            "a frame analysis. It is part of the hosted service."
        ),
    },
    "mechanical/A-2406": {
        "group": "aluminium-members",
        "slug": "a-2406-russian-aluminium-column",
        "guidance": (
            "Use this for a column that must follow the Russian code. Start with type 1 for tubes, box and "
            "I-sections, and type 2 for tees, angles and channels. An open U-section can twist: close it "
            "with battens if the result warns you. It is part of the hosted service."
        ),
    },
    "mechanical/A-4304": {
        "group": "aluminium-combined",
        "slug": "a-4304-russian-aluminium-beam-column",
        "guidance": (
            "Use this for a column with a moment that must follow the Russian code. Give the slenderness out "
            "of the plane of bending as well, because an open I-section often fails that way first. If it "
            "does, add a side support or close the section. It is part of the hosted service."
        ),
    },
    "mechanical/A-9301": {
        "group": "aluminium-shells",
        "slug": "a-9301-aluminium-gusset-joint",
        "guidance": (
            "Use this for a first size of the round plates in an aluminium lattice shell. If buckling "
            "governs, a thicker plate or a smaller free middle helps much more than a stronger alloy. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/A-9608": {
        "group": "aluminium-decks",
        "slug": "a-9608-aluminium-concrete-composite-beam",
        "guidance": (
            "Use this to see what a concrete slab adds to an aluminium beam. The moment often doubles, but "
            "only if the connectors carry the full force between slab and beam, so check their number first. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/A-1613": {
        "group": "aluminium-beams",
        "slug": "a-1613-csm-aluminium-continuous-beam",
        "guidance": (
            "Use this to see how much a two-span box beam gains from strain hardening and from the shift of "
            "moments, for research or an existing structure. For design to a code use A-4502. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/A-8004": {
        "group": "aluminium-fire",
        "slug": "a-8004-shanghai-aluminium-fire-material",
        "guidance": (
            "Use this for the strength of aluminium in a fire when the project follows the Shanghai "
            "standard. The numbers come from the 2021 draft, so compare them with the standard in force "
            "before you rely on them. It is part of the hosted service."
        ),
    },
    "mechanical/A-8106": {
        "group": "aluminium-fire",
        "slug": "a-8106-aluminium-large-hall-fire",
        "guidance": (
            "Use this for roofs of sports halls, terminals and atriums, where a local fire heats the member "
            "far less than the standard fire curve. Within 5 m of the fire the radiation of the flame often "
            "governs. The formulas come from the 2021 draft of the Shanghai standard. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/A-8208": {
        "group": "aluminium-fire",
        "slug": "a-8208-shanghai-aluminium-fire-member",
        "guidance": (
            "Use this after A-8106 has given the metal temperature, or compare the critical temperature here "
            "with it. The column and beam factors change with the temperature, unlike in Eurocode 9. The "
            "formulas come from the 2021 draft of the Shanghai standard. It is part of the hosted service."
        ),
    },
    "mechanical/A-1108": {
        "group": "aluminium-basis",
        "slug": "a-1108-aluminium-typical-properties",
        "guidance": (
            "Use this to compare alloys early on, for example to see how much hardness or shear strength you "
            "give up with 6063-T5 instead of 6061-T6. For a strength check take the guaranteed minimum of "
            "A-1107 or of your code. It is part of the hosted service."
        ),
    },
    "mechanical/A-9703": {
        "group": "aluminium-basis",
        "slug": "a-9703-aluminium-extrusion-tolerances",
        "guidance": (
            "Use this before you order long profiles or when a delivery looks bent. The bow grows with the "
            "length, but the twist stops at a largest value, so long pieces are often limited by bow. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/A-1305": {
        "group": "aluminium-basis",
        "slug": "a-1305-aluminium-strength-high-temperature",
        "guidance": (
            "Use this to see whether an alloy still makes sense for a part that stays hot for years. Heat- "
            "treated alloys such as 6061-T6 lose strength fast above 150 °C; 2219 and 2618 hold out longer. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/A-1307": {
        "group": "aluminium-basis",
        "slug": "a-1307-aluminium-strength-low-temperature",
        "guidance": (
            "Use this for tanks and pipes with cold liquids. Aluminium gets stronger in the cold and does "
            "not turn brittle as plain steel does, so the room temperature strength is the safe value. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/A-9702": {
        "group": "aluminium-basis",
        "slug": "a-9702-aluminium-minimum-bend-radius",
        "guidance": (
            "Use this before you draw a bent part. If the radius is too large for the drawing, a softer "
            "temper such as 5052-H32 in place of 6061-T6 usually helps more than thinner sheet. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/A-6111": {
        "group": "aluminium-joints",
        "slug": "a-6111-en-aluminium-end-plate",
        "guidance": (
            "Use this for a beam splice or a beam end with a welded end plate. The soft zone beside the weld "
            "usually limits the beam, so a stronger plate stops helping early. A bolt row outside the flange "
            "raises the moment more than thicker bolts. It is part of the hosted service."
        ),
    },
    "mechanical/A-8105": {
        "group": "aluminium-fire",
        "slug": "a-8105-external-column-fire",
        "guidance": (
            "Use this for a column in front of a facade that is to stay without fire protection. Distance "
            "from the wall and a place between the windows help most; a heat screen on the side facing the "
            "wall helps when the flame is behind the column. It is part of the hosted service."
        ),
    },
    "mechanical/A-9207": {
        "group": "aluminium-shells",
        "slug": "a-9207-stiffened-aluminium-cylinder",
        "guidance": (
            "Use this for silo and tank walls with stringers, rings or corrugated sheet. Stringers mainly "
            "help against compression, rings and corrugations against wind and vacuum. Keep the stringers "
            "closer than the largest spacing, or each one works as a column on its own. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/A-9705": {
        "group": "aluminium-beams",
        "slug": "a-9705-aluminium-beam-code-comparison",
        "guidance": (
            "Use this when a project moves from one country to another, or to see why two offices get "
            "different sizes. Deflection often governs and is nearly the same in all codes; the codes differ "
            "most for beams without side support. It is part of the hosted service."
        ),
    },
    "mechanical/A-3209": {
        "group": "aluminium-beams",
        "slug": "a-3209-aa-aluminium-beam-check",
        "guidance": (
            "Use this to check an existing beam that was designed to the old US rules; new work follows the "
            "current Aluminum Design Manual. Aluminium beams often fail by deflection first, since the "
            "modulus is a third of that of steel. A support at midspan raises the allowable stress against "
            "sideways buckling most. It is part of the hosted service."
        ),
    },
    "mechanical/A-4204": {
        "group": "aluminium-combined",
        "slug": "a-4204-aa-aluminium-beam-column",
        "guidance": (
            "Use this to check an existing member that was designed to the old US rules; new work follows "
            "the current Aluminum Design Manual. The axial force makes the bending grow, so a stiffer "
            "section helps more than a stronger alloy. It is part of the hosted service."
        ),
    },
    "mechanical/A-4502": {
        "group": "aluminium-beams",
        "slug": "a-4502-en-aluminium-plastic-hinges",
        "guidance": (
            "Use this for a continuous beam of a ductile alloy when an elastic analysis is a little short. "
            "Soft alloys with strong hardening gain most. For hard alloys such as 6082-T6 the factor drops "
            "below 1 and the elastic result usually governs. It is part of the hosted service."
        ),
    },
    "mechanical/A-5202": {
        "group": "aluminium-girders",
        "slug": "a-5202-en-aluminium-stiffened-web",
        "guidance": (
            "Use this when the web of a deep girder is so slender that much of it is lost in bending. Place "
            "the stiffener at about a fifth to a quarter of the depth from the compression flange. A weak "
            "stiffener buckles with the web and brings little, so check the column factor. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/A-7015": {
        "group": "aluminium-fatigue",
        "slug": "a-7015-en-aluminium-inspection-interval",
        "guidance": (
            "Use this when the safe life is shorter than the design life and you plan inspections for "
            "cracks. A better inspection method often gains more time than a thicker part, because a crack "
            "is slow while it is short. Penetrant testing at a weld toe finds 15 mm, the eye only 50 mm. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/A-7016": {
        "group": "aluminium-fatigue",
        "slug": "a-7016-en-aluminium-crack-growth",
        "guidance": (
            "Use this for a known or assumed crack, for example after an inspection. Most of the life is "
            "spent while the crack is short, so the first size matters far more than the final one. In or "
            "near a weld choose near_weld yes. It is part of the hosted service."
        ),
    },
    "mechanical/A-9007": {
        "group": "aluminium-panels",
        "slug": "a-9007-gb-aluminium-roof-panel",
        "guidance": (
            "Use this for a standing seam or trapezoidal panel once you know its effective section. Thin "
            "panels often fail by crushing of the web at a support or by lift at the clips, not by bending. "
            "Test the seam under lift, since the code gives no formula for it. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/A-9410": {
        "group": "aluminium-facades",
        "slug": "a-9410-curtain-wall-mullion-design",
        "guidance": (
            "Use this to size a mullion from wind, weight and earthquake in one step. Deflection governs "
            "most tall storeys; a second bracket close to the upper floor lowers it strongly but adds a "
            "large bracket force. Hang the mullion from its top so that it stays in tension. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/A-7008": {
        "group": "aluminium-fatigue",
        "slug": "a-7008-en-aluminium-fatigue-damage",
        "guidance": (
            "Use this when the stress ranges change during the life, as with wind, traffic or cranes. Count "
            "the cycles first with M-1307. The row with the largest share of the damage shows which loads to "
            "lower; a better detail category helps more than a stronger alloy. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/A-8205": {
        "group": "aluminium-fire",
        "slug": "a-8205-aluminium-fire-protection-thickness",
        "guidance": (
            "Use this to choose the insulation of an aluminium member. A lower load in the fire raises the "
            "critical temperature and saves insulation. Bare aluminium seldom lasts longer than a few "
            "minutes, so check the time of the bare member first. It is part of the hosted service."
        ),
    },
    "mechanical/A-8206": {
        "group": "aluminium-fire",
        "slug": "a-8206-en-aluminium-fire-check",
        "guidance": (
            "Use this for a beam, post or strut of aluminium that must last in a fire, when you know its "
            "dimensions. Compare the temperature at the end with the critical temperature: the gap shows how "
            "much insulation is missing. A-8205 then finds the thickness for a simple load. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/A-1403": {
        "group": "aluminium-plates",
        "slug": "a-1403-aluminium-effective-section",
        "guidance": (
            "Use this when a flange or web of your profile is too slender to count in full. It repeats the "
            "search for the neutral axis for you and works for both codes, so you can compare them. The "
            "results go into the checks of beams and columns that ask for effective values. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/A-3005": {
        "group": "aluminium-beams",
        "slug": "a-3005-gb-aluminium-beam-check",
        "guidance": (
            "Use this to size a simply supported aluminium beam to the Chinese code in one step. Look at "
            "which check governs: if it is lateral buckling, add a side support or choose a box; if it is "
            "deflection, a deeper section helps more than a stronger alloy. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/A-3107": {
        "group": "aluminium-beams",
        "slug": "a-3107-en-aluminium-beam-check",
        "guidance": (
            "Use this to size a simply supported aluminium beam to Eurocode 9 in one step. Look at which "
            "check governs: if it is lateral buckling, add a side support or choose a box; if it is "
            "deflection, a deeper section helps more than a stronger alloy. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/A-4005": {
        "group": "aluminium-combined",
        "slug": "a-4005-gb-beam-column-check",
        "guidance": (
            "Use this for a post or strut with bending to the Chinese code when you know the dimensions of "
            "the profile and not its effective values. If buckling about the weak axis governs, shorten that "
            "length first. For welded members use G-7407. It is part of the hosted service."
        ),
    },
    "mechanical/A-4106": {
        "group": "aluminium-combined",
        "slug": "a-4106-en-beam-column-check",
        "guidance": (
            "Use this for a post or strut with bending to Eurocode 9 when you know the dimensions of the "
            "profile. It finds the class for each load and starts on the safe side. If the result is just "
            "above 1, enter the fillets, take the refined exponents and, for unequal end moments on pinned "
            "ends, the governing section. It is part of the hosted service."
        ),
    },
    "mechanical/A-1101": {
        "group": "aluminium-basis",
        "slug": "a-1101-gb-aluminium-design-strength",
        "guidance": (
            "Use this first in any check to the Chinese aluminium code: it gives the design strength of the "
            "alloy, of the zone beside a weld and of the weld itself. Enter the thickness, because 6063A has "
            "two rows. For a product the table does not list, take its minimum strengths from A-1102. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/A-1102": {
        "group": "aluminium-basis",
        "slug": "a-1102-gb-aluminium-minimum-strength",
        "guidance": (
            "Use this when you need the proof strength or tensile strength of a Chinese plate, bar, tube or "
            "profile, for example to find the class of a section or the strength of an alloy that table "
            "4.3.4 leaves out. Choose the kind of product with care: drawn and extruded tube differ. It is "
            "part of the hosted service."
        ),
    },
    "mechanical/A-1103": {
        "group": "aluminium-basis",
        "slug": "a-1103-en-aluminium-plate-strength",
        "guidance": (
            "Use this at the start of a check to Eurocode 9 for parts cut from sheet or plate. Say how the "
            "part is welded: TIG welding and thick metal lower the strength beside the weld further. The "
            "buckling class and the exponent go into the checks of sections and members. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/A-1104": {
        "group": "aluminium-basis",
        "slug": "a-1104-en-aluminium-extrusion-strength",
        "guidance": (
            "Use this at the start of a check to Eurocode 9 for extruded profiles, tube and bar or drawn "
            "tube. Enter the thickest wall first and the thinnest next: if they fall in different rows, the "
            "lower strength holds for the whole profile. Then use the factors beside welds in the member "
            "checks. It is part of the hosted service."
        ),
    },
    "mechanical/A-1105": {
        "group": "aluminium-basis",
        "slug": "a-1105-en-aluminium-forging-strength",
        "guidance": (
            "Use this for forged nodes, lugs and fittings in a design to Eurocode 9. Check the stress across "
            "the grain with the transverse values, which are lower. If you do not know the grain direction, "
            "use the transverse values. It is part of the hosted service."
        ),
    },
    "mechanical/A-1106": {
        "group": "aluminium-basis",
        "slug": "a-1106-en-aluminium-casting-strength",
        "guidance": (
            "Use this for cast nodes, brackets and shoes in a design to Eurocode 9. Enter the stresses of an "
            "elastic analysis at the worst point, or leave them out to get the strengths only. The tensile "
            "strength often governs, because its partial factor is 2. It is part of the hosted service."
        ),
    },
    "mechanical/A-1107": {
        "group": "aluminium-basis",
        "slug": "a-1107-us-aluminium-minimum-strength",
        "guidance": (
            "Use this to follow or check an old American design: it gives the strengths that the formulas of "
            "the 1967 specification ask for. For new work take the strengths of the current Aluminum Design "
            "Manual. Bearing and shear strengths go into the fastener check A-6201. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/A-1109": {
        "group": "aluminium-basis",
        "slug": "a-1109-is-aluminium-permissible-stress",
        "guidance": (
            "Use this at the start of a check to the Indian code: it gives the permissible stresses of the "
            "alloy and the strengths behind them. They hold where nothing buckles; for struts and beams go "
            "on with the buckling checks. For an alloy the code does not list, use A-1113. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/A-6003": {
        "group": "aluminium-joints",
        "slug": "a-6003-gb-aluminium-fastener-strength",
        "guidance": (
            "Use this to get the strengths for a bolted or riveted joint to the Chinese aluminium code, then "
            "size the joint in A-6001. The thickness ratio tells you which side governs: plates thinner than "
            "this share of the bolt diameter fail in bearing first. It is part of the hosted service."
        ),
    },
    "mechanical/A-6404": {
        "group": "aluminium-joints",
        "slug": "a-6404-en-aluminium-weld-metal",
        "guidance": (
            "Use this before you size a butt or fillet weld to Eurocode 9 in A-6405 or A-6406. For two "
            "alloys the weaker weld metal counts. Compare 5356 with 4043A: the first gives more strength, "
            "while the choice may rest on cracking, corrosion or colour after anodizing. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/A-9404": {
        "group": "aluminium-facades",
        "slug": "a-9404-curtain-wall-aluminium-strength",
        "guidance": (
            "Use this for the profiles of a glass curtain wall designed to JGJ 102, then check the mullion "
            "in A-9401. The values are lower than those of the general aluminium code, because the "
            "specification keeps a total safety factor of 1.8. It is part of the hosted service."
        ),
    },
    "mechanical/A-1001": {
        "group": "aluminium-basis",
        "slug": "a-1001-gb-design-strength",
        "featured_case": "A-1001-V1",
        "guidance": (
            "Start here for every aluminium design to the Chinese code: it turns the strengths of the "
            "material certificate into the design values the other checks ask for. The zone next to a weld "
            "gets its own, lower values. Next to a weld the strength of a T6 alloy falls to about half."
        ),
        "formulas_latex": [
            r"f = \frac{f_{0.2}}{1.2}, \quad f_v = \frac{f}{\sqrt{3}}",
            r"f_{u,haz} = \frac{\rho_{haz} f_u}{1.3}, \quad f_{v,haz} = \frac{f_{u,haz}}{\sqrt{3}}",
            r"f_{ud} = \frac{f_u}{1.3}, \quad r_y = \frac{f_{0.2}}{f_u}",
        ],
    },
    "mechanical/A-1002": {
        "group": "aluminium-basis",
        "slug": "a-1002-gb-deflection-limits",
        "featured_case": "A-1002-V1",
        "guidance": (
            "Use this early: aluminium bends three times as much as steel, so the deflection and not the "
            "strength often sets the depth of a beam. For a frame under wind choose column_top and enter the "
            "height."
        ),
        "formulas_latex": [
            r"v_{lim} = \frac{l_r}{n}, \quad n = \begin{cases} 250 & \text{main member} \\ 200 & \text{purlin} \\ 180 & \text{cladding} \\ 300 & \text{column top} \end{cases}",
            r"l_r = l, \text{ or } 2 l \text{ for a cantilever}",
            r"v_n = v - v_0, \quad U = \frac{v_n}{v_{lim}}, \quad n_a = \frac{l_r}{v_n}",
        ],
    },
    "mechanical/A-1003": {
        "group": "aluminium-basis",
        "slug": "a-1003-gb-slenderness-limits",
        "featured_case": "A-1003-V1",
        "guidance": (
            "Use this to pick a first section for truss members, bracing and space frame rods, before the "
            "buckling check. It gives the smallest radius of gyration for the length you have."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_0}{i}, \quad U = \frac{\lambda}{\lambda_{lim}}",
            r"i_{min} = \frac{l_0}{\lambda_{lim}}, \quad l_{max} = \lambda_{lim} \, i",
        ],
    },
    "mechanical/A-1004": {
        "group": "aluminium-basis",
        "slug": "a-1004-en-partial-factors",
        "featured_case": "A-1004-V1",
        "guidance": (
            "Use this to turn a strength from a table into a design strength. Yielding and buckling get the "
            "lower factor, everything that breaks gets the higher one. Check the national annex of the "
            "country where the structure stands."
        ),
        "formulas_latex": [
            r"\gamma_M = \gamma_{NA} \text{ if given, otherwise } \gamma_{rec}",
            r"\gamma_{rec} = 1.10 \text{ (yielding, buckling)}, \; 1.25 \text{ (fracture, fasteners, bearing, welds)}",
            r"\gamma_{rec} = 1.1 \text{ or } 1.25 \text{ (slip)}, \; 1.0 \text{ (pins, service)}, \; 3.0 \text{ (bonded)}",
            r"f_d = \frac{f_k}{\gamma_M}, \quad f_{vd} = \frac{f_d}{\sqrt{3}}",
        ],
    },
    "mechanical/A-1005": {
        "group": "aluminium-basis",
        "slug": "a-1005-adm-safety-factors",
        "featured_case": "A-1005-V1",
        "guidance": (
            "Use this to turn a nominal strength into the strength that you may use. The factor depends on "
            "how the part fails: yielding and buckling have the lowest one, screws the highest one. Pick asd "
            "for service loads and lrfd for factored loads."
        ),
        "formulas_latex": [
            r"k = \frac{1}{\Omega} \text{ (ASD)}, \quad \varphi \text{ (LRFD)}",
            r"R_a = k R_n",
            r"U = \frac{R_r}{R_a}",
            r"\gamma = \varphi \Omega",
        ],
    },
    "mechanical/A-1006": {
        "group": "aluminium-basis",
        "slug": "a-1006-aa-safety-factors",
        "featured_case": "A-1006-V1",
        "guidance": (
            "Use this to see which factor belongs to which kind of failure. Fracture and column buckling need "
            "the larger one. Bridges need more than buildings. This is an old edition: use it to check "
            "existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F = \frac{F_n}{n}",
            r"\text{fracture, column buckling: } n = 1.95 \text{ (building)}, \; 2.20 \text{ (bridge)}",
            r"\text{yielding, beam buckling: } n = 1.65, \; 1.85; \quad \text{shear buckling of webs: } n = 1.20, \; 1.35",
            r"\text{bearing strength, fasteners, fillet welds: } n = 1.2 \cdot 1.95 = 2.34, \; 1.2 \cdot 2.20 = 2.64",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-1007": {
        "group": "aluminium-basis",
        "slug": "a-1007-is-load-increase",
        "featured_case": "A-1007-V1",
        "guidance": (
            "Use this for load cases that last only a short time. Check the lasting loads against the normal "
            "stress as well, because the higher value never helps them."
        ),
        "formulas_latex": [
            r"p_{inc} = k p",
            r"\text{normal: } k = 1; \quad \text{wind or seismic: } k = 1.25",
            r"\text{erection: } k = 1.15; \quad \text{erection with wind or seismic: } k = 1.25",
            r"U = \max \left( \frac{f}{p_{inc}}, \frac{f_0}{p} \right)",
        ],
    },
    "mechanical/A-1008": {
        "group": "aluminium-basis",
        "slug": "a-1008-sp-working-factor",
        "featured_case": "A-1008-V1",
        "guidance": (
            "Use this first when a project follows the Russian code. The working condition factor lowers the "
            "design strength of some members. The slenderness limit keeps members from being too thin, "
            "whatever the force."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_{ef}}{i}",
            r"\lambda_u = 100,\ 120,\ 150,\ 70 \text{ or } 300, \quad 0.7 \lambda_u \text{ (unsymmetrical)}",
            r"\gamma_c = 0.60 \ldots 1.0, \quad \gamma_c = \begin{cases} 0.90 & \lambda \le 50 \\ 0.75 & \lambda > 50 \end{cases} \text{ (web of a flat truss)}",
            r"i_{min} = \frac{l_{ef}}{\lambda_u}",
            r"U = \frac{\lambda}{\lambda_u}",
        ],
    },
    "mechanical/A-1009": {
        "group": "aluminium-basis",
        "slug": "a-1009-en-execution-class",
        "featured_case": "A-1009-V1",
        "guidance": (
            "Use this before you write the specification for the workshop. The class sets how much is checked "
            "during welding and assembly, so agree it with the client early."
        ),
        "formulas_latex": [
            r"\text{CC1: } EXC = 1 \text{ (SC1)}, \; 1 \text{ (SC2)}, \; 2 \text{ (SC2, welded)}",
            r"\text{CC2: } EXC = 2 \text{ (SC1)}, \; 3 \text{ (SC2)}",
            r"\text{CC3: } EXC = 3, \; 4 \text{ (SC2, welded)}",
            r"\text{CC3, extreme consequences: } EXC = 4",
            r"U_k = \frac{E_k}{R_k}",
        ],
    },
    "mechanical/A-1010": {
        "group": "aluminium-basis",
        "slug": "a-1010-is-member-limits",
        "featured_case": "A-1010-V1",
        "guidance": (
            "Use this early in the design. Aluminium bends three times as much as steel under the same "
            "stress, so deflection often decides the size of a beam."
        ),
        "formulas_latex": [
            r"\text{ties: } \lambda_{max} = 180, \text{ or } 250 + 2.9 f \text{ without reversal, shock or outdoor use}",
            r"\text{struts: } \lambda_{max} = 120 \text{ with shock or side loads, otherwise } 180",
            r"\Delta_{max} = \frac{L}{360} \text{ (plaster)}, \; \frac{L}{200}, \frac{L}{100} \text{ (purlin)}, \; \frac{L}{175} \text{ (mullion)}, \; \frac{L}{325} \text{ (column)}",
            r"\text{glass: } \Delta_{max} = \frac{L^2}{280000} \text{ mm}",
            r"t_{min} = 1.2 \text{ mm (sections)}, \; 1.0 \text{ mm (stressed skin)}",
        ],
    },
    "mechanical/A-1112": {
        "group": "aluminium-basis",
        "slug": "a-1112-adm-related-strengths",
        "featured_case": "A-1112-V1",
        "guidance": (
            "Use this when a data sheet gives only the tensile strengths. The H tempers yield earlier in "
            "compression because they are cold worked. The bearing values hold for bolts far enough from the "
            "edge."
        ),
        "formulas_latex": [
            r"F_{cy} = \begin{cases} 0.9 F_{ty} & \text{H tempers} \\ F_{ty} & \text{other tempers} \end{cases}",
            r"F_{sy} = 0.6 F_{ty}, \quad F_{su} = 0.6 F_{tu}",
            r"F_b = 2 F_{tu}, \quad F_{bs} = 1.33 F_{tu}",
            r"F_{b,a} = \frac{F_b}{1.95}, \quad F_{bs,a} = \frac{F_{bs}}{1.95}, \quad F_{su,a} = \frac{F_{su}}{1.95}",
            r"r = \frac{F_{ty}}{F_{tu}}",
        ],
    },
    "mechanical/A-1113": {
        "group": "aluminium-basis",
        "slug": "a-1113-is-permissible-stresses",
        "featured_case": "A-1113-V1",
        "guidance": (
            "Use this for an alloy that is not in the tables of the code. Enter guaranteed strengths, not "
            "typical ones. The other calculations to this code take their stresses from here."
        ),
        "formulas_latex": [
            r"p_t = 0.44 f_{2t} + 0.09 f_u, \quad p_c = 0.44 f_{2c} + 0.09 f_u",
            r"p_{bt} = 0.44 f_{2t} + 0.14 f_u, \quad p_{bc} = 0.44 f_{2c} + 0.14 f_u",
            r"p_q = 0.6 p_t, \quad p_{q,av} = 0.85 p_q",
            r"p_b = \frac{f_u}{1.4} \text{ or } \frac{f_b}{2.5}, \quad p_{b1} = 0.9 p_b",
            r"p_s = 0.44 f_{2c} - 0.02 f_u - 15, \quad \lambda_s = \sqrt{\frac{3.4 \cdot 10^5}{p_s}}",
            r"C_1 = \frac{590}{\sqrt{p_q}}, \quad C_2 = \frac{1100}{\sqrt{p_q}}",
        ],
    },
    "mechanical/A-1201": {
        "group": "aluminium-basis",
        "slug": "a-1201-gb-haz-strength",
        "featured_case": "A-1201-V1",
        "guidance": (
            "Use this whenever an aluminium part is welded. Welding heat undoes the hardening of T5, T6 and "
            "work-hardened alloys. Annealed 5083 and T4 alloys lose nothing, which can make them the better "
            "choice for welded parts."
        ),
        "formulas_latex": [
            r"\rho_{haz} = 1.0 \text{ for 6061, 6063, 6063A in T4 and 5083 in O or F}",
            r"\rho_{haz} = 0.5 \text{ (T5, T6)}, \; 0.8 \text{ (5083-H112)}, \; 0.2 \text{ (3003-H24, 3004-H34, -H36)}",
            r"f_{0.2,haz} = \rho_{haz} f_{0.2}, \quad f_{uk} = \rho_{haz} f_u",
            r"\Delta_f = 1 - \rho_{haz}",
        ],
    },
    "mechanical/A-1202": {
        "group": "aluminium-basis",
        "slug": "a-1202-gb-haz-width",
        "featured_case": "A-1202-V1",
        "guidance": (
            "Use this to mark the soft zone on the drawing and to work out how much of the section it covers. "
            "Let the parts cool down to 60 °C between the weld runs, or the zone grows. Place welds where the "
            "stress is low."
        ),
        "formulas_latex": [
            r"t_m = \frac{t_1 + t_2}{2}",
            r"b_{haz} = \begin{cases} 30 \text{ mm} \cdot \alpha_T & t_m \le 8 \text{ mm} \\ 40 \text{ mm} \cdot \alpha_T & 8 \text{ mm} < t_m \le 16 \text{ mm} \end{cases}",
            r"\alpha_T = \begin{cases} 1 & T_1 \le 60^\circ \text{C} \\ 1 + \frac{T_1 - 60}{120} & 60 < T_1 \le 120^\circ \text{C} \end{cases}",
            r"e_{lim} = 3 b_{haz}, \quad \text{the zone reaches the end if } e < e_{lim}",
        ],
    },
    "mechanical/A-1203": {
        "group": "aluminium-basis",
        "slug": "a-1203-en-haz-factors",
        "featured_case": "A-1203-V1",
        "guidance": (
            "Use this to find what is left of the strength next to a weld. Take all four strengths from the "
            "line of your alloy, product and temper. The factors then go into the checks of members and "
            "joints."
        ),
        "formulas_latex": [
            r"\rho_o = \frac{f_{o,haz}}{f_o}, \quad \rho_u = \frac{f_{u,haz}}{f_u}",
            r"f_{v,haz} = \frac{f_{u,haz}}{\sqrt{3}}",
            r"\omega_0 = \frac{\rho_u f_u / \gamma_{M2}}{f_o / \gamma_{M1}} \le 1",
        ],
    },
    "mechanical/A-1204": {
        "group": "aluminium-basis",
        "slug": "a-1204-en-haz-extent",
        "featured_case": "A-1204-V1",
        "guidance": (
            "Use this to mark the soft zones in the section before you work out its strength. The zone "
            "reaches this far from the weld in every direction. Keep the metal cool between passes: heat "
            "spreads the zone."
        ),
        "formulas_latex": [
            r"\text{MIG: } b_0 = 20, 30, 35, 40 \text{ mm for } t \le 6, 12, 25 \text{ mm and above; TIG: } 30 \text{ mm}",
            r"t = t_m \le 1.5 \, t_{min}",
            r"\alpha_2 = 1 + \frac{k (T_1 - 60)}{120} \ge 1, \quad k = 1.5 \text{ (7xxx)}, \; 1 \text{ (others)}",
            r"k_n = \frac{3}{n} \text{ (fillet)}, \; 1 \text{ (butt)}",
            r"b_{haz} = \alpha_2 k_n b_0, \quad e_{min} = 3 b_{haz}, \quad b_s = e \text{ for } e < e_{min}",
        ],
    },
    "mechanical/A-1205": {
        "group": "aluminium-basis",
        "slug": "a-1205-aa-weld-area",
        "featured_case": "A-1205-V1",
        "guidance": (
            "Use this for a section that is welded over only a part of its area, for example at a bracket. "
            "Less than 15 % of soft area does not count. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{A_w}{A} < 0.15: \; F_{pw} = F_n",
            r"\frac{A_w}{A} \ge 0.15: \; F_{pw} = F_n - \frac{A_w}{A} (F_n - F_w)",
            r"P_a = F_{pw} A",
            r"U = \frac{P}{P_a}",
        ],
    },
    "mechanical/A-1206": {
        "group": "aluminium-plates",
        "slug": "a-1206-adm-weld-affected",
        "featured_case": "A-1206-V1",
        "guidance": (
            "Use this for a flange or web with a weld along the member. Metal within 25 mm of the weld is "
            "softer. The strength of the plate is the average of soft and sound metal by area."
        ),
        "formulas_latex": [
            r"a = \frac{b_{wz}}{b} \text{ (compression)}, \quad \frac{b_{wz}}{b/2} \text{ (web in bending)}, \quad \lambda = \frac{b}{t}",
            r"F_c = F_{co} (1 - a) + F_{cw} a",
            r"F_a = \frac{F_c}{1.65} \text{ (ASD)}, \quad 0.90\, F_c \text{ (LRFD)}",
            r"\Delta F = 1 - \frac{F_c}{F_{co}}",
        ],
    },
    "mechanical/A-1207": {
        "group": "aluminium-basis",
        "slug": "a-1207-is-weld-zone",
        "featured_case": "A-1207-V1",
        "guidance": (
            "Use this for ties and shear parts with welds along or across them. Welding undoes the heat "
            "treatment near the seam, so a cross weld costs far more than a lengthwise one."
        ),
        "formulas_latex": [
            r"A_h = A_{haz} \text{ or } n b_{haz} t",
            r"\Delta A = A_h \frac{p - p_w}{p}",
            r"A_e = A - \Delta A",
            r"P_p = A_e p",
            r"p_m = \frac{P_p}{A}, \quad U = \frac{P}{P_p}",
        ],
    },
    "mechanical/A-1208": {
        "group": "aluminium-plates",
        "slug": "a-1208-gb-welded-section",
        "featured_case": "A-1208-V1",
        "guidance": (
            "Use this to get the section moduli for the bending checks of a welded beam. Welds near the "
            "neutral axis cost little, welds at the flanges cost a lot. Mark each soft zone as a rectangle: "
            "its size along the axis, its size across it, and its level."
        ),
        "formulas_latex": [
            r"A_i = b_i h_i, \quad A_{haz} = \sum A_i, \quad r = 1 - \rho_{haz}",
            r"A_e = A - r A_{haz}",
            r"y_e = \frac{A y_c - r \sum A_i y_i}{A_e}, \quad \Delta y = y_e - y_c",
            r"I_e = I + A (y_c - y_e)^2 - r \sum A_i \left( \frac{h_i^2}{12} + (y_i - y_e)^2 \right)",
            r"W_t = \frac{I_e}{h - y_e}, \quad W_b = \frac{I_e}{y_e}, \quad i_e = \sqrt{\frac{I_e}{A_e}}",
        ],
    },
    "mechanical/A-1301": {
        "group": "aluminium-basis",
        "slug": "a-1301-physical-constants",
        "featured_case": "A-1301-V1",
        "guidance": (
            "Use this for the constants that do not depend on temper. Aluminium is about a third as stiff and "
            "a third as heavy as steel, and it grows about twice as much when it gets warm."
        ),
        "formulas_latex": [
            r"\text{GB, EN: } E = 70000 \text{ MPa}, \; G = 27000 \text{ MPa}, \; \nu = 0.3, \; \alpha = 23 \cdot 10^{-6} \text{ 1/K}, \; \rho = 2700 \text{ kg/m}^3",
            r"\text{IS 8147: } E = 65500 \text{ or } 68900 \text{ MPa}, \; G = 0.38 E, \; \nu = \frac{E}{2 G} - 1",
            r"\varepsilon_T = \alpha \Delta T, \quad \Delta L = \varepsilon_T L, \quad \sigma_T = E \varepsilon_T",
            r"\gamma = \rho g, \quad g = 9.80665 \text{ m/s}^2",
        ],
    },
    "mechanical/A-1302": {
        "group": "aluminium-basis",
        "slug": "a-1302-en-stress-strain",
        "featured_case": "A-1302-V1",
        "guidance": (
            "Use this for the material curve of a finite element model or for strains near the yield point. "
            "Aluminium has no sharp yield point: the curve bends smoothly, and the exponent says how fast. A "
            "low exponent means strong hardening."
        ),
        "formulas_latex": [
            r"n_e = n \text{ or } \frac{\ln(0.002 / \varepsilon_{0x})}{\ln(f_o / f_x)}",
            r"\varepsilon_p = 0.002 \left( \frac{\sigma}{f_o} \right)^{n_e}, \quad \varepsilon = \frac{\sigma}{E} + \varepsilon_p",
            r"\frac{1}{E_t} = \frac{1}{E} + \frac{0.002 \, n_e}{f_o} \left( \frac{\sigma}{f_o} \right)^{n_e - 1}",
            r"E_s = \frac{\sigma}{\varepsilon}, \quad \varepsilon_o = \frac{f_o}{E} + 0.002",
        ],
    },
    "mechanical/A-1303": {
        "group": "aluminium-basis",
        "slug": "a-1303-en-curve-models",
        "featured_case": "A-1303-V1",
        "guidance": (
            "Use this to feed a frame or finite element program with a simple aluminium material. Two lines "
            "are enough for most frames; the smooth curve suits detailed models."
        ),
        "formulas_latex": [
            r"\varepsilon_{max} = 0.5 \varepsilon_u; \quad \varepsilon_u = 0.30 - 0.22 \frac{f_o}{400} \ge 0.08 \text{ if not given}",
            r"\text{two lines: } E_1 = \frac{f_u - f_o}{\varepsilon_{max} - f_o / E}",
            r"\text{three lines: } E_1 = \frac{f_o - f_{0.01}}{\varepsilon_e - f_{0.01} / E}",
            r"\varepsilon_e = \frac{f_o}{E} + 0.002, \quad E_2 = \frac{f_u - f_o}{\varepsilon_{max} - \varepsilon_e}",
            r"\text{no hardening: } \sigma = f_o \text{ on the last line}",
            r"x = \frac{\varepsilon E}{f_o} \le 0.5: \; \sigma = E \varepsilon",
            r"0.5 < x \le 1.5: \; \sigma = f_o (-0.2 + 1.85 x - x^2 + 0.2 x^3)",
            r"x > 1.5: \; \sigma = f_o \left[ \frac{f_u}{f_o} - \frac{1.5}{x} \left( \frac{f_u}{f_o} - 1 \right) \right]",
        ],
    },
    "mechanical/A-1304": {
        "group": "aluminium-basis",
        "slug": "a-1304-tangent-modulus",
        "featured_case": "A-1304-V1",
        "guidance": (
            "Use this to see how much stiffness is left near the proof stress. Aluminium has no yield "
            "plateau, so a stocky column buckles with the slope of the curve at its own stress, not with the "
            "full modulus."
        ),
        "formulas_latex": [
            r"\varepsilon = \frac{\sigma}{E} + 0.002 \left( \frac{\sigma}{f_o} \right)^n",
            r"E_s = \frac{E}{1 + 0.002 \frac{E}{f_o} \left( \frac{\sigma}{f_o} \right)^{n-1}}",
            r"E_t = \frac{E}{1 + 0.002 n \frac{E}{f_o} \left( \frac{\sigma}{f_o} \right)^{n-1}}",
            r"E_r = \frac{4 E E_t}{(\sqrt{E} + \sqrt{E_t})^2}",
            r"\sigma_E = \frac{\pi^2 E}{\lambda^2}",
            r"\sigma_{cr} = \frac{\pi^2 E_t(\sigma_{cr})}{\lambda^2} \text{, solved by trial}",
        ],
    },
    "mechanical/A-1306": {
        "group": "aluminium-basis",
        "slug": "a-1306-en-warm-strength",
        "featured_case": "A-1306-V1",
        "guidance": (
            "Use this for parts near ovens, engines or dark roofs that stay warm for long. Up to 80 °C "
            "nothing changes. Heat treated alloys lose a fifth of their strength at 100 °C, others a tenth."
        ),
        "formulas_latex": [
            r"k_T = 1 - k_{100} \frac{T - 80 \, ^\circ\text{C}}{20 \, ^\circ\text{C}} \le 1",
            r"k_{100} = 0.2 \text{ (heat treated)}, \; 0.1 \text{ (strain hardened)}",
            r"f_T = k_T f \quad \text{for } f_o, f_u, f_{o,haz}, f_{u,haz}",
            r"s_B = \frac{T - 80 \, ^\circ\text{C}}{20 \, ^\circ\text{C}}, \quad 0 \le s_B \le 1",
        ],
    },
    "mechanical/A-1308": {
        "group": "aluminium-basis",
        "slug": "a-1308-steel-thermal",
        "featured_case": "A-1308-V1",
        "guidance": (
            "Use this where aluminium is bolted or glued along a steel part, as in window frames and vehicle "
            "bodies. Aluminium grows about twice as much as steel, so the pair bows, or pushes on its fixings "
            "when it is held straight."
        ),
        "formulas_latex": [
            r"\varepsilon_0 = (\alpha_1 - \alpha_2) \Delta T, \quad \Delta L_0 = \varepsilon_0 L",
            r"z = \frac{h_1 + h_2}{2}",
            r"N = \frac{\varepsilon_0}{\frac{1}{E A_1} + \frac{1}{E_2 A_2} + \frac{z^2}{E I_1 + E_2 I_2}} \quad \text{(held straight: without } z^2 \text{)}",
            r"\kappa = \frac{N z}{E I_1 + E_2 I_2}, \; \delta = \frac{\kappa L^2}{8}; \quad \text{held straight: } \kappa = 0, \; M_h = N z",
            r"\sigma_{1i}, \sigma_{1o} = -\frac{N}{A_1} \mp \frac{E \kappa h_1}{2}",
            r"\sigma_{2i}, \sigma_{2o} = \frac{N}{A_2} \pm \frac{E_2 \kappa h_2}{2}",
            r"\Delta L = \alpha_1 \Delta T L - \frac{N L}{E A_1}",
        ],
    },
    "mechanical/A-1309": {
        "group": "aluminium-basis",
        "slug": "a-1309-steel-comparison",
        "featured_case": "A-1309-V1",
        "guidance": (
            "Use this at the start, when you decide between steel and aluminium. The metal weighs a third but "
            "is also a third as stiff, so the saving comes from deeper sections, not from a plain swap."
        ),
        "formulas_latex": [
            r"s_a = \frac{f_a}{\rho_a}, \; s_s = \frac{f_s}{\rho_s}, \quad e_a = \frac{E}{\rho_a}, \; e_s = \frac{E_s}{\rho_s}",
            r"k_E = \frac{E_s}{E}, \quad k_f = \frac{f_s}{f_a}, \quad k_\rho = \frac{\rho_a}{\rho_s}",
            r"r_E = k_\rho k_E \text{ (tie)}, \; k_\rho \sqrt{k_E} \text{ (beam)}, \; k_\rho k_E^{1/3} \text{ (plate)}",
            r"r_f = k_\rho k_f \text{ (tie)}, \; k_\rho k_f^{2/3} \text{ (beam)}, \; k_\rho \sqrt{k_f} \text{ (plate)}",
            r"r_d = k_\rho k_E",
            r"k_h = \sqrt{k_E} \text{ (tie)}, \; k_E^{1/4} \text{ (beam)}, \; k_E^{1/3} \text{ (plate)}",
            r"r = \max(r_E, r_f), \quad m_a = r m_s",
        ],
    },
    "mechanical/A-1401": {
        "group": "aluminium-basis",
        "slug": "a-1401-en-torsion-constant",
        "featured_case": "A-1401-V2",
        "guidance": (
            "Use this for extruded sections, where fillets and bulbs add much to the torsion constant. A few "
            "bulbs can double it at little cost in metal. The result goes into the checks for twisting and "
            "sideways buckling."
        ),
        "formulas_latex": [
            r"I_t = \sum \frac{b_i t_i^3}{3} - 0.105 \sum n_i t_i^4 + I_j",
            r"\text{cases 3 to 17: } I_j = \sum (\beta + \gamma \delta)^4 t_j^4",
            r"\text{1: } I_j = (0.07 \delta + 0.076) \frac{t_1}{t_2} D^4, \quad \text{2: } I_j = (0.10 \delta + 0.15) \frac{t_1}{t_2} D^4",
            r"\text{1: } D = 2 \left( 3 \delta + \frac{t_1}{t_2} + 1 - \sqrt{2 \left( 2 \delta + \frac{t_1}{t_2} \right) (2 \delta + 1)} \right) t_2",
            r"\text{2: } D = \frac{(\delta + 1)^2 + \left( \delta + 0.25 \frac{t_1}{t_2} \right) \frac{t_1}{t_2}}{2 \delta + 1} t_2",
        ],
    },
    "mechanical/A-1402": {
        "group": "aluminium-basis",
        "slug": "a-1402-en-warping-constant",
        "featured_case": "A-1402-V1",
        "guidance": (
            "Use this to get the values that sideways buckling of beams and twisting of struts need. A load "
            "through the shear centre does not twist the beam. In a channel that point lies outside the web."
        ),
        "formulas_latex": [
            r"\text{angle: } I_w = \frac{h_f^3 t_1^3 + b^3 t_2^3}{36}; \quad \text{tee: } I_w = \frac{h_f^3 t_1^3}{36} + \frac{2 (b/2)^3 t_2^3}{36}",
            r"\text{channel: } e = \frac{3 b^2 t_2}{h_f t_1 + 6 b t_2}",
            r"\text{channel: } I_w = \frac{h_f^2 b^3 t_2}{12} \cdot \frac{2 h_f t_1 + 3 b t_2}{h_f t_1 + 6 b t_2}",
            r"\text{lips: } e = \frac{h_f^2 b^2 t}{I_y} \left( \frac{1}{4} + \frac{c}{2 b} - \frac{2 c^3}{3 h_f^2 b} \right)",
            r"\text{lips in (+), out (-): } I_w = \frac{b^2 t}{6} (4 c^3 \pm 6 h_f c^2 + 3 h_f^2 c + h_f^2 b) - e^2 I_y",
            r"\text{I: } I_w = \frac{h_f^2 I_1 I_2}{I_1 + I_2}",
            r"\text{lipped I: } I_w = \frac{h_f^2 I_z}{4} + \frac{c^2 b^2 t}{6} (3 h_f + 2 c)",
            r"\text{Z: } I_w = \frac{h_f^2 b^3 t_2}{12} \cdot \frac{2 h_f t_1 + b t_2}{h_f t_1 + 2 b t_2}",
            r"\text{lipped Z: } S = 12 (2 b + h_f + 2 c), \; P = h_f^2 (b^2 + 2 b h_f + 4 b c + 6 h_f c)",
            r"\text{lipped Z: } I_w = \frac{b^2 t}{S} \left( P + 4 c^2 (3 b h_f + 3 h_f^2 + 4 b c + 2 h_f c + c^2) \right)",
        ],
    },
    "mechanical/A-1404": {
        "group": "aluminium-basis",
        "slug": "a-1404-extrusion-size",
        "featured_case": "A-1404-V1",
        "guidance": (
            "Use this to describe a new profile to an extruder. The circle around the section decides which "
            "press can make it, and the shape factor tells how hard it is to push."
        ),
        "formulas_latex": [
            r"A = \frac{1}{2} \left| \sum (x_i y_{i+1} - x_{i+1} y_i) \right| - \sum m A_v",
            r"u = \sum \sqrt{(x_{i+1} - x_i)^2 + (y_{i+1} - y_i)^2}, \quad u_t = u + \sum m u_v",
            r"m_l = \rho A",
            r"D: \text{ smallest circle that holds all corners}",
            r"F_s = \frac{u}{m_l}, \quad A_c = u \cdot 1 \text{ m}",
            r"R_e = \frac{\pi D_c^2}{4 A}",
        ],
    },
    "mechanical/A-1405": {
        "group": "aluminium-plates",
        "slug": "a-1405-is-lip-bulb",
        "featured_case": "A-1405-V1",
        "guidance": (
            "Use this to size the edge of a thin flange. A lip that is too small moves with the flange. One "
            "that is too large buckles by itself."
        ),
        "formulas_latex": [
            r"\lambda_f = 1.6 \frac{b}{t} \quad \left( \text{bulb: } b + \frac{t}{2} \text{ in place of } b \right)",
            r"\lambda_c = 5.1 \frac{c}{t} \text{ (lip only)}",
            r"\lambda_{fc} = 5.1 \left( 1 - \frac{c^2}{80 t^2} \right) \frac{b}{t}, \quad \text{bulb: } \frac{c^2}{256 t^2}",
            r"\lambda = \max(\lambda_f, \lambda_c, \lambda_{fc})",
            r"\lambda \le 8: \; p = 0.44 f_{2c} + k f_u, \quad k = 0.09 \text{ (strut) or } 0.14 \text{ (beam)}",
            r"8 < \lambda < \lambda_s: \text{ straight line to } p_s = 0.44 f_{2c} - 0.02 f_u - 15 \text{ at } \lambda_s",
            r"\lambda \ge \lambda_s: \; p = \frac{3.4 \cdot 10^5}{\lambda^2}",
            r"c_u = t \sqrt{80 \left( 1 - \frac{1.6}{5.1} \right)}, \quad c_{max} = \frac{1.6 b}{5.1}",
        ],
    },
    "mechanical/A-1501": {
        "group": "aluminium-plates",
        "slug": "a-1501-gb-plate-slenderness",
        "featured_case": "A-1501-V1",
        "guidance": (
            "Use this for each flange and web of an extruded or welded section in compression. If a plate is "
            "over the limit, make it thicker, add a lip or a rib, or go on with the effective thickness in "
            "mechanical/A-1601."
        ),
        "formulas_latex": [
            r"\beta = \frac{b}{t}, \quad \beta_{lim} = \beta_0 \, \varepsilon \sqrt{\eta_s k_r}, \quad t_{min} = \frac{b}{\beta_{lim}}",
            r"\varepsilon = \sqrt{\frac{240 \text{ MPa}}{f_{0.2}}}, \quad k_r = \frac{k}{k_0}, \quad k_0 = 4 \text{ or } 0.425",
            r"\text{both edges held: } \beta_0 = 21.5 \text{ (weak)}, \; 17 \text{ (strong)}; \text{ welded } 17, \; 15",
            r"\text{one edge held: } \beta_0 = 6 \text{ (weak)}, \; 5 \text{ (strong)}; \text{ welded } 5, \; 4",
        ],
    },
    "mechanical/A-1502": {
        "group": "aluminium-plates",
        "slug": "a-1502-gb-tube-slenderness",
        "featured_case": "A-1502-V1",
        "guidance": (
            "Use this for round tubes in trusses, posts and masts. The code gives no way to use a tube above "
            "the limit, so choose a thicker wall when it fails."
        ),
        "formulas_latex": [
            r"\beta = \frac{D}{t}, \quad \beta_{lim} = \beta_0 \, \frac{240 \text{ MPa}}{f_{0.2}}, \quad t_{min} = \frac{D}{\beta_{lim}}",
            r"\beta_0 = 50 \text{ (weak)}, \; 35 \text{ (strong)}; \text{ welded } 35, \; 25",
        ],
    },
    "mechanical/A-1503": {
        "group": "aluminium-plates",
        "slug": "a-1503-en-section-class",
        "featured_case": "A-1503-V1",
        "guidance": (
            "Use this first for every part of the section. The worst part sets the class of the section, and "
            "the class decides which section modulus you may use. Get the slenderness parameter from "
            "mechanical/A-1504."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{250 \text{ MPa}}{f_o} \cdot \frac{z_1}{z_2}}",
            r"\beta \le \beta_1: 1, \quad \beta \le \beta_2: 2, \quad \beta \le \beta_3: 3, \quad \text{otherwise } 4",
            r"\text{internal, } (\beta_1, \beta_2, \beta_3) / \varepsilon: \; (11, 16, 22) \text{ A}, \; (9, 13, 18) \text{ A welded}",
            r"\text{internal: } (13, 16.5, 18) \text{ B}, \; (10, 13.5, 15) \text{ B welded}",
            r"\begin{aligned} \text{outstand: } & (3, 4.5, 6) \text{ A}, \; (2.5, 4, 5) \text{ A welded}, \\ & (3.5, 4.5, 5) \text{ B}, \; (3, 3.5, 4) \text{ B welded} \end{aligned}",
        ],
    },
    "mechanical/A-1504": {
        "group": "aluminium-plates",
        "slug": "a-1504-en-plate-slenderness",
        "featured_case": "A-1504-V1",
        "guidance": (
            "Use this to get the slenderness of a flange or web before you classify it. A stress that changes "
            "over the width, a lip or a rib all help. For odd extrusions, take the buckling stress from a "
            "finite strip program."
        ),
        "formulas_latex": [
            r"\beta = \eta \frac{b}{t}",
            r"\eta = \begin{cases} 0.70 + 0.30 \psi & \psi \ge -1 \\ \frac{0.80}{1 - \psi} & \psi < -1 \end{cases}, \quad \text{outstand, peak at tip: } \eta = 1",
            r"\text{lip: } \eta = \frac{1}{\sqrt{1 + 0.1 (c/t - 1)^2}}",
            r"\text{one rib: } \eta = \frac{1}{\sqrt{1 + 2.5 \frac{(c/t - 1)^2}{b/t}}} \ge 0.5",
            r"\text{two ribs: } \eta = \frac{1}{\sqrt{1 + 4.5 \frac{(c/t - 1)^2}{b/t}}} \ge 0.33",
            r"\text{curved: } \eta = \frac{1}{\sqrt{1 + 0.006 \frac{b^4}{R^2 t^2}}}, \quad \text{numerical: } \eta = \left( \frac{\sigma_{cr0}}{\sigma_{cr}} \right)^{0.4}",
        ],
    },
    "mechanical/A-1505": {
        "group": "aluminium-plates",
        "slug": "a-1505-en-tube-class",
        "featured_case": "A-1505-V1",
        "guidance": (
            "Use this for round aluminium tubes, such as handrails, masts and scaffolding. Most stock tubes "
            "are thick enough to count in full. Only large thin tubes lose strength to local buckling."
        ),
        "formulas_latex": [
            r"D = D_o - t, \quad \beta = 3 \sqrt{\frac{D}{t}}, \quad \varepsilon = \sqrt{\frac{250 \text{ MPa}}{f_o}}",
            r"\text{class from } \frac{\beta}{\varepsilon} \text{ with the limits of internal parts}",
            r"\rho_c = \begin{cases} 1 & \beta \le \beta_3 \\ \frac{C_1}{\beta / \varepsilon} - \frac{C_2}{(\beta / \varepsilon)^2} & \beta > \beta_3 \end{cases}",
            r"(C_1, C_2) = (32, 220) \text{ A}, \; (29, 198) \text{ A welded, B}, \; (25, 150) \text{ B welded}",
            r"t_{eff} = \rho_c t, \quad A_{eff} = \pi D t_{eff}, \quad \left( \frac{D}{t} \right)_3 = \left( \frac{\beta_3}{3} \right)^2",
        ],
    },
    "mechanical/A-1507": {
        "group": "aluminium-plates",
        "slug": "a-1507-aa-slenderness-limits",
        "featured_case": "A-1507-V1",
        "guidance": (
            "Use this to see in which range a part lies. Below the first limit it yields before it buckles. "
            "Above the second it buckles while still elastic. This is an old edition: use it to check "
            "existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"S_1 = \frac{B - n F_1}{k D} \text{, or its square for } \sqrt{\;} \text{ ratios}",
            r"S_2 = \frac{C}{k} \text{ (elastic) or } \frac{k_1 B}{k D} \text{ (crippling), or its square for } \sqrt{\;} \text{ ratios}",
            r"S_1 \ge S_2: \text{ the last formula starts where it gives } F_1",
            r"S_1 < s < S_2: \; F = \frac{B - D k s}{n}",
        ],
    },
    "mechanical/A-1601": {
        "group": "aluminium-plates",
        "slug": "a-1601-gb-effective-thickness",
        "featured_case": "A-1601-V1",
        "guidance": (
            "Use this when a plate is wider than the limit in mechanical/A-1501. Work through all plates in "
            "compression, add up width times effective thickness, and use the sum as the effective area in "
            "the column checks."
        ),
        "formulas_latex": [
            r"\sigma_{cr} = \frac{\eta_s k \pi^2 E}{12 (1 - \nu^2) (b / t)^2}, \quad \lambda_p = \sqrt{\frac{f_{0.2}}{\sigma_{cr}}}",
            r"\rho_e = \frac{\alpha_1}{\lambda_p} - \frac{0.22 \, \alpha_2}{\lambda_p^2} \le 1, \quad \rho_e = 1 \text{ for } \frac{b}{t} \le \beta_{lim}",
            r"\text{one edge held, not doubly symmetric: } \rho_e \le \frac{1}{\lambda_p^2}",
            r"\text{both edges held: } (\alpha_1, \alpha_2) = \begin{cases} (1.0, 1.0) \text{ weak}, & (0.9, 0.9) \text{ strong} \\ (0.9, 0.9) \text{ weak}, & (0.8, 0.7) \text{ strong, welded} \end{cases}",
            r"\text{one edge held: } (\alpha_1, \alpha_2) = \begin{cases} (0.96, 1.0) \text{ weak}, & (0.9, 0.9) \text{ strong} \\ (0.9, 0.9) \text{ weak}, & (0.77, 0.68) \text{ strong, welded} \end{cases}",
            r"t_e = \rho_e t, \quad A_{pe} = b \, t_e",
        ],
    },
    "mechanical/A-1602": {
        "group": "aluminium-plates",
        "slug": "a-1602-gb-buckling-factor",
        "featured_case": "A-1602-V1",
        "guidance": (
            "Use this for webs in bending and for flanges bent about the weak axis, where the stress is not "
            "the same over the width. Such plates can be thinner than plates in even compression. Give k to "
            "mechanical/A-1501 or mechanical/A-1601."
        ),
        "formulas_latex": [
            r"\psi = \frac{\sigma_{min}}{\sigma_{max}}",
            r"\text{both edges held: } k = \begin{cases} \frac{8.2}{\psi + 1.05} & \psi > 0 \\ 7.81 - 6.29 \psi + 9.78 \psi^2 & -1 \le \psi \le 0 \end{cases}",
            r"\text{both edges held, } \psi < -1: \; k = 5.98 (1 - \psi)^2",
            r"\text{peak at the held edge: } k = \begin{cases} \frac{0.578}{\psi + 0.34} & \psi > 0 \\ 1.7 - 5 \psi + 17.1 \psi^2 & -1 \le \psi \le 0 \end{cases}",
            r"\text{peak at the free edge: } k = 0.425",
            r"\sigma_{cr} = \frac{k \pi^2 E}{12 (1 - \nu^2) (b / t)^2}, \quad k_r = \frac{k}{k_0}",
        ],
    },
    "mechanical/A-1603": {
        "group": "aluminium-plates",
        "slug": "a-1603-gb-stiffened-plate",
        "featured_case": "A-1603-V1",
        "guidance": (
            "Use this when you shape an extrusion: a small lip or rib costs little metal and can double the "
            "buckling stress of a thin wall. Give the factor to mechanical/A-1501 or mechanical/A-1601 as "
            "stiffener_factor."
        ),
        "formulas_latex": [
            r"\sigma_{cr0} = \frac{k_0 \pi^2 E}{12 (1 - \nu^2) \beta^2}, \quad \beta = \frac{b}{t}, \quad k_0 = 4 \text{ or } 0.425",
            r"\text{lip: } \eta_s = 1 + 0.1 \left( \frac{c}{t} - 1 \right)^2",
            r"\text{ribs: } \eta_s = 1 + \frac{k (c / t - 1)^2}{\beta}, \quad k = 2.5 \text{ (one)}, \; 4.5 \text{ (two)}",
            r"\text{other ribs: } \eta_s = \left( \frac{\sigma_{num}}{\sigma_{cr0}} \right)^{0.8}",
            r"\frac{t c^3}{12} + t c \left( \frac{c + t}{2} \right)^2 = I_s",
            r"\sigma_{cr} = \eta_s \sigma_{cr0}, \quad \lambda_p = \sqrt{\frac{f_{0.2}}{\sigma_{cr}}}",
        ],
    },
    "mechanical/A-1604": {
        "group": "aluminium-plates",
        "slug": "a-1604-gb-welded-plate",
        "featured_case": "A-1604-V1",
        "guidance": (
            "Use this for each plate with a weld on or along it. The code keeps the strength of the base "
            "metal and makes the plate thinner in the soft zone instead. The sum over all plates is the "
            "effective area for mechanical/A-2105."
        ),
        "formulas_latex": [
            r"t_{e,haz} = \rho_{haz} t",
            r"t_o = t \text{ in tension}, \; t_e \text{ in compression}, \quad t_z = \min(t_{e,haz}, t_o)",
            r"A_{pe} = b_z t_z + (b - b_z) t_o, \quad \rho_A = \frac{A_{pe}}{b t}, \quad \Delta A = b t - A_{pe}",
        ],
    },
    "mechanical/A-1605": {
        "group": "aluminium-plates",
        "slug": "a-1605-en-local-buckling",
        "featured_case": "A-1605-V1",
        "guidance": (
            "Use this for each part of class 4. Work out the area and section modulus with the smaller "
            "thickness, not with a smaller width as in steel. In a soft zone the lower of the two factors "
            "counts."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{250 \text{ MPa}}{f_o}}",
            r"\rho_c = \begin{cases} 1 & \beta \le \beta_3 \\ \frac{C_1}{\beta / \varepsilon} - \frac{C_2}{(\beta / \varepsilon)^2} & \beta > \beta_3 \end{cases}",
            r"\text{internal: } (32, 220) \text{ A}, \; (29, 198) \text{ A welded, B}, \; (25, 150) \text{ B welded}",
            r"\text{outstand: } (10, 24) \text{ A}, \; (9, 20) \text{ A welded, B}, \; (8, 16) \text{ B welded}",
            r"\text{unsymmetrical outstand: } \rho_c \le \frac{120}{(\beta / \varepsilon)^2}",
            r"t_{eff} = \rho_c t, \quad t_{eff,haz} = \min(\rho_c, \rho_o) \, t",
        ],
    },
    "mechanical/A-1606": {
        "group": "aluminium-plates",
        "slug": "a-1606-aa-buckling-constants",
        "featured_case": "A-1606-V1",
        "guidance": (
            "Use this to get the constants of the straight lines in the buckling formulas. Choose the member "
            "first: columns, flat parts, tubes, bars and shear webs each have their own set. This is an old "
            "edition: use it to check existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"B = a F_y \left( 1 + \frac{F_y^p}{c} \right) \quad (F_y \text{ in ksi})",
            r"D = \frac{B}{e} \left( \frac{j B}{E} \right)^q",
            r"C = 0.41 \frac{B}{D} \text{ (aged) or } \frac{2 B}{3 D}; \quad \text{bars: } \frac{2 B}{3 D}",
            r"\text{tube: } B - D \sqrt{C} = \frac{\pi^2 E}{16 C \left( 1 + \sqrt{C} / 35 \right)^2}",
            r"\text{tube in bending: } C = \left( \frac{B_{tb} - B_t}{D_{tb} - D_t} \right)^2",
            r"k_1 = 0.35, \; k_2 = 2.27 \text{ (aged plates in compression), else } 0.50, \; 2.04",
        ],
    },
    "mechanical/A-1607": {
        "group": "aluminium-plates",
        "slug": "a-1607-aa-column-plates",
        "featured_case": "A-1607-V1",
        "guidance": (
            "Use this for each flat part of a column. An outstand buckles much earlier than a part held along "
            "both edges, so thin outstands need lips. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{b}{t} \le S_1: \; F = \frac{F_{cy}}{k_c n_y}, \quad k_c = 1.12 \text{ (aged) or } 1.10",
            r"S_1 < \frac{b}{t} < S_2: \; F = \frac{B_p - k D_p b / t}{n_u}, \quad k = 5.1 \text{ (outstand) or } 1.6",
            r"\text{outstand, } \frac{b}{t} \ge S_2: \; F = \frac{\pi^2 E}{n_u (5.1 b / t)^2}",
            r"\text{both edges, } \frac{b}{t} \ge S_2: \; F = \frac{k_2 \sqrt{B_p E}}{1.6 n_u b / t}",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-1608": {
        "group": "aluminium-plates",
        "slug": "a-1608-aa-weighted-average",
        "featured_case": "A-1608-V1",
        "guidance": (
            "Use this for a section whose parts have different allowable stresses. The strong parts help the "
            "weak ones, but the member as a whole must not buckle first. This is an old edition: use it to "
            "check existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_{av} = \frac{\sum A_i F_i}{\sum A_i}",
            r"F = \min(F_{av}, F_c)",
            r"P_a = F \sum A_i",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-1609": {
        "group": "aluminium-plates",
        "slug": "a-1609-adm-local-buckling",
        "featured_case": "A-1609-P31",
        "guidance": (
            "Use this for each flange, web or round wall of a profile. Thick plates reach the yield "
            "strength, thinner ones buckle first. Give the nominal strengths to A-2302 for a column or to "
            "A-3205 for a beam."
        ),
        "formulas_latex": [
            r"\lambda = \frac{b}{t}, \quad \sqrt{\frac{b}{t}} \text{ (round)}, \quad 4.62 \frac{b}{t} \sqrt{\frac{1 + A_s/(b t)}{1 + \sqrt{1 + 10.67 I_o/(b t^3)}}} \text{ (stiffener)}",
            r"F_c = \begin{cases} s F_{cy} & \lambda \le \lambda_1 \\ B - k D \lambda & \lambda_1 < \lambda < \lambda_2 \end{cases}",
            r"F_c = \frac{k_2 \sqrt{B E}}{k \lambda} \text{ or } \frac{\pi^2 E}{(k \lambda)^2} \quad (\lambda \ge \lambda_2)",
            r"\lambda_1 = \frac{B - s F_{cy}}{k D}, \quad \lambda_2 = \frac{k_1 B}{k D} \text{ or } \frac{C}{k}",
            r"k = 5,\ 1.6,\ 1,\ m,\ 3.5,\ 0.29, \quad s = 1 \text{ (compression)},\ 1.5 \text{ (bending)}",
            r"m = \begin{cases} 1.15 + \psi/2 & \psi > -1 \\ \frac{1.3}{1 - \psi} & \psi \le -1 \end{cases}",
            r"F_c = \frac{\pi^2 E}{16 \lambda^2 (1 + \lambda/35)^2} \quad (\lambda \ge \lambda_2, \text{ round})",
            r"F_c = B_{tb} - D_{tb} \lambda \quad (\lambda \le \lambda_1, \text{ round, bending})",
            r"F_e = \frac{\pi^2 E}{(k \lambda)^2}",
            r"F_a = \frac{F_c}{1.65} \text{ (ASD)}, \quad 0.90\, F_c \text{ (LRFD)}",
            r"U = \frac{f}{F_a}, \quad r = \frac{F_c}{F_{cy}}",
        ],
    },
    "mechanical/A-1610": {
        "group": "aluminium-plates",
        "slug": "a-1610-adm-direct-strength",
        "featured_case": "A-1610-V1",
        "guidance": (
            "Use this for extrusions with a shape that does not split into simple flanges and webs. A finite "
            "strip program gives the elastic buckling stress of the whole section. This calculation turns it "
            "into a strength."
        ),
        "formulas_latex": [
            r"\lambda_{eq} = \pi \sqrt{\frac{E}{F_e}}",
            r"F_c = \begin{cases} s F_{cy} & \lambda_{eq} \le \lambda_1 \\ B - D \lambda_{eq} & \lambda_1 < \lambda_{eq} < \lambda_2 \\ \frac{k_2 \sqrt{B E}}{\lambda_{eq}} & \lambda_{eq} \ge \lambda_2 \end{cases}",
            r"\lambda_1 = \frac{B - s F_{cy}}{D}, \quad \lambda_2 = \frac{k_1 B}{D}, \quad s = 1 \text{ (compression)},\ 1.5 \text{ (bending)}",
            r"F_a = \frac{F_c}{1.65} \text{ (ASD)}, \quad 0.90\, F_c \text{ (LRFD)}",
            r"U = \frac{f}{F_a}, \quad g = \frac{F_c}{F_e}",
        ],
    },
    "mechanical/A-1611": {
        "group": "aluminium-plates",
        "slug": "a-1611-is-local-buckling",
        "featured_case": "A-1611-V1",
        "guidance": (
            "Use this for each flat part of a section. The part with the largest slenderness governs. Compare "
            "it with the slenderness of the whole member as well."
        ),
        "formulas_latex": [
            r"\lambda = m \frac{b}{t}",
            r"\text{both edges held: } m = 1.6 \text{ (uniform)}, \; 1.2 \text{ (zero at one edge)}, \; 0.7 \text{ (bending)}",
            r"\text{one edge free, uniform: } m = 5.1",
            r"\text{free edge compressed: } m = 4.4 \text{ (zero at the support)}, \; 3.6 \text{ (tension there)}",
            r"\text{support compressed: } m = 2.5 \text{ (zero at the free edge)}, \; 1.8 \text{ (tension)}",
            r"\lambda \le 8: \; p_1 = 0.44 f_{2c} + 0.09 f_u \text{ (strut) or } 0.14 f_u \text{ (beam)}",
            r"8 < \lambda < \lambda_s: \text{ straight line to } p_s = 0.44 f_{2c} - 0.02 f_u - 15 \text{ at } \lambda_s",
            r"\lambda \ge \lambda_s: \; p_1 = \frac{3.4 \cdot 10^5}{\lambda^2}",
            r"\lambda > \lambda_s, \; \lambda > \lambda_c: \; k = 1 + \left( \frac{\lambda}{\lambda_s} - 1 \right) \left( 1 - \frac{\lambda_c}{\lambda} \right)",
            r"p = k p_1, \quad U = \frac{f}{p}",
        ],
    },
    "mechanical/A-1612": {
        "group": "aluminium-plates",
        "slug": "a-1612-is-channel-local",
        "featured_case": "A-1612-V1",
        "guidance": (
            "Use this when the check part by part is too hard on a thin channel or I-section. The stiffer "
            "part holds the weaker one, so the whole section often carries more."
        ),
        "formulas_latex": [
            r"\lambda = m \frac{a}{t_1}",
            r"\lambda_1 = \max \left( 1.6 \frac{a}{t_1}, 5.1 \frac{b}{t_2} \right)",
            r"\lambda \le 8: \; p = 0.44 f_{2c} + 0.09 f_u",
            r"8 < \lambda < \lambda_s: \text{ straight line to } p_s = 0.44 f_{2c} - 0.02 f_u - 15 \text{ at } \lambda_s",
            r"\lambda \ge \lambda_s: \; p = \frac{3.4 \cdot 10^5}{\lambda^2}",
            r"U = \frac{f}{p}",
        ],
    },
    "mechanical/A-1614": {
        "group": "aluminium-plates",
        "slug": "a-1614-aa-tube-wall",
        "featured_case": "A-1614-V1",
        "guidance": (
            "Use this for the wall of a round tube in compression. Check the tube as a column too: the lower "
            "of the two values counts. This is an old edition: use it to check existing structures or old "
            "drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{R}{t} \le S_1: \; F = \frac{F_{cy}}{k_c n_y}, \quad k_c = 1.12 \text{ (aged) or } 1.10",
            r"S_1 < \frac{R}{t} < S_2: \; F = \frac{B_t - D_t \sqrt{R / t}}{n_u}",
            r"\frac{R}{t} \ge S_2: \; F = \frac{\pi^2 E}{16 n_u \frac{R}{t} \left( 1 + \frac{\sqrt{R / t}}{35} \right)^2}",
            r"S_2: \text{ where the last two formulas meet}",
            r"P_a = F \pi \left( R^2 - (R - t)^2 \right)",
        ],
    },
    "mechanical/A-2001": {
        "group": "aluminium-members",
        "slug": "a-2001-gb-tension-member",
        "featured_case": "A-2001-V1",
        "guidance": (
            "Use this for ties, truss members and hangers. Take the worst cut through the member: at the "
            "first row of holes, or along a weld across the bar. For a weld across the whole bar, the zone "
            "covers the full area."
        ),
        "formulas_latex": [
            r"A_{en} = A - A_h - A_{haz} (1 - \rho_{haz})",
            r"\sigma_n = \frac{\kappa_N N}{A_{en}} \le f, \quad \sigma_g = \frac{N}{A} \le f",
            r"\kappa_N = 1, \text{ or } 1 - 0.5 \frac{n_1}{n} \text{ with friction-type bolts}",
            r"N_R = f \min \left( \frac{A_{en}}{\kappa_N}, A \right), \quad U = \frac{\max(\sigma_n, \sigma_g)}{f}",
        ],
    },
    "mechanical/A-2002": {
        "group": "aluminium-members",
        "slug": "a-2002-en-tension",
        "featured_case": "A-2002-V1",
        "guidance": (
            "Use this for ties, hangers and truss members in tension. The whole length must not yield, and "
            "the weakest cut must not break. One weld across a tie of 6082-T6 costs a large part of its "
            "strength, so weld where the force is low."
        ),
        "formulas_latex": [
            r"N_{o,Rd} = \frac{A_g f_o}{\gamma_{M1}}, \quad A_g = A \text{ without lengthwise welds}",
            r"N_{u,h} = \frac{0.9 A_{net} f_u}{\gamma_{M2}}",
            r"N_{u,w} = \frac{A_{eff} f_u}{\gamma_{M2}}",
            r"N_{t,Rd} = \min(N_{o,Rd}, N_{u,h}, N_{u,w}), \quad U = \frac{N_{Ed}}{N_{t,Rd}}",
        ],
    },
    "mechanical/A-2003": {
        "group": "aluminium-members",
        "slug": "a-2003-aa-tension",
        "featured_case": "A-2003-V1",
        "guidance": (
            "Use this for ties and truss members. Yielding and fracture have different safety factors, so "
            "check which one governs. This is an old edition: use it to check existing structures or old "
            "drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_1 = \frac{F_{ty}}{n_y}",
            r"F_2 = \frac{F_{tu}}{k_t n_u}",
            r"F = \min(F_1, F_2)",
            r"P_a = F A_n",
            r"U = \frac{P}{P_a}",
        ],
    },
    "mechanical/A-2004": {
        "group": "aluminium-members",
        "slug": "a-2004-is-tie",
        "featured_case": "A-2004-V1",
        "guidance": (
            "Use this for ties and truss members. An angle bolted through one leg pulls off its axis, so part "
            "of the free leg does not count."
        ),
        "formulas_latex": [
            r"A_1 = n_1 d t",
            r"A_2 = n_2 d t - \sum m \frac{s^2 t}{4 g}",
            r"A_d = \max(A_1, A_2)",
            r"A_w = A_h \frac{p_t - p_{wt}}{p_t}",
            r"A_l = k A_o, \quad \text{single: } k = 0.6 \text{ or } 0.4; \quad \text{double: } k = 0.2 \text{ or } 0",
            r"A_n = A - A_d - A_w - A_l",
            r"P_t = p_t A_n, \quad U = \frac{P}{P_t}",
        ],
    },
    "mechanical/A-2005": {
        "group": "aluminium-members",
        "slug": "a-2005-sp-tension",
        "featured_case": "A-2005-V1",
        "guidance": (
            "Use this for ties and tension members of a truss by the Russian code. With ordinary bolts the "
            "holes are taken off in full. With friction bolts a part of the force has already passed over "
            "before it reaches the hole."
        ),
        "formulas_latex": [
            r"A_d = A_n \text{ (ordinary)}, \quad A_d = \begin{cases} A & A_n \ge 0.85 A \\ 1.18 A_n & A_n < 0.85 A \end{cases} \text{ (friction bolts)}",
            r"\sigma = \frac{N}{A_d}",
            r"N_R = A_d R \gamma_c",
            r"A_{req} = \frac{N}{R \gamma_c}",
            r"U = \frac{N}{A_d R \gamma_c}",
        ],
    },
    "mechanical/A-2006": {
        "group": "aluminium-members",
        "slug": "a-2006-en-staggered-holes",
        "featured_case": "A-2006-V1",
        "guidance": (
            "Use this when bolt rows are offset. A crack can run straight across or in a zigzag from hole to "
            "hole, and the line that loses more metal counts. A longer offset makes the zigzag harmless."
        ),
        "formulas_latex": [
            r"\Delta A_1 = n_1 d t",
            r"A_s = t \sum \min \left( \frac{s_k^2}{4 p_k}, 0.65 s_k \right)",
            r"\Delta A_2 = n_2 d t - A_s",
            r"A_{net} = A_g - \max(\Delta A_1, \Delta A_2)",
        ],
    },
    "mechanical/A-2007": {
        "group": "aluminium-members",
        "slug": "a-2007-en-one-leg-angle",
        "featured_case": "A-2007-V2",
        "guidance": (
            "Use this for ties and bracing made of single angles. The force enters through one leg only, so "
            "the angle also bends. More bolts or a longer pitch raise the resistance."
        ),
        "formulas_latex": [
            r"n = 1: \; N_{u,Rd} = \frac{2 A_1 f_u}{\gamma_{M2}}",
            r"n \ge 2: \; N_{u,Rd} = \frac{\beta A_{net} f_u}{\gamma_{M2}}",
            r"n = 2: \; \beta = 0.4 \; (p_1 = 2.5 d_0) \text{ to } 0.7 \; (p_1 = 5 d_0)",
            r"n \ge 3: \; \beta = 0.5 \; (p_1 = 2.5 d_0) \text{ to } 0.7 \; (p_1 = 5 d_0)",
            r"N_{o,Rd} = \frac{A_g f_o}{\gamma_{M1}}, \quad U = \frac{N_{Ed}}{\min(N_{u,Rd}, N_{o,Rd})}",
        ],
    },
    "mechanical/A-2101": {
        "group": "aluminium-members",
        "slug": "a-2101-gb-column-factor",
        "featured_case": "A-2101-V1",
        "guidance": (
            "Use this for the plain buckling factor when you want to compare alloys or check a table value. "
            "Alloys in T6 are weakly hardening and do a little better than others at the same slenderness."
        ),
        "formulas_latex": [
            r"\lambda_r = \frac{\lambda}{\pi} \sqrt{\frac{f_{0.2}}{E}}, \quad \lambda_t = \lambda \sqrt{\frac{f_{0.2}}{240 \text{ MPa}}}",
            r"\eta_0 = \alpha (\lambda_r - \lambda_{r0}), \quad s = 1 + \eta_0 + \lambda_r^2",
            r"\varphi = \frac{s - \sqrt{s^2 - 4 \lambda_r^2}}{2 \lambda_r^2}, \quad \varphi = 1 \text{ for } \lambda_r \le \lambda_{r0}",
            r"\alpha = 0.20, \; \lambda_{r0} = 0.15 \text{ (weak)}; \quad \alpha = 0.35, \; \lambda_{r0} = 0.10 \text{ (strong)}",
            r"\sigma_b = \varphi f_{0.2}",
        ],
    },
    "mechanical/A-2102": {
        "group": "aluminium-members",
        "slug": "a-2102-gb-column",
        "featured_case": "A-2102-V1",
        "guidance": (
            "Use this for posts and struts with an I, box or tube section and no bending. With bending use "
            "mechanical/G-7407. A weld across the member can halve its resistance, so keep brackets away from "
            "the middle of a slender post."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l_0}{i}, \quad \lambda_r = \frac{\lambda}{\pi} \sqrt{\frac{f_{0.2}}{E}}",
            r"\varphi_t = \eta_e \eta_h \varphi, \quad \eta_e = \frac{A_e}{A}, \quad N_R = \min(\varphi_{tx}, \varphi_{ty}) A f, \quad U = \frac{N}{N_R}",
            r"\text{no weld: } \eta_h = 1; \quad \text{weld across: } \eta_h = \rho_{haz}",
            r"\text{weld along: } \lambda_e = \lambda_r \sqrt{\eta_e}, \quad a = 1 - \frac{A_{haz}}{A} (1 - \rho_{haz})",
            r"\text{weak: } \eta_h = 1 - (1 - a) 10^{-\lambda_e} - (0.05 + 0.1 a) \lambda_e^{1.3 (1 - \lambda_e)}",
            r"\text{strong, } \lambda_e > 0.2: \; \eta_h = 1 + 0.04 (4 \lambda_e)^{0.5 - \lambda_e} - 0.22 \lambda_e^{1.4 (1 - \lambda_e)}",
        ],
    },
    "mechanical/A-2103": {
        "group": "aluminium-members",
        "slug": "a-2103-gb-monosymmetric-column",
        "featured_case": "A-2103-V1",
        "guidance": (
            "Use this for channels, tees and angles as struts. These sections bend and twist at the same "
            "time, so a short, thin-walled strut can be much weaker than its bending slenderness suggests. A "
            "closed section avoids the problem."
        ),
        "formulas_latex": [
            r"\lambda_x = \frac{l_{0x}}{i_x}, \quad \lambda_y = \frac{l_{0y}}{i_y}, \quad i_0^2 = i_x^2 + i_y^2 + y_0^2",
            r"\lambda_\omega = \sqrt{\frac{i_0^2 A}{I_t / 25.7 + I_\omega / l_\omega^2}}, \quad R = \lambda_y^2 + \lambda_\omega^2",
            r"\lambda_{y \omega} = \sqrt{\frac{1}{2} \left( R + \sqrt{R^2 - 4 \lambda_y^2 \lambda_\omega^2 \left( 1 - \frac{y_0^2}{i_0^2} \right)} \right)}",
            r"\psi = \frac{y_{max} - y_{min}}{y_{max} + y_{min}}, \quad \lambda_e = \frac{\lambda}{\pi} \sqrt{\frac{\eta_e f_{0.2}}{E}}",
            r"\eta_a = 1 - c \, \psi^2 \frac{\lambda_e^2}{(1 + \lambda_e^2) (1 + \lambda_e)^2}, \quad c = 2.4 \text{ (weak)}, \; 3.2 \text{ (strong)}",
            r"\varphi_t = \eta_e \eta_a \varphi, \quad N_R = \min(\varphi_{tx}, \varphi_{ty \omega}) A f",
        ],
    },
    "mechanical/A-2104": {
        "group": "aluminium-members",
        "slug": "a-2104-gb-welded-ends",
        "featured_case": "A-2104-V1",
        "guidance": (
            "Use this before the column check whenever a strut or post is welded at its ends. The heat "
            "softens the metal just where a stiff joint needs it. Bolted ends, or an alloy in temper T4, keep "
            "the shorter buckling length."
        ),
        "formulas_latex": [
            r"l_0 = \mu l, \quad \lambda = \frac{l_0}{i}",
            r"\mu = 0.5 \text{ (fixed, fixed)}, \; 0.699 \text{ (fixed, pinned)}, \; 1 \text{ (pinned)}, \; 2 \text{ (fixed, free)}",
            r"\text{welded end counts as pinned unless the temper is O, F or T4}",
            r"r_\mu = \frac{\mu}{\mu_0}",
        ],
    },
    "mechanical/A-2105": {
        "group": "aluminium-members",
        "slug": "a-2105-gb-compression-strength",
        "featured_case": "A-2105-V1",
        "guidance": (
            "Use this at holes, splices and welds of a compression member. Holes filled with bolts are taken "
            "off here as well. For the whole member the buckling check in mechanical/A-2102 nearly always "
            "gives the lower resistance."
        ),
        "formulas_latex": [
            r"A_{en} = A_e - A_h",
            r"\sigma_n = \frac{\kappa_N N}{A_{en}} \le f, \quad \sigma_g = \frac{N}{A} \le f",
            r"\kappa_N = 1, \text{ or } 1 - 0.5 \frac{n_1}{n} \text{ with friction-type bolts}",
            r"N_R = f \min \left( \frac{A_{en}}{\kappa_N}, A \right), \quad U = \frac{\max(\sigma_n, \sigma_g)}{f}",
        ],
    },
    "mechanical/A-2106": {
        "group": "aluminium-members",
        "slug": "a-2106-gb-truss-lengths",
        "featured_case": "A-2106-V2",
        "guidance": (
            "Use this for roof trusses, towers and stage trusses of aluminium. Out of the plane the chord "
            "buckles between the points held by purlins or bracing, not between the joints. Then go on with "
            "the column check in mechanical/A-2102."
        ),
        "formulas_latex": [
            r"\text{chord, through web member: } l_{0x} = l, \quad l_{0y} = k_N l_1",
            r"k_N = 0.75 + 0.25 \frac{N_2}{N_1} \ge 0.5 \text{ over two panels, otherwise } 1",
            r"\text{support web member, or no gussets: } l_{0x} = l_{0y} = l_{0u} = l",
            r"\text{other web member with gussets: } l_{0x} = 0.8 l, \; l_{0y} = l, \; l_{0u} = 0.9 l",
            r"\lambda_x = \frac{l_{0x}}{i_x}, \quad \lambda_y = \frac{l_{0y}}{i_y}",
        ],
    },
    "mechanical/A-2201": {
        "group": "aluminium-members",
        "slug": "a-2201-en-section-compression",
        "featured_case": "A-2201-V2",
        "guidance": (
            "Use this for the strength of the cut through a strut. Holes filled with bolts carry pressure and "
            "do not count, open and slotted holes do. Then check buckling with mechanical/A-2203."
        ),
        "formulas_latex": [
            r"N_{eff} = \frac{A_{eff} f_o}{\gamma_{M1}}",
            r"N_{u,Rd} = \frac{A_{net} f_u}{\gamma_{M2}}",
            r"N_{c,Rd} = \min(N_{eff}, N_{u,Rd}), \quad U = \frac{N_{Ed}}{N_{c,Rd}}",
        ],
    },
    "mechanical/A-2202": {
        "group": "aluminium-members",
        "slug": "a-2202-en-flexural-factor",
        "featured_case": "A-2202-V1",
        "guidance": (
            "Use this once for each axis of a strut. The length factors are larger than in theory, because "
            "real joints are never fully stiff. Aluminium is three times as flexible as steel, so buckling "
            "rules at shorter lengths."
        ),
        "formulas_latex": [
            r"k_u = 0.7, \; 0.85, \; 1.0, \; 1.25, \; 1.5, \; 2.1 \text{ by end conditions, or } k",
            r"L_{cr} = k_u L, \quad \lambda = \frac{L_{cr}}{i}, \quad N_{cr} = \frac{\pi^2 E A}{\lambda^2}",
            r"\lambda_r = \frac{\lambda}{\pi} \sqrt{\frac{A_{eff}}{A} \cdot \frac{f_o}{E}}",
            r"\varphi = 0.5 (1 + \alpha (\lambda_r - \lambda_0) + \lambda_r^2), \quad \chi = \frac{1}{\varphi + \sqrt{\varphi^2 - \lambda_r^2}} \le 1",
            r"(\alpha, \lambda_0) = (0.20, 0.10) \text{ class A}, \; (0.32, 0) \text{ class B}",
        ],
    },
    "mechanical/A-2203": {
        "group": "aluminium-members",
        "slug": "a-2203-en-strut-buckling",
        "featured_case": "A-2203-V1",
        "guidance": (
            "Use this for struts, posts and truss members. A weld at the middle of a strut hurts most, a weld "
            "at a pinned end hurts least. Open sections can also twist: check them with mechanical/A-2204."
        ),
        "formulas_latex": [
            r"\lambda_r = \frac{L_{cr}}{i \pi} \sqrt{\frac{A_{eff}}{A} \cdot \frac{f_o}{E}}, \quad N_c = \frac{A_{eff} f_o}{\gamma_{M1}}",
            r"\text{class A: } \kappa = 1 - (1 - r_A) 10^{-\lambda_r} - (0.05 + 0.1 r_A) \lambda_r^{1.3 (1 - \lambda_r)}",
            r"r_A = 1 - \frac{A_{haz} (1 - \rho_o)}{A}",
            r"\text{class B: } \kappa = 1 + 0.04 (4 \lambda_r)^{0.5 - \lambda_r} - 0.22 \lambda_r^{1.4 (1 - \lambda_r)}, \; 1 \text{ for } \lambda_r \le 0.2",
            r"\omega_x = \frac{\omega_0}{\chi_w + (1 - \chi_w) \sin(\pi x_s / L_{cr})}, \quad \chi_w \text{ from } \lambda_r \sqrt{\omega_0}",
            r"N_{b,Rd} = k_c \min(\kappa \chi, \omega_x \chi_w) N_c, \quad k_c = 0.4 \text{ (one side)}, \; 1 \text{ (centred)}",
        ],
    },
    "mechanical/A-2204": {
        "group": "aluminium-members",
        "slug": "a-2204-en-torsional-buckling",
        "featured_case": "A-2204-V2",
        "guidance": (
            "Use this for angles, tees, channels and cruciform sections. They twist easily because their "
            "torsion constant is small. Hollow sections and stocky I-sections do not need it."
        ),
        "formulas_latex": [
            r"N_y = \frac{\pi^2 E I_y}{L_y^2}, \quad N_z = \frac{\pi^2 E I_z}{L_z^2}, \quad i_s^2 = \frac{I_y + I_z}{A} + y_s^2 + z_s^2",
            r"N_T = \frac{1}{i_s^2} \left( G I_t + \frac{\pi^2 E I_w}{L_T^2} \right)",
            r"a_y = \frac{\alpha_{yw} y_s^2}{i_s^2}, \quad a_z = \frac{\alpha_{zw} z_s^2}{i_s^2}",
            r"(N_y - N)(N_z - N)(N_T - N) = N^2 \left( a_z (N_y - N) + a_y (N_z - N) \right)",
            r"\lambda_T = \sqrt{\frac{A_{eff} f_o}{N_{cr}}}, \quad (\alpha, \lambda_0) = (0.35, 0.4) \text{ general}, \; (0.20, 0.6) \text{ radiating}",
            r"N_{b,Rd} = \frac{\chi A_{eff} f_o}{\gamma_{M1}}",
        ],
    },
    "mechanical/A-2205": {
        "group": "aluminium-members",
        "slug": "a-2205-en-local-weld",
        "featured_case": "A-2205-V1",
        "guidance": (
            "Use this when a strut or beam has one weld across it, or open holes, away from its ends. The "
            "nearer the weak spot is to the middle of the buckled shape, the more it costs. The factor goes "
            "into the buckling checks."
        ),
        "formulas_latex": [
            r"\omega_0 = \frac{\rho f_u / \gamma_{M2}}{f_o / \gamma_{M1}} \le 1 \text{ (weld, holes)}, \quad \omega_0 = \rho \text{ (long weld)}",
            r"\lambda_w = \lambda_r \sqrt{\omega_0}, \quad \chi_w = \chi(\lambda_w)",
            r"\omega_x = \frac{\omega_0}{\chi_w + (1 - \chi_w) \sin(\pi x_s / l_c)}",
        ],
    },
    "mechanical/A-2206": {
        "group": "aluminium-members",
        "slug": "a-2206-en-buckling-length",
        "featured_case": "A-2206-V1",
        "guidance": (
            "Use this as the first step of a column check. Pick the end condition that the real joints can "
            "give, and choose the softer one if you are not sure."
        ),
        "formulas_latex": [
            r"k = 0.7 \text{ (fixed, fixed)}, \; 0.85 \text{ (fixed, pinned)}, \; 1.0 \text{ (pinned, pinned)}",
            r"k = 1.25 \text{ (sway, fixed)}, \; 1.5 \text{ (sway, partly fixed)}, \; 2.1 \text{ (cantilever)}",
            r"L_{cr} = k L, \quad \lambda = \frac{L_{cr}}{i}",
            r"\bar{\lambda} = \frac{\lambda}{\pi} \sqrt{\frac{A_{eff}}{A} \frac{f_o}{E}}",
        ],
    },
    "mechanical/A-2207": {
        "group": "aluminium-members",
        "slug": "a-2207-en-torsion-slenderness",
        "featured_case": "A-2207-V1",
        "guidance": (
            "Use this for a quick check of thin angles, tees and channels as struts. They often twist before "
            "they bend. The table needs only the sizes of the section, no torsion or warping constants."
        ),
        "formulas_latex": [
            r"\text{angle: } \lambda_0 = 5 \frac{b}{t} - 0.6 \rho^{1.5} \sqrt{\frac{b}{t}}, \; X = 0.6, \; s = \frac{\lambda_b}{\lambda_0}",
            r"\begin{aligned} \text{unequal: } & \lambda_0 = \frac{h}{t} \left( 4.2 + 0.8 \frac{b^2}{h^2} \right) - 0.6 \rho^{1.5} \sqrt{\frac{h}{t}}, \\ & X = 0.6 - 0.4 \left( 1 - \frac{b}{h} \right)^2 \end{aligned}",
            r"\begin{aligned} & \text{unequal: } s = \left( 1 + 6 \left( 1 - \frac{b}{h} \right)^2 \right) \frac{\lambda_b}{\lambda_0}; \\ & \text{cruciform: } \lambda_0 = 5.1 \frac{b}{t} - \rho^{1.5} \sqrt{\frac{b}{t}}, \; k = 1 \end{aligned}",
            r"\begin{aligned} \text{two angles: } & \lambda_0 = \left( 4.4 + 1.1 \frac{b^2}{h^2} \right) \frac{b}{t} - 0.7 \rho^{1.5} \sqrt{\frac{b}{t}}, \\ & X = 1.1 - 0.3 \frac{h}{b} \end{aligned}",
            r"\begin{aligned} \text{tee: } & \lambda_0 = \left( 1.4 + 1.5 \frac{b}{h} + 1.1 \frac{h}{b} \right) \frac{h}{t} - \rho^{1.5} \sqrt{\frac{h}{t}}, \\ & X = 1.3 - 0.8 \frac{h}{b} + 0.2 \frac{h^2}{b^2} \end{aligned}",
            r"\begin{aligned} \text{channel: } & \lambda_0 = \frac{b}{t} \left( 7 + 1.5 \frac{h}{b} \cdot \frac{t}{t_1} \right), \\ \text{lips: } & \lambda_0 = \frac{b}{t} \left( 7 + 1.5 \frac{h}{b} + 5 \frac{c}{b} \right) \end{aligned}",
            r"\text{channel: } X = 0.38 \frac{h}{b} - 0.04 \frac{h^2}{b^2}, \; \text{lips in: less } 0.25 \frac{c}{b}",
            r"\text{channel: } Y = 0.14 - 0.02 \frac{h}{b} - 0.02 \frac{t}{t_1}",
            r"\begin{aligned} \text{lips: } Y = 0.12 - 0.02 \frac{h}{b} & + \frac{0.6 (c/b)^2}{h/b - 0.5} \text{ (in)}, \\ & - \frac{0.05 \, c/b}{h/b - 0.5} \text{ (out)} \end{aligned}",
            r"\lambda_t = \frac{\lambda_0}{\sqrt{1 + Y \lambda_0^2 / \lambda_b^2}} \text{ (channels)}, \; \lambda_0 \text{ (others)}",
            r"k = \sqrt{\frac{2 X s^2}{1 + s^2 - \sqrt{(1 + s^2)^2 - 4 X s^2}}}",
            r"\lambda_{T,rel} = \frac{k \lambda_t}{\pi} \sqrt{\frac{A_{eff}}{A} \cdot \frac{f_o}{E}}",
        ],
    },
    "mechanical/A-2301": {
        "group": "aluminium-members",
        "slug": "a-2301-aa-column",
        "featured_case": "A-2301-V1",
        "guidance": (
            "Use this for columns whose flat parts are thick enough not to buckle locally. A weld at "
            "midheight lowers the strength of short columns most. This is an old edition: use it to check "
            "existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{L}{r} \le S_1: \; F = \frac{F_{cy}}{k_c n_y}, \quad k_c = 1.12 \text{ (aged) or } 1.10",
            r"S_1 < \frac{L}{r} < S_2: \; F = \frac{B_c - D_c L / r}{n_u}",
            r"\frac{L}{r} \ge S_2 = C_c: \; F = \frac{\pi^2 E}{n_u (L / r)^2}",
            r"P_a = F A",
            r"U = \frac{P}{P_a}",
        ],
    },
    "mechanical/A-2302": {
        "group": "aluminium-members",
        "slug": "a-2302-adm-column",
        "featured_case": "A-2302-P4",
        "guidance": (
            "Use this for a column under a centred load. It compares buckling of the member, of its plates, "
            "and of both together. Find the plate strengths with A-1609 and, for open sections, the "
            "slenderness for twisting with A-2303."
        ),
        "formulas_latex": [
            r"F_c = \begin{cases} F_{cy} & \lambda \le \lambda_1 \\ (B_c - D_c \lambda) \left( 0.85 + 0.15 \frac{C_c - \lambda}{C_c - \lambda_1} \right) & \lambda_1 < \lambda < C_c \\ \frac{0.85 \pi^2 E}{\lambda^2} & \lambda \ge C_c \end{cases}",
            r"\lambda_1 = \frac{B_c - F_{cy}}{D_c}, \quad \lambda_2 = C_c",
            r"F_c = F_{co} \left( 1 - \frac{A_{wz}}{A_g} \right) + F_{cw} \frac{A_{wz}}{A_g} \text{ (lengthwise welds)}",
            r"P_L = \sum F_{ci} A_i + F_{cy} \left( A_g - \sum A_i \right)",
            r"F_{rc} = \left( \frac{0.85 \pi^2 E}{\lambda^2} \right)^{1/3} F_e^{2/3} \quad (F_e < F_c)",
            r"P_n = \min(F_c A_g,\ P_L,\ F_{rc} A_g)",
            r"P_a = \frac{P_n}{1.65} \text{ (ASD)}, \quad 0.90\, P_n \text{ (LRFD)}",
            r"U = \frac{P_r}{P_a}",
        ],
    },
    "mechanical/A-2303": {
        "group": "aluminium-members",
        "slug": "a-2303-adm-torsional-buckling",
        "featured_case": "A-2303-V1",
        "guidance": (
            "Use this for channels, tees, angles and other open sections in compression. They can twist "
            "before they bow out. Compare the slenderness here with the one for bending and give the larger "
            "one to A-2302."
        ),
        "formulas_latex": [
            r"r_o^2 = x_o^2 + y_o^2 + \frac{I_x + I_y}{A_g}",
            r"\lambda_x = \frac{L_x}{\sqrt{I_x/A_g}}, \quad \lambda_y = \frac{L_y}{\sqrt{I_y/A_g}}",
            r"F_{ex} = \frac{\pi^2 E}{\lambda_x^2}, \quad F_{ey} = \frac{\pi^2 E}{\lambda_y^2}, \quad F_{ez} = \frac{G J + \pi^2 E C_w / L_z^2}{A_g r_o^2}",
            r"F_e = F_{ez} \text{ (double)}",
            r"F_e = \frac{F_{ey} + F_{ez}}{2 H} \left( 1 - \sqrt{1 - \frac{4 F_{ey} F_{ez} H}{(F_{ey} + F_{ez})^2}} \right), \quad H = 1 - \frac{y_o^2}{r_o^2} \text{ (single)}",
            r"(F_e - F_{ex})(F_e - F_{ey})(F_e - F_{ez}) - F_e^2 (F_e - F_{ey}) \left( \frac{x_o}{r_o} \right)^2 - F_e^2 (F_e - F_{ex}) \left( \frac{y_o}{r_o} \right)^2 = 0 \text{ (none)}",
            r"\lambda_e = \pi \sqrt{\frac{E}{F_e}}, \quad \lambda = \max(\lambda_e, \lambda_x, \lambda_y)",
            r"F_c = F_c(\lambda) \text{ of A-2302}",
            r"P_a = \frac{F_c A_g}{1.65} \text{ (ASD)}, \quad 0.90\, F_c A_g \text{ (LRFD)}",
            r"U = \frac{P_r}{P_a}",
        ],
    },
    "mechanical/A-2304": {
        "group": "aluminium-members",
        "slug": "a-2304-aa-thin-column",
        "featured_case": "A-2304-V1",
        "guidance": (
            "Use this when the flanges are thin. A flange that has buckled leaves the column less stiff, so "
            "the column then buckles earlier as well. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F = \min(F_c, F_p)",
            r"\frac{b}{t} > S_2 \text{ and } \frac{b}{t} > 0.6 \frac{L}{r}: \; F \le F_{rc}",
            r"F_{rc} = \frac{\pi^2 E}{n_u (L / r)^{2/3} (1.6 b / t)^{4/3}}",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-2305": {
        "group": "aluminium-members",
        "slug": "a-2305-aa-welded-column",
        "featured_case": "A-2305-V1",
        "guidance": (
            "Use this when a weld lies between the ends of a column. Welds close to the supports do far less "
            "harm than welds at midheight. This is an old edition: use it to check existing structures or old "
            "drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{L}{r} > \sqrt{\frac{250000}{F_{cyw}}}: \; \frac{L_w}{r} = \frac{L}{r} \quad (F_{cyw} \text{ in ksi})",
            r"\text{otherwise: } \frac{L_w}{r} = \frac{L}{r} \sqrt{\frac{1 + 100 L_h / L}{1 + \frac{L_h}{L} \left( \frac{L}{r} \right)^2 \frac{F_{cyw}}{2500}}}",
            r"F_w: \text{ column formula with } \frac{L_w}{r}, \; F_w \le \frac{F_{cyw}}{n_y}",
            r"\frac{A_w}{A} \ge 0.15: \; F = F_n - \frac{A_w}{A} (F_n - F_w), \text{ otherwise } F = F_n",
            r"P_a = F A",
        ],
    },
    "mechanical/A-2401": {
        "group": "aluminium-members",
        "slug": "a-2401-is-strut",
        "featured_case": "A-2401-V1",
        "guidance": (
            "Use this for struts loaded through the centroid. Thin open sections can also twist or buckle "
            "locally, so enter those slenderness values too. The largest one governs."
        ),
        "formulas_latex": [
            r"\lambda_c = \frac{l}{r}, \quad \lambda = \max(\lambda_c, \lambda_t, \lambda_l)",
            r"\lambda \le 8: \; p = 0.44 f_{2c} + 0.09 f_u",
            r"8 < \lambda < \lambda_s: \text{ straight line to } p_s = 0.44 f_{2c} - 0.02 f_u - 15 \text{ at } \lambda_s",
            r"\lambda \ge \lambda_s: \; p = \frac{3.4 \cdot 10^5}{\lambda^2}",
            r"P_c = p A, \quad U = \frac{P}{P_c}",
        ],
    },
    "mechanical/A-2402": {
        "group": "aluminium-members",
        "slug": "a-2402-is-effective-length",
        "featured_case": "A-2402-V1",
        "guidance": (
            "Use this before any strut check. In a truss the length differs from axis to axis, and a single "
            "angle can also buckle about its weak axis."
        ),
        "formulas_latex": [
            r"\text{strut: } l = K L, \quad K = 0.67 \text{ (both fixed)}, \; 0.85 \text{ (one fixed)}, \; 1.0 \text{ (pinned)}",
            r"\text{sway: } K = 1.0 \text{ (fixed)}, \; 1.5 \text{ (partly held)}, \; 2.0 \text{ (cantilever)}; \quad \text{battened: } 1.1 K",
            r"\text{chord: } l_x = L, \; l_y = k L, \; l_z = \frac{1 + 2 k}{3} L",
            r"\text{web N: } L, \; L, \; 0.8 L \text{ or } 0.7 L; \quad \text{web X: } 0.5 L, \; 0.5 L, \; 0.45 L \text{ or } 0.4 L",
            r"\text{web diamond, half: } 0.5 L, \; L, \; 0.5 L \text{ or } 0.45 L; \quad \text{web K: } 0.45 L, \; 0.5 L, \; 0.4 L \text{ or } 0.35 L",
            r"\lambda = \max \frac{l}{r}",
        ],
    },
    "mechanical/A-2403": {
        "group": "aluminium-members",
        "slug": "a-2403-is-torsional-buckling",
        "featured_case": "A-2403-V1",
        "guidance": (
            "Use this for thin angles, tees, channels and cross shapes. Short struts of this kind twist "
            "before they bend, so more side supports do not help. Thicker metal does."
        ),
        "formulas_latex": [
            r"\text{equal angle: } \lambda_t = 5.2 \frac{a}{t} - 1.3 \left( \frac{R}{t} \right)^2",
            r"\text{unequal angle: } \lambda_t^2 = \lambda_o^2 + \lambda_y^2 \sqrt{\frac{a}{b} - 1}, \quad \lambda_o = 2.6 \frac{a + b}{t} - 1.3 \left( \frac{R}{t} \right)^2",
            r"\text{pair: } \lambda_t^2 = \lambda_o^2 + \lambda_y^2 \frac{a}{2 b}, \quad \lambda_o = 1.9 \frac{a + 2 b}{t} - 1.3 \left( \frac{R}{t} \right)^2",
            r"\text{tee: } \lambda_t^2 = \lambda_o^2 + 0.8 \lambda_y^2 \frac{a}{b}, \quad \lambda_o = \frac{3.2 a + b}{t} - 2 \left( \frac{R}{t} \right)^2",
            r"\text{bulbs on angles add } -2 \left( \frac{d}{t} - 1 \right)^3 + 1.5 \left( \frac{d}{t} - 1 \right) \frac{R}{t}",
            r"\text{channel: } \lambda_t = 0.5 \left( k_t \frac{b}{t} + \lambda_y \right)",
            r"\text{two axes: } \lambda_t = \lambda_o = \sqrt{\frac{I_p}{0.038 J + H / l^2}}",
            r"\text{one axis: } \lambda_t = k \max(\lambda_o, \lambda_y), \quad \rho = \frac{\min(\lambda_o, \lambda_y)}{\max(\lambda_o, \lambda_y)}, \quad c = \frac{I_u + I_v}{I_p}",
            r"\frac{1}{k^2} = \frac{2}{1 + \rho^2 + \sqrt{(1 + \rho^2)^2 - 4 c \rho^2}}",
            r"p \text{ from } \lambda_t \text{ by the curve of A-2401}, \quad U = \frac{f}{p}",
        ],
    },
    "mechanical/A-2404": {
        "group": "aluminium-members",
        "slug": "a-2404-is-eccentric-strut",
        "featured_case": "A-2404-V1",
        "guidance": (
            "Use this for angles, channels and tees bolted to one side of a gusset, and for pairs with the "
            "gusset between them. A pair carries much more than two single struts."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L}{r}, \quad p_c \text{ from the curve of A-2401}",
            r"\text{single: } p = \min(0.4 p_c, p_t)",
            r"\text{double: } \lambda_1 = \frac{s}{r_1} \le 0.7 \lambda, \quad s_{max} = 0.7 \lambda r_1",
            r"\text{double: } p = \min(p_c, p_c(\lambda_1), p_t)",
            r"P_c = p A, \quad U = \frac{P}{P_c}",
        ],
    },
    "mechanical/A-2405": {
        "group": "aluminium-members",
        "slug": "a-2405-is-welded-strut",
        "featured_case": "A-2405-V1",
        "guidance": (
            "Use this for struts with welds. One small bracket welded on at midheight softens the metal where "
            "the strut bends most. Welds near the ends hardly matter."
        ),
        "formulas_latex": [
            r"\lambda = \frac{l}{r}, \quad p_c \text{ from the curve of A-2401}",
            r"\lambda \le 8: \; p_{wc} = p_{wt}, \text{ then a straight line to } \frac{p_{wt}}{3} \text{ at } \lambda_w = \sqrt{\frac{3.4 \cdot 10^5}{p_{wt} / 3}}",
            r"\lambda \ge \lambda_w: \; p_{wc} = \frac{3.4 \cdot 10^5}{\lambda^2}",
            r"\text{symmetric lengthwise welds: } p = p_c - n (p_c - p_{wc}), \quad n = \frac{A_h}{A}",
            r"\text{other lengthwise and crosswise welds: } p = p_{wc}",
            r"\text{welds near the ends, or O and M conditions: } p = p_c",
            r"P_c = p A, \quad U = \frac{P}{P_c}",
        ],
    },
    "mechanical/A-2408": {
        "group": "aluminium-members",
        "slug": "a-2408-as-column",
        "featured_case": "A-2408-P2",
        "guidance": (
            "Use this for posts and columns in Australia and New Zealand. The code first finds the stress "
            "for buckling of the whole column, then the one for its walls. The lower one counts. Heat- "
            "treated alloys need buckling constants from its table."
        ),
        "formulas_latex": [
            r"\lambda = \frac{L_e}{\pi r} \sqrt{\frac{F_{cy}}{E}}",
            r"\varphi_{cc} = \begin{cases} \min(1 - 0.21 \lambda,\ 0.95) & \lambda \le 1.2 \\ \min(0.14 \lambda + 0.58,\ 0.95) & \lambda > 1.2 \end{cases}",
            r"B_c = F_{cy} \left( 1 + \sqrt{\frac{F_{cy}}{6900}} \right), \quad D_c = \frac{B_c}{20} \sqrt{\frac{6 B_c}{E}}",
            r"S_1 = \frac{B_c - F_{cy}}{D}, \quad D = \pi D_c \sqrt{\frac{E}{F_{cy}}}, \quad S_2 = \frac{C_c}{\pi} \sqrt{\frac{F_{cy}}{E}}, \quad C_c = \frac{2 B_c}{3 D_c} \text{ or } \frac{0.41 B_c}{D_c}",
            r"F_L = \begin{cases} \varphi_{cc} F_{cy} & \lambda \le S_1 \\ \varphi_{cc} (B_c - D \lambda) & S_1 < \lambda < S_2 \\ \frac{\varphi_{cc} F_{cy}}{\lambda^2} & \lambda \ge S_2 \end{cases}",
            r"B_p = F_{cy} \left( 1 + \frac{F_{cy}^{1/3}}{14.5} \right), \quad D_p = \frac{B_p}{20} \sqrt{\frac{6 B_p}{E}}",
            r"F_w = \min \left( 0.95 F_{cy},\ 0.85 \left( B_p - 1.6 D_p \frac{b}{t} \right) \right)",
            r"F_d = \min(F_L, F_w), \quad N_d = F_d A, \quad U = \frac{N_c}{N_d}",
        ],
    },
    "mechanical/A-2409": {
        "group": "aluminium-members",
        "slug": "a-2409-csa-round-tube",
        "featured_case": "A-2409-V1",
        "guidance": (
            "Use this for round tubes by the Canadian code. It covers folding of the thin wall, not buckling "
            "of the whole column. A thick tube may use its plastic bending strength."
        ),
        "formulas_latex": [
            r"\lambda = 4 \sqrt{\frac{R}{t}} \left( 1 + 0.03 \sqrt{\frac{R}{t}} \right), \quad R = \frac{D}{2}",
            r"\lambda_r = \frac{\lambda}{\pi} \sqrt{\frac{F_y}{E}}",
            r"\beta = \frac{1 + a (\lambda_r - 0.5) + \lambda_r^2}{2 \lambda_r^2}, \quad a = 0.2 \text{ (heat-treated)},\ 0.4 \text{ (other)}",
            r"F_b = \begin{cases} 1 & \lambda_r \le 0.5 \\ \beta - \sqrt{\beta^2 - \frac{1}{\lambda_r^2}} & \lambda_r > 0.5 \end{cases}",
            r"P_r = \varphi_y A F_b F_y",
            r"M_r = \begin{cases} \varphi_y Z F_y & n = 1,\ \lambda_r \le 0.3 \\ \varphi_y S F_y & n = 2,\ \lambda_r \le 0.5 \\ \varphi_y S F_b F_y & n = 3 \end{cases}",
            r"U = \frac{P}{P_r} + \frac{M}{M_r}",
        ],
    },
    "mechanical/A-2501": {
        "group": "aluminium-members",
        "slug": "a-2501-en-laced-column",
        "featured_case": "A-2501-V1",
        "guidance": (
            "Use this for masts and columns of two chords with diagonal bars. The bars stretch, which makes "
            "the column softer than its chords alone suggest. Check the bars and their joints for the forces "
            "given here."
        ),
        "formulas_latex": [
            r"I_{eff} = 0.5 h_0^2 A_{ch}, \quad N_{cr} = \frac{\pi^2 E I_{eff}}{L^2}, \quad e_0 = \frac{L}{500}",
            r"\text{zigzag: } S_v = \frac{n E A_d a h_0^2}{2 d^3}, \quad d = \sqrt{h_0^2 + (a/2)^2}",
            r"\text{with posts: } S_v = \frac{n E A_d a h_0^2}{d^3}, \quad d = \sqrt{h_0^2 + a^2}",
            r"\text{N-lacing: } S_v = \frac{n E A_d a h_0^2}{d^3 \left( 1 + \frac{A_d h_0^3}{A_v d^3} \right)}",
            r"M_{Ed} = k_{II} (N_{Ed} e_0 + M_I), \quad k_{II} = \frac{1}{1 - N_{Ed}/N_{cr} - N_{Ed}/S_v}",
            r"N_{ch} = 0.5 N_{Ed} + \frac{M_{Ed} h_0 A_{ch}}{2 I_{eff}}, \quad V_{Ed} = \frac{\pi M_{Ed}}{L}",
            r"N_d = \frac{V_{Ed} d}{n h_0}, \quad N_v = \frac{V_{Ed}}{n}, \quad U = \frac{N_{ch}}{N_{b,Rd}}",
        ],
    },
    "mechanical/A-2502": {
        "group": "aluminium-members",
        "slug": "a-2502-en-battened-column",
        "featured_case": "A-2502-V1",
        "guidance": (
            "Use this for columns of two channels joined by flat plates. The chords bend between the plates, "
            "so keep these close together. Check the plates and their joints for the shear force and moment "
            "given here."
        ),
        "formulas_latex": [
            r"I_1 = 0.5 h_0^2 A_{ch} + 2 I_{ch}, \quad \lambda = \frac{L}{\sqrt{I_1 / (2 A_{ch})}}",
            r"\mu = 1 \; (\lambda \le 75), \quad 2 - \frac{\lambda}{75}, \quad 0 \; (\lambda \ge 150)",
            r"I_{eff} = 0.5 h_0^2 A_{ch} + 2 \mu I_{ch}, \quad N_{cr} = \frac{\pi^2 E I_{eff}}{L^2}",
            r"S_v = \frac{24 E I_{ch}}{a^2 \left( 1 + \frac{2 I_{ch}}{n I_b} \cdot \frac{h_0}{a} \right)} \le \frac{2 \pi^2 E I_{ch}}{a^2}",
            r"M_{Ed} = k_{II} \left( \frac{N_{Ed} L}{500} + M_I \right), \quad k_{II} = \frac{1}{1 - N_{Ed}/N_{cr} - N_{Ed}/S_v}",
            r"N_{ch} = 0.5 N_{Ed} + \frac{M_{Ed} h_0 A_{ch}}{2 I_{eff}}, \quad V_{Ed} = \frac{\pi M_{Ed}}{L}, \quad U = \frac{N_{ch}}{N_{b,Rd}}",
            r"M_{ch} = \frac{V_{Ed} a}{4}, \quad V_b = \frac{V_{Ed} a}{n h_0}, \quad M_b = \frac{V_{Ed} a}{2 n}",
        ],
    },
    "mechanical/A-2503": {
        "group": "aluminium-members",
        "slug": "a-2503-en-close-members",
        "featured_case": "A-2503-V1",
        "guidance": (
            "Use this for struts made of two angles or channels. With connections this close the pair is "
            "checked as one member, without the extra slenderness of battened columns."
        ),
        "formulas_latex": [
            r"s_{max} = 15 i_{min} \text{ (side by side)}, \; 70 i_{min} \text{ (star)}",
            r"n = \left\lceil \frac{L}{s_{max}} \right\rceil, \quad s_n = \frac{L}{n}",
            r"U = \frac{s}{s_{max}}",
            r"i_y = 0.87 i_0",
        ],
    },
    "mechanical/A-2504": {
        "group": "aluminium-members",
        "slug": "a-2504-is-battened-strut",
        "featured_case": "A-2504-V1",
        "guidance": (
            "Use this for struts made of two channels or angles with plates or bars between them. The bars "
            "carry little force, but without them each part would buckle by itself."
        ),
        "formulas_latex": [
            r"S = 0.025 P, \quad S_1 = \frac{S}{2}",
            r"\text{battens: } e_{min} = 0.75 a, \quad t_{min} = \max \left( \frac{a}{36}, 2.5 \text{ mm} \right), \text{ with flanges } \max \left( \frac{a}{50}, 2.5 \text{ mm} \right)",
            r"\text{battens: } V = \frac{S d}{2 a}, \quad M = \frac{S d}{4}",
            r"\text{battens: } \lambda_1 = \frac{d}{r_1} \le \min(0.7 \lambda_x, 50), \quad \lambda_x \le 0.8 \lambda_p",
            r"\text{lacing: } \tan \theta = \frac{2 a}{d} \text{ (single) or } \frac{a}{d} \text{ (double)}, \quad 40^\circ \le \theta \le 70^\circ",
            r"\text{lacing: } F = \frac{S_1}{\sin \theta} \text{ (single) or } \frac{S_1}{2 \sin \theta} \text{ (double)}, \quad \lambda_x \le \lambda_p",
        ],
    },
    "mechanical/A-2505": {
        "group": "aluminium-members",
        "slug": "a-2505-sp-built-up-column",
        "featured_case": "A-2505-V1",
        "guidance": (
            "Use this for a column of two or more profiles that are tied by plates or bars. The ties give a "
            "little, so the column buckles earlier than a solid one. The result is a larger slenderness for "
            "the usual column check."
        ),
        "formulas_latex": [
            r"n = \frac{I_b b}{I_s l_b}",
            r"\alpha = \frac{10 d^3}{b^2 l_b}",
            r"\lambda_{ef} = \sqrt{\lambda^2 + 0.82 k (1 + n) \lambda_b^2}, \quad k = 1 \text{ or } 2 \text{ (battens)}",
            r"\lambda_{ef} = \sqrt{\lambda^2 + k \alpha \frac{A}{A_d}}, \quad k = 1,\ 2 \text{ or } 0.67 \text{ (lacing)}",
            r"\lambda_r = \lambda_{ef} \sqrt{\frac{R}{E}}, \quad \lambda_{rb} = \lambda_b \sqrt{\frac{R}{E}}",
            r"\lambda_u = 1.4 \text{ (battens)},\ \min(2.7, \lambda_r) \text{ (lacing)}, \quad U_b = \frac{\lambda_{rb}}{\lambda_u}",
            r"Q_f = 4.2 \cdot 10^{-6} \left( 4000 - \frac{E}{R} \right) \frac{N}{\varphi}",
            r"Q_s = 0.5 Q_f,\ 0.8 Q_f \text{ (three sides)}",
            r"F_s = \frac{Q_s l_b}{b}, \quad M_s = \frac{Q_s l_b}{2}",
            r"N_d = \frac{Q_s d}{b} \text{ (triangular)}, \quad \frac{0.5 Q_s d}{b} \text{ (crossed)}",
        ],
    },
    "mechanical/A-3001": {
        "group": "aluminium-beams",
        "slug": "a-3001-gb-bending-strength",
        "featured_case": "A-3001-V1",
        "guidance": (
            "Use this for purlins, mullions and beams. The section moduli must already leave out what local "
            "buckling, welds and holes take away. For a channel or tee bent about x, the free tips are "
            "usually the weak edge."
        ),
        "formulas_latex": [
            r"\sigma_x = \max \left( \frac{M_x}{\gamma_{x1} W_{x1}}, \frac{M_x}{\gamma_{x2} W_{x2}} \right)",
            r"\sigma_y = \frac{M_y}{\gamma_y W_y}, \quad \sigma = \sigma_x + \sigma_y, \quad U = \frac{\sigma}{f}",
            r"M_{Rx} = f \min(\gamma_{x1} W_{x1}, \gamma_{x2} W_{x2})",
        ],
    },
    "mechanical/A-3002": {
        "group": "aluminium-beams",
        "slug": "a-3002-gb-lateral-buckling",
        "featured_case": "A-3002-V1",
        "guidance": (
            "Use this for a beam whose flange in compression is not held sideways. Get the critical moment "
            "from mechanical/A-3003 or from a computer model. If the factor is small, a side support helps "
            "more than a stronger alloy."
        ),
        "formulas_latex": [
            r"\lambda_b = \sqrt{\frac{W_{ex} f}{M_{cr}}}, \quad \eta_b = \alpha (\lambda_b - \lambda_{b0}), \quad s = 1 + \eta_b + \lambda_b^2",
            r"\varphi_b = \frac{s - \sqrt{s^2 - 4 \lambda_b^2}}{2 \lambda_b^2}, \quad \varphi_b = 1 \text{ for } \lambda_b \le \lambda_{b0}",
            r"\alpha = 0.20, \; \lambda_{b0} = 0.36 \text{ (weak)}; \quad \alpha = 0.25, \; \lambda_{b0} = 0.30 \text{ (strong)}",
            r"M_R = \varphi_b W_{ex} f, \quad U = \frac{M_x}{M_R}",
        ],
    },
    "mechanical/A-3003": {
        "group": "aluminium-beams",
        "slug": "a-3003-gb-critical-moment",
        "featured_case": "A-3003-V1",
        "guidance": (
            "Use this to feed the lateral buckling check in mechanical/A-3002. Mind the sign of the load "
            "height: a load standing on the top flange pushes the beam over and is negative, a load hung from "
            "the bottom flange steadies it and is positive."
        ),
        "formulas_latex": [
            r"M_{cr} = \beta_1 N_y \left( c + \sqrt{c^2 + \frac{I_\omega}{I_y} + \frac{G I_t l^2}{\pi^2 E I_y}} \right)",
            r"c = \beta_2 e_a + \beta_3 \beta_y, \quad N_y = \frac{\pi^2 E I_y}{l_y^2}",
            r"l_y = l \text{ without side supports}, \; 0.5 l \text{ with them}",
        ],
    },
    "mechanical/A-3004": {
        "group": "aluminium-beams",
        "slug": "a-3004-gb-unbraced-length",
        "featured_case": "A-3004-V1",
        "guidance": (
            "Use this first for a simply supported aluminium I-beam: if the flange is wide enough for its "
            "free length, no buckling check is needed. The limits are much shorter than for steel, because "
            "aluminium is less stiff."
        ),
        "formulas_latex": [
            r"r = \frac{l}{b}, \quad r_{lim} = r_0 \sqrt{\frac{240 \text{ MPa}}{f_{0.2}}}",
            r"r_0 = 7.8 \text{ (load on top flange)}, \; 12.0 \text{ (bottom flange)}, \; 9.5 \text{ (side supports)}",
            r"l_{max} = r_{lim} b, \quad b_{min} = \frac{l}{r_{lim}}",
        ],
    },
    "mechanical/A-3101": {
        "group": "aluminium-beams",
        "slug": "a-3101-en-bending",
        "featured_case": "A-3101-V1",
        "guidance": (
            "Use this for the bending strength of a beam section. Find the class first with "
            "mechanical/A-1503. Holes in the tension flange need the net section as well."
        ),
        "formulas_latex": [
            r"\text{class 1, 2: } \alpha = \frac{W_{pl}}{W_{el}}, \quad \text{welded } \frac{W_{pl,h}}{W_{el}}",
            r"\text{class 3: } \alpha = \alpha_e + r (\alpha_p - \alpha_e), \quad r = \frac{\beta_3 - \beta}{\beta_3 - \beta_2}",
            r"\alpha_e = 1, \; \alpha_p = \frac{W_{pl}}{W_{el}}; \quad \text{welded } \alpha_e = \frac{W_{el,h}}{W_{el}}, \; \alpha_p = \frac{W_{pl,h}}{W_{el}}",
            r"\text{class 4: } \alpha = \frac{W_{eff}}{W_{el}}",
            r"M_{o,Rd} = \frac{\alpha W_{el} f_o}{\gamma_{M1}}, \quad M_{u,Rd} = \frac{W_{net} f_u}{\gamma_{M2}}",
            r"M_{Rd} = \min(M_{o,Rd}, M_{u,Rd}), \quad U = \frac{M_{Ed}}{M_{Rd}}",
        ],
    },
    "mechanical/A-3102": {
        "group": "aluminium-beams",
        "slug": "a-3102-en-lateral-buckling",
        "featured_case": "A-3102-V1",
        "guidance": (
            "Use this for I-beams and channels whose compression flange is free to move sideways. Get the "
            "critical moment from mechanical/A-3103. Below a slenderness of 0.6, or 0.4 for thin sections, "
            "nothing is lost."
        ),
        "formulas_latex": [
            r"\lambda_{LT} = \sqrt{\frac{\alpha W_{el} f_o}{M_{cr}}}",
            r"\varphi = 0.5 (1 + \alpha_{LT} (\lambda_{LT} - \lambda_0) + \lambda_{LT}^2)",
            r"\chi_{LT} = \frac{1}{\varphi + \sqrt{\varphi^2 - \lambda_{LT}^2}} \le 1",
            r"(\alpha_{LT}, \lambda_0) = (0.10, 0.6) \text{ class 1, 2}, \; (0.20, 0.4) \text{ class 3, 4}",
            r"M_c = \frac{\alpha W_{el} f_o}{\gamma_{M1}}, \quad M_{b,Rd} = \chi_{LT} M_c",
        ],
    },
    "mechanical/A-3103": {
        "group": "aluminium-beams",
        "slug": "a-3103-en-critical-moment",
        "featured_case": "A-3103-V2",
        "guidance": (
            "Use this before the lateral buckling check. A load that sits on the top flange pushes the beam "
            "over, so its height matters. Hang the load from the bottom flange, or hold the top flange, and "
            "the beam carries more."
        ),
        "formulas_latex": [
            r"M_0 = \frac{\pi}{L} \sqrt{E I_z G I_t}, \quad M_{cr} = \mu_{cr} M_0",
            r"\kappa_{wt} = \frac{\pi}{k_w L} \sqrt{\frac{E I_w}{G I_t}}, \quad \zeta_g = \frac{\pi z_g}{k_z L} \sqrt{\frac{E I_z}{G I_t}}",
            r"\mu_{cr} = \frac{C_1}{k_z} \left( \sqrt{1 + \kappa_{wt}^2 + (C_2 \zeta_g)^2} - C_2 \zeta_g \right)",
            r"k_z, k_w = 1 \text{ (free)}, \; 0.5 \text{ (fixed)}, \; 2 \text{ (cantilever)}",
            r"\text{loads: } C_1 = C_{10} + (C_{11} - C_{10}) \kappa_{wt} \le C_{11}",
            r"\text{end moments: } C_1 = \frac{1}{\sqrt{0.310 + 0.428 \psi + 0.262 \psi^2}}",
            r"\text{any diagram: } C_1 = \frac{1.7 M_{max}}{\sqrt{M_{25}^2 + M_{50}^2 + M_{75}^2}} \le 2.5, \quad C_2 = 0.5",
            r"\text{cantilevers: } C_1(\kappa_{wt}), \; C_2(\kappa_{wt}, \zeta_g)",
        ],
    },
    "mechanical/A-3104": {
        "group": "aluminium-beams",
        "slug": "a-3104-en-cross-weld-beam",
        "featured_case": "A-3104-V1",
        "guidance": (
            "Use this when a bracket or splice is welded across a beam. The heat softens the metal there. Put "
            "such a weld near a support, where the moment and the sideways bow are small."
        ),
        "formulas_latex": [
            r"\omega_0 = \frac{\rho_u f_u / \gamma_{M2}}{f_o / \gamma_{M1}} \le 1; \quad \text{long soft zone: } \omega_0 = \rho_o",
            r"M_{Rd} = \frac{\alpha W_{el} f_o}{\gamma_{M1}}, \quad \lambda_{haz,LT} = \sqrt{\frac{\alpha W_{el} f_o}{M_{cr}}} \sqrt{\omega_0}",
            r"\omega_{xLT} = \frac{\omega_0}{\chi_{LT} + (1 - \chi_{LT}) \sin(\pi x_s / l_c)}; \quad \omega_0 \text{ at the middle or for a long zone}",
            r"M_{b,Rd} = \min(\chi_{LT} \omega_{xLT}, \chi_{LT,0}) M_{Rd}",
            r"M_{w,Rd} = \omega_0 M_{Rd}, \quad U = \max \left( \frac{M_{Ed}}{M_{b,Rd}}, \frac{M_w}{M_{w,Rd}} \right)",
        ],
    },
    "mechanical/A-3105": {
        "group": "aluminium-beams",
        "slug": "a-3105-en-post-elastic-bending",
        "featured_case": "A-3105-V1",
        "guidance": (
            "Use this when a stocky section may bend beyond the elastic limit. Aluminium hardens as it "
            "stretches, so it carries more than the plastic moment of steel theory. The beam bends a lot "
            "before it gets there."
        ),
        "formulas_latex": [
            r"M_{Rd} = \frac{\alpha_M W_{el} f_o}{\gamma_{M1}}, \quad \alpha_0 = \frac{W_{pl}}{W_{el}}",
            r"\alpha_5 = 5 - \frac{3.89 + 0.0019 n_p}{\alpha_0^{0.27 + 0.0014 n_p}}",
            r"\alpha_{10} = \alpha_0^{0.21 \log(1000 n_p)} \cdot 10^{0.0796 - 0.0809 \log(n_p / 10)}",
            r"\text{class 1: } \alpha_M = \alpha_{10} \; (\varepsilon_u \ge 8 \, \%), \; \alpha_5 \; (4 \, \% \le \varepsilon_u < 8 \, \%)",
            r"\text{class 2: } \alpha_M = \alpha_0, \quad \text{class 3: } 1, \quad \text{class 4: } \frac{W_{eff}}{W_{el}}",
            r"\text{welds: } \alpha_M \frac{W_{pl,haz}}{W_{pl}} \text{ (class 1)}, \; \frac{W_{pl,haz}}{W_{el}} \text{ (class 2)}",
            r"m = \frac{\ln \frac{10 - \alpha_{10}}{5 - \alpha_5}}{\ln \frac{\alpha_{10}}{\alpha_5}}, \quad k = \frac{5 - \alpha_5}{\alpha_5^m}",
            r"R = \alpha_M \left( 1 + \frac{2 k \alpha_M^{m-1}}{m + 1} \right) - 1",
        ],
    },
    "mechanical/A-3106": {
        "group": "aluminium-beams",
        "slug": "a-3106-en-shear-lag",
        "featured_case": "A-3106-V1",
        "guidance": (
            "Use this for wide decks and box girders. Far from the web a flange carries less stress than near "
            "it. The effect is strongest over inner supports, where the moment peaks sharply."
        ),
        "formulas_latex": [
            r"\kappa = \sqrt{1 + \frac{A_{st}}{b_0 t}} \cdot \frac{b_0}{L_e}, \quad b_{eff} = \beta_s b_0",
            r"\kappa \le 0.02: \; \beta_s = 1",
            r"\text{sagging: } \beta_1 = \frac{1}{1 + 6.4 \kappa^2}, \quad \kappa > 0.7: \; \frac{1}{5.9 \kappa}",
            r"\text{hogging: } \beta_s = \frac{1}{1 + 6 \left( \kappa - \frac{0.0004}{\kappa} \right) + 1.6 \kappa^2}, \quad \kappa > 0.7: \; \frac{1}{8.6 \kappa}",
            r"\text{end support: } \beta_s = \left( 0.55 + \frac{0.025}{\kappa} \right) \beta_1 \le \beta_1",
            r"\sigma_2 = 1.25 (\beta_s - 0.2) \sigma_1 \ge 0",
            r"\sigma_y = \sigma_2 + (\sigma_1 - \sigma_2) \left( 1 - \frac{y}{b_1} \right)^4, \quad b_1 = b_0 \text{ or } 5 \beta_s b_0",
            r"s_{50}: \; b_0 < \frac{L_e}{50}; \quad s_u: \; b_0 < \frac{L_e}{15} \text{ (sagging)}, \; \frac{L_e}{25} \text{ (others)}",
        ],
    },
    "mechanical/A-3201": {
        "group": "aluminium-beams",
        "slug": "a-3201-aa-beam-tension",
        "featured_case": "A-3201-V1",
        "guidance": (
            "Use this for the tension side of a beam. Round tubes and solid bars may carry more, because only "
            "the outer fibres reach the highest stress. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_1 = \frac{a F_{ty}}{n_y}, \quad a = 1 \text{ (structural)}, \; 1.17 \text{ (round tube)}, \; 1.30 \text{ (solid)}",
            r"F_2 = \frac{b F_{tu}}{k_t n_u}, \quad b = 1, \; 1.24, \; 1.42",
            r"F = \min(F_1, F_2)",
            r"M_a = F S",
        ],
    },
    "mechanical/A-3202": {
        "group": "aluminium-beams",
        "slug": "a-3202-aa-beam-lateral",
        "featured_case": "A-3202-V1",
        "guidance": (
            "Use this for I-beams and channels whose compression flange can move sideways. More side supports "
            "help most. Check the flange for local buckling as well. This is an old edition: use it to check "
            "existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{L_b}{r_y} \le S_1: \; F = \frac{F_{cy}}{n_y}",
            r"S_1 < \frac{L_b}{r_y} < S_2: \; F = \frac{B_c - D_c \frac{L_b}{1.2 r_y}}{n_y}",
            r"\frac{L_b}{r_y} \ge S_2 = 1.2 C_c: \; F = \frac{\pi^2 E}{n_y \left( \frac{L_b}{1.2 r_y} \right)^2}",
            r"\text{axis: } r_{ye} = \frac{k_b}{1.7} \sqrt{\frac{I_y d}{S_c} \sqrt{1 + 0.152 \frac{J}{I_y} \left( \frac{L_b}{d} \right)^2}}",
            r"\text{flange: } r_{ye} = \frac{k_b}{1.7} \sqrt{\frac{I_y d}{S_c} \left( \pm 0.5 + \sqrt{1.25 + 0.152 \frac{J}{I_y} \left( \frac{L_b}{d} \right)^2} \right)}",
            r"M_a = F S_c",
        ],
    },
    "mechanical/A-3203": {
        "group": "aluminium-beams",
        "slug": "a-3203-aa-beam-closed",
        "featured_case": "A-3203-V1",
        "guidance": (
            "Use this for beams that are hard to twist or have no thin flange. Round tubes can only buckle in "
            "the wall. Bars and boxes can still move sideways when they are deep and long. This is an old "
            "edition: use it to check existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\text{tube: } s = \frac{R_b}{t}; \quad \text{solid: } s = \frac{d}{t} \sqrt{\frac{L_b}{d}}; \quad \text{box: } s = \frac{L_b S_c}{I_y}",
            r"s \le S_1: \; F = \frac{a F_{cy}}{n_y}, \quad a = 1.17 \text{ (tube)}, \; 1.30 \text{ (solid)}, \; 1 \text{ (box)}",
            r"\text{tube: } F = \frac{B_{tb} - D_{tb} \sqrt{s}}{n_y}; \quad s \ge S_2: \; F \text{ as for tubes in compression (A-1614)}",
            r"\text{solid: } F = \frac{B_b - 2.3 D_b s}{n_y}; \quad s \ge S_2: \; F = \frac{\pi^2 E}{5.29 n_y s^2}",
            r"\text{box: } F = \frac{B_c - 1.6 D_c \sqrt{s}}{n_y}; \quad s \ge S_2: \; F = \frac{\pi^2 E}{2.56 n_y s}",
            r"M_a = F S_c",
        ],
    },
    "mechanical/A-3204": {
        "group": "aluminium-beams",
        "slug": "a-3204-aa-beam-parts",
        "featured_case": "A-3204-V1",
        "guidance": (
            "Use this for each flat part of a beam. Webs may be much thinner than flanges, because only their "
            "edge carries the full stress. This is an old edition: use it to check existing structures or old "
            "drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{b}{t} \le S_1: \; F = \frac{a F_{cy}}{n_y}, \quad a = 1 \text{ (flanges)}, \; 1.30 \text{ (stems, webs)}",
            r"S_1 < \frac{b}{t} < S_2: \; F = \frac{B - k D b / t}{n_y}",
            r"k = 5.1, \; 1.6 \text{ (flanges, with } B_p, D_p \text{)}; \quad 3.5, \; 0.67, \; 0.29 \text{ (stem, webs, with } B_b, D_b \text{)}",
            r"\frac{b}{t} \ge S_2: \; F = \frac{k_2 \sqrt{B E}}{n_y k b / t}",
            r"\text{stem, } \frac{b}{t} \ge S_2: \; F = \frac{\pi^2 E}{n_y (3.5 b / t)^2}",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-3205": {
        "group": "aluminium-beams",
        "slug": "a-3205-adm-beam",
        "featured_case": "A-3205-P2",
        "guidance": (
            "Use this for the moment that a section can carry when the beam is held sideways. It takes the "
            "plastic section modulus, but no more than 1.5 times the elastic one. For free lengths go on to "
            "A-3206."
        ),
        "formulas_latex": [
            r"M_{np} = \begin{cases} \min(Z F_{cy},\ 1.5 S_t F_{ty},\ 1.5 S_c F_{cy}) & \text{wrought} \\ \min(S_t F_{ty},\ S_c F_{cy}) & \text{cast} \end{cases}",
            r"M_{nu} = \frac{Z F_{tu}}{k_t}",
            r"M_{nLB} = \sum \frac{F_i I_i}{c_i}",
            r"M_a = \min \left( \frac{M_{np}}{1.65},\ \frac{M_{nu}}{1.95},\ \frac{M_{nLB}}{1.65} \right) \text{ (ASD)}",
            r"M_a = \min(0.90 M_{np},\ 0.75 M_{nu},\ 0.90 M_{nLB}) \text{ (LRFD)}",
            r"U = \frac{M_r}{M_a}, \quad s = \frac{Z}{S_c}",
        ],
    },
    "mechanical/A-3206": {
        "group": "aluminium-beams",
        "slug": "a-3206-adm-lateral-buckling",
        "featured_case": "A-3206-P1",
        "guidance": (
            "Use this for a beam whose compression flange is held only at some points. A load on the top "
            "flange pushes the beam over, a load that hangs from the bottom flange holds it back. First find "
            "the yield moment with A-3205."
        ),
        "formulas_latex": [
            r"r_{ye}^2 = \frac{I_y}{S_c} \left( u + \sqrt{u^2 + \frac{C_w}{I_y} + \frac{0.038 J L_b^2}{I_y}} \right), \quad u = -\frac{d}{4},\ 0,\ \frac{d}{4}",
            r"C_{b,u} = C_b \text{ or } \frac{4 M_{max}}{\sqrt{M_{max}^2 + 4 M_A^2 + 7 M_B^2 + 4 M_C^2}} \le 3",
            r"\lambda = \frac{L_b}{r_{ye} \sqrt{C_{b,u}}}",
            r"M_{nmb} = \begin{cases} M_{np} \left( 1 - \frac{\lambda}{C_c} \right) + \frac{\pi^2 E \lambda S_c}{C_c^3} & \lambda < C_c \\ \frac{\pi^2 E S_c}{\lambda^2} & \lambda \ge C_c \end{cases}",
            r"M_e = \frac{\pi^2 E S_c}{\lambda^2}",
            r"M_{rc} = \left( \frac{\pi^2 E}{\lambda^2} \right)^{1/3} F_e^{2/3} S_c \quad (F_e < M_{nmb}/S_c)",
            r"M_a = \frac{\min(M_{nmb}, M_{rc})}{1.65} \text{ (ASD)}, \quad 0.90\, \min(M_{nmb}, M_{rc}) \text{ (LRFD)}",
            r"U = \frac{M_r}{M_a}",
        ],
    },
    "mechanical/A-3207": {
        "group": "aluminium-beams",
        "slug": "a-3207-adm-single-angle",
        "featured_case": "A-3207-V1",
        "guidance": (
            "Use this for an angle that works as a small beam, for example a shelf or a purlin. An angle "
            "bends out of the plane of the load unless something holds it. The leg that stands in "
            "compression decides most cases."
        ),
        "formulas_latex": [
            r"\lambda = \frac{b}{t}, \quad M_y = \min(S_c F_{cy},\ S_t F_{ty}), \quad S \to 0.8 S \text{ (geometric axis, no restraint)}",
            r"M_{nL} = \begin{cases} S_c \min(1.5 F_{cy},\ B_{br} - 4 D_{br} \lambda) & \lambda < C_{br}/4 \\ \frac{\pi^2 E S_c}{(4 \lambda)^2} & \lambda \ge C_{br}/4 \end{cases} \text{ (tip in compression)}",
            r"M_{nL} = \begin{cases} S_c \min(F_{cy},\ B_p - 5 D_p \lambda) & \lambda < C_p/5 \\ \frac{\pi^2 E S_c}{(5 \lambda)^2} & \lambda \ge C_p/5 \end{cases} \text{ (leg in uniform compression)}",
            r"M_{nY} = 1.5 M_y",
            r"M_{nT} = \begin{cases} \left( 0.92 - \frac{0.17 M_e}{M_y} \right) M_e & M_e \le M_y \\ \min \left( 1.92 - 1.17 \sqrt{\frac{M_y}{M_e}},\ 1.3 \right) M_y & M_e > M_y \end{cases}",
            r"M_e = \frac{c E b^4 t C_b}{L_b^2} \left( \sqrt{1 + 0.88 \left( \frac{L_b t}{b^2} \right)^2} \mp 1 \right), \quad c = 0.73 \text{ or } 0.58",
            r"M_e = \frac{9 E A_g r_z t C_b}{8 L_b} \left( \sqrt{1 + w^2} + w \right), \quad w = \frac{4.4 \beta_w r_z}{L_b t} \text{ (major axis)}",
            r"M_n = \min(M_{nL},\ M_{nY},\ M_{nT})",
            r"M_a = \frac{M_n}{1.65} \text{ (ASD)}, \quad 0.90\, M_n \text{ (LRFD)}",
            r"U = \frac{M_r}{M_a}",
        ],
    },
    "mechanical/A-3208": {
        "group": "aluminium-beams",
        "slug": "a-3208-aa-lipped-flange",
        "featured_case": "A-3208-V1",
        "guidance": (
            "Use this to size the lip of a thin flange. A lip that is large enough makes the flange behave as "
            "if both edges were held, which allows about three times the width. This is an old edition: use "
            "it to check existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\text{lip or bulb: } r_L \ge \frac{b}{5}",
            r"\text{plain lip of the same thickness: } b_L \ge \frac{b}{3}",
            r"\text{lip large enough: } F \text{ as for a flange held along both edges, } k = 1.6 \text{ (A-3204)}",
            r"\text{lip too small: } F \text{ as for an outstand, } k = 5.1 \text{ (A-3204)}",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-3210": {
        "group": "aluminium-beams",
        "slug": "a-3210-aa-visible-buckling",
        "featured_case": "A-3210-V1",
        "guidance": (
            "Use this when waves in the surface are not acceptable, or when thin flanges have buckled and "
            "leave the beam less stiff against moving sideways. This is an old edition: use it to check "
            "existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_{ab} = \frac{\pi^2 E}{n_a (k b / t)^2}, \quad k = 1.6, \; 5.1, \; 0.67 \text{ or } 0.29",
            r"\frac{b}{t} > S_2 \text{ and } \frac{b}{t} > 0.16 \frac{L_b}{r_y}: \; F \le F_{rb}",
            r"F_{rb} = \frac{\pi^2 E}{n_y \left( \frac{L_b}{1.2 r_y} \right)^{2/3} (5.1 b / t)^{4/3}}",
            r"F = \text{smallest value that applies}",
            r"U = \frac{f}{F}",
        ],
    },
    "mechanical/A-3301": {
        "group": "aluminium-beams",
        "slug": "a-3301-is-beam-stresses",
        "featured_case": "A-3301-V1",
        "guidance": (
            "Use this for the main stress check of a beam. Bolt holes count on the tension side. On the "
            "compression side a filled hole does no harm."
        ),
        "formulas_latex": [
            r"f_{bt} = \frac{M y_t}{I} \cdot \frac{A_t}{A_{tn}}, \quad f_{bc} = \frac{M y_c}{I} \cdot \frac{A_c}{A_{cn}}",
            r"p_{bt} = 0.44 f_{2t} + 0.14 f_u",
            r"p_{bc} \text{ from } \lambda \text{ by the curve for bending (A-1611)}",
            r"f_q = \frac{V}{D t}",
            r"p_q = 0.6 (0.44 f_{2t} + 0.09 f_u), \quad C_1 = \frac{590}{\sqrt{p_q}}",
            r"p_{q,av} = \min \left( 0.85 p_q, \; \frac{5.35 \pi^2 E}{12 (1 - 0.33^2)} \left( \frac{t}{d} \right)^2 \right), \quad E = 68900 \text{ N/mm}^2",
            r"U = \max \left( \frac{f_{bt}}{p_{bt}}, \frac{f_{bc}}{p_{bc}}, \frac{f_q}{p_{q,av}} \right)",
        ],
    },
    "mechanical/A-3302": {
        "group": "aluminium-beams",
        "slug": "a-3302-is-lateral-buckling",
        "featured_case": "A-3302-V1",
        "guidance": (
            "Use this for beams whose compression flange can move sideways. A load on top of the beam pushes "
            "it over, and a load hung below steadies it. Side supports help most."
        ),
        "formulas_latex": [
            r"\lambda_{lat} = 2.3 \left( \frac{I_x (I_x - I_y)}{J I_y} \right)^{1/4} \sqrt{\frac{l_f}{y}} \, k_w",
            r"l_f = k_1 k_2 (L + k_3 y_l), \quad \text{side support at the loads: } l_f = k_1 k_2 L",
            r"\text{beam: } k_1 = 0.7, \; 1.0, \; 1.2; \quad \text{cantilever: } k_1 = 1.0, \; 1.2, \; 2.5",
            r"\text{end moments: } k_2 = \max \left( 0.6 + 0.4 \frac{M_1}{M_2}, 0.4 \right)",
            r"k_2 = 0.74 \text{ (central)}, \; 0.89 \text{ (uniform)}, \; 0.96 \text{ (quarter points)}, \; 0.78 \text{ (tip)}, \; 0.49 \text{ (cantilever uniform)}",
            r"k_3 = 0.9 \frac{b}{t_2} \text{ (I)}, \; 1.5 \text{ (solid)}, \; 2.1 \text{ (hollow)}, \; 2.7 \sqrt{\frac{I_y}{J}} \text{ (other)}; \quad \text{cantilever: one third}",
            r"\text{one axis: add } 5 g \sqrt{\frac{I_y}{J}} \text{ to } L",
            r"k_w = \left( 1 + \frac{26 H}{L^2 J} \right)^{-1/4}",
            r"\lambda \le 8: \; p = 0.44 f_{2c} + 0.14 f_u",
            r"8 < \lambda < \lambda_s: \text{ straight line to } p_s = 0.44 f_{2c} - 0.02 f_u - 15 \text{ at } \lambda_s",
            r"\lambda \ge \lambda_s: \; p = \frac{3.4 \cdot 10^5}{\lambda^2}",
            r"U = \frac{f}{p} + \frac{f_y}{0.44 f_{2t} + 0.14 f_u}",
        ],
    },
    "mechanical/A-3303": {
        "group": "aluminium-beams",
        "slug": "a-3303-sp-beam",
        "featured_case": "A-3303-V2",
        "guidance": (
            "Use this for a beam by the Russian code. It also tells whether the compression flange is held "
            "closely enough. If it is not, take the factor for lateral buckling from annex D of the code and "
            "enter it."
        ),
        "formulas_latex": [
            r"\sigma = \frac{M}{W_n}, \quad U_1 = \frac{\sigma}{R \gamma_c}, \quad M_R = W_n R \gamma_c",
            r"\tau = \frac{Q S}{I t_w} \cdot \frac{s}{s - d}, \quad U_2 = \frac{\tau}{R_s \gamma_c}",
            r"\lambda_b = \frac{l_{ef}}{b} \sqrt{\frac{R}{E}}",
            r"\lambda_{ub} = 0.45 \left( 0.35 + 0.0032 \frac{b}{t} + \left( 0.76 - 0.02 \frac{b}{t} \right) \frac{b}{h} \right) \text{ (top flange)}",
            r"\lambda_{ub} = 0.45 \left( 0.57 + 0.0032 \frac{b}{t} + \left( 0.92 - 0.02 \frac{b}{t} \right) \frac{b}{h} \right) \text{ (bottom flange)}",
            r"\lambda_{ub} = 0.45 \left( 0.41 + 0.0032 \frac{b}{t} + \left( 0.73 - 0.016 \frac{b}{t} \right) \frac{b}{h} \right) \text{ (pure bending)}",
            r"U_3 = \frac{M}{\varphi_b W_c R \gamma_c} \quad (\lambda_b > \lambda_{ub})",
        ],
    },
    "mechanical/A-3401": {
        "group": "aluminium-beams",
        "slug": "a-3401-gb-shear-strength",
        "featured_case": "A-3401-V1",
        "guidance": (
            "Use this at the supports and under point loads. For the first moment take the area above the "
            "neutral axis: the flange and the upper half of the web."
        ),
        "formulas_latex": [
            r"\tau = \frac{V S}{I t_w}, \quad U = \frac{\tau}{f_v}",
            r"V_R = \frac{f_v I t_w}{S}, \quad t_{req} = t_w U",
        ],
    },
    "mechanical/A-3402": {
        "group": "aluminium-beams",
        "slug": "a-3402-en-shear",
        "featured_case": "A-3402-V1",
        "guidance": (
            "Use this for beams with stout webs, such as extruded sections. The shear must stay below half of "
            "the resistance, or the bending strength falls too. Slender webs of plate girders need other "
            "rules."
        ),
        "formulas_latex": [
            r"\text{webs: } A_v = n t_w (h_w - \Sigma d - (1 - \rho_o) b_{haz})",
            r"\text{solid bar: } A_v = 0.8 A_e, \quad \text{round tube: } A_v = 0.6 A_e",
            r"\frac{h_w}{t_w} < r_w = 39 \sqrt{\frac{250 \text{ MPa}}{f_o}}",
            r"V_{Rd} = \frac{A_v f_o}{\sqrt{3} \gamma_{M1}}, \quad U = \frac{V_{Ed}}{V_{Rd}}",
        ],
    },
    "mechanical/A-3403": {
        "group": "aluminium-beams",
        "slug": "a-3403-en-bending-shear",
        "featured_case": "A-3403-V1",
        "guidance": (
            "Use this where large shear and large moment meet, as over an inner support or in a cantilever. "
            "Up to half of the shear resistance nothing changes. In an I-section the flanges keep their full "
            "strength."
        ),
        "formulas_latex": [
            r"r_V = \frac{V_{Ed}}{V_{Rd}}, \quad s_V = \begin{cases} 1 & r_V \le 0.5 \\ 1 - (2 r_V - 1)^2 & r_V > 0.5 \end{cases}, \quad f_{o,V} = s_V f_o",
            r"r_V \le 0.5: \; M_{v,Rd} = M_{Rd}",
            r"\text{I-section: } M_{v,Rd} = \frac{f_o}{\gamma_{M1}} \left( t_f b_f (h - t_f) + \frac{s_V t_w h_w^2}{k} \right) \le M_{Rd}",
            r"h_w = h - 2 t_f, \quad k = 4 \text{ (class 1, 2)}, \; 6 \text{ (class 3)}",
            r"\text{other section: } M_{v,Rd} = s_V M_{Rd}",
            r"U = \max \left( r_V, \frac{M_{Ed}}{M_{v,Rd}} \right)",
        ],
    },
    "mechanical/A-3404": {
        "group": "aluminium-beams",
        "slug": "a-3404-aa-web-shear",
        "featured_case": "A-3404-V1",
        "guidance": (
            "Use this for webs with and without upright stiffeners. Stiffeners help only if the web is thin, "
            "and they must be stiff enough themselves. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\text{no stiffeners: } s_w = \frac{h}{t}, \quad n = n_y",
            r"\text{stiffeners: } s_w = \frac{a_e}{t}, \quad a_e = \frac{a_1}{\sqrt{1 + 0.7 (a_1 / a_2)^2}}, \quad n = n_a",
            r"s_w \le S_1: \; F = \frac{F_{sy}}{n_y}",
            r"S_1 < s_w < S_2: \; F = \frac{B_s - 1.25 D_s s_w}{n} \le \frac{F_{sy}}{n_y}",
            r"s_w \ge S_2: \; F = \frac{\pi^2 E}{n (1.25 s_w)^2} \le \frac{F_{sy}}{n_y}",
            r"V_a = F h t",
        ],
    },
    "mechanical/A-3405": {
        "group": "aluminium-beams",
        "slug": "a-3405-adm-shear",
        "featured_case": "A-3405-P1",
        "guidance": (
            "Use this for the web of a beam without stiffeners, for flanges that carry shear, and for round "
            "tubes. Short beams with point loads are often limited by shear, and thin webs buckle in slanted "
            "folds."
        ),
        "formulas_latex": [
            r"\lambda = \frac{b}{t}, \quad 2.9 \left( \frac{b}{t} \right)^{5/8} \left( \frac{L_v}{b} \right)^{1/4} \text{ (pipe)}",
            r"F_{sy} = 0.6 F_{ty}, \quad F_{su} = 0.6 F_{tu}",
            r"F_s = \begin{cases} \min(F_{sy},\ s (B_s - k D_s \lambda)) & \lambda < \lambda_2 \\ \min \left( F_{sy},\ \frac{s \pi^2 E}{(k \lambda)^2} \right) & \lambda \ge \lambda_2 \end{cases}",
            r"\lambda_1 = \frac{s B_s - F_{sy}}{s k D_s}, \quad \lambda_2 = \frac{C_s}{k}",
            r"(k, s) = (1.25, 1) \text{ web}, \quad (3, 1) \text{ one edge}, \quad (1.25, 1.3) \text{ pipe}",
            r"V_g = \frac{F_s A_v}{1.65} \text{ (ASD)}, \quad 0.90\, F_s A_v \text{ (LRFD)}",
            r"V_u = \frac{F_{su} A_{vn}}{1.95} \text{ (ASD)}, \quad 0.75\, F_{su} A_{vn} \text{ (LRFD)}",
            r"V_a = \min(V_g, V_u), \quad U = \frac{V_r}{V_a}",
        ],
    },
    "mechanical/A-3406": {
        "group": "aluminium-beams",
        "slug": "a-3406-aa-tube-shear",
        "featured_case": "A-3406-V1",
        "guidance": (
            "Use this for round tubes with a large force across them close to a support. The tube is treated "
            "like a flat web of a matching slenderness. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{h}{t} = 2.9 \left( \frac{R}{t} \right)^{5/8} \left( \frac{L_t}{R} \right)^{1/4}",
            r"\frac{h}{t} \le S_1: \; F = \frac{F_{sy}}{n_y}",
            r"S_1 < \frac{h}{t} < S_2: \; F = \frac{B_s - 1.25 D_s h / t}{n_y}",
            r"\frac{h}{t} \ge S_2: \; F = \frac{\pi^2 E}{n_y (1.25 h / t)^2}",
            r"f_s = \frac{V Q}{2 I t}, \quad Q = \frac{2 (R^3 - r^3)}{3}, \; I = \frac{\pi (R^4 - r^4)}{4}, \; r = R - t",
        ],
    },
    "mechanical/A-3407": {
        "group": "aluminium-beams",
        "slug": "a-3407-is-shear-plate",
        "featured_case": "A-3407-V1",
        "guidance": (
            "Use this for webs and shear panels without stiffeners. Thin plates form slanted waves long "
            "before the metal yields. Shorter panels or thicker metal raise the stress."
        ),
        "formulas_latex": [
            r"p_q = 0.6 (0.44 f_{2t} + 0.09 f_u), \quad q_0 = 0.85 p_q",
            r"q_e = k \frac{\pi^2 E}{12 (1 - 0.33^2)} \left( \frac{t}{c} \right)^2, \quad c = \min(b, d)",
            r"\alpha = \frac{\max(b, d)}{c}: \; k = 5.35 + \frac{4}{\alpha^2} \; (\alpha \le 2), \quad k = 5.35 \; (\alpha > 2)",
            r"p_{q,av} = \min(q_0, q_e)",
            r"V_p = p_{q,av} d t, \quad U = \frac{V}{V_p}",
            r"t_0 = t \sqrt{\frac{q_0}{q_e}}",
        ],
    },
    "mechanical/A-3501": {
        "group": "aluminium-beams",
        "slug": "a-3501-en-web-load",
        "featured_case": "A-3501-V1",
        "guidance": (
            "Use this where a beam rests on a support or carries a post, and the web has no stiffener there. "
            "A longer bearing or a thicker flange spreads the force. If it fails, weld or bolt a stiffener to "
            "the web."
        ),
        "formulas_latex": [
            r"\begin{aligned} k_F &= k_1 + 2 \left( \frac{b_w}{a} \right)^2, \; k_1 = 6 \text{ (one flange)}, \; 3.5 \text{ (both)} \\ k_F &= 2 + \frac{6 (s_s + c)}{b_w} \le 6 \text{ (near end)} \end{aligned}",
            r"F_{cr} = \frac{0.9 k_F E t_w^3}{h_w}, \quad m_1 = \frac{f_{of} b_f}{f_{ow} t_w}",
            r"m_2 = 0.02 \left( \frac{h_w}{t_f} \right)^2 \text{ for } \lambda_F > 0.5, \text{ otherwise } 0",
            r"l_y = s_s + 2 t_f (1 + \sqrt{m_1 + m_2}) \le a",
            r"\text{near end: } l_y \le l_e + t_f \sqrt{\frac{m_1}{2} + \left( \frac{l_e}{t_f} \right)^2 + m_2}, \; l_e + t_f \sqrt{m_1 + m_2}",
            r"l_e = \frac{k_F E t_w^2}{2 f_{ow} h_w} \le s_s + c",
            r"\lambda_F = \sqrt{\frac{l_y t_w f_{ow}}{F_{cr}}}, \quad \chi_F = \frac{0.5}{\lambda_F} \le 1, \quad L_{eff} = \chi_F l_y",
            r"F_{Rd} = \frac{L_{eff} t_w f_{ow}}{\gamma_{M1}}",
        ],
    },
    "mechanical/A-3502": {
        "group": "aluminium-beams",
        "slug": "a-3502-as-web-crippling",
        "featured_case": "A-3502-V1",
        "guidance": (
            "Use this where a load or a support presses on a thin web. Channels are weaker here than the "
            "code says, so the calculation also uses a rule from tests. Bolt the flanges to the support if "
            "the channel fails."
        ),
        "formulas_latex": [
            r"\sigma_w = 0.46 f_y + 0.02 \sqrt{E f_y}",
            r"P_n = \frac{1.2 t^2 \sin \theta\, \sigma_w (N + 33)}{10 + r_i (1 - \cos \theta)} \text{ (end)}",
            r"P_n = \frac{t^2 \sin \theta\, \sigma_w (N + 140)}{10 + r_i (1 - \cos \theta)} \text{ (interior)}",
            r"P_c = \frac{0.31 k_f t^2 \sin \theta\, \sigma_w (N + 238)}{10 + r_i (1 - \cos \theta)} \left( 1 - 0.05 \sqrt{\frac{h}{t}} \right) \text{ (end)}",
            r"P_c = \frac{0.258 k_f t^2 \sin \theta\, \sigma_w (N + 780)}{10 + r_i (1 - \cos \theta)} \left( 1 - 0.025 \sqrt{\frac{h}{t}} \right) \text{ (interior)}",
            r"k_f = \max \left( 1,\ 0.6 \left( \frac{N h}{t^2} \right)^a \right), \quad a = 0.126 \text{ or } 0.095",
            r"R_d = \varphi_w P_n, \text{ or } \varphi_w \min(P_n, P_c) \text{ (channel)}",
            r"U = \frac{F}{n_w R_d}",
        ],
    },
    "mechanical/A-3504": {
        "group": "aluminium-beams",
        "slug": "a-3504-is-bearing-stiffener",
        "featured_case": "A-3504-V1",
        "guidance": (
            "Use this under point loads and over supports. If the web alone is too weak, add a pair of "
            "stiffeners. The stiffener then works like a short column."
        ),
        "formulas_latex": [
            r"\lambda_w = 1.73 \frac{d}{t}, \quad p_c \text{ from the curve of A-2401}",
            r"b = \min \left( b_s, \frac{d_o}{2} \right) + \frac{d_o}{2}, \quad R_w = p_c t b",
            r"\lambda_s = \frac{0.7 L_s}{r_s}, \quad p_s \text{ from the same curve}",
            r"U = \frac{0.75 R}{p_s A_s}",
            r"I_{min} = \frac{d_o^3 t_o}{250} \cdot \frac{R}{W}, \quad w_{min} = \frac{d_o}{3.5}",
        ],
    },
    "mechanical/A-3601": {
        "group": "aluminium-beams",
        "slug": "a-3601-en-section-torsion",
        "featured_case": "A-3601-V1",
        "guidance": (
            "Use this for members that are twisted. Closed tubes carry torque many hundred times better than "
            "open sections of the same weight. In open sections add the stresses from warping at the worst "
            "point."
        ),
        "formulas_latex": [
            r"T_{Rd} = \frac{W_{T,pl} f_o}{\sqrt{3} \gamma_{M1}}, \quad U = \frac{T_{Ed}}{T_{Rd}}",
            r"r_\sigma = \frac{\sigma_x + \sigma_w}{f_o / \gamma_{M1}}, \quad r_\tau = \frac{\sqrt{3} (\tau_t + \tau_w + \tau_V)}{f_o / \gamma_{M1}}",
            r"K_y = r_\sigma^2 + r_\tau^2 \le C, \quad U = \max \left( r_\sigma, r_\tau, \frac{K_y}{C} \right)",
        ],
    },
    "mechanical/A-3602": {
        "group": "aluminium-beams",
        "slug": "a-3602-en-shear-torsion",
        "featured_case": "A-3602-V1",
        "guidance": (
            "Use this when a shear force acts beside the shear centre and twists the beam. The torsion takes "
            "up part of the shear strength. Take the shear resistance without torsion from mechanical/A-3402."
        ),
        "formulas_latex": [
            r"r_t = \frac{\sqrt{3} \tau_t}{f_o / \gamma_{M1}}, \quad r_w = \frac{\sqrt{3} \tau_w}{f_o / \gamma_{M1}}",
            r"\text{I-section: } k_T = \sqrt{1 - \frac{r_t}{1.25}}",
            r"\text{channel: } k_T = \sqrt{1 - \frac{r_t}{1.25}} - r_w",
            r"\text{hollow: } k_T = 1 - r_t",
            r"V_{T,Rd} = k_T V_{Rd}, \quad U = \frac{V_{Ed}}{V_{T,Rd}}",
        ],
    },
    "mechanical/A-3603": {
        "group": "aluminium-beams",
        "slug": "a-3603-aa-tube-torsion",
        "featured_case": "A-3603-V1",
        "guidance": (
            "Use this for shafts and masts of round tube. Rings or end plates shorten the free length and "
            "raise the buckling stress of thin walls. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{h}{t} = 2.9 \left( \frac{R}{t} \right)^{5/8} \left( \frac{L_t}{R} \right)^{1/4}",
            r"\frac{h}{t} \le S_1: \; F = \frac{F_{sy}}{n_y}",
            r"S_1 < \frac{h}{t} < S_2: \; F = \frac{B_s - 1.25 D_s h / t}{n_y}",
            r"\frac{h}{t} \ge S_2: \; F = \frac{\pi^2 E}{n_y (1.25 h / t)^2}",
            r"f_s = \frac{T R}{J}, \quad J = \frac{\pi (R^4 - r^4)}{2}, \; r = R - t",
        ],
    },
    "mechanical/A-3604": {
        "group": "aluminium-beams",
        "slug": "a-3604-adm-tube-torsion",
        "featured_case": "A-3604-V1",
        "guidance": (
            "Use this for masts, drive tubes and arms that twist. A thin wall buckles in slanted waves long "
            "before the metal yields. Rings around the tube shorten the length and help."
        ),
        "formulas_latex": [
            r"R_b = \frac{D - t}{2}, \quad \lambda = 2.9 \left( \frac{R_b}{t} \right)^{5/8} \left( \frac{L_s}{R_b} \right)^{1/4}",
            r"F_{sy} = 0.6 F_{ty}, \quad F_{su} = 0.6 F_{tu}",
            r"F_s = \begin{cases} \min(F_{sy},\ B_s - 1.25 D_s \lambda) & \lambda < \lambda_2 \\ \min \left( F_{sy},\ \frac{\pi^2 E}{(1.25 \lambda)^2} \right) & \lambda \ge \lambda_2 \end{cases}",
            r"\lambda_1 = \frac{B_s - F_{sy}}{1.25 D_s}, \quad \lambda_2 = \frac{C_s}{1.25}",
            r"F_a = \min \left( \frac{F_s}{1.65},\ \frac{F_{su}}{1.95} \right) \text{ (ASD)}, \quad \min(0.90 F_s,\ 0.75 F_{su}) \text{ (LRFD)}",
            r"J = \frac{\pi}{32} \left( D^4 - (D - 2t)^4 \right), \quad T_a = \frac{2 F_a J}{D}",
            r"U = \frac{T_r}{T_a}",
        ],
    },
    "mechanical/A-3605": {
        "group": "aluminium-beams",
        "slug": "a-3605-multicell-torsion",
        "featured_case": "A-3605-V3",
        "guidance": (
            "Use this for hollow extrusions with several chambers, such as deck planks and mullions. The "
            "outer walls do most of the work. An inner wall between two equal cells carries almost nothing."
        ),
        "formulas_latex": [
            r"q_i \left( \frac{s_i}{t_i} + \sum \frac{s_w}{t_w} \right) - q_{i-1} \left( \frac{s_w}{t_w} \right)_{i-1} - q_{i+1} \left( \frac{s_w}{t_w} \right)_i = 2 A_i G \theta",
            r"T = 2 \sum A_i q_i, \quad I_t = \frac{T}{G \theta}",
            r"\tau_i = \frac{q_i}{t_i}, \quad \tau_w = \frac{|q_i - q_{i+1}|}{t_w}",
            r"q_{max} = \max(q_i), \quad \tau_o = \max(\tau_i)",
            r"\tau_{max} = \max(\tau_o, \tau_w), \quad U = \frac{\tau_{max}}{f_v}",
        ],
    },
    "mechanical/A-3701": {
        "group": "aluminium-beams",
        "slug": "a-3701-en-deflection-inertia",
        "featured_case": "A-3701-V1",
        "guidance": (
            "Use this for beams of class 4. In service the thin parts buckle only a little, so the stiffness "
            "lies between the full and the effective section. Deflection rules many aluminium beams, so do "
            "this check early."
        ),
        "formulas_latex": [
            r"\sigma_{gr} = \frac{M_{ser}}{W_c}, \quad r_\sigma = \frac{\sigma_{gr}}{f_o} \le 1",
            r"I_{ser} = I_{gr} - r_\sigma (I_{gr} - I_{eff})",
            r"w = w_{gr} \frac{I_{gr}}{I_{ser}}",
        ],
    },
    "mechanical/A-3702": {
        "group": "aluminium-beams",
        "slug": "a-3702-aa-deflection-width",
        "featured_case": "A-3702-V1",
        "guidance": (
            "Use this for the sag of thin sections. A part that has buckled at working load no longer adds "
            "its full width to the stiffness. This is an old edition: use it to check existing structures or "
            "old drawings, not for new design."
        ),
        "formulas_latex": [
            r"f_{cr} = n_a F_{ab} = \frac{\pi^2 E}{(k b / t)^2}, \quad k = 5.1 \text{ (outstand)}, \; 1.6 \text{ (both edges)}, \; 0.67, \; 0.29 \text{ (webs)}",
            r"f_a \le f_{cr}: \; b_e = b",
            r"f_a > f_{cr}: \; b_e = b \sqrt{\frac{f_{cr}}{f_a}}",
        ],
    },
    "mechanical/A-3704": {
        "group": "aluminium-beams",
        "slug": "a-3704-required-inertia",
        "featured_case": "A-3704-V1",
        "guidance": (
            "Use this as the first step in sizing an aluminium beam, because deflection usually decides it. "
            "Pick a profile with at least this value, then check its strength."
        ),
        "formulas_latex": [
            r"\delta_{lim} = \min \left( \frac{L}{n}, \delta_{max} \right)",
            r"\text{even load: } I_{req} = \frac{k q L^4}{E \delta_{lim}}; \quad \text{point load: } I_{req} = \frac{k P L^3}{E \delta_{lim}}",
            r"\text{simple: } k = \frac{5}{384} \text{ (even)}, \frac{1}{48} \text{ (point)}; \quad \text{cantilever: } \frac{1}{8} \text{ (even)}, \frac{1}{3} \text{ (tip)}",
            r"\text{fixed ends: } k = \frac{1}{384} \text{ (even)}, \frac{1}{192} \text{ (point)}; \quad \text{fixed and pinned: } \frac{39 + 55 \sqrt{33}}{65536}",
            r"I_{st} = \frac{I_{req} E}{210000}",
            r"\delta = \frac{I_{req} \delta_{lim}}{I}, \quad U = \frac{\delta}{\delta_{lim}}",
        ],
    },
    "mechanical/A-3705": {
        "group": "aluminium-decks",
        "slug": "a-3705-beam-vibration",
        "featured_case": "A-3705-V1",
        "guidance": (
            "Use this for walkways, platforms and stage beams of aluminium. They are light, so people can "
            "make them swing even when strength and deflection are fine."
        ),
        "formulas_latex": [
            r"f = \frac{\beta^2}{2 \pi L^2} \sqrt{\frac{E I}{m}}, \quad f_p = \frac{\beta^2}{2 \pi L^2} \sqrt{\frac{E I}{m + m_p}}",
            r"\beta = \pi \text{ (pinned)}, \; 3.9266 \text{ (fixed, pinned)}, \; 4.7300 \text{ (fixed)}, \; 1.8751 \text{ (cantilever)}",
            r"h = \left\lceil \frac{f}{f_2} \right\rceil \ge 1, \quad f_s = \frac{f}{h}",
            r"M = \mu m L, \quad \mu = 0.5, \; 0.4390, \; 0.3965, \; 0.25",
            r"a = \frac{F_h}{2 \zeta M}",
            r"I_{req} = I \left( \frac{f_{min}}{f} \right)^2",
            r"U = \max \left( \frac{f_{min}}{f}, \frac{a}{a_{lim}} \right)",
        ],
    },
    "mechanical/A-4002": {
        "group": "aluminium-combined",
        "slug": "a-4002-gb-beam-column",
        "featured_case": "A-4002-V1",
        "guidance": (
            "Use this for a channel or tee that carries its load off centre, such as a bracket post or a "
            "frame member. If the free tips are in tension, both edges are checked. For bending about both "
            "axes use mechanical/G-7407."
        ),
        "formulas_latex": [
            r"\lambda_x = \frac{l_{0x}}{i_x}, \quad N_E = \frac{\pi^2 E A}{1.2 \lambda_x^2}",
            r"\sigma_x = \frac{N}{\varphi_{tx} A} + \frac{\beta_m M_x}{\gamma_1 W_{1ex} (1 - \eta_1 N / N_E)}, \quad U_x = \frac{\sigma_x}{f}",
            r"\sigma_t = \left| \frac{N}{A_e} - \frac{\beta_m M_x}{\gamma_2 W_{2ex} (1 - \eta_2 N / N_E)} \right|",
            r"U_t = \frac{\sigma_t}{f}, \quad (\eta_1, \eta_2) = (0.75, 1.15) \text{ weak}, \; (0.9, 1.25) \text{ strong}",
            r"U_y = \frac{1}{f} \left( \frac{N}{\varphi_{ty} A} + \frac{\eta M_x}{\varphi_b W_{1ex}} \right), \quad \eta = 1 \text{ (I)}, \; 0.7 \text{ (closed)}",
        ],
    },
    "mechanical/A-4004": {
        "group": "aluminium-combined",
        "slug": "a-4004-gb-moment-factor",
        "featured_case": "A-4004-V2",
        "guidance": (
            "Use this to bring down the moment in the column check when it is large at one end only. Mind the "
            "signs: moments that bend the member to the same side have the same sign. When in doubt take 1."
        ),
        "formulas_latex": [
            r"\text{end moments alone: } \beta_m = 0.65 + 0.35 \psi_M, \quad \psi_M = \frac{M_2}{M_1}, \; |M_1| \ge |M_2|",
            r"\text{with a load across: } \beta_m = \begin{cases} 1 & \psi_M \ge 0 \\ 0.85 & \psi_M < 0 \end{cases}",
            r"\text{load alone, cantilever or sway frame: } \beta_m = 1",
            r"M_{eq} = \beta_m M_a, \quad M_a = |M_1|",
        ],
    },
    "mechanical/A-4101": {
        "group": "aluminium-combined",
        "slug": "a-4101-en-section-interaction",
        "featured_case": "A-4101-V1",
        "guidance": (
            "Use this for the strength of the cut with the largest moment, such as at the end of a column. "
            "Then check buckling along the member. Without shape factors the check is a plain sum of ratios."
        ),
        "formulas_latex": [
            r"n = \frac{N_{Ed}}{\omega_0 N_{Rd}}, \quad m_y = \frac{M_y}{\omega_0 M_{y,Rd}}, \quad m_z = \frac{M_z}{\omega_0 M_{z,Rd}}",
            r"\text{open: } K_y = n^{\xi_0} + m_y, \quad K_{yz} = n^{\eta_0} + m_y^{\gamma_0} + m_z^{\xi_0}",
            r"\eta_0 = \alpha_y^2 \alpha_z^2 \in [1, 2], \quad \gamma_0 = \alpha_z^2 \in [1, 1.56], \quad \xi_0 = \alpha_y^2 \in [1, 1.56], \quad \text{or } 1",
            r"\text{hollow, solid: } K_{yz} = n^\psi + (m_y^{1.7} + m_z^{1.7})^{0.6}",
            r"\psi = 1.3 \text{ (hollow)}, \; 2 \text{ (solid)}, \text{ or } \alpha_y \alpha_z \text{ between 1 and that value}",
            r"K = \max(K_y, K_{yz}) \le 1, \quad e_N = \eta_0 \text{ or } \psi",
        ],
    },
    "mechanical/A-4102": {
        "group": "aluminium-combined",
        "slug": "a-4102-en-bending-shear-axial",
        "featured_case": "A-4102-V1",
        "guidance": (
            "Use this at supports and frame corners, where moment, shear and axial force meet. Shear up to "
            "half of the resistance costs nothing. Above that the web counts with less strength."
        ),
        "formulas_latex": [
            r"\rho = \left( \frac{2 V_{Ed}}{V_{Rd}} - 1 \right)^2 \; (V_{Ed} > 0.5 V_{Rd}), \quad \text{otherwise } 0",
            r"N_{V,Rd} = \left( 2 b_f t_f + (1 - \rho) h_w t_w \right) \frac{f_o}{\gamma_{M1}}, \quad h_w = h - 2 t_f",
            r"M_{V,Rd} = \left( b_f t_f (h - t_f) + (1 - \rho) \frac{t_w h_w^2}{4} \right) \frac{f_o}{\gamma_{M1}}, \; \text{class 3: } \frac{t_w h_w^2}{6}",
            r"K = \left( \frac{N_{Ed}}{N_{V,Rd}} \right)^{\xi_0} + \frac{M_{Ed}}{M_{V,Rd}} \le 1",
            r"\xi_0 = 1 \; \text{or} \; \xi_0 = \alpha_y^2, \quad 1 \le \xi_0 \le 1.56",
        ],
    },
    "mechanical/A-4103": {
        "group": "aluminium-combined",
        "slug": "a-4103-en-beam-column",
        "featured_case": "A-4103-V1",
        "guidance": (
            "Use this for posts and frame members that are pressed and bent at once. For a tube or box this "
            "is the only buckling check needed. An I-section or channel also needs mechanical/A-4104."
        ),
        "formulas_latex": [
            r"n_y = \frac{N_{Ed}}{\chi_y \omega_{xy} N_{Rd}}, \quad n_z = \frac{N_{Ed}}{\chi_z \omega_{xz} N_{Rd}}, \quad m = \frac{M}{\omega_0 M_{Rd}}",
            r"\text{open: } K_y = n_y^{\xi_{yc}} + m_y, \quad K_z = n_z^{\eta_c} + m_z^{\xi_{zc}}",
            r"\text{open, refined: } \xi_{yc} = \xi_0 \chi_y, \; \eta_c = \eta_0 \chi_z, \; \xi_{zc} = \xi_0 \chi_z, \text{ each} \ge 0.8",
            r"\text{solid: } K = n^{\eta_c} + m^{\xi_c}, \quad \eta_c = 2 \chi \ge 0.8, \; \xi_c = 1.56 \chi \ge 0.8",
            r"\text{hollow: } K_y = \max(n)^{\psi_c} + (m_y^{1.7} + m_z^{1.7})^{0.6}, \quad \psi_c = 1.3 \chi_{min} \ge 0.8",
            r"\text{safe: all these exponents are } 0.8",
        ],
    },
    "mechanical/A-4104": {
        "group": "aluminium-combined",
        "slug": "a-4104-en-lateral-interaction",
        "featured_case": "A-4104-V2",
        "guidance": (
            "Use this for I-sections and channels under compression and bending that are not held sideways. "
            "Get the two buckling factors first. A brace on the compression flange raises both of them."
        ),
        "formulas_latex": [
            r"n_z = \frac{N_{Ed}}{\chi_z \omega_x N_{Rd}}, \quad m_y = \frac{M_y}{\chi_{LT} \omega_{xLT} M_{y,Rd}}, \quad m_z = \frac{M_z}{\omega_0 M_{z,Rd}}",
            r"K = n_z^{\eta_c} + m_y^{\gamma_c} + m_z^{\xi_{zc}} \le 1",
            r"\text{safe: } \eta_c = \xi_{zc} = 0.8, \; \gamma_c = 1",
            r"\text{refined: } \eta_c = \eta_0 \chi_z \ge 0.8, \; \gamma_c = \gamma_0, \; \xi_{zc} = \xi_0 \chi_z \ge 0.8",
            r"\eta_0 = \alpha_y^2 \alpha_z^2, \; \gamma_0 = \alpha_z^2, \; \xi_0 = \alpha_y^2, \quad \alpha \le 1.25",
        ],
    },
    "mechanical/A-4105": {
        "group": "aluminium-combined",
        "slug": "a-4105-en-governing-section",
        "featured_case": "A-4105-V1",
        "guidance": (
            "Use this when the two end moments of a column differ. The worst place then lies between the "
            "larger moment and the middle. Take the factors and the moment there into mechanical/A-4103 or "
            "A-4104."
        ),
        "formulas_latex": [
            r"\cos \frac{\pi x_s}{l_c} = \frac{M_1 - M_2}{M_{Rd}} \cdot \frac{N_{Rd}}{N_{Ed}} \cdot \frac{1}{\pi (1/\chi - 1)}, \quad x_s \ge 0",
            r"\omega_x = \frac{1}{\chi + (1 - \chi) \sin(\pi x_s / l_c)}",
            r"\omega_{xLT} = \frac{1}{\chi_{LT} + (1 - \chi_{LT}) \sin(\pi x_s / l_c)}",
            r"M_x = M_1 - (M_1 - M_2) \frac{x_s}{l_c}",
        ],
    },
    "mechanical/A-4201": {
        "group": "aluminium-combined",
        "slug": "a-4201-aa-axial-bending",
        "featured_case": "A-4201-V1",
        "guidance": (
            "Use this for columns with side load or an eccentric force. The axial force makes the bending "
            "grow, most of all when the moment is largest at midheight. This is an old edition: use it to "
            "check existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_{ec} = \frac{\pi^2 E}{n_u (L / r)^2}",
            r"\frac{M_c}{M_m} \ge 0.9: \; U = \frac{f_a}{F_a} + \frac{f_b}{F_b (1 - f_a / F_{ec})}",
            r"\frac{M_c}{M_m} \le 0.5: \; U = \frac{f_a}{F_a} + \frac{f_b}{F_b}",
            r"\text{between: } U = \frac{f_a}{F_a} + \frac{f_b}{F_b \left( 1 - \left( 2 \frac{M_c}{M_m} - 1 \right) \frac{f_a}{F_{ec}} \right)}",
        ],
    },
    "mechanical/A-4202": {
        "group": "aluminium-combined",
        "slug": "a-4202-aa-shear-interaction",
        "featured_case": "A-4202-V1",
        "guidance": (
            "Use this at supports, where moment and shear are both large. A moderate shear stress costs "
            "little, because it enters as a square. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"U = \frac{f_a}{F_a} + \frac{f_b}{F_b} + \left( \frac{f_s}{F_s} \right)^2 \le 1",
        ],
    },
    "mechanical/A-4203": {
        "group": "aluminium-combined",
        "slug": "a-4203-adm-combined",
        "featured_case": "A-4203-V1",
        "guidance": (
            "Use this as the last step for a member with several forces at once. Find each strength first, "
            "with A-2302, A-3205, A-3206 and A-3405. All forces and strengths must follow the same design "
            "method."
        ),
        "formulas_latex": [
            r"p = \frac{P_r}{P_c}",
            r"U_1 = p + \frac{M_{rz}}{M_{cz}} + \frac{M_{ry}}{M_{cy}}",
            r"U_2 = p + \left( \frac{M_{rz}}{M_{cz}} \right)^2 + \left( \frac{V_{ry}}{V_{cy}} \right)^2",
            r"U_3 = p + \left( \frac{M_{ry}}{M_{cy}} \right)^2 + \left( \frac{V_{rz}}{V_{cz}} \right)^2",
            r"U = \max(U_1, U_2, U_3) \le 1",
        ],
    },
    "mechanical/A-4301": {
        "group": "aluminium-combined",
        "slug": "a-4301-is-axial-bending",
        "featured_case": "A-4301-V1",
        "guidance": (
            "Use this for ties and struts that also bend. In a strut the axial force makes the bending grow, "
            "so slender struts need more reserve."
        ),
        "formulas_latex": [
            r"\text{tension: } U = \frac{f_a}{p_a} + \frac{f_b}{p_b}",
            r"\text{compression: } U = \frac{f_a}{p_a} + \frac{f_b}{p_b (1 - f_a / p_e)}",
            r"p_e = \frac{\pi^2 E}{\lambda^2}",
            r"U_a = \frac{f_a}{p_a}, \quad U_b = k \frac{f_b}{p_b}, \quad k = \frac{1}{1 - f_a / p_e}",
            r"f_{b,max} = \left( 1 - \frac{f_a}{p_a} \right) \frac{p_b}{k}",
        ],
    },
    "mechanical/A-4302": {
        "group": "aluminium-combined",
        "slug": "a-4302-is-equivalent-stress",
        "featured_case": "A-4302-V1",
        "guidance": (
            "Use this where a large moment, a large shear force and perhaps a point load meet, for example "
            "over an inner support. Take all stresses at the same point."
        ),
        "formulas_latex": [
            r"\text{tension side: } f_{eq} = \sqrt{f_b^2 + f_c^2 + f_b f_c + 3 f_q^2}",
            r"\text{compression side: } f_{eq} = \sqrt{f_b^2 + f_c^2 - f_b f_c + 3 f_q^2}",
            r"p_{eq} = 0.9 f_{02}",
            r"U = \max \left( \frac{f_{eq}}{p_{eq}}, \frac{f_b}{p_b}, \frac{f_q}{p_q} \right)",
        ],
    },
    "mechanical/A-4303": {
        "group": "aluminium-combined",
        "slug": "a-4303-is-plate-interaction",
        "featured_case": "A-4303-V1",
        "guidance": (
            "Use this for thin webs and panels with several stresses at once. A plate in pure bending holds "
            "far more stress than one pressed evenly."
        ),
        "formulas_latex": [
            r"p_1 = \min \left( k_b \frac{t^2}{d^2}, \; 0.44 f_{2c} + k f_u \right), \quad k = 0.09 \text{ (uniform stress) or } 0.14",
            r"p_{q,av} \text{ from A-3407, with } f_{2c} \text{ for the proof stress}",
            r"n = 1.0 \; (f_2 / f_1 = 1), \; 1.41 \; (0), \; 2.0 \; (-1), \text{ straight lines between}",
            r"U_1 = \left( \frac{f_1}{p_1} \right)^n, \quad U_q = \left( \frac{f_q}{p_{q,av}} \right)^2",
            r"U = U_1 + U_q",
        ],
    },
    "mechanical/A-4401": {
        "group": "aluminium-combined",
        "slug": "a-4401-gb-second-order",
        "featured_case": "A-4401-V1",
        "guidance": (
            "Use this first for every aluminium frame without bracing. Aluminium frames sway three times as "
            "far as steel frames of the same section, so second-order effects come early. Bracing is often "
            "cheaper than larger columns."
        ),
        "formulas_latex": [
            r"\theta = \frac{\Sigma N \, \Delta u}{\Sigma H \, h}, \quad \text{second-order analysis for } \theta > 0.1",
            r"H_n = \frac{k_c k_s Q_i}{200}",
            r"k_s = \sqrt{0.5 + \frac{1}{n_s}} \le 1, \quad k_c = \sqrt{0.5 + \frac{1}{n_c}} \le 1",
            r"\alpha_2 = \frac{1}{1 - \theta}, \quad M_{II} = M_{Ib} + \alpha_2 M_{Is}",
        ],
    },
    "mechanical/A-4402": {
        "group": "aluminium-combined",
        "slug": "a-4402-gb-frame-column",
        "featured_case": "A-4402-V3",
        "guidance": (
            "Use this to find the buckling length of a column in its frame. Take the two length factors from "
            "mechanical/G-2503, which needs the stiffness of the beams. For a braced frame, first add up the "
            "column resistances of the storey for both cases."
        ),
        "formulas_latex": [
            r"l_0 = \mu h, \quad \lambda = \frac{l_0}{i}",
            r"\text{no bracing: } \mu = \mu_0 \text{ (first order)}, \; 1 \text{ (second order with notional force)}",
            r"S_{req} = 3 (1.2 \, \Sigma N_b - \Sigma N_0)",
            r"S_b \ge S_{req}: \; \mu = \mu_1",
            r"S_b < S_{req}: \; \varphi = \varphi_0 + (\varphi_1 - \varphi_0) \frac{S_b}{S_{req}}",
        ],
    },
    "mechanical/A-4403": {
        "group": "aluminium-combined",
        "slug": "a-4403-en-frame-imperfections",
        "featured_case": "A-4403-V1",
        "guidance": (
            "Use this at the start of a frame analysis. No column stands perfectly plumb, so the code asks "
            "for a small sideways force. If wind already pushes hard enough, you may leave the sway out."
        ),
        "formulas_latex": [
            r"\varphi = \frac{\alpha_h \alpha_m}{200}",
            r"\frac{2}{3} \le \alpha_h = \frac{2}{\sqrt{h}} \le 1 \; (h \text{ in m}), \quad \alpha_m = \sqrt{0.5 \left( 1 + \frac{1}{m} \right)}",
            r"e_0 = \frac{L}{300} \text{ (A)}, \; \frac{L}{200} \text{ (B)}; \quad \text{plastic: } \frac{L}{250}, \; \frac{L}{150}",
            r"H_\varphi = \varphi N_{Ed}, \quad q_0 = \frac{8 N_{Ed} e_0}{L^2}, \quad H_0 = \frac{4 N_{Ed} e_0}{L}",
            r"s_\varphi = 1 \text{ if } H_{Ed} \ge 0.15 V_{Ed}",
        ],
    },
    "mechanical/A-4404": {
        "group": "aluminium-combined",
        "slug": "a-4404-en-second-order-need",
        "featured_case": "A-4404-V2",
        "guidance": (
            "Use this to choose the kind of frame analysis. Get the critical load from a program or from "
            "mechanical/A-4401. A factor below 10 means that the sway adds moments you must not ignore."
        ),
        "formulas_latex": [
            r"\alpha_{cr} = \frac{F_{cr}}{F_{Ed}}",
            r"s_{II} = 0 \; (\alpha_{cr} \ge 10), \quad 1 \text{ otherwise}",
            r"k_{sw} = \frac{1}{1 - 1/\alpha_{cr}}",
            r"\lambda_{lim} = 0.5 \sqrt{\frac{A f_o}{N_{Ed}}}",
            r"s_e = 1 \text{ if } s_{II} = 1 \text{ and } \lambda_{rel} > \lambda_{lim}",
        ],
    },
    "mechanical/A-4405": {
        "group": "aluminium-combined",
        "slug": "a-4405-en-bracing-forces",
        "featured_case": "A-4405-V1",
        "guidance": (
            "Use this for roof bracing that keeps beams from buckling sideways. The members are never quite "
            "straight and push on the bracing. A soft bracing gets more load, so give its stiffness if you "
            "know it."
        ),
        "formulas_latex": [
            r"\alpha_m = \sqrt{0.5 \left( 1 + \frac{1}{m} \right)}, \quad e_0 = \frac{\alpha_m L}{500}",
            r"q_0 = m N \frac{8 (e_0 + \delta)}{L^2}, \quad N = N_{Ed} \text{ or } \frac{M_{Ed}}{h}",
            r"\delta = \frac{5 (q_0 + q) L^4}{384 E_b I_b} \text{ or } \delta_q",
            r"M_b = \frac{(q_0 + q) L^2}{8}, \quad R_b = \frac{(q_0 + q) L}{2}",
            r"F_s = \frac{\alpha_m m N}{100}",
        ],
    },
    "mechanical/A-4406": {
        "group": "aluminium-combined",
        "slug": "a-4406-adm-reduced-stiffness",
        "featured_case": "A-4406-P1",
        "guidance": (
            "Use this before a second-order analysis of an aluminium frame by the US manual. Put the reduced "
            "stiffness into the frame model. Do not use it for deflections in normal use."
        ),
        "formulas_latex": [
            r"E_r = 0.8 E",
            r"K_b = E_r \tau_b I, \quad r = 0.8 \tau_b",
            r"K_a = E_r A",
            r"P_e = \frac{\pi^2 K_b}{L^2}",
            r"n = \frac{P}{P_e}, \quad B = \frac{1}{1 - n}",
        ],
    },
    "mechanical/A-4407": {
        "group": "aluminium-combined",
        "slug": "a-4407-adm-beam-bracing",
        "featured_case": "A-4407-V1",
        "guidance": (
            "Use this to size the purlins, struts or cross frames that hold a beam sideways. A brace needs "
            "little strength, but it must be stiff enough. A soft brace does not count as a support."
        ),
        "formulas_latex": [
            r"s = 2.00 \text{ (ASD)},\ \frac{1}{0.75} \text{ (LRFD)}, \quad C_d = 1 \text{ or } 2",
            r"F_f = \frac{M_r}{h_o}",
            r"P_{br} = 0.01 C_d F_f, \quad \beta_{br} = \frac{4 s M_r C_d}{L_{br} h_o} \text{ (panel)}",
            r"P_{br} = 0.02 C_d F_f, \quad \beta_{br} = \frac{10 s M_r C_d}{L_{br} h_o} \text{ (point)}",
            r"M_{br} = 0.02 M_r, \quad \beta_T = \frac{2.4 s L M_r^2}{n_b E I_{ye} C_b^2} \text{ (torsional)}",
            r"\beta_{Tb} = \frac{\beta_T}{1 - \beta_T/\beta_{sec}}",
            r"U = \max \left( \frac{P_{br}}{P_b}, \frac{\beta_{br}}{k_b} \right) \text{ or } \max \left( \frac{M_{br}}{M_b}, \frac{\beta_{Tb}}{k_t} \right)",
        ],
    },
    "mechanical/A-4503": {
        "group": "aluminium-beams",
        "slug": "a-4503-h-beam-rotation",
        "featured_case": "A-4503-V1",
        "guidance": (
            "Use this to see how far an H-shaped aluminium beam can turn before it loses strength. That "
            "tells whether moments may move to other parts of the frame. The formulas come from a fit to "
            "computer models, so stay inside their range."
        ),
        "formulas_latex": [
            r"h = H - t_f, \quad \lambda = 0.807 \frac{b_f}{t_f} \sqrt{\frac{f_{02}}{E}}, \quad \alpha = \frac{b_f t_w}{2 h t_f}, \quad s = \frac{L_s}{b_f}",
            r"M_{02} = \left( b_f t_f h + \frac{t_w h^2}{6} \right) f_{02}, \quad \theta_{02} = \frac{f_{02} L_s}{E h}",
            r"m = \frac{(0.001 s - 0.377) \alpha + 1.498 n^{-0.015} s^{0.0002 n - 0.068}}{1.025} \lambda^{0.084 \ln n - 0.472}",
            r"R_0 = \frac{82.831 s^{-0.166}}{1.2166} e^{1.942 \alpha s^{-0.287} - \alpha \lambda - 1.789 \lambda n^{0.166} s^{0.254}}",
            r"R = \frac{222129.692 \sqrt{\alpha}\, n^{-0.891} s^{-1.645}}{1.2128} e^{-0.775 \alpha - (4.56 - 0.004 s - 0.0005 \ln n) \lambda}",
            r"M_{max} = m M_{02}, \quad \theta_m = (R_0 + 1) \theta_{02}, \quad \theta_u = (R + 1) \theta_{02}",
            r"U = \frac{R_{req}}{\min(R_0, R)}",
        ],
    },
    "mechanical/A-5001": {
        "group": "aluminium-girders",
        "slug": "a-5001-en-plate-compression",
        "featured_case": "A-5001-V1",
        "guidance": (
            "Use this for a flat plate that is pressed in its plane, held along its long edges. A slender "
            "plate folds into buckles and only part of it carries load. Ribs help more than extra thickness, "
            "see mechanical/A-5101."
        ),
        "formulas_latex": [
            r"\beta = \frac{b}{t}, \quad \varepsilon = \sqrt{\frac{250 \text{ MPa}}{f_o}}, \quad \rho_p = \rho_p(\beta / \varepsilon)",
            r"\chi = \chi(\lambda_{rel}), \quad \lambda_{rel} = \frac{3.5 a}{\pi t} \sqrt{\frac{f_o}{E}}",
            r"\rho_c = \max(\rho_p, \chi)",
            r"A_{eff} = t \left( \rho_c (b - b_{haz}) + \min(\rho_c, \rho_o) b_{haz} \right)",
            r"N_{o,Rd} = \frac{A_{eff} f_o}{\gamma_{M1}}, \quad N_{u,Rd} = \frac{A_{net} f_u}{\gamma_{M2}}",
            r"U = \frac{N_{Ed}}{\min(N_{o,Rd}, N_{u,Rd})}",
        ],
    },
    "mechanical/A-5002": {
        "group": "aluminium-girders",
        "slug": "a-5002-en-plate-moment",
        "featured_case": "A-5002-V1",
        "guidance": (
            "Use this for a plate that bends in its own plane, such as a deep gusset or a wall panel. Only "
            "the pressed half can buckle. Hold the pressed edge, or the plate must count as an outstand."
        ),
        "formulas_latex": [
            r"\beta = 0.40 \frac{b}{t}",
            r"\text{class 1, 2: } W = \frac{t b^2}{4}",
            r"\text{class 3: } W = W_{el} + \frac{\beta_3 - \beta}{\beta_3 - \beta_2} \left( \frac{t b^2}{4} - W_{el} \right), \quad W_{el} = \frac{t b^2}{6}",
            r"\text{class 4: } W \text{ with } \rho_c t \text{ in the pressed half}",
            r"M_{o,Rd} = \frac{W f_o}{\gamma_{M1}}, \quad M_{u,Rd} = \frac{W_{net} f_u}{\gamma_{M2}}",
            r"U = \frac{M_{Ed}}{\min(M_{o,Rd}, M_{u,Rd})}",
        ],
    },
    "mechanical/A-5003": {
        "group": "aluminium-girders",
        "slug": "a-5003-en-plate-shear",
        "featured_case": "A-5003-V1",
        "guidance": (
            "Use this for a flat panel in shear without ribs. Thin panels form diagonal folds long before "
            "they yield. A rib across the panel shortens the folds and raises the resistance."
        ),
        "formulas_latex": [
            r"\beta = \frac{b}{t}, \quad \varepsilon = \sqrt{\frac{250 \text{ MPa}}{f_o}}, \quad \text{slender: } \beta > 39 \varepsilon",
            r"V_{y,Rd} = \frac{A_{net} f_o}{\sqrt{3} \gamma_{M1}}",
            r"k_\tau = 5.34 + 4.00 \left( \frac{b}{a} \right)^2",
            r"v_1 = \frac{17 t \varepsilon \sqrt{k_\tau}}{b} \le \frac{430 k_\tau t^2 \varepsilon^2}{b^2}, \; v_1 \le 1",
            r"V_{b,Rd} = \frac{v_1 b t f_o}{\sqrt{3} \gamma_{M1}}",
            r"U = \frac{V_{Ed}}{\min(V_{y,Rd}, V_{b,Rd})}",
        ],
    },
    "mechanical/A-5004": {
        "group": "aluminium-girders",
        "slug": "a-5004-en-plate-interaction",
        "featured_case": "A-5004-V1",
        "guidance": (
            "Use this after the single checks of a flat plate, mechanical/A-5001 to A-5003. The ratios for "
            "force and moment add up. Shear counts only above half of its resistance."
        ),
        "formulas_latex": [
            r"n = \frac{N_{Ed}}{N_{c,Rd}}, \quad m = \frac{M_{Ed}}{M_{c,Rd}}, \quad v = \frac{V_{Ed}}{V_{Rd}}",
            r"K_v = (2 v - 1)^2 \; (v > 0.5), \quad \text{otherwise } 0",
            r"K = n + m + K_v, \quad U = \max(K, v)",
        ],
    },
    "mechanical/A-5005": {
        "group": "aluminium-girders",
        "slug": "a-5005-plate-pressure",
        "featured_case": "A-5005-V3",
        "guidance": (
            "Use this for cladding, covers and tank walls of flat sheet. A thin sheet soon carries load like "
            "a membrane, so its deflection grows more slowly than the load."
        ),
        "formulas_latex": [
            r"D = \frac{E t^3}{12 (1 - \nu^2)}, \quad Q = \frac{p b^4}{E t^4} \le 400",
            r"w_0 = \frac{16 p}{\pi^6 D} \sum_{m,n \text{ odd}} \frac{\pm 1}{m n \left( \frac{m^2}{a^2} + \frac{n^2}{b^2} \right)^2}",
            r"w + \beta w^3 = w_0; \quad \beta = 0 \text{ if } a > 2 b",
            r"\beta = \frac{\frac{E t}{16} \left( \frac{1}{a^4} + \frac{1}{b^4} \right) + \frac{t}{\pi^2} \left( \frac{H_a}{a^2} + \frac{H_b}{b^2} \right)}{D \left( \frac{1}{a^2} + \frac{1}{b^2} \right)^2}",
            r"H_a = \frac{\pi^2 E}{8 (1 - \nu^2)} \left( \frac{1}{a^2} + \frac{\nu}{b^2} \right), \; H_b \text{ likewise; sliding edges: } 0",
            r"\sigma_m = \left( \frac{\pi^2 E}{8 b^2} + H_b \right) w^2",
            r"\sigma_b = \sigma_0 \frac{w}{w_0} + \sigma_m, \quad \sigma_a \text{ likewise}",
            r"U = \max \left( \frac{\sigma_b}{f}, \frac{\sigma_a}{f}, \frac{w}{w_{lim}} \right)",
        ],
    },
    "mechanical/A-5101": {
        "group": "aluminium-girders",
        "slug": "a-5101-en-stiffened-plate",
        "featured_case": "A-5101-V1",
        "guidance": (
            "Use this for ribbed plates in decks and hulls. The ribs act as columns that the plate holds in "
            "place like a row of springs. Cross beams at a short distance make the buckles shorter and the "
            "plate stronger."
        ),
        "formulas_latex": [
            r"\text{one: } c = \frac{0.27 E t^3 b}{b_1^2 (b - b_1)^2}; \quad \text{two: } c = \frac{1.1 E t^3}{b_1^2 (3 b - 4 b_1)}",
            r"\text{multiple: } c = \frac{8.9 E t^3}{b^3}",
            r"l_w = \pi \left( \frac{E I_y}{c} \right)^{1/4}",
            r"N_{cr} = \begin{cases} \frac{\pi^2 E I_y}{L^2} + \frac{L^2 c}{\pi^2} & L < l_w \\ 2 \sqrt{c E I_y} & L \ge l_w \end{cases}",
            r"\lambda_{rel} = \sqrt{\frac{A_{eff} f_o}{N_{cr}}}, \quad \chi = \chi(\lambda_{rel})",
            r"N_{c,Rd} = \frac{\chi A_{eff} f_o}{\gamma_{M1}}, \quad N_{u,Rd} = \frac{A_{net} f_u}{\gamma_{M2}}",
            r"M_{o,Rd} = \frac{\chi I_{eff} f_o}{y_{st} \gamma_{M1}}, \quad U = \frac{N_{Ed}}{\min(N_{c,Rd}, N_{u,Rd})}",
        ],
    },
    "mechanical/A-5103": {
        "group": "aluminium-girders",
        "slug": "a-5103-en-stiffened-shear",
        "featured_case": "A-5103-V1",
        "guidance": (
            "Use this for decks, side walls and large web panels with many ribs in one direction. If the "
            "whole field buckles first, stiffer ribs help; if the plate between them does, move the ribs "
            "closer."
        ),
        "formulas_latex": [
            r"V_{y,Rd} = \frac{A_{net} f_o}{\sqrt{3} \gamma_{M1}}",
            r"B_y = \frac{E t^3}{10.9}, \quad B_x = \frac{E I_y}{b}",
            r"\tau_{cr} = \frac{32.4}{t L^2} \sqrt[4]{B_y B_x^3}",
            r"\lambda_l = 0.35 \frac{p}{t} \sqrt{\frac{f_o}{E}}, \quad \rho_l = \frac{1.15}{0.9 + \lambda_l} \le 1",
            r"\lambda_g = \sqrt{\frac{f_o}{\sqrt{3} \tau_{cr}}}, \quad \rho_g = \frac{1.5}{0.5 + \lambda_g^2} \le 1",
            r"V_{b,Rd} = \min(\rho_l, \rho_g) \frac{b t f_o}{\sqrt{3} \gamma_{M1}}",
            r"U = \frac{V_{Ed}}{\min(V_{y,Rd}, V_{b,Rd})}",
        ],
    },
    "mechanical/A-5104": {
        "group": "aluminium-girders",
        "slug": "a-5104-en-ribbed-panel-buckling",
        "featured_case": "A-5104-V1",
        "guidance": (
            "Use this for extruded deck planks, corrugated sheets and ribbed plates. They are much stiffer "
            "along the ribs than across. The buckling load tells you how slender the panel is, and "
            "mechanical/A-5101 turns it into a resistance."
        ),
        "formulas_latex": [
            r"B_x = \frac{E I_L}{p}",
            r"\begin{aligned} \text{open stiffeners: } & B_y = \frac{E t^3}{12 (1 - \nu^2)}, \; H = \frac{G t^3}{6}; \\ \text{corrugated: } & \text{both times } \frac{p}{s} \end{aligned}",
            r"\begin{aligned} \text{truss core: } & B_y = \frac{E t t_2 h^2}{t + t_2}, \; H = \frac{G I_t}{p}; \\ \text{tongue and groove: } & B_y = 0 \end{aligned}",
            r"N_{cr} = \frac{\pi^2}{b} \left( B_x \frac{b^2}{L^2} + 2 H + B_y \frac{L^2}{b^2} \right), \quad \frac{L}{b} < \left( \frac{B_x}{B_y} \right)^{1/4}",
            r"\text{otherwise } N_{cr} = \frac{2 \pi^2}{b} \left( \sqrt{B_x B_y} + H \right)",
            r"\varphi = \frac{L}{b} \left( \frac{B_y}{B_x} \right)^{1/4}, \quad \eta_h = \frac{H}{\sqrt{B_x B_y}} < 1.5",
            r"\begin{aligned} k_\tau = {} & 3.25 - 0.567 \varphi + 1.92 \varphi^2 \\ & + (1.95 + 0.1 \varphi + 2.75 \varphi^2) \eta_h \end{aligned}",
            r"\tau_{cr} = \frac{k_\tau \pi^2}{L^2 (t + t_2)} (B_y B_x^3)^{1/4}, \quad \varphi \le 1",
        ],
    },
    "mechanical/A-5105": {
        "group": "aluminium-decks",
        "slug": "a-5105-deck-stiffness",
        "featured_case": "A-5105-V1",
        "guidance": (
            "Use this to turn a hollow extruded deck into a flat plate for a calculation or a finite element "
            "model. Sloping webs make the panel much stiffer in shear across the webs than upright ones."
        ),
        "formulas_latex": [
            r"A_w = \frac{t_w h}{p} \text{ (upright)}, \; \frac{2 t_w \sqrt{h^2 + p^2/4}}{p} \text{ (inclined)}, \quad A = t_1 + t_2 + A_w",
            r"z = \frac{(t_1 + A_w/2) h}{A}",
            r"I_x = t_1 (h - z)^2 + t_2 z^2 + A_w \left[ \left( \frac{h}{2} - z \right)^2 + \frac{h^2}{12} \right] + \frac{t_1^3 + t_2^3}{12}, \quad D_x = E I_x",
            r"D_y = E \left( \frac{t_1 t_2 h^2}{t_1 + t_2} + \frac{t_1^3 + t_2^3}{12} \right)",
            r"H = \frac{E}{1 + \nu} \frac{t_1 t_2 h^2}{t_1 + t_2}",
            r"\text{inclined: } S_y = E t_w \sin^2 \theta \cos \theta, \quad \tan \theta = \frac{2 h}{p}",
            r"\text{upright: } a_i = \frac{p^2}{12 D_i} + 2 c, \quad c = \frac{h p}{6 D_w}, \quad D = \frac{E t^3}{12 (1 - \nu^2)}",
            r"\text{upright: } S_y = \frac{a_1 + a_2 + 2 c}{a_1 a_2 - c^2}",
            r"D_{y,eff} = \frac{D_y}{1 + \frac{\pi^2 D_y}{S_y b_w^2}}",
        ],
    },
    "mechanical/A-5201": {
        "group": "aluminium-girders",
        "slug": "a-5201-en-girder-bending",
        "featured_case": "A-5201-V2",
        "guidance": (
            "Use this for deep girders welded from plates. The slender web folds in its pressed part, and the "
            "metal beside the welds is soft. Most of the moment goes through the flanges, so put the metal "
            "there."
        ),
        "formulas_latex": [
            r"\beta_f = \frac{b_{f1} - t_w}{2 t_{f1}}, \quad \rho_f = \rho_f(\beta_f)",
            r"\beta_w = \frac{\eta h_w}{t_w}, \quad \eta = 0.70 + 0.30 \psi \; (\psi > -1), \; \frac{0.80}{1 - \psi} \; (\psi \le -1)",
            r"\text{soft zones: } \rho_o t; \quad \text{in compression: } \min(\rho_o, \rho) t",
            r"W_{net}: \text{ soft zones, holes}; \quad W_{eff}: \text{ soft zones, } \rho_f, \rho_w",
            r"M_{o1} = \frac{W_{net} f_o}{\gamma_{M1}}, \quad M_{o2} = \frac{W_{eff} f_o}{\gamma_{M1}}",
            r"U = \max \left( \frac{M_{Ed}}{M_{o1}}, \frac{M_a}{M_{o2}} \right)",
        ],
    },
    "mechanical/A-5203": {
        "group": "aluminium-girders",
        "slug": "a-5203-en-girder-shear",
        "featured_case": "A-5203-V2",
        "guidance": (
            "Use this for the web of a deep girder. After the web folds, it still carries shear as a row of "
            "tension bands between the stiffeners. Closer stiffeners raise the resistance, and a rigid end "
            "post anchors the last band."
        ),
        "formulas_latex": [
            r"\lambda_w = 0.35 \frac{b_w}{t_w} \sqrt{\frac{f_{ow}}{E}} \text{ (supports only)}, \quad \frac{0.81}{\sqrt{k_\tau}} \cdot \frac{b_w}{t_w} \sqrt{\frac{f_{ow}}{E}} \text{ (others)}",
            r"k_\tau = \begin{cases} 5.34 + 4 (b_w/a)^2 + k_{st} & a \ge b_w \\ 4 + 5.34 (b_w/a)^2 + k_{st} & a < b_w \end{cases}",
            r"k_{st} = 9 \left( \frac{b_w}{a} \right)^2 \left( \frac{I}{t_w^3 b_w} \right)^{3/4} \ge \frac{2.1}{t_w} \left( \frac{I}{b_w} \right)^{1/3}, \quad I = \frac{I_{st}}{3}",
            r"n_{st} \le 2, \; \alpha < 3: \; k_\tau = 4.1 + \frac{6.3 + 0.18 i}{\alpha^2} + 2.2 i^{1/3}, \quad i = \frac{I}{t_w^3 b_w}, \; \alpha = \frac{a}{b_w}",
            r"\lambda_w \ge \frac{0.81}{\sqrt{k_{\tau 1}}} \cdot \frac{b_{w1}}{t_w} \sqrt{\frac{f_{ow}}{E}}",
            r"\eta = 0.7 + 0.35 \frac{f_{uw}}{f_{ow}} \le 1.2; \quad \rho_v = \eta \; \left( \lambda_w \le \frac{0.83}{\eta} \right), \; \frac{0.83}{\lambda_w}",
            r"\text{rigid end post, } \lambda_w \ge 0.937: \; \rho_v = \frac{2.3}{1.66 + \lambda_w}",
            r"V_{w,Rd} = \frac{\rho_v t_w h_w f_{ow}}{\sqrt{3} \gamma_{M1}}, \quad V_{Rd} = V_{w,Rd} + V_{f,Rd}",
            r"V_{f,Rd} = \frac{b_f t_f^2 f_{of}}{c_f \gamma_{M1}} \left( 1 - \left( \frac{M_{Ed}}{M_{f,Rd}} \right)^2 \right)",
            r"c_f = a \left( 0.08 + \frac{4.4 b_f t_f^2 f_{of}}{t_w b_w^2 f_{ow}} \right)",
        ],
    },
    "mechanical/A-5204": {
        "group": "aluminium-girders",
        "slug": "a-5204-en-stiffened-web-load",
        "featured_case": "A-5204-V1",
        "guidance": (
            "Use this when wheels or posts press on a girder that has a rib along its web. The rib keeps the "
            "web below the load from folding. Place it at a fifth to a quarter of the depth below the loaded "
            "flange."
        ),
        "formulas_latex": [
            r"\gamma_s = \frac{10.9 I_{sl}}{h_w t_w^3} \le 13 \left( \frac{a}{h_w} \right)^3 + 210 \left( 0.3 - \frac{b_1}{h_w} \right)",
            r"k_F = 6 + 2 \left( \frac{h_w}{a} \right)^2 + \left( 5.44 \frac{b_1}{a} - 0.21 \right) \sqrt{\gamma_s}",
            r"F_{cr} = \frac{0.9 k_F E t_w^3}{h_w}, \quad m_1 = \frac{f_{of} b_f}{f_{ow} t_w}",
            r"m_2 = 0.02 \left( \frac{h_w}{t_f} \right)^2 \; (\lambda_F > 0.5), \quad \text{otherwise } 0",
            r"l_y = s_s + 2 t_f (1 + \sqrt{m_1 + m_2}) \le a",
            r"\lambda_F = \sqrt{\frac{l_y t_w f_{ow}}{F_{cr}}}, \quad \chi_F = \frac{0.5}{\lambda_F} \le 1",
            r"F_{Rd} = \frac{\chi_F l_y t_w f_{ow}}{\gamma_{M1}}",
        ],
    },
    "mechanical/A-5205": {
        "group": "aluminium-girders",
        "slug": "a-5205-en-girder-interaction",
        "featured_case": "A-5205-V2",
        "guidance": (
            "Use this at inner supports of continuous girders, where moment and shear are both high. As long "
            "as the flanges alone can carry the moment, the web is free for the shear. Above that the two "
            "share the web."
        ),
        "formulas_latex": [
            r"M_N = M_{pl,Rd} \left( 1 - \left( \frac{N_{Ed}}{N_{f,Rd}} \right)^2 \right), \quad M_{fN} = M_{f,Rd} \left( 1 - \frac{N_{Ed}}{N_{f,Rd}} \right)",
            r"M_{Ed} > M_{fN}: \; U_{MV} = \frac{M_{Ed} + M_{fN}}{2 M_N} + \frac{V_{Ed}}{V_{w,Rd}} \left( 1 - \frac{M_{fN}}{M_N} \right)",
            r"M_{Ed} \le M_{fN}: \; V_{Ed} \le V_{w,Rd} + V_{f,Rd}",
            r"U_F = \frac{1}{1.4} \left( \frac{F_{Ed}}{F_{Rd}} + 0.8 \left( \frac{M_{Ed}}{M_{o,Rd}} + \frac{N_{Ed}}{N_{c,Rd}} \right) \right)",
            r"U = \max \left( \frac{M_{Ed}}{M_{o,Rd}}, U_{MV}, U_F, \ldots \right)",
        ],
    },
    "mechanical/A-5206": {
        "group": "aluminium-girders",
        "slug": "a-5206-en-flange-folding",
        "featured_case": "A-5206-V1",
        "guidance": (
            "Use this to choose the web thickness of a deep or curved girder. When a girder bends, its "
            "pressed flange pushes on the web. A web that is too thin folds, and the flange snaps into it."
        ),
        "formulas_latex": [
            r"\lambda_{max} = \frac{k E}{f_{of}} \sqrt{\frac{b_w t_w}{A_{fc}}}",
            r"k = 0.3 \text{ (plastic rotation)}, \; 0.4 \text{ (plastic)}, \; 0.55 \text{ (elastic)}",
            r"\text{curved: } \frac{\lambda_{max}}{\sqrt{1 + \frac{b_w E}{3 r f_{of}}}}",
            r"\text{stiffeners: } \lambda_{max} \left( 1 + \left( \frac{b_w}{a} \right)^2 \right)",
            r"U = \frac{b_w / t_w}{\lambda_{max}}",
        ],
    },
    "mechanical/A-5207": {
        "group": "aluminium-girders",
        "slug": "a-5207-en-corrugated-girder",
        "featured_case": "A-5207-V1",
        "guidance": (
            "Use this for girders with a thin folded web, which need few stiffeners. The flanges take the "
            "whole moment, so size them first, then choose the folds for the shear force."
        ),
        "formulas_latex": [
            r"p = a_0 + a_1 + 2 \sqrt{a_2^2 - d^2}, \quad s = a_0 + a_1 + 2 a_2",
            r"z = \frac{(a_0 + a_2) d}{s}, \quad I_x = t_w \left[ \left( a_0 + \frac{2 a_2}{3} \right) d^2 - s z^2 \right]",
            r"B_x = \frac{p}{s} \frac{E t_w^3}{10.9}, \quad B_z = \frac{E I_x}{p}, \quad \tau_{cr} = \frac{32.4}{t_w h_w^2} \sqrt[4]{B_x B_z^3}",
            r"\lambda_l = 0.35 \frac{a_{max}}{t_w} \sqrt{\frac{f_{o,w}}{E}}, \quad \rho_l = \frac{1.15}{0.9 + \lambda_l} \le 1",
            r"\lambda_g = \sqrt{\frac{f_{o,w}}{\sqrt{3} \tau_{cr}}}, \quad \rho_g = \frac{1.5}{0.5 + \lambda_g^2} \le 1",
            r"\rho_c = \min(\rho_l, \rho_g, \rho_o), \quad V_{Rd} = \rho_c t_w h_w \frac{f_{o,w}}{\sqrt{3} \gamma_{M1}}",
            r"\rho_z = 1 - 0.4 \sqrt{\frac{\sigma_x \gamma_{M1}}{f_{o,f}}}, \quad h_f = h_w + \frac{t_1 + t_2}{2}",
            r"M_{Rd} = \min(b_2 t_2, \chi_{LT} b_1 t_1) h_f \rho_z \frac{f_{o,f}}{\gamma_{M1}}",
            r"U = \max \left( \frac{M_{Ed}}{M_{Rd}}, \frac{V_{Ed}}{V_{Rd}} \right)",
        ],
    },
    "mechanical/A-5208": {
        "group": "aluminium-girders",
        "slug": "a-5208-is-girder-web",
        "featured_case": "A-5208-V1",
        "guidance": (
            "Use this for deep webs. It first tells you which stiffeners the web needs, then checks bending "
            "and shear together. Shear rules near supports and bending at midspan."
        ),
        "formulas_latex": [
            r"C_1 = \frac{590}{\sqrt{p_q}}, \quad C_2 = \frac{1100}{\sqrt{p_q}}",
            r"\frac{d}{t} \le C_1: \text{ no stiffeners}; \quad \le C_2: \text{ upright}; \quad \text{above: upright and lengthwise}",
            r"\text{no stiffeners: } p_{q,av} = \min \left( 0.85 p_q, \; \frac{5.35 \pi^2 E}{12 (1 - 0.33^2)} \left( \frac{t}{d} \right)^2 \right), \quad E = 68900 \text{ N/mm}^2",
            r"\text{with stiffeners: } p_{q,av} = \min(0.85 p_q, p_{14})",
            r"n = 1.0 \; (f_2 / f_1 = 1), \; 1.41 \; (0), \; 2.0 \; (-1), \text{ straight lines between}",
            r"U = \left( \frac{f_1}{p_1} \right)^n + \left( \frac{f_q}{p_{q,av}} \right)^2",
            r"I_{f,min} = 0.00035 b t^3",
        ],
    },
    "mechanical/A-5301": {
        "group": "aluminium-girders",
        "slug": "a-5301-en-web-stiffeners",
        "featured_case": "A-5301-V1",
        "guidance": (
            "Use this to size the ribs across the web of a girder and the post at its end. A rib must be "
            "stiff enough to stop the folds of the web. The welds between web and flange carry the shear "
            "flow."
        ),
        "formulas_latex": [
            r"I_{min} = \frac{1.5 h_w^3 t_w^3}{a^2} \; \left( \frac{a}{h_w} < \sqrt{2} \right), \quad 0.75 h_w t_w^3 \text{ otherwise}",
            r"N_{st} = V_{Ed} - \frac{\rho_v h_w t_w f_{ow}}{\sqrt{3} \gamma_{M1}} \ge 0",
            r"A_{min} = \frac{4 h_f t_w^2}{e}, \quad e_{min} = 0.1 h_f",
            r"v_w = \frac{V_{Ed}}{h_w} \quad \text{if } V_{Ed} \le \frac{\rho_v h_w t_w f_{ow}}{\sqrt{3} \gamma_{M1}}",
            r"\text{otherwise } v_w = \frac{\eta t_w f_{ow}}{\sqrt{3} \gamma_{M1}}",
            r"U = \frac{\text{needed}}{\text{given}}",
        ],
    },
    "mechanical/A-5302": {
        "group": "aluminium-girders",
        "slug": "a-5302-aa-web-stiffener",
        "featured_case": "A-5302-V1",
        "guidance": (
            "Use this to size the upright stiffeners of a thin web. The stiffener needs stiffness, not "
            "strength. One under a point load needs extra. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\frac{s}{h} \le 0.4: \; I_s = \frac{n_a V h^2}{22400} \cdot \frac{s}{h} \quad \text{(inches, kips)}",
            r"\frac{s}{h} \ge 0.4: \; I_s = \frac{n_a V h^2}{140000} \cdot \frac{h}{s} \quad \text{(inches, kips)}",
            r"I_{req} = I_s, \quad \text{with a point load: } I_s + \frac{P h^2 n_u}{\pi^2 E}",
            r"U = \frac{I_{req}}{I}",
            r"t_s = \frac{b_s}{12}",
        ],
    },
    "mechanical/A-5303": {
        "group": "aluminium-girders",
        "slug": "a-5303-aa-lengthwise-stiffener",
        "featured_case": "A-5303-V1",
        "guidance": (
            "Use this for deep webs that buckle in bending. One stiffener along the web, near the compression "
            "flange, lets the web be about half as thick. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"I_h = 2 \cdot 10^{-6} \alpha f t h^3 \left( \left( 1 + \frac{6 A_h}{h t} \right) \left( \frac{s}{h} \right)^2 + 0.4 \right) \quad \text{(inches, ksi)}",
            r"\alpha = 1 \text{ (both sides) or } 3.5 \text{ (one side)}",
            r"h_s = 0.4 h_c",
            r"U = \frac{I_h}{I}",
        ],
    },
    "mechanical/A-5304": {
        "group": "aluminium-girders",
        "slug": "a-5304-is-web-stiffeners",
        "featured_case": "A-5304-V1",
        "guidance": (
            "Use this to size stiffeners. Closer upright stiffeners must each be stiffer, because the web "
            "between them carries more. The outer leg must not be too thin itself."
        ),
        "formulas_latex": [
            r"I_u = 1.3 \frac{d^3 t^3}{b^2}",
            r"I_l = 4 d t^3",
            r"U = \frac{I_{req}}{I}",
            r"b_{max} = 1.5 d, \quad t_{s,min} = \frac{s}{12}",
            r"e_{max} = 13.5 \frac{t_s^2}{t}",
            r"q = 123 \frac{t^2}{s} \text{ N/mm}",
        ],
    },
    "mechanical/A-5305": {
        "group": "aluminium-girders",
        "slug": "a-5305-sp-webs-flanges",
        "featured_case": "A-5305-V1",
        "guidance": (
            "Use this for the plates of a member by the Russian code. For a beam it checks one web panel "
            "between stiffeners. For a column it compares the plate with the largest slenderness allowed, "
            "which grows with the slenderness of the column."
        ),
        "formulas_latex": [
            r"\lambda_p = \frac{h}{t} \sqrt{\frac{R}{E}}",
            r"\lambda_u = 75 \left( 1 - \frac{95 R}{E} \right) \sqrt{\frac{R}{E}} \text{ (welded, extruded)}, \quad 115 \left( 1 - \frac{123 R}{E} \right) \sqrt{\frac{R}{E}} \text{ (bolted)}",
            r"\sigma_{cr} = \frac{30 R}{\lambda_p^2}",
            r"\tau_{cr} = 10.3 \left( 1 + \frac{0.76}{\mu^2} \right) \frac{R_s E}{R} \left( \frac{t}{d} \right)^2",
            r"\vartheta = 1 - \frac{11 \left( \sigma_i/R - 0.7 \right)^2}{1 + 507 R/E} \quad (\sigma_i > 0.7 R), \quad \sigma_i = \sqrt{\frac{4}{9} \sigma^2 + 3 \tau^2}",
            r"U = \frac{1}{\vartheta \gamma_c} \sqrt{\left( \frac{\sigma}{\sigma_{cr}} \right)^2 + \left( \frac{\tau}{\tau_{cr}} \right)^2} \text{ (beam)}",
            r"b_r = \frac{h}{30} + 40 \text{ mm}, \quad t_r = \frac{b_r}{12}, \quad I_r = 3 h t^3",
            r"\lambda_u = \begin{cases} \frac{c_1}{\sqrt{E/R + 507}} & \lambda_r \le 1 \\ c_5 & \lambda_r \ge 5 \end{cases} \text{ (column, linear between)}",
            r"k_\sigma = \sqrt{\frac{R \varphi}{\sigma_N}}, \quad 1 \le k_\sigma \le 1.5, \quad k_\sigma \lambda_u \le 5.3 \text{ (web)},\ 1.3 \text{ (flange)}",
            r"U = \frac{\lambda_p}{\lambda_u}, \quad t_{min} = \frac{h}{\lambda_u} \sqrt{\frac{R}{E}} \text{ (column)}",
        ],
    },
    "mechanical/A-6001": {
        "group": "aluminium-joints",
        "slug": "a-6001-gb-bolts-rivets",
        "featured_case": "A-6001-V1",
        "guidance": (
            "Use this for bolts and rivets in windows, curtain walls, roofs and light aluminium frames. "
            "Bearing on the soft aluminium decides more often than the bolt itself. Take the strengths from "
            "tables 4.3.5-1 and 4.3.5-2 of the code."
        ),
        "formulas_latex": [
            r"N_{vb} = n_v \frac{\pi d_s^2}{4} f_{vb}, \quad d_s = d \text{ (shank)}, \; d_e \text{ (thread)}, \; d_0 \text{ (rivet)}",
            r"N_{cb} = d \, t_s f_{cb}, \quad N_R = \min(N_{vb}, N_{cb})",
            r"N_{tb} = \frac{\pi d_e^2}{4} f_{tb}",
            r"U_{vt} = \sqrt{\left( \frac{N_v}{N_{vb}} \right)^2 + \left( \frac{N_t}{N_{tb}} \right)^2} \le 1, \quad U_c = \frac{N_v}{N_{cb}} \le 1, \quad N_t \le N_{tpb}",
        ],
    },
    "mechanical/A-6002": {
        "group": "aluminium-joints",
        "slug": "a-6002-gb-bolt-punching",
        "featured_case": "A-6002-V1",
        "guidance": (
            "Use this when a steel or stainless bolt pulls on a thin aluminium flange or sheet. A larger "
            "washer or a thicker plate helps; a stronger bolt does not."
        ),
        "formulas_latex": [
            r"d_m = \frac{s + e}{2}, \text{ or } d_w \text{ with a washer}",
            r"N_{tpb} = 0.8 \pi d_m t_p f_v, \quad U = \frac{N_t}{N_{tpb}}, \quad t_{req} = \frac{N_t}{0.8 \pi d_m f_v}",
        ],
    },
    "mechanical/A-6004": {
        "group": "aluminium-joints",
        "slug": "a-6004-gb-friction-bolts",
        "featured_case": "A-6004-V2",
        "guidance": (
            "Use this where the joint must not slip, such as in splices under changing load. The slip factor "
            "must come from tests on the real surfaces; do not take a value for blasted steel. Below the "
            "head, check punching with mechanical/A-6002."
        ),
        "formulas_latex": [
            r"N_{vb} = 0.8 \, n_f \mu P",
            r"N_{tb} = \min(0.8 P, N_{tpb})",
            r"U = U_v + U_t = \frac{N_v}{N_{vb}} + \frac{N_t}{N_{tb}} \le 1",
        ],
    },
    "mechanical/A-6005": {
        "group": "aluminium-joints",
        "slug": "a-6005-gb-bearing-bolts",
        "featured_case": "A-6005-V2",
        "guidance": (
            "Use this for high-strength bolts that may slip into bearing. The soft aluminium nearly always "
            "gives way before the bolt, so thicker plates help more than a higher bolt class. With tension in "
            "the bolt, bearing is cut by a factor of 1.2."
        ),
        "formulas_latex": [
            r"N_{vb} = n_v \frac{\pi d_s^2}{4} f_{vb}, \quad d_s = d \text{ (shank)}, \; d_e \text{ (thread)}",
            r"N_{cb} = d \, t_s f_{cb}, \quad N_{tb} = \frac{\pi d_e^2}{4} f_{tb}, \quad N_R = \min(N_{vb}, N_{cb})",
            r"U_{vt} = \sqrt{\left( \frac{N_v}{N_{vb}} \right)^2 + \left( \frac{N_t}{N_{tb}} \right)^2} \le 1",
            r"U_c = \frac{c \, N_v}{N_{cb}} \le 1, \quad c = 1.2 \text{ with tension}, \; 1 \text{ without}; \quad N_t \le N_{tpb}",
        ],
    },
    "mechanical/A-6006": {
        "group": "aluminium-joints",
        "slug": "a-6006-gb-long-joints",
        "featured_case": "A-6006-V1",
        "guidance": (
            "Use this after the check of a single bolt or rivet. In a long joint the end bolts take more than "
            "their share, a packing plate lets the bolts bend, and a plate on one side only pulls at them. A "
            "double lap joint avoids the last one."
        ),
        "formulas_latex": [
            r"r_l = \frac{l_1}{d_0}, \quad \beta_l = \begin{cases} 1 & r_l \le 15 \\ 1.1 - \frac{r_l}{150} \ge 0.7 & r_l > 15 \end{cases}",
            r"\beta_p = \frac{9 d_f}{8 d_f + 3 t_p} \text{ for } t_p > \frac{d_f}{3}, \quad d_f = d \text{ or } d_0",
            r"N_{Rr} = \beta_l \beta_p N_R",
            r"n_{req} = \left\lceil \frac{k_1 N}{N_{Rr}} \right\rceil \ge 2, \quad k_1 = 1.1 \text{ on one side}, \; 1 \text{ otherwise}",
            r"U = \frac{k_1 N}{n N_{Rr}}, \quad r_g = \frac{t_g}{d_f} \le 4.5",
        ],
    },
    "mechanical/A-6007": {
        "group": "aluminium-joints",
        "slug": "a-6007-gb-bolt-spacing",
        "featured_case": "A-6007-V1",
        "guidance": (
            "Use this to lay out the holes. Holes that are too close tear out; holes that are too far apart "
            "let water in between the plates and let thin sheets buckle. Enter your own distances to have "
            "them checked."
        ),
        "formulas_latex": [
            r"s_{min} = 2.5 d_0, \quad e_{1min} = 2 d_0, \quad e_{2min} = 1.5 d_0",
            r"s_0 = \min(14 t, 200 \text{ mm}), \quad s_{2max} = s_0",
            r"s_{1max} = s_0 \text{ (compression)}, \; m s_0 \text{ (tension)}",
            r"m = 1 \text{ (outer row)}, \; 2 \text{ (inner row)}, \; \text{each times } 1.5 \text{ if sheltered}",
            r"e_{max} = \begin{cases} 4 t + 40 \text{ mm} & \text{exposed} \\ \max(12 t, 150 \text{ mm}) & \text{sheltered} \end{cases}",
        ],
    },
    "mechanical/A-6008": {
        "group": "aluminium-joints",
        "slug": "a-6008-gb-joint-sizes",
        "featured_case": "A-6008-V1",
        "guidance": (
            "Use this to check the drawing before the strength checks. Aluminium takes the heat out of a weld "
            "fast, so a small fillet on a thick plate does not fuse well. That is why the least leg grows "
            "with the plate."
        ),
        "formulas_latex": [
            r"h_{fmin} = \max(0.7 t_{min}, 3 \text{ mm})",
            r"t_d = \frac{d}{4}, \quad d_{max} = 4 t_{min}",
            r"l_{wmin} = 8 h_f, \quad l_{wmax} = 70 h_f \text{ for an uneven force}",
        ],
    },
    "mechanical/A-6101": {
        "group": "aluminium-joints",
        "slug": "a-6101-en-bolts-rivets",
        "featured_case": "A-6101-V1",
        "guidance": (
            "Use this for one fastener of a joint, the one with the largest force. In aluminium the plate "
            "mostly gives way before a steel bolt does, so end distance and thickness count most. Isolate "
            "steel bolts against corrosion."
        ),
        "formulas_latex": [
            r"F_{v,Rd} = \frac{n_v \alpha_v f_{ub} A_i}{\gamma_{M2}}, \quad A_i = A_s \text{ (thread)}, \; \frac{\pi d^2}{4} \text{ (shank)}, \; \frac{\pi d_0^2}{4} \text{ (rivet)}",
            r"\alpha_v = 0.6 \text{ (4.6, 5.6, 8.8, any shank, rivet)}, \; 0.5 \text{ (others)}",
            r"F_{b,Rd} = \frac{k_1 \alpha_b f_u d (t - d_c / 2)}{\gamma_{M2}}",
            r"\alpha_b = \min \left( \frac{e_1}{3 d_0}, \frac{p_1}{3 d_0} - \frac{1}{4}, \frac{f_{ub}}{f_u}, 1 \right), \; \le 0.66 \text{ (slots)}",
            r"k_1 = \min \left( \frac{2.8 e_2}{d_0} - 1.7, \frac{1.4 p_2}{d_0} - 1.7, 2.5 \right)",
            r"\begin{aligned} F_{t,Rd} &= \frac{k_2 f_{ub} A_i}{\gamma_{M2}}, \quad k_2 = 0.9, \; 0.63 \text{ (countersunk)}, \\ & \quad 0.5 \text{ (aluminium)}, \; 0.6 \text{ (rivet)} \end{aligned}",
            r"B_{p,Rd} = \frac{0.6 \pi d_m t_p f_u}{\gamma_{M2}}, \quad U_{vt} = \frac{F_v}{F_{v,Rd}} + \frac{F_t}{1.4 F_{t,Rd}} \le 1",
            r"\begin{aligned} & \text{shear} \times 0.7 \text{ (countersunk; wide holes)}, \\ & \text{bearing} \times 0.8 \text{ (oversize, short slot)}, \; \times 0.65 \text{ (long)} \end{aligned}",
            r"\text{cut threads: } \times 0.85 \text{ on tension and on shear in the thread}",
        ],
    },
    "mechanical/A-6103": {
        "group": "aluminium-joints",
        "slug": "a-6103-en-hole-spacing",
        "featured_case": "A-6103-V1",
        "guidance": (
            "Use this to lay out the holes. The smallest distances leave little bearing strength, so take "
            "more where you can. The largest distances keep water out of the gap between the plates."
        ),
        "formulas_latex": [
            r"e_{1,min} = e_{2,min} = 1.2 d_0, \quad p_{1,min} = 2.2 d_0, \quad p_{2,min} = 2.4 d_0",
            r"\text{staggered: } p_{1,min} = 2.4 d_0, \quad p_{2,min} = 1.2 d_0",
            r"e_{max} = \begin{cases} 4 t + 40 \text{ mm} & \text{exposed} \\ \max(12 t, 150 \text{ mm}) & \text{protected} \end{cases}",
            r"\text{compression: } p_{1,max} = p_{2,max} = \min(14 t, 200 \text{ mm})",
            r"\text{tension: } p_{1,max} = \min(14 t, 200 \text{ mm}) \text{ (outer)}, \; \min(28 t, 400 \text{ mm}) \text{ (inner)}",
            r"\text{tension, protected: } p_{1,max} \times 1.5",
            r"U = \max \left( \frac{\text{minimum}}{\text{value}}, \frac{\text{value}}{\text{maximum}} \right)",
        ],
    },
    "mechanical/A-6104": {
        "group": "aluminium-joints",
        "slug": "a-6104-en-rivet-joint",
        "featured_case": "A-6104-V1",
        "guidance": (
            "Use this to find how many rivets a joint needs and whether the package of plates is thin enough "
            "to rivet. A driven rivet fills its hole, so the hole diameter counts in shear."
        ),
        "formulas_latex": [
            r"F_{v,Rd} = \frac{0.6 n_v f_{ur}}{\gamma_{M2}} \frac{\pi d_0^2}{4} \quad \text{(countersunk: } \times 0.7 \text{)}",
            r"F_{b,Rd} = \frac{k_1 \alpha_b f_u d \left( t - \frac{d_c}{2} \right)}{\gamma_{M2}}",
            r"\alpha_b = \min \left( \frac{e_1}{3 d_0}, \frac{p_1}{3 d_0} - \frac{1}{4}, \frac{f_{ur}}{f_u}, 1 \right)",
            r"k_1 = \min \left( 2.8 \frac{e_2}{d_0} - 1.7, 1.4 \frac{p_2}{d_0} - 1.7, 2.5 \right)",
            r"F_{Rd} = \min(F_{v,Rd}, F_{b,Rd})",
            r"n_{req} = \frac{F_{Ed}}{F_{Rd}} \text{ rounded up; single lap: at least } 2",
            r"l_g \le 4.5 d \text{ (hammer)}, \; 6.5 d \text{ (press)}",
            r"U = \frac{F_{Ed}}{n F_{Rd}}",
        ],
    },
    "mechanical/A-6105": {
        "group": "aluminium-joints",
        "slug": "a-6105-en-friction-grip",
        "featured_case": "A-6105-V1",
        "guidance": (
            "Use this for joints that must not move, such as splices with changing loads. The bolts clamp the "
            "plates and friction carries the force. Only blasted, clean faces reach these slip factors."
        ),
        "formulas_latex": [
            r"F_{p,C} = 0.7 f_{ub} A_s",
            r"F_{s,Rd} = \frac{n_f \mu (F_{p,C} - 0.8 F_t)}{\gamma}",
            r"\mu = 0.27, \; 0.33, \; 0.37, \; 0.40 \quad \text{for } \Sigma t \ge 12, \; 18, \; 24, \; 30 \text{ mm}",
            r"\gamma = 1.25 \text{ (ultimate)}, \; 1.10 \text{ (service)}",
            r"U = \frac{F_v}{F_{s,Rd}}",
        ],
    },
    "mechanical/A-6106": {
        "group": "aluminium-joints",
        "slug": "a-6106-en-block-tearing",
        "featured_case": "A-6106-V1",
        "guidance": (
            "Use this for short bolted ends of thin parts, such as angle ties and coped beams. The metal "
            "tears across the last bolts and shears along the lines of bolts at once. One more bolt in line, "
            "or more spacing, helps."
        ),
        "formulas_latex": [
            r"A_{nt} = (L_t - n_t d_0) t, \quad A_{nv} = m (L_v - (n_1 - 0.5) d_0) t",
            r"V_t = \frac{k f_u A_{nt}}{\gamma_{M2}}, \quad k = 1 \text{ (concentric)}, \; 0.5 \text{ (eccentric)}",
            r"V_v = \frac{f_o A_{nv}}{\sqrt{3} \gamma_{M1}}",
            r"V_{eff,Rd} = V_t + V_v, \quad U = \frac{V_{Ed}}{V_{eff,Rd}}",
        ],
    },
    "mechanical/A-6107": {
        "group": "aluminium-joints",
        "slug": "a-6107-en-long-packed-joints",
        "featured_case": "A-6107-V1",
        "guidance": (
            "Use this after the check of a single bolt. In a long joint the end bolts take more than their "
            "share. Packing plates bend the bolts, and a single lap with one row tilts."
        ),
        "formulas_latex": [
            r"0.75 \le \beta_{Lf} = 1 - \frac{L_j - 15 d}{200 d} \le 1",
            r"\beta_p = \frac{9 d}{8 d + 3 t_p} \; \left( t_p > \frac{d}{3} \right), \quad \text{otherwise } 1",
            r"F_{v,red} = \beta_{Lf} \beta_p F_{v,Rd}",
            r"\text{single lap, one row: } F_b \le F_{b,1} = \frac{1.5 f_u d t}{\gamma_{M2}}",
            r"F_{Rd} = n \min(F_{v,red}, F_b), \quad U = \frac{F_{Ed}}{F_{Rd}}",
        ],
    },
    "mechanical/A-6108": {
        "group": "aluminium-joints",
        "slug": "a-6108-en-pin-connections",
        "featured_case": "A-6108-V1",
        "guidance": (
            "Use this for hinges and lugs. The pin bends between the plates, so keep the gaps small. A pin "
            "that must come out again needs a lower stress, or it seizes in the hole."
        ),
        "formulas_latex": [
            r"F_{v,Rd} = \frac{0.6 A f_{up}}{\gamma_{Mp}}, \quad A = \frac{\pi d^2}{4}",
            r"F_{b,Rd} = \frac{1.5 t d f_{min}}{\gamma_{M1}}, \quad t = \min(t_1, 2 t_2), \; f_{min} = \min(f_o, f_{op})",
            r"M_{Rd} = \frac{1.5 W f_{op}}{\gamma_{M1}}, \quad W = \frac{\pi d^3}{32}",
            r"M_{Ed} = \frac{F_{Ed} (2 t_2 + 4 e + t_1)}{8}, \quad U_{MV} = \left( \frac{M_{Ed}}{M_{Rd}} \right)^2 + \left( \frac{F_{Ed}}{2 F_{v,Rd}} \right)^2 \le 1",
            r"a_{min} = \frac{F_{Ed} \gamma_{M1}}{2 t f_o} + \frac{2 d_0}{3}, \quad c_{min} = \frac{F_{Ed} \gamma_{M1}}{2 t f_o} + \frac{d_0}{3}",
            r"U_{ser}: \; F_{ser} \gamma_{M6} \le 0.6 t d f_{min}, \quad M_{ser} \gamma_{M6} \le 0.8 W f_{op}",
            r"\sigma_h = 0.591 \sqrt{\frac{E_m F_{ser} (d_0 - d)}{d^2 t}} \le \frac{2.5 f_{min}}{\gamma_{M6}}",
            r"E_m = \frac{2 E_p E}{E_p + E}",
        ],
    },
    "mechanical/A-6109": {
        "group": "aluminium-joints",
        "slug": "a-6109-en-prying-force",
        "featured_case": "A-6109-V1",
        "guidance": (
            "Use this for end plates and flanges pulled by a web. A thin plate bends and levers on its edge, "
            "so the bolts carry more than the outside force. A thicker plate removes the extra force."
        ),
        "formulas_latex": [
            r"n = \min(e, 1.25 m)",
            r"M_w = \frac{t_f^2 l_{eff} \rho_o f_o}{4 \gamma_{M1}}, \quad M_b = \frac{t_f^2 (l_{eff} - d_0 n_b / 2) f_o}{4 \gamma_{M1}}",
            r"Q = \max \left( 0, \frac{F_{Ed} m - 2 M_w}{n} \right)",
            r"F_t = \frac{F_{Ed} + Q}{n_b}",
            r"F_1 = \frac{2 (M_w + M_b)}{m}, \quad F_0 = \frac{2 M_w}{m}",
            r"t_0 = t_f \sqrt{\frac{F_{Ed}}{F_0}}",
            r"U = \max \left( \frac{F_{Ed}}{F_1}, \frac{F_t}{F_{t,Rd}} \right)",
        ],
    },
    "mechanical/A-6110": {
        "group": "aluminium-joints",
        "slug": "a-6110-en-t-stub",
        "featured_case": "A-6110-V1",
        "guidance": (
            "Use this for bolted end plates in tension. A thin plate bends and its edges press on the "
            "support, which adds force to the bolts. A weld at the web softens the plate where it bends most."
        ),
        "formulas_latex": [
            r"n = \min(e, 1.25 m)",
            r"\frac{f_u}{k} = f_o \left( 1 + \psi \frac{f_u - f_o}{f_o} \right), \quad \psi = \frac{\varepsilon_u - 1.5 \varepsilon_o}{1.5 (\varepsilon_u - \varepsilon_o)}, \; \varepsilon_o = \frac{f_o}{E}",
            r"\text{one inner row: } l_{eff,2} = 4 m + 1.25 e, \quad l_{eff,1} = \min(2 \pi m, l_{eff,2})",
            r"M_w = \frac{t_f^2 l_{eff} \rho_u (f_u / k)}{4 \gamma_{M1}}, \quad M_b = \frac{t_f^2 (l_{eff,1} - d_0) (f_u / k)}{4 \gamma_{M1}}",
            r"F_1 = \frac{2 (M_w + M_b)}{m}, \quad \text{without prying } \frac{2 M_w}{m}",
            r"F_{2a} = \frac{2 M_w + n n_b B_o}{m + n}, \quad B_o = \frac{0.9 f_{yb} A_s}{\gamma_{M2}}",
            r"F_{2b} = \frac{2 M_o + n n_b B_u}{m + n}, \quad M_o = \frac{t_f^2 l_{eff,2} \rho_o f_o}{4 \gamma_{M1}}",
            r"F_3 = n_b B_u, \quad F_{Rd} = \min(F_1, F_{2a}, F_{2b}, F_3)",
            r"Q = \frac{2 M_b}{n} \text{ (mode 1)}, \; n_b B - F_{Rd} \text{ (mode 2)}, \; 0 \text{ (mode 3)}",
        ],
    },
    "mechanical/A-6201": {
        "group": "aluminium-joints",
        "slug": "a-6201-aa-fastener",
        "featured_case": "A-6201-V1",
        "guidance": (
            "Use this for a group of rivets or bolts that share the load evenly. Thin plates fail in bearing, "
            "thick ones let the fastener shear off. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_s = \frac{F_{su}}{1.2 n_u}, \quad P_s = F_s m \frac{\pi D_s^2}{4}",
            r"F_b = \min \left( \frac{F_{by}}{n_y}, \frac{F_{bu}}{1.2 n_u} \right) \min \left( 1, \frac{e}{2 D} \right), \quad P_b = F_b D_e \left( t - \frac{c}{2} \right)",
            r"\text{rivets: } D_s = D_e = D_h \le 1.04 D \text{ (cold)}, \; 1.07 D \text{ (hot)}; \quad \text{bolts: } D_e = D, \; D_s = D \text{ or } D_r",
            r"G > 4.5 D: \; g = 0.5 + \frac{G}{9 D}, \text{ otherwise } g = 1",
            r"P_1 = \frac{\min(P_s, P_b)}{g}, \quad P_a = N P_1",
            r"s_{min} = 2.5 D \text{ (bolts)}, \; 3 D \text{ (rivets)}",
        ],
    },
    "mechanical/A-6202": {
        "group": "aluminium-joints",
        "slug": "a-6202-aa-net-section",
        "featured_case": "A-6202-V1",
        "guidance": (
            "Use this for plates with rows of holes that are offset. A zigzag line crosses more holes but is "
            "also longer. Try every line that could tear. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"D_n = D_h \text{ (drilled)}, \; D_h + 0.79 \text{ mm (punched)}",
            r"w_1 = w - n D_n",
            r"w_2 = w - \sum D_n + \sum \frac{s^2}{4 g}",
            r"w_n = \min(w_1, w_2), \quad A_n = w_n t",
        ],
    },
    "mechanical/A-6203": {
        "group": "aluminium-joints",
        "slug": "a-6203-aa-hollow-rivet",
        "featured_case": "A-6203-V1",
        "guidance": (
            "Use this for semi-tubular rivets that are set in one stroke. Look at the length of the solid "
            "part first, because the hollow end must stay clear of the shear plane."
        ),
        "formulas_latex": [
            r"c \ge c_{min} = 0.25 d",
            r"P_s = F_s \frac{\pi d^2}{4} m",
            r"P_b = k_e F_{br} d t, \quad k_e = \frac{e}{2 d} \le 1, \quad e \ge 1.5 d",
            r"P_a = n \min(P_s, P_b)",
            r"U = \frac{P}{P_a}",
        ],
    },
    "mechanical/A-6204": {
        "group": "aluminium-joints",
        "slug": "a-6204-adm-bolted-joint",
        "featured_case": "A-6204-V1",
        "guidance": (
            "Use this for a bolted lap joint by the US manual. It gives the bolt strength, the bearing at "
            "the holes and the tearing out of a whole block of the plate. Work out the block areas from the "
            "drawing."
        ),
        "formulas_latex": [
            r"R_1 = \frac{n n_s A_b F_{sb}}{2.34} \text{ (ASD)}, \quad 0.65 n n_s A_b F_{sb} \text{ (LRFD)}",
            r"R_2 = \frac{2 n D t F_{tu}}{1.95} \text{ (ASD)}, \quad 0.75 \cdot 2 n D t F_{tu} \text{ (LRFD)}, \quad d_e \ge 2 D",
            r"A_v = \frac{A_{gv} + A_{nv}}{2}",
            r"R_3 = \frac{0.6 F_{tu} A_v + F_{tu} A_{nt} / k_t}{1.95} \text{ (ASD)}, \quad 0.75 (\ldots) \text{ (LRFD)}",
            r"R_a = \min(R_1, R_2, R_3), \quad r_a = \frac{\min(R_1, R_2)}{n}",
            r"U = \frac{P}{R_a}",
        ],
    },
    "mechanical/A-6205": {
        "group": "aluminium-joints",
        "slug": "a-6205-adm-screw-shear",
        "featured_case": "A-6205-V1",
        "guidance": (
            "Use this for tapping screws that join two sheets or a sheet to a profile. When the part away "
            "from the head is thin, the screw tilts and its thread tears out. Two diameters of edge distance "
            "give the full bearing strength."
        ),
        "formulas_latex": [
            r"R_b = \min \left( \min(d_{e1}, 2D)\, t F_{tu1},\ \min(d_{e2}, 2D)\, t_2 F_{tu2} \right), \quad t = t_1 - \frac{h_c}{2} \text{ (countersunk)}",
            r"R_t = 4.2 \sqrt{t_2^3 D}\, F_{tu2} \quad (t_2 \le t_1)",
            r"R_s = \frac{A_r F_{su}}{1.25}, \quad F_{su} = 285 \text{ or } 255 \text{ MPa}",
            r"R_n = \min(R_b,\ R_t,\ R_s)",
            r"V_a = \frac{R_n}{3.0} \text{ (ASD)}, \quad 0.50\, R_n \text{ (LRFD)}",
            r"T_s = \frac{A_r F_{tu}}{1.25 \cdot 3.0}, \quad F_{tu} = 470 \text{ or } 430 \text{ MPa}",
            r"T_o = \frac{(0.27 + 1.45 r) D (r D) F_{ty1}}{3.0}, \quad r = \min \left( \frac{t_1}{D}, 1.1 \right), \quad 1.5 < t_1 < 5 \text{ mm}",
            r"U = \frac{V_r}{V_a}",
        ],
    },
    "mechanical/A-6206": {
        "group": "aluminium-joints",
        "slug": "a-6206-screw-chase-pull-out",
        "featured_case": "A-6206-V1",
        "guidance": (
            "Use this for the screws that hold a pressure plate or retainer in the open groove of a curtain "
            "wall profile. The wind suction on the glass pulls them out. Only thread that is full and inside "
            "the groove counts, so take off the chamfer and the point."
        ),
        "formulas_latex": [
            r"L_e = L_s - c - p, \quad p = 1.27,\ 6.35 \text{ or } 5.715 \text{ mm}",
            r"w_c = w_i + h_r",
            r"R_n = 13.548 \text{ mm}^2 \cdot \frac{L_e F_{tu}}{w_c} \left( \frac{14}{n} \right)^2",
            r"R_a = \frac{R_n}{\Omega}",
            r"L_{req} = \frac{T \Omega L_e}{R_n}",
        ],
    },
    "mechanical/A-6207": {
        "group": "aluminium-joints",
        "slug": "a-6207-screw-slot-end",
        "featured_case": "A-6207-V2",
        "guidance": (
            "Use this for screws that go into the end of a profile, along its length. Transoms and window "
            "frames are often joined this way. For a screw across the open groove of a pressure plate use "
            "A-6206."
        ),
        "formulas_latex": [
            r"P = 0.29 D L F_{tu}",
            r"R_1 = \frac{P}{\Omega}, \quad R_a = n R_1",
            r"r = \frac{L}{D}",
            r"U = \frac{T}{R_a}, \quad L_{req} = U L",
        ],
    },
    "mechanical/A-6208": {
        "group": "aluminium-joints",
        "slug": "a-6208-aa-pin-bearing",
        "featured_case": "A-6208-V1",
        "guidance": (
            "Use this for pins, rollers and milled surfaces that press on aluminium. The values are lower "
            "than for bolts, because the parts may move. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_1 = \frac{F_{by}}{1.5 n_y}",
            r"F_2 = \frac{F_{bu}}{1.8 n_u}",
            r"F = \min(F_1, F_2)",
            r"P_a = F A_b",
            r"U = \frac{P}{P_a}",
        ],
    },
    "mechanical/A-6301": {
        "group": "aluminium-joints",
        "slug": "a-6301-is-bolts",
        "featured_case": "A-6301-V1",
        "guidance": (
            "Use this for bolts and solid rivets that share a load evenly. Thin plates fail in bearing. Long "
            "bolts and packing plates bend the shank, so more bolts are needed."
        ),
        "formulas_latex": [
            r"P_s = m k p_s \frac{\pi d^2}{4}, \quad m = 1 \text{ or } 2 \text{ planes}, \; k = 0.9 \text{ with play}",
            r"P_b = p_b k_i k_e d \left( t - \frac{c}{2} \right), \quad k_i = 1.1 \text{ for the inner plate, else } 1",
            r"\text{outer plates: } P_b \le p_b k_e d m t_1",
            r"k_e = \frac{e}{2 d} \le 1; \quad \text{sheared edge: } \frac{e}{2 d + 3 \text{ mm}}",
            r"k_g = 1 + 0.01 \frac{g - 4 d}{1.5 \text{ mm}}, \quad g \le 5 d",
            r"k_p = 1 + 0.02 \frac{p - 6 \text{ mm}}{1.5 \text{ mm}}",
            r"n_{req} = \max \left( \frac{V k_g k_p}{P_s}, \frac{V k_g}{P_b} \right)",
            r"P_t = p_t A_r, \text{ countersunk } \tfrac{2}{3} \text{ of it}",
            r"s_{min} = 2.5 d",
        ],
    },
    "mechanical/A-6302": {
        "group": "aluminium-joints",
        "slug": "a-6302-is-hole-layout",
        "featured_case": "A-6302-V1",
        "guidance": (
            "Use this to lay out holes. Fasteners too close together or to the edge tear the plate. Those too "
            "far apart let the plates open and water get in."
        ),
        "formulas_latex": [
            r"\Delta = 0.13 \text{ mm (close-fitting bolts)}",
            r"\Delta = 0.4 \text{ mm } (d < 12 \text{ mm}) \text{ or } 0.8 \text{ mm (other bolts, aluminium rivets)}",
            r"\Delta = 0.8 \text{ mm } (d < 12 \text{ mm}) \text{ or } 1.6 \text{ mm (steel rivets)}",
            r"s_{min} = 2.5 d",
            r"\text{tension: } s_{max} = \min(16 t, 200 \text{ mm}); \quad \text{compression, shear: } \min(8 t, 200 \text{ mm})",
            r"s_e = \min(8 t, 100 \text{ mm}); \quad \text{staggered: both limits } 1.5 \text{ times}",
            r"\text{never above } \min(32 t, 300 \text{ mm}) \text{ in tension or } \min(20 t, 300 \text{ mm}) \text{ in compression}",
            r"e_{min} = 1.5 d, \quad e_2 = 2 d, \text{ sheared edges } 3 \text{ mm more}",
        ],
    },
    "mechanical/A-6303": {
        "group": "aluminium-joints",
        "slug": "a-6303-sp-bolts",
        "featured_case": "A-6303-V1",
        "guidance": (
            "Use this for a bolted or riveted joint by the Russian code. Each fastener can fail in shear, or "
            "the hole can give way. Friction bolts do neither: they press the parts together so hard that "
            "they do not slip."
        ),
        "formulas_latex": [
            r"N_s = n_s \frac{\pi d^2}{4} R_{bs}",
            r"N_p = d t R_{bp}",
            r"N_{tR} = \frac{\pi d_0^2}{4} R_{bt} \text{ (bolt)}, \quad 0.4 \pi d^2 R_{rs} \text{ (rivet head)}",
            r"P = R_{bt} A_{bn}, \quad Q_{bh} = \frac{0.8 P \mu}{\gamma_h}, \quad \mu = 0.45,\ 0.40,\ 0.15",
            r"N_1 = \min(N_s, N_p), \quad n_s \gamma_c Q_{bh} \text{ (friction bolts)}",
            r"N_R = \frac{n N_1}{k}, \quad k = 1,\ 1.1 \text{ or } 1.5",
            r"n_{req} = \left\lceil \frac{k N}{N_1} \right\rceil",
            r"U = \max \left( \frac{N}{N_R}, \frac{N_t}{n N_{tR}} \right)",
        ],
    },
    "mechanical/A-6401": {
        "group": "aluminium-joints",
        "slug": "a-6401-gb-butt-weld",
        "featured_case": "A-6401-V1",
        "guidance": (
            "Use this for plates welded edge to edge and for full penetration tee joints. Without run-off "
            "plates both ends of the weld are lost. In T6 alloys the soft zone beside the weld breaks first, "
            "so check mechanical/A-6403 too."
        ),
        "formulas_latex": [
            r"l_w = L \text{ with run-off plates}, \text{ otherwise } L - 2 t",
            r"\sigma = \frac{N}{l_w t} + \frac{6 M}{l_w^2 t}",
            r"\tau = \frac{V}{l_w t}, \text{ or } \frac{1.5 V}{l_w t} \text{ if a moment acts}",
            r"\sigma_v = \sqrt{\sigma^2 + 3 \tau^2}",
            r"U = \max \left( \frac{\sigma}{f_{tw}}, \frac{\tau}{f_{vw}}, \frac{\sigma_v}{f_{tw}} \right), \quad N_R = l_w t f_{tw}",
        ],
    },
    "mechanical/A-6402": {
        "group": "aluminium-joints",
        "slug": "a-6402-gb-fillet-weld",
        "featured_case": "A-6402-V1",
        "guidance": (
            "Use this for lap, tee and corner joints in aluminium. The strength depends on the filler: 5356 "
            "is a little stronger than 4043 in 6061. Check the soft zone beside the weld with "
            "mechanical/A-6403 as well."
        ),
        "formulas_latex": [
            r"h_e = 0.7 h_f, \quad l_w = L - 2 h_f",
            r"\sigma_f = \frac{N}{m h_e l_w}, \quad \tau_f = \frac{V}{m h_e l_w}",
            r"\sigma_c = \sqrt{\left( \frac{\sigma_f}{\beta_f} \right)^2 + \tau_f^2} \le f_{fw}, \quad \beta_f = 1.22, \quad U = \frac{\sigma_c}{f_{fw}}",
            r"V_R = m h_e l_w f_{fw}, \quad N_R = \beta_f V_R, \quad h_{req} = h_f U",
        ],
    },
    "mechanical/A-6403": {
        "group": "aluminium-joints",
        "slug": "a-6403-gb-weld-haz",
        "featured_case": "A-6403-V1",
        "guidance": (
            "Use this after every weld check in aluminium. For T6 alloys this is usually the check that "
            "decides, not the weld. For fillet welds run it twice: at the toe through the plate and on the "
            "leg face."
        ),
        "formulas_latex": [
            r"A_f = m l t \text{ (weld toe)}, \quad A_f = m l h_f \text{ (fusion face)}",
            r"\sigma_{haz} = \frac{N}{A_f} \le f_{u,haz}, \quad \tau_{haz} = \frac{V}{A_f} \le f_{v,haz}",
            r"\sigma_v = \sqrt{\sigma_{haz}^2 + 3 \tau_{haz}^2} \le f_{u,haz}",
            r"U = \max \left( \frac{\sigma_{haz}}{f_{u,haz}}, \frac{\tau_{haz}}{f_{v,haz}}, \frac{\sigma_v}{f_{u,haz}} \right)",
        ],
    },
    "mechanical/A-6405": {
        "group": "aluminium-joints",
        "slug": "a-6405-en-butt-welds",
        "featured_case": "A-6405-V1",
        "guidance": (
            "Use this for plates welded edge to edge. The filler metal decides the strength of the weld, and "
            "the choice also affects cracking and colour. Without run-off plates the weak start and end do "
            "not count."
        ),
        "formulas_latex": [
            r"L_e = L_w - 2 t, \quad L_e = L_w \text{ with run-off plates}",
            r"\sigma_{Ed} = \frac{N_{Ed}}{t_e L_e}, \quad \tau_{Ed} = \frac{V_{Ed}}{t_e L_e}, \quad t_e = t \text{ (full penetration)}",
            r"\sigma_c = \sqrt{\sigma_{Ed}^2 + 3 \tau_{Ed}^2} \le \frac{f_w}{\gamma_{Mw}}",
            r"N_{Rd} = \frac{t_e L_e f_w}{\gamma_{Mw}}, \quad V_{Rd} = \frac{N_{Rd}}{\sqrt{3}}",
            r"U = \frac{\sigma_c \gamma_{Mw}}{f_w}",
        ],
    },
    "mechanical/A-6406": {
        "group": "aluminium-joints",
        "slug": "a-6406-en-fillet-welds",
        "featured_case": "A-6406-V1",
        "guidance": (
            "Use this for tee joints, laps and brackets. Split the force into its parts across and along the "
            "weld. Two welds on both sides of a plate are far better than one, because a single weld bends "
            "open."
        ),
        "formulas_latex": [
            r"L_e = L_w; \quad L_w > 100 a, \text{ uneven: } L_e = \left( 1.2 - \frac{0.2 L_w}{100 a} \right) L_w",
            r"\sigma_\perp = \frac{|F_1 + F_2|}{\sqrt{2} n_w a L_e}, \quad \tau_\perp = \frac{|F_1 - F_2|}{\sqrt{2} n_w a L_e}",
            r"\tau_\parallel = \frac{F_3}{n_w a L_e}",
            r"\sigma_c = \sqrt{\sigma_\perp^2 + 3 (\tau_\perp^2 + \tau_\parallel^2)} \le \frac{f_w}{\gamma_{Mw}}",
            r"U = \frac{\sigma_c \gamma_{Mw}}{f_w}, \quad a_{req} = U a",
        ],
    },
    "mechanical/A-6407": {
        "group": "aluminium-joints",
        "slug": "a-6407-en-weld-haz",
        "featured_case": "A-6407-V1",
        "guidance": (
            "Use this after the check of the weld itself. In heat-treated alloys the strip beside the weld is "
            "often weaker than the weld, so a bigger weld does not help. A thicker plate, or a weld at a "
            "place with less force, does."
        ),
        "formulas_latex": [
            r"A_f = m L t \text{ (toe)}, \; m L g \text{ (fusion boundary)}, \; m L t_e \text{ (partial butt weld)}",
            r"\sigma_{haz} = \frac{N_{Ed}}{A_f}, \quad \tau_{haz} = \frac{V_{Ed}}{A_f}",
            r"\sigma_c = \sqrt{\sigma_{haz}^2 + 3 \tau_{haz}^2} \le \frac{f_{u,haz}}{\gamma_{Mw}}",
            r"N_{Rd} = \frac{A_f f_{u,haz}}{\gamma_{Mw}}, \quad V_{Rd} = \frac{N_{Rd}}{\sqrt{3}}",
            r"U = \frac{\sigma_c \gamma_{Mw}}{f_{u,haz}}",
        ],
    },
    "mechanical/A-6408": {
        "group": "aluminium-joints",
        "slug": "a-6408-aa-welds",
        "featured_case": "A-6408-V1",
        "guidance": (
            "Use this for fillet and butt welds. A weld can fail in the filler or in the softened metal "
            "beside it, so enter the strengths of both. This is an old edition: use it to check existing "
            "structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"\text{fillet: } F_1 = \frac{F_{sf}}{1.2 n_u}, \; F_2 = \frac{\sqrt{2} F_{suw}}{1.2 n_u}, \; F = \min(F_1, F_2), \; h_e = \frac{a}{\sqrt{2}}",
            r"\text{butt: } F_3 = \frac{0.9 F_{tuw}}{n_u}, \; F_4 = \frac{F_{tyw}}{n_y}, \; F = \min(F_3, F_4), \; h_e = a",
            r"q_a = F h_e, \quad P_a = F h_e L",
            r"U = \frac{P}{P_a}",
        ],
    },
    "mechanical/A-6409": {
        "group": "aluminium-joints",
        "slug": "a-6409-adm-welds",
        "featured_case": "A-6409-V4",
        "guidance": (
            "Use this for the size of a weld. The metal beside an aluminium weld is soft, so it often fails "
            "before the weld metal does. Take both strengths for the welded state."
        ),
        "formulas_latex": [
            r"R_B = F_{tuw} S_w L_{we}, \quad R_W = F_{tux} S_w L_{we} \text{ (complete groove, normal)}",
            r"R_B = F_{tuw} S_w L_{we}, \quad R_W = 0.6 F_{tux} S_w L_{we} \text{ (partial groove, normal)}",
            r"R_B = 0.6 F_{tuw} S_w L_{we}, \quad R_W = 0.6 F_{tux} S_w L_{we} \text{ (groove, shear)}",
            r"R_B = 0.6 F_{tuw} S_w L_{we}, \quad R_W = 0.6 \cdot 0.85 F_{tux} S_{we} L_{we}, \quad S_{we} = \frac{S_w}{\sqrt{2}} \text{ (fillet; } R_W \text{ times 1.36 if transverse)}",
            r"R_B = 0.6 F_{tuw} A_p, \quad R_W = 0.6 F_{tux} A_p \text{ (plug)}",
            r"R_B = \frac{c \pi}{4} F_{tuw} D^2, \quad R_W = \frac{c \pi}{4} F_{tux} (D - 1.191 p)^2, \quad c = 1 \text{ or } 0.6 \text{ (stud)}",
            r"S_w \le \frac{L_{we}}{4}, \quad L_{we} \le 100 S_w \text{ (fillet)}",
            r"S_{min} = \begin{cases} 3 & t \le 6 \\ 5 & t \le 13 \\ 6 & t \le 20 \\ 8 & t > 20 \text{ mm} \end{cases}",
            r"R_n = \min(R_B, R_W)",
            r"R_a = \frac{R_n}{1.95} \text{ (ASD)}, \quad 0.75\, R_n \text{ (LRFD)}",
            r"U = \frac{R_r}{R_a}",
        ],
    },
    "mechanical/A-6410": {
        "group": "aluminium-joints",
        "slug": "a-6410-is-welds",
        "featured_case": "A-6410-V1",
        "guidance": (
            "Use this for full penetration butt welds and for fillet welds. The soft metal beside a fillet "
            "weld can fail before the weld, so both are checked."
        ),
        "formulas_latex": [
            r"\text{butt: } L_e = L \text{ with run-off plates, otherwise } L - 2 w; \quad a = t",
            r"\text{fillet: } L_e = L - 2 n z; \quad a = 0.7 z",
            r"P_w = p_w a L_e",
            r"\text{fillet: } P_h = p_h \cdot 1.1 z L_e",
            r"P = P_w \text{ (butt) or } \min(P_w, P_h) \text{ (fillet)}, \quad U = \frac{F}{P}",
        ],
    },
    "mechanical/A-6411": {
        "group": "aluminium-joints",
        "slug": "a-6411-sp-welds",
        "featured_case": "A-6411-V3",
        "guidance": (
            "Use this for welds by the Russian code. The start and the end of each weld do not count, so "
            "short welds lose much of their strength. Check the soft metal beside the weld as well."
        ),
        "formulas_latex": [
            r"l_w = l - 3 k_f, \quad l_w = l \text{ (run-off tabs)}",
            r"t_w = k_f \text{ (butt)}, \quad 0.9 k_f \text{ or } 0.7 k_f \text{ (fillet)}",
            r"\sigma_1 = \frac{N}{n t_w l_w} + \sigma_b, \quad \tau = \frac{Q}{n t_w l_w}",
            r"\sigma_w = \frac{\sigma_1}{2} + \sqrt{\frac{\sigma_1^2}{4} + \tau^2} \text{ (butt)}, \quad \sqrt{\sigma_1^2 + \tau^2} \text{ (fillet)}",
            r"N_R = n t_w l_w R_w \gamma_c",
            r"U = \frac{\sigma_w}{R_w \gamma_c}",
        ],
    },
    "mechanical/A-6412": {
        "group": "aluminium-joints",
        "slug": "a-6412-en-fillet-size",
        "featured_case": "A-6412-V1",
        "guidance": (
            "Use this to choose the leg of a fillet weld at a T-joint. Without forces it makes the weld as "
            "strong as the softened plate next to it, which is all the joint can use."
        ),
        "formulas_latex": [
            r"\text{without forces: } n_u = \frac{t f_{u,haz}}{\gamma_{Mw}} \text{ (across) or } v_u = \frac{t f_{u,haz}}{\sqrt{3} \gamma_{Mw}} \text{ (along)}",
            r"a_w = \frac{\sqrt{2 n_u^2 + 3 v_u^2} \, \gamma_{Mw}}{m f_w}, \quad m = 2 \text{ or } 1 \text{ welds}",
            r"g_h = \frac{\sqrt{n_u^2 + 3 v_u^2} \, \gamma_{Mw}}{m f_{u,haz}}",
            r"g = \max(\sqrt{2} a_w, g_h), \quad a = \frac{g}{\sqrt{2}}",
            r"U_p = \frac{\sqrt{n_u^2 + 3 v_u^2} \, \gamma_{Mw}}{t f_{u,haz}}",
        ],
    },
    "mechanical/A-6413": {
        "group": "aluminium-joints",
        "slug": "a-6413-en-weld-group",
        "featured_case": "A-6413-V2",
        "guidance": (
            "Use this for brackets welded flat on a plate with a load beside the welds. The welds turn around "
            "their common centre, so the corner farthest from it is stressed most."
        ),
        "formulas_latex": [
            r"A_w = \sum a l, \quad x_c = \frac{\sum a l x}{A_w}, \quad y_c = \frac{\sum a l y}{A_w}",
            r"I_p = \sum a l \left( \frac{l^2}{12} + r^2 \right), \; r \text{ from the middle of each weld to the centroid}",
            r"T = M + F_y (x_F - x_c) - F_x (y_F - y_c)",
            r"s_x = \frac{F_x}{A_w} - \frac{T (y - y_c)}{I_p}, \quad s_y = \frac{F_y}{A_w} + \frac{T (x - x_c)}{I_p}",
            r"s_l, s_t: \text{ parts of } (s_x, s_y) \text{ along and across the weld}",
            r"\sigma_c = \sqrt{2 s_t^2 + 3 s_l^2} \le \frac{f_w}{\gamma_{Mw}}",
            r"\sigma_h = \sqrt{1.5} \sqrt{s_x^2 + s_y^2} \le \frac{f_{u,haz}}{\gamma_{Mw}}",
            r"k_a = \frac{\sigma_c \gamma_{Mw}}{f_w}, \quad U = \max \left( k_a, \frac{\sigma_h \gamma_{Mw}}{f_{u,haz}} \right)",
        ],
    },
    "mechanical/A-6415": {
        "group": "aluminium-joints",
        "slug": "a-6415-weld-preheat",
        "featured_case": "A-6415-V1",
        "guidance": (
            "Use this before you weld thick aluminium. Heat helps the weld to fuse, but too much of it "
            "softens the metal around it. Measure the part again before each run and wait if it is too hot."
        ),
        "formulas_latex": [
            r"m_p = 121\,^\circ\mathrm{C} - T_p",
            r"T_u = 177\,^\circ\mathrm{C}, \quad 343\,^\circ\mathrm{C} \text{ (solution heat treated and aged after welding)}",
            r"m_i = T_u - T_i",
            r"r_t = \frac{t_h}{2 \text{ h}}",
            r"Q_p = m c_p (T_p - T_0)",
        ],
    },
    "mechanical/A-6501": {
        "group": "aluminium-joints",
        "slug": "a-6501-en-bonded-joint",
        "featured_case": "A-6501-V1",
        "guidance": (
            "Use this for bonded stiffeners, sleeves and laps that carry shear only. The partial factor of 3 "
            "covers ageing and scatter; tests on the real joint are still needed."
        ),
        "formulas_latex": [
            r"f_{v,adh} = 35, \; 25, \; 20 \text{ MPa, or from tests}",
            r"f_{v,d} = \frac{f_{v,adh}}{\gamma_{Ma}}",
            r"\tau = \frac{F_{Ed}}{n b L}, \quad U = \frac{\tau}{f_{v,d}}",
            r"F_{Rd} = f_{v,d} n b L, \quad L_{req} = \frac{F_{Ed}}{n b f_{v,d}}",
            r"r_y = \frac{F_{Rd}}{b t f_o}",
        ],
    },
    "mechanical/A-6502": {
        "group": "aluminium-joints",
        "slug": "a-6502-en-hybrid-joint",
        "featured_case": "A-6502-V1",
        "guidance": (
            "Use this when a welded joint is strengthened with bolts, or the other way round. Only preloaded "
            "bolts that are tightened after welding work together with the welds."
        ),
        "formulas_latex": [
            r"F_b = n F_{s,Rd}",
            r"\eta = 1 \text{ (tightened after welding)}, \; 0 \text{ (before, or clearance)}, \; \eta_b \text{ (tested)}",
            r"F_{Rd} = F_{w,Rd} + \eta F_b",
            r"U = \frac{F_{Ed}}{F_{Rd}}, \quad r_w = \frac{F_{w,Rd}}{F_{Rd}}, \quad U_w = \frac{F_{Ed}}{F_{w,Rd}}",
        ],
    },
    "mechanical/A-6503": {
        "group": "aluminium-joints",
        "slug": "a-6503-en-joint-class",
        "featured_case": "A-6503-V2",
        "guidance": (
            "Use this before a frame analysis to decide if a joint needs a spring in the model. Compare the "
            "joint with a piece of the member of the same length."
        ),
        "formulas_latex": [
            r"\text{rigid: } r_S = \frac{S_j \theta_e}{M_e} \ge 1",
            r"\text{full strength: } r_M = \frac{M_j}{M_u} \ge 1; \quad \text{elastic strength restored: } r_e = \frac{M_j}{M_e} \ge 1",
            r"\text{ductile: } r_\theta = \frac{\theta_j}{\theta_u} \ge 1; \quad \text{brittle: } \theta_j < \theta_e",
            r"\text{elastic: ignore the joint if } r_S \ge 1 \text{ and } r_e \ge 1",
            r"\text{plastic: ignore it if } r_M \ge 1, \text{ or } r_e \ge 1 \text{ and } r_\theta \ge 1",
            r"\text{hardening: ignore it if } r_S \ge 1, \; r_M \ge 1, \; r_\theta \ge 1",
        ],
    },
    "mechanical/A-7001": {
        "group": "aluminium-fatigue",
        "slug": "a-7001-en-fatigue-plain-members",
        "featured_case": "A-7001-V1",
        "guidance": (
            "Use this for parts of a member away from any weld or bolt. At holes and notches, use the peak "
            "stress at the edge. Welds nearby almost always decide first, so check them before you refine "
            "this."
        ),
        "formulas_latex": [
            r"\Delta\sigma_{tab} = 90 \text{ (machined)}, \; 71 \text{ (as delivered)}, \; 100 \text{ (holes, notches)}; \quad m_1 = m_2 = 7",
            r"\text{alloy 7020: } \Delta\sigma_{tab} = 125, \; 80, \; 140",
            r"\Delta\sigma_C = \Delta\sigma_{tab} \text{ moved } n_s \text{ steps in } 140, 125, 112, 100, 90, 80, 71, 63, 56, \ldots, 12",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}",
            r"\Delta\sigma_L = \Delta\sigma_D \left( \frac{N_D}{10^8} \right)^{1/m_2}",
        ],
    },
    "mechanical/A-7002": {
        "group": "aluminium-fatigue",
        "slug": "a-7002-en-fatigue-attachments",
        "featured_case": "A-7002-V1",
        "guidance": (
            "Use this where a bracket, cleat or stiffener is welded to a loaded member. Even a small plate "
            "welded on halves the fatigue strength. Move it to a place with low stress, or give it a ground "
            "radius of 50 mm."
        ),
        "formulas_latex": [
            r"\text{3.1, 3.3, 3.5 to 3.8: } \Delta\sigma_{tab} = 32, 28, 18, 36, 36, 23; \quad m_1 = 3.4",
            r"\text{3.2: } 25, 23, 20; \quad \text{3.4: } 23, 20, 18 \quad \text{for } t \le 4, 10, 15 \text{ mm}",
            r"\text{5.1 to 5.7: } \Delta\sigma_{tab} = 63, 56, 45, 45, 40, 36, 28; \quad m_1 = 4.3",
            r"n_s = 2 \text{ up: plate in bending, } t \le 15 \text{ mm}",
            r"\Delta\sigma_C = \Delta\sigma_{tab} \text{ moved } n_s \text{ steps in } 140, 125, 112, 100, 90, 80, 71, 63, 56, \ldots, 12",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}",
            r"\Delta\sigma_L = \Delta\sigma_D \left( \frac{N_D}{10^8} \right)^{1/m_2}",
        ],
    },
    "mechanical/A-7003": {
        "group": "aluminium-fatigue",
        "slug": "a-7003-en-fatigue-welded-joints",
        "featured_case": "A-7003-V1",
        "guidance": (
            "Use this for joints that the stress has to cross. Grinding the weld flush and welding from both "
            "sides help most. Avoid fillet welds on one side only: their root cracks early and out of sight."
        ),
        "formulas_latex": [
            r"\begin{aligned} \Delta\sigma_{tab}\text{-}m_1 = {} & 56\text{-}7, \; 45\text{-}7 \text{ (7.1)}; \\ & 50\text{-}4.3, \; 40\text{-}3.4, \; 36\text{-}3.4 \text{ (7.2)} \end{aligned}",
            r"\begin{aligned} & 40\text{-}4.3, \; 32\text{-}3.4 \text{ (7.3)}; \\ & 45\text{-}4.3, \; 40\text{-}4.3, \; 32\text{-}3.4 \text{ (7.4)} \end{aligned}",
            r"\begin{aligned} & 18\text{-}3.4 \text{ (7.5)}, \; 36\text{-}3.4 \text{ (7.6)}; \\ & 28, 25, 12, 23, 18, 14\text{-}3.4 \text{ (9.1 to 9.6)} \end{aligned}",
            r"\Delta\sigma_C = \Delta\sigma_{tab} \text{ moved } n_s \text{ steps in } 140, 125, 112, 100, 90, 80, 71, 63, 56, \ldots, 12",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}",
            r"\Delta\sigma_L = \Delta\sigma_D \left( \frac{N_D}{10^8} \right)^{1/m_2}",
        ],
    },
    "mechanical/A-7004": {
        "group": "aluminium-fatigue",
        "slug": "a-7004-en-built-beam-fatigue",
        "featured_case": "A-7004-V1",
        "guidance": (
            "Use this for girders welded from plates. The end of a cover plate and the splice of the tension "
            "flange are the usual weak spots. Place splices where the moment changes little."
        ),
        "formulas_latex": [
            r"\text{11.1 to 11.4: } \Delta\sigma_{tab} = 40, 40, 36, 32; \quad m_1 = 3.4",
            r"\text{13.1, 13.2: } \Delta\sigma_{tab} = 23, 18; \quad m_1 = 3.4",
            r"\text{13.3 to 13.5: } \Delta\sigma_{tab} = 32, 25, 20; \quad m_1 = 4.3",
            r"\Delta\sigma_C = \Delta\sigma_{tab} \text{ moved } n_s \text{ steps in } 140, 125, 112, 100, 90, 80, 71, 63, 56, \ldots, 12",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}",
            r"\Delta\sigma_L = \Delta\sigma_D \left( \frac{N_D}{10^8} \right)^{1/m_2}",
        ],
    },
    "mechanical/A-7005": {
        "group": "aluminium-fatigue",
        "slug": "a-7005-en-fatigue-bolted-joints",
        "featured_case": "A-7005-V1",
        "guidance": (
            "Use this for the aluminium plates at the bolts. Preloaded bolts pass the force by friction, so "
            "the full section counts. Without preload the net section counts, and the bolts can work loose."
        ),
        "formulas_latex": [
            r"\Delta\sigma_{tab} = 56, \quad m_1 = m_2 = 4",
            r"\Delta\sigma = \frac{\Delta N}{A} \text{ (preloaded)}, \quad \frac{\Delta N}{A_{net}} \text{ (not preloaded)}",
            r"\Delta\sigma_C = \Delta\sigma_{tab} \text{ moved } n_s \text{ steps in } 140, 125, 112, 100, 90, 80, 71, 63, 56, \ldots, 12",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}",
            r"\Delta\sigma_L = \Delta\sigma_D \left( \frac{N_D}{10^8} \right)^{1/m_2}",
        ],
    },
    "mechanical/A-7006": {
        "group": "aluminium-fatigue",
        "slug": "a-7006-en-fatigue-curve",
        "featured_case": "A-7006-V1",
        "guidance": (
            "Use this to read the curve of a detail: how many cycles it lasts, or what stress it stands. Get "
            "the category first. Halving the stress range of a welded detail makes it last about ten times as "
            "long, and more beyond the knee."
        ),
        "formulas_latex": [
            r"m_2 = m_1 + 2 \text{ (welded)}, \quad m_2 = m_1 \text{ (plain, bolted)}",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}, \quad \Delta\sigma_L = \Delta\sigma_D \left( \frac{N_D}{10^8} \right)^{1/m_2}",
            r"\Delta\sigma_R = \begin{cases} \Delta\sigma_C (2 \cdot 10^6 / N)^{1/m_1} & N \le N_D \\ \Delta\sigma_D (N_D / N)^{1/m_2} & N_D < N \le 10^8 \\ \Delta\sigma_L & N > 10^8 \end{cases}",
            r"\Delta\sigma_d = \gamma_{Ff} \gamma_{Mf} \Delta\sigma, \quad \Delta\sigma_{Rd} = \frac{\Delta\sigma_R}{\gamma_{Mf}}",
            r"N_i = \begin{cases} 2 \cdot 10^6 (\Delta\sigma_C / \Delta\sigma_d)^{m_1} & \Delta\sigma_d \ge \Delta\sigma_D \\ N_D (\Delta\sigma_D / \Delta\sigma_d)^{m_2} & \Delta\sigma_d < \Delta\sigma_D \end{cases}",
        ],
    },
    "mechanical/A-7007": {
        "group": "aluminium-fatigue",
        "slug": "a-7007-en-fatigue-check",
        "featured_case": "A-7007-V1",
        "guidance": (
            "Use this as the last step of a fatigue design, with the category from mechanical/A-7001 to "
            "A-7005. If all cycles stay below the constant amplitude limit, the life has no end. A part that "
            "nobody inspects needs the higher factor."
        ),
        "formulas_latex": [
            r"\Delta\sigma_{Ed} = \gamma_{Ff} K_{gt} \Delta\sigma_E",
            r"\Delta\sigma_R = \Delta\sigma_C \text{ (equivalent)}, \; \Delta\sigma_D \text{ (unlimited)}, \; \Delta\sigma_C \left( \frac{2 \cdot 10^6}{n} \right)^{1/m_1} \ge \Delta\sigma_D \text{ (cycles)}",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2 \cdot 10^6}{N_D} \right)^{1/m_1}",
            r"\begin{aligned} \gamma_{Mf} = {} & 1.1, 1.2, 1.3 \text{ (safe life 1)}, \; 1.0, 1.1, 1.2 \text{ (safe life 2)}, \\ & 1.0, 1.0, 1.1 \text{ (damage tolerant)} \end{aligned}",
            r"\Delta\sigma_{Rd} = \frac{\Delta\sigma_R}{\gamma_{Mf}}, \quad U = \frac{\Delta\sigma_{Ed}}{\Delta\sigma_{Rd}}",
        ],
    },
    "mechanical/A-7009": {
        "group": "aluminium-fatigue",
        "slug": "a-7009-en-fatigue-stress-ratio",
        "featured_case": "A-7009-V1",
        "guidance": (
            "Use this when part of the cycle is compression, which hardly opens a crack. Near welds, residual "
            "stress keeps the crack open anyway, so there is no bonus. Leave the bonus out when you are not "
            "sure."
        ),
        "formulas_latex": [
            r"\Delta\sigma = \sigma_{max} - \sigma_{min}",
            r"\text{base metal: } R = \frac{\sigma_{min} + \sigma_{res}}{\sigma_{max} + \sigma_{res}}",
            r"\text{simple joint: } R = \frac{2 \sigma_{res} - \Delta\sigma}{2 \sigma_{res} + \Delta\sigma}",
            r"\text{base metal: } f_R = 1.2 - 0.4 R, \quad 1.0 \, (R \ge 0.5) \text{ to } 1.6 \, (R \le -1)",
            r"\text{simple joint: } f_R = 0.9 - 0.4 R, \quad 1.0 \, (R \ge -0.25) \text{ to } 1.3 \, (R \le -1); \quad \text{complex: } 1",
            r"\Delta\sigma_{C,R} = f_R \Delta\sigma_C",
        ],
    },
    "mechanical/A-7010": {
        "group": "aluminium-fatigue",
        "slug": "a-7010-en-hot-spot-reference",
        "featured_case": "A-7010-V1",
        "guidance": (
            "Use this for a welded detail that no table shows. Model your detail and a similar one from the "
            "tables in the same way, with the same mesh near the weld. The ratio of the two hot spot stresses "
            "then gives the category."
        ),
        "formulas_latex": [
            r"r_{HS} = \frac{\sigma_{HS,ref}}{\sigma_{HS}}, \quad \Delta\sigma_C = r_{HS} \Delta\sigma_{ref}",
            r"\Delta\sigma_D = \Delta\sigma_C \left( \frac{2}{5} \right)^{1/m_1}, \quad \Delta\sigma_L = \Delta\sigma_D \left( \frac{1}{20} \right)^{1/(m_1 + 2)}",
            r"U = \frac{\gamma_{Ff} \Delta\sigma_E \gamma_{Mf}}{\Delta\sigma_C}",
        ],
    },
    "mechanical/A-7011": {
        "group": "aluminium-fatigue",
        "slug": "a-7011-en-low-cycle-fatigue",
        "featured_case": "A-7011-V1",
        "guidance": (
            "Use this for parts with few but heavy cycles, such as test rigs and parts loaded a few times a "
            "day. The normal curve is too cautious there. The peak stress must still stay below the static "
            "strength."
        ),
        "formulas_latex": [
            r"m_0 = m_1 \; (R \ge 0); \quad m_r = 5, 4, 4, 4, 3, 3.3 \text{ at } R = -1 \text{ by detail}",
            r"\frac{1}{m_0} = \frac{-R}{m_r} + \frac{1 + R}{m_1}, \quad -1 \le R \le 0",
            r"\Delta\sigma_5 = \Delta\sigma_C \cdot 20^{1/m_1}",
            r"N_i = 10^5 \left( \frac{\Delta\sigma_5}{\gamma_{Ff} \gamma_{Mf} \Delta\sigma} \right)^{m_0}",
            r"\Delta\sigma_{Rd} = \frac{\Delta\sigma_5}{\gamma_{Mf}} \left( \frac{10^5}{N} \right)^{1/m_0}",
        ],
    },
    "mechanical/A-7012": {
        "group": "aluminium-fatigue",
        "slug": "a-7012-en-fatigue-castings",
        "featured_case": "A-7012-V1",
        "guidance": (
            "Use this for cast nodes and brackets. The largest pore decides the strength, so agree on it with "
            "the foundry and have it tested. Fine pores cost more to make."
        ),
        "formulas_latex": [
            r"d_{max} = 0.2, 0.5, 0.9, 1.5, 2.0 \text{ mm: } \Delta\sigma_C = 71, 50, 40, 32, 25 \text{ (plain)}, \; m_1 = 7",
            r"\Delta\sigma_C = 45, 40, 25, 20, 16 \text{ (at bolts)}, \; m_1 = 4",
            r"\Delta\sigma_D = \Delta\sigma_C \text{ (plain)}, \quad \Delta\sigma_C \left( \frac{2}{5} \right)^{1/4} \text{ (at bolts)}",
            r"\Delta\sigma_L = \Delta\sigma_C \left( \frac{1}{50} \right)^{1/m_1}, \quad \Delta\sigma_5 = \Delta\sigma_C \cdot 20^{1/m_1}",
        ],
    },
    "mechanical/A-7013": {
        "group": "aluminium-fatigue",
        "slug": "a-7013-en-fatigue-bonded-joints",
        "featured_case": "A-7013-V2",
        "guidance": (
            "Use this for glued double lap joints. A lap longer than 15 mm does not help, because the ends "
            "carry most of the force. Glue ages in heat and moisture, so test important joints."
        ),
        "formulas_latex": [
            r"L_a = \min(L, 15 \text{ mm}), \quad \Delta\tau = \frac{\Delta q}{L_a}",
            r"\Delta\tau_C = 0.11 f_v, \quad f_v = 35, 25, 20 \text{ MPa if not given}",
            r"\Delta\tau_{Rd} = \frac{\Delta\tau_C}{\gamma_{Mf}} \left( \frac{2 \cdot 10^6}{n} \right)^{1/6}, \quad n \le 10^8",
            r"U = \frac{\gamma_{Ff} \Delta\tau}{\Delta\tau_{Rd}}",
        ],
    },
    "mechanical/A-7014": {
        "group": "aluminium-fatigue",
        "slug": "a-7014-en-weld-toe-improvement",
        "featured_case": "A-7014-V1",
        "guidance": (
            "Use this when one weld toe limits the life of a structure that is already designed or built. The gain in "
            "life is much larger than the gain in strength. Moving the weld to a place with less stress is cheaper if "
            "you still can."
        ),
        "formulas_latex": [
            r"\Delta\sigma_{C,i} = k_i \Delta\sigma_C",
            r"\Delta\sigma_5 = \Delta\sigma_C \cdot 20^{1/m_1}",
            r"m_i = \frac{\ln 20}{\ln (\Delta\sigma_5 / \Delta\sigma_{C,i})}",
            r"\Delta\sigma_R = \Delta\sigma_5 \left( \frac{10^5}{N} \right)^{1/m_i}, \quad 10^5 \le N \le 2 \cdot 10^6",
            r"N_i = 10^5 \left( \frac{\Delta\sigma_5}{\Delta\sigma_d} \right)^{m_i}, \quad \Delta\sigma_d = \gamma_{Ff} \gamma_{Mf} \Delta\sigma",
            r"d_g = d_u + 0.5 \text{ mm} \le d_{max} = \min(2 \text{ mm}, 0.05 t)",
        ],
    },
    "mechanical/A-7101": {
        "group": "aluminium-fatigue",
        "slug": "a-7101-us-fatigue-categories",
        "featured_case": "A-7101-P1",
        "guidance": (
            "Use this to check an aluminium detail with one stress range by the US rules. Look up the detail "
            "in the table of the code to find its letter. For ranges of different size use A-7102."
        ),
        "formulas_latex": [
            r"k, A, m, S_L \text{: category of the detail}",
            r"S_{rd} = A N^{-1/m} \ge S_L, \quad 10^5 \le N \le 5 \cdot 10^6",
            r"U = \frac{S_{ra}}{S_{rd}}",
            r"N_f = \left( \frac{A}{S_{ra}} \right)^m \quad (S_{ra} \ge S_L)",
        ],
    },
    "mechanical/A-7102": {
        "group": "aluminium-fatigue",
        "slug": "a-7102-us-variable-stress",
        "featured_case": "A-7102-V1",
        "guidance": (
            "Use this when an aluminium detail sees stress ranges of different size, by the US rules. Count "
            "the cycles of each range first. The result is one range that does the same damage."
        ),
        "formulas_latex": [
            r"N = \sum n_i, \quad S_{max} = \max(S_{ri})",
            r"S_{re} = \left( \sum \frac{n_i}{N} S_{ri}^m \right)^{1/m}",
            r"S_{rd} = A N^{-1/m}, \quad N \ge 10^5",
            r"U = \frac{S_{re}}{S_{rd}}, \text{ or } \frac{S_{max}}{S_L} \text{ for } S_{max} < S_L",
            r"N_f = \left( \frac{A}{S_{re}} \right)^m",
        ],
    },
    "mechanical/A-7103": {
        "group": "aluminium-fatigue",
        "slug": "a-7103-aa-load-cycles",
        "featured_case": "A-7103-V1",
        "guidance": (
            "Use this to see quickly if fatigue matters for a platform, ramp or crane part. Welds lower the "
            "limit to a fifth, so a few loads a day can be enough to pass it."
        ),
        "formulas_latex": [
            r"N = n_d D Y",
            r"N_{lim} = 100\,000 \text{ without welds}, \; 20\,000 \text{ with welds}",
            r"r_N = \frac{N}{N_{lim}}",
            r"Y_{lim} = \frac{N_{lim}}{n_d D}, \quad n_{max} = \frac{N_{lim}}{D Y}",
        ],
    },
    "mechanical/A-7104": {
        "group": "aluminium-fatigue",
        "slug": "a-7104-iiw-aluminium-fat-class",
        "featured_case": "A-7104-P21",
        "guidance": (
            "Use this to find the class of a weld when the project follows the IIW rules and not Eurocode 9. "
            "An aluminium weld has about a third of the class of the same weld in steel. If a joint can "
            "crack at the toe and at the root, look up both."
        ),
        "formulas_latex": [
            r"FAT = \text{table (detail)}",
            r"FAT = \max(14, F_0 (1 - r_\tau)), \quad F_0 = 32 \text{ or } 28",
            r"C_1 = 2 \cdot 10^6 FAT^{m_1}",
            r"\Delta\sigma_L = FAT \left( \frac{2 \cdot 10^6}{N_L} \right)^{1/m_1}",
            r"m_2 = 2 m_1 - 1",
        ],
    },
    "mechanical/A-7105": {
        "group": "aluminium-fatigue",
        "slug": "a-7105-iiw-aluminium-fatigue-check",
        "featured_case": "A-7105-V1",
        "guidance": (
            "Use this for a welded aluminium part under loads that vary, with the class from A-7104. With "
            "varying loads the damage sum may only reach 0.5. If the mean stress changes a lot as well, it "
            "may only reach 0.2. Eurocode 9 has its own curves, in A-7008."
        ),
        "formulas_latex": [
            r"FAT_d = \frac{FAT f_R f_t}{\gamma_M}",
            r"f_R = \begin{cases} 1.2 - 0.4 R & -1 \le R \le 0.5 \text{ (low)} \\ 0.9 - 0.4 R & -1 \le R \le -0.25 \text{ (medium)} \\ 1 & \text{(high)} \end{cases}",
            r"f_t = \left( \frac{25}{\max(t, L/2)} \right)^n \le 1, \quad n = 0.3,\ 0.2,\ 0.2,\ 0.1",
            r"N_i = \begin{cases} 2 \cdot 10^6 (FAT_d / \Delta\sigma_i)^{m_1} & \Delta\sigma_i \ge \Delta\sigma_L \\ N_L (\Delta\sigma_L / \Delta\sigma_i)^{m_2} & \Delta\sigma_i < \Delta\sigma_L \end{cases}",
            r"m_1 = 3 \text{ or } 5, \quad N_L = 10^7 \text{ or } 10^8, \quad m_2 = 22 \text{ or } 2 m_1 - 1",
            r"D_\sigma = \sum \frac{n_i}{N_i} \le D, \quad D = 1,\ 0.5 \text{ or } 0.2",
            r"\Delta\sigma_{eq} = \Delta\sigma_R \left( \frac{D}{D_\sigma} \sum n_i \right), \quad \Delta\sigma_R = \Delta\sigma_R \left( \sum n_i \right)",
            r"I = \left( \frac{\Delta\sigma_{eq}}{\Delta\sigma_R} \right)^2 + \left( \frac{\Delta\tau_{eq}}{\Delta\tau_R} \right)^2 \le 1",
            r"U = \max \left( \frac{D_\sigma}{D}, \frac{D_\tau}{D}, I \right)",
        ],
    },
    "mechanical/A-7106": {
        "group": "aluminium-fatigue",
        "slug": "a-7106-is-fatigue-stress",
        "featured_case": "A-7106-V1",
        "guidance": (
            "Use this for parts under loads that come back many times. The detail matters far more than the "
            "alloy: a small welded bracket can cut the allowed stress to a third."
        ),
        "formulas_latex": [
            r"f_t = f_1 \left( \frac{f_2}{f_1} \right)^x, \quad x = \frac{\log(N / N_1)}{\log(N_2 / N_1)}",
            r"N > 10^8 \text{ counts as } 10^8",
            r"k_R = \frac{1}{2 (1 - R)} \text{ (values for } R = 0.5 \text{), otherwise } 1",
            r"p = k_R f_t",
            r"k_e = 1 + 3 \frac{e}{t}, \quad f_d = k_e f_{max}",
            r"U = \frac{f_d}{p}",
        ],
    },
    "mechanical/A-7107": {
        "group": "aluminium-fatigue",
        "slug": "a-7107-is-fatigue-damage",
        "featured_case": "A-7107-V1",
        "guidance": (
            "Use this when the loads differ in size, as on bridges and cranes. Sort the cycles into groups "
            "first. A few large cycles often do more harm than millions of small ones."
        ),
        "formulas_latex": [
            r"p_E \le f_i \le p_A: \; N_i \text{ between the given stresses, straight lines in } \log f \text{ and } \log N",
            r"f_i > p_A \text{ or } f_i < p_E: \; N_i \text{ from the formula of the code:}",
            r"\log N_i = \log 20 \, \frac{\log p_C - \log f_i}{\log p_A - \log p_C} + \log(2 \cdot 10^6)",
            r"f_i < p_E: \; N_i \ge 10^8",
            r"D = \sum \frac{n_i}{N_i} \le 1",
            r"m = \frac{1}{D}",
            r"f_i \le p_0: \text{ the group does not count}",
        ],
    },
    "mechanical/A-7108": {
        "group": "aluminium-fatigue",
        "slug": "a-7108-is-acceptance-test",
        "featured_case": "A-7108-V1",
        "guidance": (
            "Use this to plan a load test of a structure that is hard to calculate. Load it in steps, wait, "
            "then unload and see how much of the deflection goes back."
        ),
        "formulas_latex": [
            r"Q_t = 1.5 \varphi Q, \quad W_t = 1.25 W, \quad P_t = Q_t + W_t",
            r"G_t = 1.1 G, \text{ or } 0.9 G \text{ if it relieves}",
            r"\Delta P = \frac{P_t}{n}, \quad n \ge 5",
            r"\rho = 1 - \frac{\delta_r}{\delta} \ge 95 \, \%",
            r"k = 5.0, \; 4.2, \; 3.9, \; 3.75, \; 3.5 \text{ for } 1, 2, 3, 4, 10 \text{ specimens}",
            r"\text{between them: straight line over } \log n_s",
            r"N_{req} = k N, \quad N_c = \frac{N_{req}}{2}",
            r"N_m = (N_1 N_2 \cdots)^{1/m}, \quad U = \frac{N_{req}}{N_m}",
        ],
    },
    "mechanical/A-7109": {
        "group": "aluminium-fatigue",
        "slug": "a-7109-notch-sensitivity",
        "featured_case": "A-7109-V1",
        "guidance": (
            "Use this for holes, grooves and fillets in parts without welds. Small notches hurt less than "
            "the elastic stress says. The Neuber constant of the alloy tells how much less. Welds have their "
            "own classes, in A-7002."
        ),
        "formulas_latex": [
            r"K_w = \sqrt{\frac{1 - 2a/w}{1 + 2a/w}} \text{ (internal)}, \quad 1 - \frac{2a}{w} \text{ (edge)}",
            r"K_t = 1 + 2 K_w \sqrt{\frac{a}{\rho}}, \quad K_t = K_T \text{ (as entered)}",
            r"K_N = 1 + \frac{K_t - 1}{1 + \frac{\pi}{\pi - \omega/2} \sqrt{\rho_N/\rho}}",
            r"q = \frac{K_N - 1}{K_t - 1}",
            r"S_N = \frac{S_0}{K_N}, \quad U = \frac{S}{S_N}",
        ],
    },
    "mechanical/A-8001": {
        "group": "aluminium-fire",
        "slug": "a-8001-en-hot-strength",
        "featured_case": "A-8001-V1",
        "guidance": (
            "Use this to see how fast an alloy loses strength in a fire. At 200 °C many tempered alloys have "
            "lost a third or more, and at 350 °C almost everything is gone. Get the temperature of the metal "
            "from mechanical/A-8101 or A-8102."
        ),
        "formulas_latex": [
            r"k_o(\theta_{al}) \text{ from the tables at } 20, 100, 150, 200, 250, 300, 350, 550 \, ^\circ\text{C}",
            r"f_{o,\theta} = k_o f_o, \quad f_{fi,d} = \frac{f_{o,\theta}}{\gamma_{M,fi}}",
        ],
    },
    "mechanical/A-8002": {
        "group": "aluminium-fire",
        "slug": "a-8002-en-hot-modulus",
        "featured_case": "A-8002-V1",
        "guidance": (
            "Use this for deflections and elastic buckling loads of hot members. Stiffness falls more slowly "
            "than strength. At 300 °C about two thirds are left."
        ),
        "formulas_latex": [
            r"E_\theta = 70, \; 69.3, \; 67.9, \; 65.1, \; 60.2 \text{ GPa at } 20, 50, 100, 150, 200 \, ^\circ\text{C}",
            r"E_\theta = 54.6, \; 47.6, \; 37.8, \; 28, \; 0 \text{ GPa at } 250, 300, 350, 400, 550 \, ^\circ\text{C}",
            r"k_E = \frac{E_\theta}{70000 \text{ MPa}}",
        ],
    },
    "mechanical/A-8003": {
        "group": "aluminium-fire",
        "slug": "a-8003-en-thermal-properties",
        "featured_case": "A-8003-V1",
        "guidance": (
            "Use this for a thermal model of an aluminium part, or to see how far a member grows in a fire. "
            "Aluminium grows about twice as much as steel. It also spreads heat quickly, so a section heats "
            "evenly."
        ),
        "formulas_latex": [
            r"\varepsilon_{th} = 0.1 \cdot 10^{-7} \theta_{al}^2 + 22.5 \cdot 10^{-6} \theta_{al} - 4.5 \cdot 10^{-4}, \quad \Delta L = \varepsilon_{th} L",
            r"c_{al} = 0.41 \theta_{al} + 903",
            r"\lambda_{al} = \begin{cases} 0.07 \theta_{al} + 190 & \text{3xxx, 6xxx} \\ 0.1 \theta_{al} + 140 & \text{5xxx, 7xxx} \end{cases}",
            r"\rho_{al} = 2700 \text{ kg/m}^3, \quad a_{al} = \frac{\lambda_{al}}{c_{al} \rho_{al}}",
        ],
    },
    "mechanical/A-8101": {
        "group": "aluminium-fire",
        "slug": "a-8101-en-bare-member-heating",
        "featured_case": "A-8101-V1",
        "guidance": (
            "Use this first when a structure has no fire protection. Most bare aluminium members reach their "
            "critical temperature within a few minutes. Stocky parts heat more slowly than thin ones."
        ),
        "formulas_latex": [
            r"\Delta\theta_{al} = \frac{k_{sh}}{c_{al} \rho_{al}} \frac{A_m}{V} \dot{h}_{net} \Delta t, \quad \frac{A_m}{V} \ge 10 \text{ m}^{-1}, \; \Delta t \le 5 \text{ s}",
            r"\dot{h}_{net} = \alpha_c (\theta_g - \theta_{al}) + \Phi \varepsilon_m \sigma_{SB} \left( (\theta_g + 273)^4 - (\theta_{al} + 273)^4 \right)",
            r"c_{al} = 0.41 \theta_{al} + 903, \quad \rho_{al} = 2700, \quad \sigma_{SB} = 5.67 \cdot 10^{-8}",
            r"\alpha_c = 25 \text{ W/(m}^2\text{K)}, \; 50 \text{ (hydrocarbon)}",
        ],
    },
    "mechanical/A-8102": {
        "group": "aluminium-fire",
        "slug": "a-8102-en-insulated-member-heating",
        "featured_case": "A-8102-V1",
        "guidance": (
            "Use this to choose the thickness of the fire protection. Aluminium must stay much cooler than "
            "steel, so it needs far more insulation. Check with the maker that the boards stay fixed: the "
            "metal below grows twice as much as steel."
        ),
        "formulas_latex": [
            r"\Delta\theta_w = \frac{\lambda_p / d_p}{c_{al} \rho_{al}} \frac{A_p}{V} \frac{1}{1 + \varphi / 3} (\theta_g - \theta_{al}) \Delta t",
            r"\Delta\theta_{al} = \Delta\theta_w - (e^{\varphi / 10} - 1) \Delta\theta_g \ge 0, \quad \Delta t \le 30 \text{ s}",
            r"\varphi = \frac{c_p \rho_p}{c_{al} \rho_{al}} d_p \frac{A_p}{V}",
            r"c_{al} = 0.41 \theta_{al} + 903, \quad \rho_{al} = 2700",
        ],
    },
    "mechanical/A-8103": {
        "group": "aluminium-fire",
        "slug": "a-8103-en-section-factor",
        "featured_case": "A-8103-V2",
        "guidance": (
            "Use this before the heating calculation. The factor says how much surface takes up heat for each "
            "volume of metal. A low factor means slow heating. The flanges of an I-section shade its web, "
            "which the shadow factor counts."
        ),
        "formulas_latex": [
            r"\text{contour: } \frac{A_m}{V} = \frac{P - b_c}{A}",
            r"\text{box: } \frac{A_m}{V} = \frac{2 (b + h)}{A} \text{ (four sides)}, \; \frac{2 h + b}{A} \text{ (three sides)}",
            r"\text{thin: } \frac{A_m}{V} = \frac{1}{t} \text{ (closed)}, \; \frac{2}{t} \text{ (open)}",
            r"\text{flat: } \frac{A_m}{V} = \frac{2 b + 2 t}{b t} \text{ (four sides)}, \; \frac{b + 2 t}{b t} \text{ (three sides)}",
            r"k_{sh} = \frac{F_b}{A_m / V} \le 1, \quad \text{with } 0.9 F_b \text{ for I-sections}",
        ],
    },
    "mechanical/A-8104": {
        "group": "aluminium-fire",
        "slug": "a-8104-en-fire-void",
        "featured_case": "A-8104-V1",
        "guidance": (
            "Use this for beams and hangers above a ceiling that was tested for fire. Enter the temperature "
            "measured in the void, not the fire curve below the ceiling."
        ),
        "formulas_latex": [
            r"\theta_v(t): \text{ straight lines between the rows of the table}",
            r"\Delta \theta_{al} = \frac{k_{sh}}{c_{al} \rho_{al}} \frac{A_m}{V} h_{net} \Delta t, \quad \frac{A_m}{V} \ge 10 \text{ 1/m}, \quad \Delta t \le 5 \text{ s}",
            r"h_{net} = \alpha_c (\theta_v - \theta_{al}) + \varepsilon_m \sigma \left[ (\theta_v + 273)^4 - (\theta_{al} + 273)^4 \right]",
            r"c_{al} = 0.41 \theta_{al} + 903, \quad \rho_{al} = 2700 \text{ kg/m}^3",
        ],
    },
    "mechanical/A-8201": {
        "group": "aluminium-fire",
        "slug": "a-8201-en-fire-class",
        "featured_case": "A-8201-V1",
        "guidance": (
            "Use this before you check a beam or column in fire. The stiffness of hot aluminium falls more "
            "slowly than its strength, so plates buckle later than at room temperature."
        ),
        "formulas_latex": [
            r"\varepsilon = \sqrt{\frac{250}{f_o}}",
            r"g_\theta = \sqrt{\frac{k_E}{k_o}}",
            r"\text{room temperature: } \beta \text{ against } \beta_i = \left( \frac{\beta_i}{\varepsilon} \right) \varepsilon",
            r"\text{real values: } \beta \text{ against } \beta_i g_\theta",
            r"\beta_3 = \left( \frac{\beta_3}{\varepsilon} \right) \varepsilon \text{, times } g_\theta \text{ with real values}",
        ],
    },
    "mechanical/A-8202": {
        "group": "aluminium-fire",
        "slug": "a-8202-en-fire-tension",
        "featured_case": "A-8202-V1",
        "guidance": (
            "Use this for ties and hangers in a fire. Take the cold resistance from mechanical/A-2002 and the "
            "temperature of the metal from a heating calculation. Loads in a fire are lower than in the "
            "normal design."
        ),
        "formulas_latex": [
            r"N_{fi,Rd} = \frac{k_o \min(N_{o,Rd} \gamma_{M1}, N_{u,Rd} \gamma_{M2})}{\gamma_{M,fi}}",
            r"N_{fi,Rd} = \frac{f_o}{\gamma_{M,fi}} \sum A_i k_i \text{ (several temperatures)}",
            r"k_o = k_o(\theta_{al}), \quad k_i = k_o(\theta_i)",
            r"U = \frac{N_{fi,Ed}}{N_{fi,Rd}}",
        ],
    },
    "mechanical/A-8203": {
        "group": "aluminium-fire",
        "slug": "a-8203-en-fire-beams",
        "featured_case": "A-8203-V1",
        "guidance": (
            "Use this for beams in a fire. A floor slab on top keeps the upper flange cooler, so enter the "
            "parts with their own temperatures. A beam that can buckle sideways needs that resistance as "
            "well."
        ),
        "formulas_latex": [
            r"M_{fi,Rd} = \frac{k_o \min(M_{c,Rd} \gamma_{M1}, M_{u,Rd} \gamma_{M2})}{\gamma_{M,fi}}",
            r"M_{fi,Rd} = \frac{f_o}{\gamma_{M,fi}} \sum A_i z_i k_i \text{ (class 1, 2, several temperatures)}",
            r"M_{b,fi,Rd} = \frac{k_o M_{b,Rd} \gamma_{M1}}{\gamma_{M,fi}}",
            r"V_{fi,Rd} = \frac{k_w V_{Rd} \gamma_{M1}}{\gamma_{M,fi}}",
            r"k_o = k_o(\theta_{al}), \quad k_i = k_o(\theta_i), \quad k_w = k_o(\theta_w)",
        ],
    },
    "mechanical/A-8204": {
        "group": "aluminium-fire",
        "slug": "a-8204-en-fire-columns",
        "featured_case": "A-8204-V1",
        "guidance": (
            "Use this for posts and struts in a fire. Hot aluminium creeps, which costs another sixth of the "
            "buckling strength. A column that goes on through cooler storeys is held better, so its buckling "
            "length is shorter."
        ),
        "formulas_latex": [
            r"N_{b,fi,Rd} = \frac{k_o N_{b,Rd} \gamma_{M1}}{1.2 \, \gamma_{M,fi}}",
            r"k_o = k_o(\theta_{al})",
            r"l_{fi} = 0.5 L \text{ (intermediate storey)}, \; 0.7 L \text{ (top storey)}",
            r"U = \frac{N_{fi,Ed}}{N_{b,fi,Rd}}",
        ],
    },
    "mechanical/A-8301": {
        "group": "aluminium-basis",
        "slug": "a-8301-en-contact-protection",
        "featured_case": "A-8301-P1",
        "guidance": (
            "Use this when aluminium is bolted or riveted to steel or stainless steel. The place of the "
            "structure matters more than the alloy: near the sea the metals must be kept apart."
        ),
        "formulas_latex": [
            r"k_M = 0, 1, 2, 3 \text{ for } 0, \; 0/X, \; X, \; Y \text{ of table D.2}",
            r"k_1 = 0, 1, 2 \text{ (washers or compound; 1 in brackets)}",
            r"k_2 = 0, 1, 2 \text{ (prime coat; 1 in brackets)}",
            r"k_a, \; k_z = 0 \text{ or } 1 \text{ (paint near the contact, more zinc protection)}",
        ],
    },
    "mechanical/A-8302": {
        "group": "aluminium-basis",
        "slug": "a-8302-en-durability-protection",
        "featured_case": "A-8302-V1",
        "guidance": (
            "Use this to decide if an aluminium structure needs paint or another coat. Most common alloys "
            "need none in the country or in towns; the sea and heavy industry change that."
        ),
        "formulas_latex": [
            r"k_D = \max(\text{rating of all alloys}), \; A = 1, \; B = 2, \; C = 3",
            r"k_P = 0, 1, 2, 3 \text{ from table D.1; B has rows for } t < 3 \text{ and } t \ge 3 \text{ mm}",
            r"\text{concrete face: } n_c = 1 \text{ (rural)}, \; 2 \text{ (industrial, marine)}",
            r"\text{in concrete: } n_c = 2, \; h_c = 75 \text{ mm}; \quad \text{in soil: } n_c = 2",
        ],
    },
    "mechanical/A-8303": {
        "group": "aluminium-basis",
        "slug": "a-8303-gb-anodic-coating",
        "featured_case": "A-8303-V1",
        "guidance": (
            "Use this to write the coating into the order and to judge the measured values on delivery. Both "
            "the mean and the thinnest spot must pass. Near the sea, near chimneys and on handrails go for "
            "AA20 or AA25."
        ),
        "formulas_latex": [
            r"(s_{am}, s_{lm}) = (15, 12) \text{ AA15}, \; (20, 16) \text{ AA20}, \; (25, 20) \text{ AA25, in } \mu\text{m}",
            r"r_a = \frac{s_a}{s_{am}} \ge 1, \quad r_l = \frac{s_l}{s_{lm}} \ge 1",
            r"n_{AA} = \text{largest class with } s_a \ge s_{am} \text{ and } s_l \ge s_{lm}",
        ],
    },
    "mechanical/A-8304": {
        "group": "aluminium-basis",
        "slug": "a-8304-is-corrosion-protection",
        "featured_case": "A-8304-P1",
        "guidance": (
            "Use this for structures to the Indian standard. It gives the protection of the structure as a "
            "whole and one of five procedures for the contact faces of its joints."
        ),
        "formulas_latex": [
            r"k_P \text{ from table 18; } k_P = 0 \text{ for rating B, moderate or marine, } t > 3.15 \text{ mm}",
            r"k_J \text{ from table 19 (aluminium), 20 (galvanized), 21 (steel), 22 (corrosion resisting)}",
            r"\text{aluminium, corrosion-resisting bolts: } k_J = 3 \text{ in place of } 4",
            r"\text{copper: } k_J = 3 \text{ (mild)}, \; 5 \text{ (elsewhere)}",
            r"k_i = 1 \text{ for } k_J = 5",
        ],
    },
    "mechanical/A-8305": {
        "group": "aluminium-basis",
        "slug": "a-8305-pit-depth",
        "featured_case": "A-8305-V1",
        "guidance": (
            "Use this to plan inspections of aluminium in water or outdoors. Pits grow fast at first and "
            "then slow down. Measure the deepest pit on a part or a sample that has stood in the same place."
        ),
        "formulas_latex": [
            r"K = \frac{d_1}{t_1^m}",
            r"d = K t^m, \quad m = \frac{1}{3}",
            r"g = \left( \frac{t}{t_1} \right)^m",
            r"t_s = \left( \frac{s}{K} \right)^{1/m}",
            r"U = \frac{d}{s}",
        ],
    },
    "mechanical/A-8306": {
        "group": "aluminium-basis",
        "slug": "a-8306-galvanic-area-ratio",
        "featured_case": "A-8306-V1",
        "guidance": (
            "Use this when aluminium touches steel in wet surroundings and you know the rate for one pair of "
            "areas. A small steel bolt in a large aluminium plate does little harm. A small aluminium part "
            "on a large steel one goes fast."
        ),
        "formulas_latex": [
            r"a = \frac{A_C}{A_A}",
            r"K = \frac{r_1}{1 + a_1}",
            r"r = K (1 + a)",
            r"g = \frac{r}{r_1}",
            r"d = r t, \quad t_s = \frac{s}{r}, \quad U = \frac{d}{s}",
        ],
    },
    "mechanical/A-9001": {
        "group": "aluminium-panels",
        "slug": "a-9001-gb-panel-flange",
        "featured_case": "A-9001-V2",
        "guidance": (
            "Use this for the wide flat part of a standing seam tray or a trapezoidal panel. The sheet is so "
            "thin that only part of it counts. Ribs help the whole tray, but the strips between them still "
            "buckle, so the narrowest spacing of the ribs often decides."
        ),
        "formulas_latex": [
            r"\rho_e = \min(\rho_w, \rho_s, \rho_r), \quad t_e = \rho_e t, \quad A_{fe} = b \, t_e",
            r"\rho_w = \frac{\alpha_1}{\lambda_p} - \frac{0.22 \, \alpha_2}{\lambda_p^2} \le 1",
            r"\lambda_p = \sqrt{\frac{f_{0.2}}{\sigma_{cr}}}, \quad \sigma_{cr} = \frac{\eta_s k_0 \pi^2 E}{12 (1 - \nu^2) \beta^2}, \quad \beta = \frac{b}{t}",
            r"\rho_s: \text{ strip of width } b_s \text{ held along both edges, } \eta_s = 1",
            r"\rho_r: \text{ rib of height } c \text{ held along one edge, } \eta_s = 1",
            r"\eta_s = 1 + 0.1 \left( \frac{c}{t} - 1 \right)^2 \text{ (lip)}, \; 1 + \frac{k (c / t - 1)^2}{\beta} \text{ (ribs, } k = 2.5 \text{ or } 4.5)",
        ],
    },
    "mechanical/A-9002": {
        "group": "aluminium-panels",
        "slug": "a-9002-gb-panel-bending",
        "featured_case": "A-9002-V1",
        "guidance": (
            "Use this to choose the purlin spacing for a roof panel. A person on the roof often rules over "
            "snow on short spans. Work with one pitch of the panel and the effective section moduli of that "
            "pitch."
        ),
        "formulas_latex": [
            r"q_{re} = \eta_F \frac{F}{B}, \quad P = q_{re} B",
            r"M_{mq} = a_1 q B l^2, \quad M_{mF} = a_1 g B l^2 + a_3 P l",
            r"M_{sq} = a_2 q B l^2, \quad M_{sF} = a_2 g B l^2 + a_4 P l",
            r"a_1 = \frac{1}{8}, \frac{9}{128}, \frac{2}{25}; \quad a_2 = 0, \frac{1}{8}, \frac{1}{10} \text{ for 1, 2, 3 spans}",
            r"a_3 = \frac{1}{4}, \frac{13}{64}, \frac{1}{5}; \quad a_4 = 0, \frac{3}{32}, \frac{1}{10}",
            r"M_u = W_e f, \quad M_{us} = W_{es} f, \quad U = \max \left( \frac{M_{mq}}{M_u}, \frac{M_{mF}}{M_u}, \frac{M_{sq}}{M_{us}}, \frac{M_{sF}}{M_{us}} \right)",
        ],
    },
    "mechanical/A-9003": {
        "group": "aluminium-panels",
        "slug": "a-9003-gb-panel-shear",
        "featured_case": "A-9003-V2",
        "guidance": (
            "Use this for high panels with thin webs near the supports. Above a certain slenderness the "
            "resistance falls with the square of the height, so a rib in the web or a thicker sheet helps "
            "more than a stronger alloy."
        ),
        "formulas_latex": [
            r"\beta_w = \frac{h}{t}, \quad \beta_c = \frac{875}{\sqrt{f_{0.2}}}",
            r"\tau_{cr} = \begin{cases} \frac{320 \sqrt{f_{0.2}}}{\beta_w} & \beta_w \le \beta_c \\ \frac{280000}{\beta_w^2} & \beta_w > \beta_c \end{cases}",
            r"\tau = \frac{V}{n_w h t \sin \theta}, \quad U = \frac{\tau}{\min(\tau_{cr}, f_v)}",
            r"V_u = h t \sin \theta \, \min(\tau_{cr}, f_v), \quad V_R = n_w V_u",
        ],
    },
    "mechanical/A-9004": {
        "group": "aluminium-panels",
        "slug": "a-9004-gb-web-crushing",
        "featured_case": "A-9004-V1",
        "guidance": (
            "Use this where the panel sits on a purlin. The thin webs can fold under the support force. A "
            "wider support helps at inner supports; at the end the code counts only 10 mm. Follow up with "
            "mechanical/A-9006 at inner supports."
        ),
        "formulas_latex": [
            r"R_w = \alpha t^2 \sqrt{f E} \left( 0.5 + \sqrt{\frac{0.02 \, l_s}{t}} \right) \left( 2.4 + \left( \frac{\theta}{90^\circ} \right)^2 \right)",
            r"\alpha = 0.12, \; l_s = l_c \text{ (inner)}; \quad \alpha = 0.06, \; l_s = 10 \text{ mm (end)}",
            r"R_R = n_w R_w, \quad U = \frac{R}{R_R}",
        ],
    },
    "mechanical/A-9005": {
        "group": "aluminium-panels",
        "slug": "a-9005-gb-roof-clip",
        "featured_case": "A-9005-V1",
        "guidance": (
            "Use this for the clips of a standing seam roof. Pressure from snow makes a tall clip buckle, "
            "lift by wind pulls at its thinnest section. High clips over thick insulation need the most care."
        ),
        "formulas_latex": [
            r"\sigma = \frac{R}{t_1 L_s} \le f, \quad R_s = t_1 L_s f",
            r"t_m = \frac{t_1 + t_2}{2}, \quad l_0 = \mu H, \quad \lambda = \frac{l_0 \sqrt{12}}{t_m}",
            r"R_b = \varphi \, t_m L_s f",
            r"U = \max \left( \frac{R}{R_s}, \frac{R}{R_b} \right), \quad \text{lift: } \frac{R}{R_s} \text{ only}",
        ],
    },
    "mechanical/A-9006": {
        "group": "aluminium-panels",
        "slug": "a-9006-gb-panel-interaction",
        "featured_case": "A-9006-V1",
        "guidance": (
            "Use this at every inner support of a panel over several spans, where the largest moment, the "
            "support force and the shear meet. If it fails, a wider support or a shorter span helps."
        ),
        "formulas_latex": [
            r"r_M = \frac{M}{M_u}, \quad r_R = \frac{R}{R_R}, \quad r_V = \frac{V}{V_R}",
            r"K_{MR} = 0.94 r_M^2 + r_R^2 \le 1, \quad r_M \le 1, \quad r_R \le 1",
            r"K_{MV} = r_M^2 + r_V^2 \le 1",
            r"U = \max \left( r_M, r_R, \sqrt{K_{MR}}, \sqrt{K_{MV}} \right)",
        ],
    },
    "mechanical/A-9008": {
        "group": "aluminium-panels",
        "slug": "a-9008-aa-formed-sheet",
        "featured_case": "A-9008-V1",
        "guidance": (
            "Use this for trapezoidal roofing and siding sheets. The flange buckles first, and the web beside "
            "it still helps, so the two stresses are averaged. This is an old edition: use it to check "
            "existing structures or old drawings, not for new design."
        ),
        "formulas_latex": [
            r"F_{ba} = \frac{F_{bf} + F_{bh} \frac{h}{3 b}}{1 + \frac{h}{3 b}}",
            r"F_{bf} \text{: flange held along both edges}, \quad F_{bh} \text{: web in bending (A-3204)}",
            r"\text{tension: the same average with the values of A-3201 (structural and solid) and } b_t",
            r"b_t > b: \; F_{bt} \le \text{compressive value of a flange of width } b_t",
            r"M_a = \min(F_{ba} S_c, F_{bt} S_t)",
        ],
    },
    "mechanical/A-9009": {
        "group": "aluminium-panels",
        "slug": "a-9009-aa-seam-roof",
        "featured_case": "A-9009-V1",
        "guidance": (
            "Use this for folded aluminium roofs on a wood deck. Narrow pans allow thinner sheet, and long "
            "runs need cleats that let the roof slide when it gets warm."
        ),
        "formulas_latex": [
            r"t_{min} = 0.6096 \text{ mm } (a \le 508 \text{ mm}), \; 0.8128 \text{ mm } (a \le 660.4 \text{ mm, or not residential})",
            r"a_p = a - 3.175 \text{ mm}",
            r"n_c = \left\lceil \frac{L}{304.8} \right\rceil + 1",
            r"n_s = \left\lceil \frac{L}{L_s} \right\rceil, \quad L_s \le 3048 \text{ mm}",
            r"s_r \ge \frac{3}{12}, \quad \text{sealed cross seams for } s_r < \frac{6}{12}",
            r"L \le 9144 \text{ mm with fixed cleats}",
        ],
    },
    "mechanical/A-9010": {
        "group": "aluminium-panels",
        "slug": "a-9010-roof-thermal-movement",
        "featured_case": "A-9010-V1",
        "guidance": (
            "Use this to place the fixed point of a long standing seam sheet. In the middle it halves the "
            "movement at both ends. At the ridge the flashing stays still, but the clips near the eaves need "
            "the most travel."
        ),
        "formulas_latex": [
            r"\Delta_1 = \left( \alpha (T_{max} - T_0) + \alpha_s \Delta T_s \right) x, \quad \Delta_2 = \left( \alpha (T_0 - T_{min}) + \alpha_s \Delta T_s \right) x",
            r"x = x_f \text{ (eaves)}, \quad L - x_f \text{ (ridge)}",
            r"L_{max} = \frac{s_c}{\text{larger strain}}",
            r"U = \frac{\max(\Delta_1, \Delta_2)}{s_c} \le 1",
            r"\sigma_T = E \alpha \Delta T, \quad E = 70000 \text{ MPa}",
        ],
    },
    "mechanical/A-9101": {
        "group": "aluminium-panels",
        "slug": "a-9101-en-sheeting-thickness",
        "featured_case": "A-9101-V4",
        "guidance": (
            "Use this first for thin sheets. Wide flat parts buckle early and count with a smaller thickness. "
            "A folded stiffener splits a wide flange into narrower parts, but it can give way itself, so its "
            "own area is lowered too."
        ),
        "formulas_latex": [
            r"\lambda_p = 1.052 \frac{b_p}{t} \sqrt{\frac{f_o}{E k_\sigma}} \; \left( \cdot \sqrt{\frac{\sigma_{com} \gamma_{M1}}{f_o}} \text{ below the design strength} \right)",
            r"\rho = \begin{cases} 1 & \lambda_p \le 0.517 \\ 0.90 (1 - 0.22 / \lambda_p) / \lambda_p & \lambda_p > 0.517 \end{cases}, \quad t_{eff} = \rho t",
            r"k_\sigma = 4, \; \frac{8.2}{1.05 + \psi}, \; 7.81 - 6.26 \psi + 9.78 \psi^2, \; 5.98 (1 - \psi)^2",
            r"A_s = \frac{t_{eff} b_p}{2} + t b_s + \frac{t_{eff,2} b_{p2}}{2}",
            r"\sigma_{cr,s} = \frac{4.2 \kappa_w E}{A_s} \sqrt{\frac{I_s t^3}{4 b_p^2 (2 b_p + 3 b_s)}} \text{ (one stiffener)}",
            r"\chi_d = \begin{cases} 1 & \lambda_s \le 0.25 \\ 1.155 - 0.62 \lambda_s & \lambda_s < 1.04 \\ 0.53 / \lambda_s & \lambda_s \ge 1.04 \end{cases}, \quad \lambda_s = \sqrt{\frac{f_o}{\sigma_{cr,s}}}",
        ],
    },
    "mechanical/A-9102": {
        "group": "aluminium-panels",
        "slug": "a-9102-en-sheeting-strength",
        "featured_case": "A-9102-V1",
        "guidance": (
            "Use this for the plain strength of one width of sheeting. Take the effective area for even "
            "compression and the effective section modulus for bending, because different parts buckle in "
            "each case."
        ),
        "formulas_latex": [
            r"N_{t,Rd} = \frac{A_g f_o}{\gamma_{M1}} \le F_{net,Rd}",
            r"N_{c,Rd} = \frac{A_{eff} f_o}{\gamma_{M1}}",
            r"M_{c,Rd} = \frac{W_{eff} f_o}{\gamma_{M1}}",
            r"M_{c,Rd} = \frac{f_o}{\gamma_{M1}} \left( W_{el} + 4 (W_{pl} - W_{el}) \left( 1 - \frac{\lambda}{\lambda_{el}} \right) \right) \le \frac{W_{pl} f_o}{\gamma_{M1}}",
            r"U = \max \left( \frac{N_{t,Ed}}{N_{t,Rd}}, \frac{N_{c,Ed}}{N_{c,Rd}}, \frac{M_{Ed}}{M_{c,Rd}} \right)",
        ],
    },
    "mechanical/A-9103": {
        "group": "aluminium-panels",
        "slug": "a-9103-en-sheeting-shear",
        "featured_case": "A-9103-V1",
        "guidance": (
            "Use this near supports of short, heavily loaded spans. High thin webs fold before they yield. A "
            "cleat that keeps the web in shape at the support, or a fold along the web, raises the "
            "resistance."
        ),
        "formulas_latex": [
            r"V_{b,Rd} = \frac{h_w}{\sin \varphi} \cdot \frac{t f_{bv}}{\gamma_{M1}}",
            r"\lambda_w = 0.346 \frac{s_w}{t} \sqrt{\frac{f_o}{E}}",
            r"\text{stiffeners: } \lambda_w = 0.346 \frac{s_d}{t} \sqrt{\frac{5.34 f_o}{k_\tau E}} \ge 0.346 \frac{s_p}{t} \sqrt{\frac{f_o}{E}}",
            r"k_\tau = 5.34 + \frac{2.10}{t} \left( \frac{\Sigma I_s}{s_d} \right)^{1/3}",
            r"f_{bv} = \begin{cases} 0.58 f_o & \lambda_w \le 0.83 \\ 0.48 f_o / \lambda_w & \lambda_w \le 1.40 \text{, or with cleats} \\ 0.67 f_o / \lambda_w^2 & \lambda_w > 1.40 \end{cases}",
        ],
    },
    "mechanical/A-9104": {
        "group": "aluminium-panels",
        "slug": "a-9104-en-sheeting-support",
        "featured_case": "A-9104-V1",
        "guidance": (
            "Use this where a purlin presses on the webs of the sheet. End supports carry only half as much "
            "as inner ones. A wider bearing helps, but it counts in full only when the shear on both sides is "
            "about equal."
        ),
        "formulas_latex": [
            r"R_{w,Rd} = \frac{\alpha t^2 \sqrt{f_o E}}{\gamma_{M1}} \left( 1 - 0.1 \sqrt{\frac{r}{t}} \right) \left( 0.5 + \sqrt{\frac{0.02 l_a}{t}} \right) \left( 2.4 + \left( \frac{\varphi}{90^\circ} \right)^2 \right)",
            r"\text{category 1: } \alpha = 0.075, \; l_a = s_s \le 40 \text{ mm}; \quad \text{category 2: } \alpha = 0.15",
            r"\text{category 2: } l_a = \begin{cases} s_s & \beta_v \le 0.2 \\ 10 \text{ mm} & \beta_v \ge 0.3 \end{cases}",
            r"\beta_v = \frac{|V_1| - |V_2|}{|V_1| + |V_2|}",
            r"\kappa_{a,s} = 1.45 - 0.05 \frac{e_{max}}{t} \le 0.95 + \frac{35000 t^2 e_{min}}{b_d^2 s_p}",
        ],
    },
    "mechanical/A-9105": {
        "group": "aluminium-panels",
        "slug": "a-9105-en-sheeting-combined",
        "featured_case": "A-9105-V1",
        "guidance": (
            "Use this at inner supports, where the moment and the reaction are largest at the same place, and "
            "for sheets that also carry an axial force. Run it for each place that may govern."
        ),
        "formulas_latex": [
            r"U_{NM} = \frac{N_{Ed}}{N_{Rd}} + \frac{M_{tot}}{M_{c,Rd}}, \quad M_{tot} = M_{Ed} + N_{Ed} e_N",
            r"\frac{M_{tot}}{M_{c,Rd}} - \frac{N_{Ed}}{N_{Rd}} \le 1 \text{ (weaker other edge)}",
            r"U_V = \frac{N_{Ed}}{N_{Rd}} + \frac{M_{tot}}{M_{c,Rd}} + \left( 1 - \frac{M_{f,Rd}}{M_{pl,Rd}} \right) \left( \frac{2 V_{Ed}}{V_{w,Rd}} - 1 \right)^2",
            r"U_F = 0.94 \left( \frac{M_{tot}}{M_{c,Rd}} \right)^2 + \left( \frac{F_{Ed}}{R_{w,Rd}} \right)^2 \le 1",
        ],
    },
    "mechanical/A-9106": {
        "group": "aluminium-panels",
        "slug": "a-9106-en-sheeting-diaphragm",
        "featured_case": "A-9106-V1",
        "guidance": (
            "Use this when the roof sheeting holds the building against wind instead of bracing. The "
            "fasteners nearly always decide, so choose their spacing with care."
        ),
        "formulas_latex": [
            r"V_{Ed} = \frac{q_{Ed} L}{2}, \quad v_{Ed} = \frac{V_{Ed}}{b}, \quad F_e = \frac{q_{Ed} L^2}{8 b}",
            r"\tau_{Ed} = \frac{v_{Ed}}{t} \le \tau_{lim} = \frac{0.25 f_o}{\gamma_{M1}}",
            r"v_s = \frac{F_s}{s_s}, \quad s_s \le 500 \text{ mm}, \quad v_c = \frac{F_c}{s_c}",
            r"v_{Rd} = \min(v_s, v_c)",
            r"r_p = \frac{v_p}{1.4 v_{Rd}} \ge 1, \quad r_m = \frac{v_o}{1.25 v_{Rd}} \ge 1",
            r"r_o \le 0.03, \; \text{ or } 0.15 \text{ with a detailed calculation}",
            r"U = \max \left( \frac{v_{Ed}}{v_{Rd}}, \frac{\tau_{Ed}}{\tau_{lim}} \right)",
        ],
    },
    "mechanical/A-9107": {
        "group": "aluminium-panels",
        "slug": "a-9107-en-sheeting-fasteners",
        "featured_case": "A-9107-V1",
        "guidance": (
            "Use this for cladding and roofing sheets on purlins. Wind suction pulls the sheet over the screw "
            "head or the screw out of the purlin, so check both. Larger washers and more screws help most."
        ),
        "formulas_latex": [
            r"F_{b,Rd} = \frac{2.5 f_m \sqrt{t^3 d}}{\gamma_{M3}} \le F_{b2} \; (t_s = t), \quad \text{linear up to } t_s = 2.5 t",
            r"F_{b2} = \frac{1.5 f_m t d}{\gamma_{M3}} = F_{b,Rd} \; (t_s \ge 2.5 t \text{ or timber})",
            r"F_{net,Rd} = \frac{A_{net} f_u}{\gamma_{M3}}",
            r"\text{screw: } F_{v,Rd} = \frac{380 A_s}{\gamma_{M3}}, \quad F_{t,Rd} = \frac{560 A_s}{\gamma_{M3}}",
            r"\text{rivet: } F_{v,Rd} = \frac{38 d^2}{\gamma_{M3}}, \quad F_{t,Rd} = \frac{47 d^2}{\gamma_{M3}}",
            r"F_{p,Rd} = \begin{cases} 6.1 \alpha_L \alpha_E \alpha_M t f_u \sqrt{d_w / 22} / \gamma_{M3} & \text{screw} \\ 2.35 \alpha_E t f_o / \gamma_{M3} & \text{rivet} \end{cases}",
            r"\alpha_L = 1 \; (f_u < 215 \text{ MPa or } L < 1.5 \text{ m}), \; 1.25 - \frac{L}{6} \text{ up to } 4.5 \text{ m}, \; 0.5",
            r"\text{screw: } F_{o,Rd} = \frac{0.95 f_{u,s} \sqrt{t_s^3 d}}{\gamma_{M3}}",
            r"\text{rivet: } F_{o,Rd} = \frac{0.47 \, t_s d f_{o,s}}{\gamma_{M3}} \text{ (steel)}, \; \frac{0.20 \, t_s d f_{o,s}}{\gamma_{M3}} \text{ (aluminium)}",
            r"U_1 = \frac{F_{t,Ed}}{\min(F_{p,Rd}, F_{o,Rd})} + \frac{F_{v,Ed}}{\min(F_{b,Rd}, F_{net,Rd})}",
            r"U = \max \left( U_1, \frac{F_{v,Ed}}{F_{v,Rd}}, \frac{F_{t,Ed}}{F_{t,Rd}} \right)",
        ],
    },
    "mechanical/A-9108": {
        "group": "aluminium-panels",
        "slug": "a-9108-sp-thin-sheet",
        "featured_case": "A-9108-V2",
        "guidance": (
            "Use this for cladding and roof sheet by the Russian code. It finds the compressive stress at "
            "which the thin faces buckle. Trapezoidal sheet also flattens under load, so it bends more than "
            "a simple beam formula says."
        ),
        "formulas_latex": [
            r"c = 1.16 t \sqrt{\frac{E}{R}}",
            r"w_e = \min(w,\ 2 c), \quad \sigma_m = \frac{R w_e}{w}",
            r"\sigma_e = k_{loc} E \left( \frac{t}{a} \right)^2 \text{ (trapezoidal, bending)}",
            r"\sigma_e = 3.6 E \left( \frac{t}{\max(a, b)} \right)^2 \text{ (trapezoidal, compression)}",
            r"\sigma_e = \frac{0.22 E t}{r} \text{ (wavy, bending)}, \quad \frac{0.12 E t}{r} \text{ (wavy, compression)}",
            r"\sigma_u = \zeta \sigma_e \le R",
            r"U = \frac{\sigma}{\sigma_u}, \quad \frac{\sigma}{\sigma_m} \text{ (flat sheet)}",
            r"f = \alpha f_0",
        ],
    },
    "mechanical/A-9109": {
        "group": "aluminium-panels",
        "slug": "a-9109-en-perforated-sheeting",
        "featured_case": "A-9109-V1",
        "guidance": (
            "Use this for acoustic decks and sun screens. The holes are smeared into a thinner solid sheet. "
            "There is one thickness for strength, another for local buckling and a third for support forces, "
            "so do not mix them."
        ),
        "formulas_latex": [
            r"t_{a,eff} = 1.18 t \left( 1 - \frac{d}{0.9 a} \right)",
            r"t_{b,eff} = t \left( 1.18 \left( 1 - \frac{d}{a} \right) \right)^{1/3}",
            r"t_{c,eff} = t \left( 1 - \left( \frac{d}{a} \right)^2 \frac{s_{per}}{s_w} \right)^{1.5}",
            r"\omega_h = \frac{\pi}{2 \sqrt{3}} \left( \frac{d}{a} \right)^2",
        ],
    },
    "mechanical/A-9110": {
        "group": "aluminium-panels",
        "slug": "a-9110-en-sheeting-deflection",
        "featured_case": "A-9110-V1",
        "guidance": (
            "Use this for the sag under wind, snow or a person on the roof. At working load less of the sheet "
            "has buckled, so its stiffness lies between the full and the effective value. Aluminium sheets "
            "are often limited by sag, not by strength."
        ),
        "formulas_latex": [
            r"I_{eff,ser} = I_{gr} - \frac{\sigma_{gr}}{f_o} (I_{gr} - I_{eff})",
            r"\sigma_{gr} = \frac{M_k}{W_{gr}}, \quad M_k = \frac{q_k l^2}{8} \text{ (three spans: } \frac{q_k l^2}{10} \text{)}",
            r"\delta = k \frac{q_k l^4}{E I_{eff,ser}}",
            r"k = \frac{5}{384}, \; 0.00542, \; 0.00688 \text{ for one, two and three spans}",
        ],
    },
    "mechanical/A-9201": {
        "group": "aluminium-shells",
        "slug": "a-9201-en-shell-axial",
        "featured_case": "A-9201-V1",
        "guidance": (
            "Use this for silo and tank walls pressed from above. Small dents decide how much a thin shell "
            "carries, so the tolerance class matters. Pressure inside smooths dents out, but high pressure "
            "makes the wall fail at its foot."
        ),
        "formulas_latex": [
            r"\sigma_{x,Rd} = \frac{\alpha_x \rho_w \chi_x f_o}{\gamma_{M1}}; \quad \frac{r}{t} \le \frac{0.03 E}{f_o}: \; \frac{f_o}{\gamma_{M1}}",
            r"\sigma_{x,cr} = 0.605 E C_x \frac{t}{r}, \quad \lambda_x = \sqrt{\frac{f_o}{\sigma_{x,cr}}}, \quad \omega = \frac{l}{\sqrt{r t}}",
            r"C_x = \begin{cases} 1.36 - 1.83 / \omega + 2.07 / \omega^2 & \omega \le 1.7 \\ 1 & \omega < 0.5 r / t \\ 1 - \frac{0.2}{C_{xb}} \left( \frac{2 \omega t}{r} - 1 \right) \ge 0.6 & \omega \ge 0.5 r / t \end{cases}",
            r"\alpha_x = \frac{1}{1 + 2.60 \left( \frac{1}{Q} \sqrt{\frac{0.6 E}{f_o}} (\lambda_x - \lambda_0) \right)^{1.44}}",
            r"\chi = \frac{1}{\varphi + \sqrt{\varphi^2 - \lambda^2}} \le 1, \quad \varphi = 0.5 \left( 1 + \mu (\lambda - \lambda_0) + \lambda^2 \right)",
            r"\alpha_{pe} = \alpha_x + (1 - \alpha_x) \frac{\bar{p}}{\bar{p} + 0.3 / \sqrt{\alpha_x}}, \quad \bar{p} = \frac{p r}{t \sigma_{x,cr}}",
            r"\alpha_{pp} = \left( 1 - \left( \frac{\bar{p}}{\lambda_x^2} \right)^2 \right) \left( 1 - \frac{1}{1.12 + s^{1.5}} \right) \frac{s^2 + 1.21 \lambda_x^2}{s (s + 1)}, \quad s = \frac{r}{400 t}",
            r"\omega_0 \le \rho_w = \omega_0 + (1 - \omega_0) \frac{\lambda - \lambda_0}{\lambda_w - \lambda_0} \le 1",
            r"\lambda_w = \lambda_0 + 1.39 (1 - \rho_{o,haz})(\lambda_{w0} - \lambda_0) \le \lambda_{w0}",
        ],
    },
    "mechanical/A-9202": {
        "group": "aluminium-shells",
        "slug": "a-9202-en-shell-pressure",
        "featured_case": "A-9202-V1",
        "guidance": (
            "Use this for tanks under vacuum, empty silos in the wind and pipes under outside pressure. Rings "
            "help most: half the free length gives about twice the pressure. Wind counts as a smaller even "
            "pressure."
        ),
        "formulas_latex": [
            r"\sigma_{\theta,Rd} = \frac{\alpha_\theta \rho_w \chi_\theta f_o}{\gamma_{M1}}; \quad \frac{r}{t} \le 0.21 \sqrt{\frac{E}{f_o}}: \; \frac{f_o}{\gamma_{M1}}",
            r"\sigma_{\theta,cr} = 0.92 E \frac{C_\theta}{\omega} \cdot \frac{t}{r}, \quad \lambda_\theta = \sqrt{\frac{f_o}{\sigma_{\theta,cr}}}, \quad \omega = \frac{l}{\sqrt{r t}}",
            r"\frac{\omega}{C_\theta} \ge 1.63 \frac{r}{t}: \; \sigma_{\theta,cr} = E \left( \frac{t}{r} \right)^2 \left( 0.275 + 2.03 \left( \frac{C_\theta r}{\omega t} \right)^4 \right)",
            r"\alpha_\theta = \frac{1}{1 + 0.2 (1 - \alpha_{ref}) (\lambda_\theta - \lambda_0) / \alpha_{ref}^2}",
            r"\chi = \frac{1}{\varphi + \sqrt{\varphi^2 - \lambda^2}} \le 1, \quad \varphi = 0.5 \left( 1 + \mu (\lambda - \lambda_0) + \lambda^2 \right)",
            r"\sigma_{\theta,Ed} = (q_s + k_w q_w) \frac{r}{t}",
            r"0.65 \le k_w = 0.46 \left( 1 + 0.1 \sqrt{\frac{C_\theta r}{\omega t}} \right) \le 1",
            r"q_{Rd} = \sigma_{\theta,Rd} \frac{t}{r}",
            r"\omega_0 \le \rho_w = \omega_0 + (1 - \omega_0) \frac{\lambda - \lambda_0}{\lambda_w - \lambda_0} \le 1",
            r"\lambda_w = \lambda_0 + 1.39 (1 - \rho_{o,haz})(\lambda_{w0} - \lambda_0) \le \lambda_{w0}",
        ],
    },
    "mechanical/A-9203": {
        "group": "aluminium-shells",
        "slug": "a-9203-en-shell-shear",
        "featured_case": "A-9203-V4",
        "guidance": (
            "Use this for tanks pushed sideways by wind or earthquake, and for tubes in torsion. When "
            "compression, outside pressure and shear act at the same place, enter all three with the results "
            "of the other two calculations."
        ),
        "formulas_latex": [
            r"\tau_{Rd} = \frac{\alpha_\tau \rho_w \chi_\tau f_o}{\sqrt{3} \gamma_{M1}}; \quad \frac{r}{t} \le 0.16 \left( \frac{E}{f_o} \right)^{0.67}: \; \frac{f_o}{\sqrt{3} \gamma_{M1}}",
            r"\tau_{cr} = 0.75 E C_\tau \sqrt{\frac{1}{\omega}} \cdot \frac{t}{r}, \quad \lambda_\tau = \sqrt{\frac{f_o}{\sqrt{3} \tau_{cr}}}, \quad \omega = \frac{l}{\sqrt{r t}}",
            r"C_\tau = \begin{cases} \sqrt{1 + 42 / \omega^3} & \omega \le 10 \\ 1 & \omega < 8.7 r / t \\ \frac{1}{3} \sqrt{\omega t / r} & \omega \ge 8.7 r / t \end{cases}",
            r"\alpha_\tau = \frac{1}{1 + 0.2 (1 - \alpha_{ref}) (\lambda_\tau - \lambda_0) / \alpha_{ref}^2}",
            r"\chi = \frac{1}{\varphi + \sqrt{\varphi^2 - \lambda^2}} \le 1, \quad \varphi = 0.5 \left( 1 + \mu (\lambda - \lambda_0) + \lambda^2 \right)",
            r"I = U_x^{k_x} + U_\theta^{k_\theta} - (\chi_x \chi_\theta)^2 U_x U_\theta + U_\tau^{k_\tau} \le 1",
            r"k_i = 1.25 + 0.75 \chi_i, \quad U_x = \frac{\sigma_{x,Ed}}{\sigma_{x,Rd}}, \; U_\theta = \frac{\sigma_{\theta,Ed}}{\sigma_{\theta,Rd}}, \; U_\tau = \frac{\tau_{Ed}}{\tau_{Rd}}",
            r"U = \max(U_x, U_\theta, U_\tau, I)",
            r"\omega_0 \le \rho_w = \omega_0 + (1 - \omega_0) \frac{\lambda - \lambda_0}{\lambda_w - \lambda_0} \le 1",
            r"\lambda_w = \lambda_0 + 1.39 (1 - \rho_{o,haz})(\lambda_{w0} - \lambda_0) \le \lambda_{w0}",
        ],
    },
    "mechanical/A-9204": {
        "group": "aluminium-shells",
        "slug": "a-9204-en-stepped-shell",
        "featured_case": "A-9204-V1",
        "guidance": (
            "Use this for silos and tanks whose wall gets thicker towards the bottom. Wind on an empty tank "
            "is the usual case, and the thin top courses decide."
        ),
        "formulas_latex": [
            r"l_a: \text{ courses with } t \le 1.5 t_{min}, \quad l_a \le \frac{L}{2}",
            r"l_a \le \frac{L}{3}: \; l_b = l_a, \; l_c = L - 2 l_a; \quad \text{else } l_b = l_c = \frac{L - l_a}{2}",
            r"t_a = \frac{1}{l_a} \sum l_j t_j, \quad t_b, \; t_c \text{ likewise}",
            r"l_{eff} = \frac{l_a}{\kappa}, \quad \kappa = \frac{l_a}{L} \text{ without a value}",
            r"\sigma_{\theta,cr,eff} = 0.92 E \frac{t_a}{\omega r}, \quad \omega = \frac{l_{eff}}{\sqrt{r t_a}}",
            r"\sigma_{\theta,cr,j} = \sigma_{\theta,cr,eff} \frac{t_a}{t_j}",
            r"q_{Rd} = \min_j \left( \alpha_\theta \chi_\theta \frac{f_o}{\gamma_{M1}} \frac{t_j}{r} \right), \; \times 0.90 \text{ with lap joints}",
        ],
    },
    "mechanical/A-9206": {
        "group": "aluminium-shells",
        "slug": "a-9206-en-conical-shell",
        "featured_case": "A-9206-V1",
        "guidance": (
            "Use this for hoppers, cone roofs and transition pieces. Each load is compared with a cylinder "
            "that buckles at the same stress, then the loads are combined."
        ),
        "formulas_latex": [
            r"L = \frac{r_2 - r_1}{\sin \beta}",
            r"N_{Rd} = \min_{r = r_1, r_2} \left( 2 \pi r t \cos \beta \, \sigma_{x,Rd} \right), \quad l_e = L, \; r_e = \frac{r}{\cos \beta}",
            r"\text{pressure, short: } l_e = L, \quad r_e = \frac{0.55 r_1 + 0.45 r_2}{\cos \beta}",
            r"\text{long: } l_e = r_2 \frac{0.53 + 0.125 \beta}{\sin \beta} < L, \quad r_e = 0.71 r_2 \frac{1 - 0.1 \beta}{\cos \beta}",
            r"q_{Rd} = \sigma_{\theta,Rd} \frac{t}{r_e}",
            r"\text{torsion: } r_e = r_1 \cos \beta (1 - \rho^{2.5})^{0.4}, \quad \rho = \frac{L \sin \beta}{r_2}",
            r"T_{Rd} = 2 \pi \tau_{Rd} (r_e \cos \beta)^2 t",
            r"U_i = \sum u^{1.25 + 0.75 \chi} - (\chi_x \chi_\theta)^2 u_x u_\theta, \quad \sigma_{Rd} = \alpha \chi \frac{f_o}{\gamma_{M1}}",
        ],
    },
    "mechanical/A-9208": {
        "group": "aluminium-shells",
        "slug": "a-9208-en-vessel-head",
        "featured_case": "A-9208-V1",
        "guidance": (
            "Use this for thin ends of tanks and tank vehicles. Pressure from inside can also make an end "
            "buckle, because its knuckle is pressed around the circumference."
        ),
        "formulas_latex": [
            r"p_{Rd} = \alpha_\theta \chi_\theta \frac{p_{Rk}}{\gamma_{M1}}, \quad \lambda_\theta = \sqrt{\frac{p_{Rk}}{p_{cr}}}",
            r"\text{outside, dished: } p_{cr} = 1.21 \left( \frac{r_S}{r} \right)^2 \beta^{0.7 \sqrt{r_S / r - 1}} E \left( \frac{t_T}{r_S} \right)^2",
            r"\beta = \max \left[ 0.105 \left( \frac{t_C}{r} \right)^{0.19}, 0.088 \left( \frac{r_T}{r} \right)^{0.23} \right]",
            r"\text{outside, conical: } p_{cr} = \frac{2.42 E \sin \alpha \cos^{1.5} \alpha}{(1 - \nu^2)^{0.75}} \left( \frac{t_T}{r'} \right)^{2.5}",
            r"r' = r - r_T (1 - \cos \alpha) + \sqrt{r_T t_T} \sin \alpha \le r",
            r"\text{outside: } p_{Rk} = f_o \left( 14.5 - \frac{450 f_o}{E} \right) \left( 1 + \frac{2 r_T}{r} + \frac{7.13 r_T^2}{r^2} \right) \frac{\cos \alpha}{(2 r / t_T)^{1.5}}",
            r"\text{inside, dished: } p_{cr} = 100 E \left( \frac{1.85 r_T}{r} + 0.68 \right) \left( \frac{t_T}{r_S} \right)^{2.45}",
            r"\text{inside, conical: } p_{cr} = 1000 E k \left( \frac{t_T}{2 r} \right)^3, \; k = \frac{56300}{\alpha^{2.5}} - 0.71 \text{ or } \frac{\eta r_T}{2 r}",
            r"\text{inside: } p_{Rk} = f_o \left( 1.2 - \frac{120 f_o}{E} \right) \left( 1 + \frac{3.9 r_T}{r} + \frac{67 r_T^2}{r^2} \right) \frac{\cos \alpha}{(2 r / t_T)^{1.25}}",
            r"\text{dished: } \cos \alpha = \frac{r - r_T}{r_S - r_T}",
        ],
    },
    "mechanical/A-9209": {
        "group": "aluminium-shells",
        "slug": "a-9209-en-shell-tolerance",
        "featured_case": "A-9209-V1",
        "guidance": (
            "Use this before the drawings are finished. It shows what better workmanship gains. For thin "
            "walls under compression along the axis the gain is large. Thick walls gain almost nothing."
        ),
        "formulas_latex": [
            r"\sigma_{Rd} = \frac{\alpha \chi f_o}{\gamma_{M1}} \quad \left( \text{shear: } \frac{f_o}{\sqrt{3}} \right)",
            r"\lambda = \sqrt{\frac{f_o}{\sigma_{cr}}}",
            r"\text{axial: } \alpha = \frac{1}{1 + 2.60 \left( \frac{1}{Q} \sqrt{\frac{0.6 E}{f_o}} (\lambda - \lambda_0) \right)^{1.44}}, \quad Q = 16, 25, 40, 50 \text{ or } 60",
            r"\text{hoop, shear: } \alpha = \frac{1}{1 + 0.2 (1 - \alpha_{ref}) (\lambda - \lambda_0) / \alpha_{ref}^2}, \quad \alpha_{ref} = 0.50, 0.65, 0.75, 0.75",
            r"\chi = \frac{1}{\varphi + \sqrt{\varphi^2 - \lambda^2}} \le 1, \quad \varphi = 0.5 \left( 1 + \mu (\lambda - \lambda_0) + \lambda^2 \right)",
            r"c_{min} = \text{lowest class with } \sigma_{Rd} \ge \sigma_{Ed}",
        ],
    },
    "mechanical/A-9304": {
        "group": "aluminium-shells",
        "slug": "a-9304-lattice-dome-buckling",
        "featured_case": "A-9304-V1",
        "guidance": (
            "Use this for a first look at a single-layer dome. Real domes fail far below the value of the "
            "perfect shape, so the knockdown factor decides. Follow it with a nonlinear analysis that "
            "includes shape errors."
        ),
        "formulas_latex": [
            r"B = \frac{2 E A}{\sqrt{3} s}, \quad D = \frac{3 \sqrt{3} E I}{4 s}",
            r"q_{cr} = \frac{4 \sqrt{B D}}{R^2}",
            r"q_a = \frac{\alpha q_{cr}}{K}, \quad U = \frac{q_k}{q_a}",
            r"N = \frac{q_k R s}{2 \sqrt{3}}",
            r"l_w = 2 \pi \left( \frac{D R^2}{B} \right)^{1/4} \ge 4 s",
            r"t_e = \sqrt{\frac{32 D}{3 B}}",
        ],
    },
    "mechanical/A-9305": {
        "group": "aluminium-members",
        "slug": "a-9305-gb-grid-shell-lengths",
        "featured_case": "A-9305-V1",
        "guidance": (
            "Use this for aluminium domes, such as roofs over tanks and halls. Out of the surface a member of "
            "a single-layer shell buckles over more than its own length, because the joints move with it. "
            "That makes deep sections pay off."
        ),
        "formulas_latex": [
            r"\text{space frame: } l_{0x} = l_{0y} = l",
            r"\text{single-layer shell: } l_{0y} = 0.9 l, \quad l_{0x} = 1.6 l",
            r"\lambda_x = \frac{l_{0x}}{i_x}, \quad \lambda_y = \frac{l_{0y}}{i_y}",
        ],
    },
    "mechanical/A-9306": {
        "group": "aluminium-formwork",
        "slug": "a-9306-truss-first-size",
        "featured_case": "A-9306-V1",
        "guidance": (
            "Use this to pick a truss for a stage or an exhibition stand before you ask the maker for load "
            "tables. It takes one simple span. The joints between truss pieces are often weaker than the "
            "chords."
        ),
        "formulas_latex": [
            r"M = \frac{(q + g) L^2}{8} + \frac{P L}{4}, \quad V = \frac{(q + g) L}{2} + \frac{P}{2}",
            r"N_{Ed} = \frac{M}{h} \text{ (two, three chords)}, \; \frac{M}{2 h} \text{ (four)}",
            r"D_{Ed} = \frac{V}{m c \sin \theta}, \quad m = 1 \text{ (two)}, \; 2 \text{ (three, four)}",
            r"c = \frac{h}{\sqrt{h^2 + b^2 / 4}} \text{ (three chords), otherwise } 1",
            r"I = k A_c h^2, \quad k = \tfrac{1}{2} \text{ (two)}, \; \tfrac{2}{3} \text{ (three)}, \; 1 \text{ (four)}",
            r"\delta = \frac{5 (q + g) L^4}{384 E I} + \frac{P L^3}{48 E I} + \delta_s",
            r"\delta_s = \frac{1}{S} \left( \frac{(q + g) L^2}{8} + \frac{P L}{4} \right), \quad S = m c^2 E A_b \sin^2 \theta \cos \theta",
            r"q_{max} = \frac{8}{L^2} \left( \frac{N_c M}{N_{Ed}} - \frac{P L}{4} \right) - g",
            r"U = \max \left( \frac{N_{Ed}}{N_c}, \frac{D_{Ed}}{N_b}, \frac{n \delta}{L} \right)",
        ],
    },
    "mechanical/A-9401": {
        "group": "aluminium-facades",
        "slug": "a-9401-gb-curtain-mullion",
        "featured_case": "A-9401-V1",
        "guidance": (
            "Use this for the upright profiles of a stick curtain wall. Hang them from the top if you can: "
            "they are then in tension and cannot buckle. The deflection often decides the depth of the "
            "profile."
        ),
        "formulas_latex": [
            r"\sigma = \frac{N}{A_n} + \frac{M}{\gamma W_n} \le f, \quad \gamma = 1.05",
            r"\sigma_s = \frac{N}{\varphi A} + \frac{M}{\gamma W (1 - 0.8 N / N_E)} \le f",
            r"N_E = \frac{\pi^2 E A}{1.1 \lambda^2}, \quad \lambda = \frac{l_0}{i} \le 150",
            r"d_f = \frac{5 q_k l^4}{384 E I} \le \frac{l}{180}; \quad \text{cantilever: } \frac{q_k l^4}{8 E I} \le \frac{2 l}{180}",
            r"U = \max \left( \frac{\sigma}{f}, \frac{\sigma_s}{f}, \frac{\lambda}{150}, \frac{d_f}{d_{f,lim}} \right)",
        ],
    },
    "mechanical/A-9402": {
        "group": "aluminium-facades",
        "slug": "a-9402-gb-curtain-transom",
        "featured_case": "A-9402-V1",
        "guidance": (
            "Use this for the level profiles between mullions. They bend sideways from wind and downwards "
            "from the weight of the glass. Glass set in front of the profile also twists it, so enter the "
            "torsion for deep outer covers."
        ),
        "formulas_latex": [
            r"\sigma = \frac{M_x}{\gamma W_{nx}} + \frac{M_y}{\gamma W_{ny}} \le f, \quad \gamma = 1.05",
            r"\tau_y = \frac{V_y S_x}{I_x t_x}, \quad \tau_x = \frac{V_x S_y}{I_y t_y}, \quad \tau + \tau_T \le f_v",
            r"\tau_T = \frac{T}{2 A_k t_k}",
            r"d = \frac{5 q l^4}{384 E I} \le \frac{l}{180}; \quad \text{cantilever: } \frac{q l^4}{8 E I} \le \frac{2 l}{180}",
            r"U = \max \left( \frac{\sigma}{f}, \frac{\tau + \tau_T}{f_v}, \frac{d}{d_{lim}} \right)",
        ],
    },
    "mechanical/A-9403": {
        "group": "aluminium-facades",
        "slug": "a-9403-gb-profile-walls",
        "featured_case": "A-9403-V1",
        "guidance": (
            "Use this when you draw a mullion or transom profile. The clauses on thickness were withdrawn in "
            "2023 in favour of a mandatory code, so check the final walls against that code as well."
        ),
        "formulas_latex": [
            r"\text{transom, aluminium: } t_{min} = 2.0 \text{ mm for } l \le 1.2 \text{ m, otherwise } 2.5 \text{ mm; steel: } 2.5 \text{ mm}",
            r"\text{mullion, aluminium: } t_{min} = 3.0 \text{ mm (open)}, \; 2.5 \text{ mm (closed); steel: } 3.0 \text{ mm}",
            r"\text{screw thread cut in the aluminium: } t_{min} \ge d_s",
            r"r_{max} \text{, free edge: } 17, 15, 13, 12 \text{ (aluminium)}, \; 15 \text{ (Q235)}, \; 12 \text{ (Q345)}",
            r"r_{max} \text{, both edges held: } 50, 45, 40, 35 \text{ (aluminium)}, \; 40 \text{ (Q235)}, \; 33 \text{ (Q345)}",
            r"b_{max} = r_{max} t, \quad U = \max \left( \frac{t_{min}}{t}, \frac{b_0 / t}{r_{max}} \right)",
        ],
    },
    "mechanical/A-9405": {
        "group": "aluminium-facades",
        "slug": "a-9405-gb-mullion-joint",
        "featured_case": "A-9405-V1",
        "guidance": (
            "Use this to set the gap between two storeys of a curtain wall. The gap has to take the summer "
            "heat, the tolerances and the shortening of the building without closing."
        ),
        "formulas_latex": [
            r"d_T = \alpha \Delta T L",
            r"d_m = d_T + d_1 + d_2",
            r"d_{min} = \max(15 \text{ mm}, d_m)",
            r"d_r = d - d_m, \quad l_{min} = 250 \text{ mm (closed mullion)}",
            r"U = \max \left( \frac{d_{min}}{d}, \frac{l_{min}}{l_s} \right)",
        ],
    },
    "mechanical/A-9406": {
        "group": "aluminium-facades",
        "slug": "a-9406-continuous-mullion",
        "featured_case": "A-9406-V2",
        "guidance": (
            "Use this when a mullion has two brackets at one floor or runs over several floors. A short span "
            "at the floor makes the mullion much stiffer, but its brackets get large forces, and one of them "
            "may pull the other way."
        ),
        "formulas_latex": [
            r"M_{i-1} l_i + 2 M_i (l_i + l_{i+1}) + M_{i+1} l_{i+1} = \frac{q}{4} (l_i^3 + l_{i+1}^3)",
            r"M_0 = \frac{q a_1^2}{2}, \quad M_n = \frac{q a_2^2}{2}",
            r"V_i = \frac{q l_i}{2} + \frac{M_{i-1} - M_i}{l_i}",
            r"M_f = \frac{V_i^2}{2 q} - M_{i-1}",
            r"E I \delta'' = -M(x)",
        ],
    },
    "mechanical/A-9407": {
        "group": "aluminium-facades",
        "slug": "a-9407-thermal-break-inertia",
        "featured_case": "A-9407-V1",
        "guidance": (
            "Use this for insulated mullions, where plastic strips join two aluminium shells. The strips slip "
            "a little, so the profile is less stiff than one solid section, above all over short spans."
        ),
        "formulas_latex": [
            r"I_0 = I_1 + I_2, \quad A_r = \frac{A_1 A_2}{A_1 + A_2}, \quad I_c = I_0 + A_r a^2",
            r"\alpha^2 = \frac{c}{E} \left( \frac{1}{A_r} + \frac{a^2}{I_0} \right)",
            r"I_{ef} = \frac{I_c}{1 + \left( \frac{I_c}{I_0} - 1 \right) \frac{384}{5 (\alpha L)^4} \left( \frac{\alpha^2 L^2}{8} - 1 + \frac{1}{\cosh(\alpha L / 2)} \right)}",
            r"\eta = \frac{I_{ef} - I_0}{I_c - I_0}",
            r"\delta = \frac{5 q L^4}{384 E I_{ef}}",
            r"T = \frac{A_r a}{I_c} q \left( \frac{L}{2} - \frac{\tanh(\alpha L / 2)}{\alpha} \right)",
            r"N = \frac{A_r a}{I_c} \left( \frac{q L^2}{8} - \frac{q}{\alpha^2} \left( 1 - \frac{1}{\cosh(\alpha L / 2)} \right) \right)",
            r"\sigma_1 = \frac{N}{A_1} + \left( \frac{q L^2}{8} - N a \right) \frac{e_1}{I_0}, \quad \sigma_2 \text{ likewise}",
            r"U = \max \left( \frac{\sigma_1}{f}, \frac{\sigma_2}{f}, \frac{T}{T_d}, \frac{\delta}{\delta_{lim}} \right)",
        ],
    },
    "mechanical/A-9409": {
        "group": "aluminium-facades",
        "slug": "a-9409-us-glazing-deflection",
        "featured_case": "A-9409-V1",
        "guidance": (
            "Use this to size a mullion for stiffness in the United States. Long spans may bend more, but in "
            "a smaller share of their length. In most curtain walls this limit decides, not the strength."
        ),
        "formulas_latex": [
            r"f_u = \begin{cases} \frac{L}{175} & L \le 4115 \text{ mm} \\ \frac{L}{240} + 6.35 \text{ mm} & L > 4115 \text{ mm} \end{cases}",
            r"n = \frac{L}{f_u}",
            r"I_{req} = \frac{5 w L^4}{384 E f_u}",
            r"f_c = f \text{ or } \frac{5 w L^4}{384 E I}",
            r"U = \frac{f_c}{f_u}",
        ],
    },
    "mechanical/A-9412": {
        "group": "aluminium-facades",
        "slug": "a-9412-gb-bracket-fasteners",
        "featured_case": "A-9412-V1",
        "guidance": (
            "Use this for the small brackets that hold a transom, and for the bolts between a mullion and its "
            "anchor. The load acts beside the fasteners, so it also turns the group."
        ),
        "formulas_latex": [
            r"T = V_y (x_F - x_c) - V_x (y_F - y_c), \quad \sum r^2 = \sum \left( (x_i - x_c)^2 + (y_i - y_c)^2 \right)",
            r"N_x = \frac{V_x}{n} - \frac{T (y_i - y_c)}{\sum r^2}, \quad N_y = \frac{V_y}{n} + \frac{T (x_i - x_c)}{\sum r^2}",
            r"N_{max} = \max \sqrt{N_x^2 + N_y^2}",
            r"N_v = n_v \frac{\pi d_e^2}{4} f_v",
            r"N_c = d t f_c",
            r"\text{transom: } t_b \ge 3 \text{ mm; building: at least } 2 \text{ bolts}, \; d \ge 10 \text{ mm}",
            r"U = \max \left( \frac{N_{max}}{N_v}, \frac{N_{max}}{N_c} \right)",
        ],
    },
    "mechanical/A-9501": {
        "group": "aluminium-formwork",
        "slug": "a-9501-gb-formwork-panel",
        "featured_case": "A-9501-V2",
        "guidance": (
            "Use this for slab and wall panels of aluminium formwork. The whole panel bends between its "
            "supports, and the thin face plate bends between the ribs. Check both."
        ),
        "formulas_latex": [
            r"M = \frac{q_d b L^2}{8}, \quad \sigma = \frac{M}{W_a} \le f_a",
            r"v = \frac{5 q_k b L^4}{384 E I_a}",
            r"v_{lim} = \min \left( \frac{L}{400}, 1.5 \text{ mm} \right), \quad v_{f,lim} = \min \left( \frac{l}{400}, 1.5 \text{ mm} \right)",
            r"\sigma_f = \frac{6 m q_d l^2}{t^2}",
            r"v_f = \frac{k q_k l^4}{B}, \quad B = \frac{E t^3}{12 (1 - \nu^2)}",
            r"U = \max \left( \frac{\sigma}{f_a}, \frac{v}{v_{lim}}, \frac{\sigma_f}{f_f}, \frac{v_f}{v_{f,lim}} \right)",
        ],
    },
    "mechanical/A-9502": {
        "group": "aluminium-formwork",
        "slug": "a-9502-gb-formwork-corner",
        "featured_case": "A-9502-V1",
        "guidance": (
            "Use this for the angle between wall and slab forms, which carries the end of the slab panels. It "
            "also gives the spacing of the props that stay when the panels come out early."
        ),
        "formulas_latex": [
            r"P = \frac{q L}{2} \text{, or the given load } P_e",
            r"M = P a",
            r"\sigma = \frac{6 M}{t^2} \le f_a",
            r"t_{req} = \sqrt{\frac{6 M}{f_a}}",
            r"s_{max} = 1300 \text{ mm}",
            r"n_p = 1 \; (b_b \le 350 \text{ mm}), \; 2 \; (\le 700 \text{ mm}), \; 3 \text{ (wider)}",
            r"U = \max \left( \frac{\sigma}{f_a}, \frac{s}{s_{max}} \right)",
        ],
    },
    "mechanical/A-9503": {
        "group": "aluminium-formwork",
        "slug": "a-9503-gb-formwork-limits",
        "featured_case": "A-9503-V2",
        "guidance": (
            "Use this to judge a deflection you have already worked out. The parts add up between the prop "
            "and the concrete, so the sum has a limit of its own."
        ),
        "formulas_latex": [
            r"\text{panel: } v_{lim} = \min \left( \frac{L}{400}, 1.5 \text{ mm} \right)",
            r"\text{waler: } v_{lim} = \min \left( \frac{L}{500}, 2.0 \text{ mm} \right)",
            r"\text{prop: } v_{lim} = \frac{L}{1000}",
            r"v_s = \sum v \le 2 \text{ mm (fair-faced concrete) or } 3 \text{ mm (plain concrete)}",
            r"U = \max \left( \frac{v}{v_{lim}}, \frac{v_s}{v_{s,lim}} \right)",
        ],
    },
    "mechanical/A-9506": {
        "group": "aluminium-decks",
        "slug": "a-9506-stage-truss-coupling",
        "featured_case": "A-9506-V2",
        "guidance": (
            "Use this for stage and exhibition trusses joined with spigots and pins. Holes in trusses that "
            "are used often wear out first. Enter the elastic limit from tests, so that the pins do not "
            "become loose."
        ),
        "formulas_latex": [
            r"F_t = \frac{M}{h n_t} + \frac{N}{n}, \quad F_c = \frac{M}{h (n - n_t)} - \frac{N}{n}",
            r"F_1 = 2 \cdot 0.6 \cdot \frac{\pi d^2}{4} \cdot \frac{f_{up}}{\gamma_{Mp}}",
            r"F_2 = \frac{1.5 D_s d \min(f_{os}, f_{yp})}{\gamma_{M1}}, \quad F_3 = \frac{1.5 \cdot 2 t d \min(f_{or}, f_{yp})}{\gamma_{M1}}",
            r"F_4 = 0.9 \left( \frac{\pi D_s^2}{4} - d D_s \right) \frac{f_{us}}{\gamma_{M2}}",
            r"F_5 = 0.9 \left( \frac{\pi (D_r^2 - (D_r - 2 t)^2)}{4} - 2 d t \right) \frac{f_{ur}}{\gamma_{M2}}",
            r"F_6 = \frac{A_c f_{haz}}{\gamma_{M1}}",
            r"F_{Rd} = \min(F_1, \ldots, F_6), \quad M_{Rd} = F_{Rd} n_t h",
            r"U = \max \left( \frac{F_t}{F_{Rd}}, \frac{F_c}{\min(F_1, F_2, F_3, F_6)} \right)",
            r"U_{ser} = \frac{M_{ser}}{h n_t F_{el}}",
        ],
    },
    "mechanical/A-9507": {
        "group": "aluminium-formwork",
        "slug": "a-9507-gb-formwork-waler",
        "featured_case": "A-9507-V1",
        "guidance": (
            "Use this for the steel tubes and ties of wall formwork. The pressure of the wet concrete is "
            "largest at the bottom, so the lowest walers and ties decide."
        ),
        "formulas_latex": [
            r"M = \frac{q_d b a^2}{8}, \quad V = \frac{q_d b a}{2}",
            r"\sigma = \frac{M}{W_s} \le f_s",
            r"\tau = \frac{V S_0}{I_s t_w} \le f_{vs}",
            r"v = \frac{5 q_k b a^4}{384 E_s I_s} \le v_{lim} = \min \left( \frac{a}{500}, 2 \text{ mm} \right)",
            r"N = a b q_d < N_t",
            r"d_{min} = 22 \text{ mm for walls from } 600 \text{ mm, otherwise } 18 \text{ mm}",
            r"U = \max \left( \frac{\sigma}{f_s}, \frac{\tau}{f_{vs}}, \frac{v}{v_{lim}}, \frac{N}{N_t} \right)",
        ],
    },
    "mechanical/A-9508": {
        "group": "aluminium-formwork",
        "slug": "a-9508-gb-formwork-stability",
        "featured_case": "A-9508-V2",
        "guidance": (
            "Check this twice: before pouring, when the light form stands in the wind, and during pouring, "
            "when the pump pushes on it. Take the smallest weight that is surely there."
        ),
        "formulas_latex": [
            r"Q_p = k_p (G_1 + G_2), \quad Q_0 = Q_w + Q_p",
            r"M_0 = \frac{Q_w h}{2} + k_p G_1 h + \frac{k_p G_2 h}{2}",
            r"Q_R = \mu G_R",
            r"K_s = \frac{Q_R}{Q_0} \ge 1.05, \quad K_o = \frac{M_R}{M_0} \ge 1.05",
            r"U = \frac{1.05}{\min(K_s, K_o)}",
        ],
    },
    "mechanical/A-9601": {
        "group": "aluminium-decks",
        "slug": "a-9601-footbridge-first-size",
        "featured_case": "A-9601-V1",
        "guidance": (
            "Use this at the start of a footbridge design. Aluminium has a third of the stiffness of steel, "
            "so deflection or frequency nearly always decides the depth of the girders."
        ),
        "formulas_latex": [
            r"g_1 = \frac{g B}{n}, \quad q_1 = \frac{q B}{n}, \quad m = \frac{g_1}{9.80665}",
            r"M_{Ed} = (\gamma_G g_1 + \gamma_Q q_1) \frac{L^2}{8}, \quad W_{req} = \frac{M_{Ed}}{f_d}",
            r"I_d = \frac{5 q_1 L^3 n_d}{384 E}",
            r"I_f = \frac{m}{E} \left( \frac{2 L^2 f_{min}}{\pi} \right)^2, \quad I_{req} = \max(I_d, I_f)",
            r"h_b = \frac{2 I_{req}}{W_{req}}",
            r"f = \frac{\pi}{2 L^2} \sqrt{\frac{E I}{m}}, \quad w = \frac{5 q_1 L^4}{384 E I}",
            r"U = \max \left( \frac{I_d}{I}, \frac{f_{min}}{f}, \frac{M_{Ed}}{W f_d} \right)",
        ],
    },
    "mechanical/A-9602": {
        "group": "aluminium-decks",
        "slug": "a-9602-deck-wheel-load",
        "featured_case": "A-9602-V2",
        "guidance": (
            "Use this for the top sheet of a deck between two webs, or for a whole hollow panel between its "
            "beams. Add the stress of the bridge as a whole before you check fatigue."
        ),
        "formulas_latex": [
            r"\text{sheet: } D_x = D_y = H = \frac{E t^3}{12 (1 - \nu^2)}, \quad W_x = W_y = \frac{t^2}{6}; \quad \text{panel: } \nu = 0",
            r"\alpha = \frac{m \pi}{a}, \quad \beta = \frac{n \pi}{b}",
            r"q_{mn} = \frac{16}{\pi^2 c_x c_y m n} \sin \frac{\alpha c_x}{2} \sin \frac{\beta c_y}{2} \sum \varphi P_i \sin \alpha x_i \sin \beta y_i",
            r"w_{mn} = \frac{q_{mn}}{D_x \alpha^4 + 2 H \alpha^2 \beta^2 + D_y \beta^4}",
            r"w = \sum \sum w_{mn} \sin \alpha x \sin \beta y",
            r"m_x = c D_x \sum \sum (\alpha^2 + \nu \beta^2) w_{mn} \sin \alpha x \sin \beta y, \; m_y \text{ likewise}",
            r"\sigma_x = \frac{m_x}{W_x}, \quad \sigma_y = \frac{m_y}{W_y}",
            r"U = \max \left( \frac{\sigma_x}{f_d}, \frac{\sigma_y}{f_d}, \frac{w}{w_{lim}} \right)",
        ],
    },
    "mechanical/A-9603": {
        "group": "aluminium-facades",
        "slug": "a-9603-gb-aluminium-railing",
        "featured_case": "A-9603-V1",
        "guidance": (
            "Use this for railings on stairs, balconies and platforms. The base of the post decides most of "
            "the time. A weld there softens the metal just where the moment is largest, so compare it with a "
            "clamped or sleeved base."
        ),
        "formulas_latex": [
            r"M_p = q_h a h, \quad V_p = q_h a",
            r"\sigma_p = \frac{M_p}{\gamma_x W_p} \le \rho_{haz} f",
            r"\sigma_r = \frac{q a^2}{8 W}; \quad \text{three or more bays: } \frac{q a^2}{10 W}",
            r"\sigma_r = \max(\sigma_h, \sigma_v) \; \text{ or } \; \sigma_h + \sigma_v",
            r"\delta_p = \frac{q_h}{\gamma_Q} \cdot \frac{a h^3}{3 E I_p}",
        ],
    },
    "mechanical/A-9604": {
        "group": "aluminium-decks",
        "slug": "a-9604-leaning-ladder",
        "featured_case": "A-9604-V1",
        "guidance": (
            "Use this to check the side rails of a ladder and the angle at which its foot holds. The need for "
            "grip is largest when the user stands at the top."
        ),
        "formulas_latex": [
            r"P_n = \gamma P \cos \alpha, \quad g = \frac{\gamma G \cos \alpha}{L}, \quad F = P_n \left( 1 - \frac{x}{L} \right) + \frac{g L}{2}",
            r"M = \kappa \max_s \left( F s - \frac{g s^2}{2} - P_n \langle s - x \rangle \right), \quad \sigma = \frac{M}{W}",
            r"w = \frac{\kappa \cos \alpha}{E I} \left[ \frac{P e (3 L^2 - 4 e^2)}{48} + \frac{5 G L^3}{384} \right], \quad e = \min(x, L - x)",
            r"H_w = \frac{(P x + G L / 2) \cos \alpha}{L \sin \alpha}, \quad V_f = P + G",
            r"\mu_x = \frac{H_w}{V_f}, \quad \mu_L = \frac{P + G/2}{(P + G) \tan \alpha}",
            r"U = \max \left( \frac{\sigma}{f_d}, \frac{\mu_L}{\mu} \right)",
        ],
    },
    "mechanical/A-9605": {
        "group": "aluminium-decks",
        "slug": "a-9605-bar-grating",
        "featured_case": "A-9605-V1",
        "guidance": (
            "Use this for aluminium gratings, walkway planks and platform decking. Enter the values of one "
            "bearing bar from the maker, and check the deflection first, because it usually decides."
        ),
        "formulas_latex": [
            r"n_b = \left\lfloor \frac{b_P}{s} \right\rfloor \ge 1",
            r"M = \gamma \left( \frac{q s L^2}{8} + \frac{P L}{4 n_b} \right), \quad \sigma = \frac{M}{W}",
            r"w = \frac{5 q s L^4}{384 E I} + \frac{P L^3}{48 E I n_b}",
            r"U_\sigma = \frac{\sigma}{f_d}, \quad U_w = \frac{w}{\min(L / n_d, w_{lim})}, \quad U = \max(U_\sigma, U_w)",
            r"q_{max} = \min \left( \frac{8 f_d W}{\gamma s L^2}, \frac{384 E I \min(L / n_d, w_{lim})}{5 s L^4} \right)",
            r"L_{max}: \; U(L_{max}) = 1",
        ],
    },
    "mechanical/A-9607": {
        "group": "aluminium-decks",
        "slug": "a-9607-aluminium-flagpole",
        "featured_case": "A-9607-P1",
        "guidance": (
            "Use this for a flagpole or a light pole that stands free. The flag often pulls harder than the "
            "wind on the pole. A weld at the base softens the metal there, so choose the base type with "
            "care."
        ),
        "formulas_latex": [
            r"C_h = 0.86 \ (z \le 5 \text{ m}), \quad 2.01 \left( \frac{z}{274} \right)^{2/9.5}",
            r"C_d = 1.10 \ (V d < 5.33), \quad \frac{9.69}{(V d)^{1.3}}, \quad 0.45 \ (V d > 10.66 \text{ m}^2/\text{s})",
            r"W_P = \sum 0.613 V^2 C_d C_h G A_i, \quad M_P = \sum W_i z_i",
            r"W_F = 0.0730 V^2 \sqrt{b l}\, C_h G \text{ (nylon, cotton)}, \quad 0.1022 V^2 \sqrt{b l}\, C_h G \text{ (polyester)}",
            r"W_T = W_P + W_F + W_h, \quad W_h = 0.613 V^2 C_h G A_h",
            r"M_T = M_P + W_F \left( L - \frac{b}{2} \right) + W_h L",
            r"f_a = \frac{D_P}{A}, \quad f_b = \frac{M_T}{S}, \quad f_v = \frac{2 W_T}{A}",
            r"F_b = 1.33 \cdot 124 \ (r_w \le 33), \quad 1.33 (190.6 - 11.67 \sqrt{r_w}), \quad F_v = 1.33 \cdot 59 \text{ (MPa)}",
            r"F_b = 1.33 \cdot 55 \ (r_w \le 62), \quad 1.33 (88.3 - 4.21 \sqrt{r_w}), \quad F_v = 1.33 \cdot 27 \text{ (welded)}",
            r"C_A = 1 - \frac{(0.38 D_{P0} + P_T (I_B/I_T)^{1/3}) L^2}{0.52 \cdot 2.46 E I_B}",
            r"U = \frac{f_a}{0.6 F_y \cdot 1.33} + \frac{f_b}{C_A F_b} + \left( \frac{f_v}{F_v} \right)^2",
            r"F_a = \frac{\pi^2 E}{1.95 (2 L / r)^2}",
        ],
    },
    "mechanical/A-9609": {
        "group": "aluminium-decks",
        "slug": "a-9609-bonded-plate-beam",
        "featured_case": "A-9609-V1",
        "guidance": (
            "Use this to strengthen an aluminium beam with a glued plate. The glue fails at the end of the "
            "plate first, so end the plate where the moment is small. Warm weather loads the glue as well, "
            "because carbon hardly grows."
        ),
        "formulas_latex": [
            r"z = y_b + t_g + \frac{t_p}{2}, \quad S = \frac{1}{E A} + \frac{z^2}{E I} + \frac{1}{E_p b_p t_p}, \quad e_T = (\alpha_a - \alpha_p) \Delta T",
            r"\lambda^2 = \frac{G_g b_p S}{t_g}, \quad c = \frac{L}{2} - a, \quad k = \frac{z}{E I}, \quad e_q = \frac{k q}{\lambda^2}",
            r"M = M_0 + \frac{q L^2}{8}, \quad M_a = \frac{q a (L - a)}{2}, \quad V_a = q \left( \frac{L}{2} - a \right)",
            r"F_p = \frac{1}{S} \left( \frac{k q L^2}{8} + e_T - e_q - \frac{k M_a + e_T - e_q}{\cosh(\lambda c)} \right), \quad \sigma_p = \frac{F_p}{b_p t_p}",
            r"\sigma_b = \frac{M y_b}{I} - F_p \left( \frac{1}{A} + \frac{z y_b}{I} \right), \quad \sigma_t = -\frac{M y_t}{I} + F_p \left( \frac{z y_t}{I} - \frac{1}{A} \right)",
            r"\tau_0 = \frac{G_g}{t_g} \left( \frac{(k M_a + e_T - e_q) \tanh(\lambda c)}{\lambda} + \frac{k V_a}{\lambda^2} \right)",
            r"I_c = I + \frac{z^2}{1/A + E/(E_p b_p t_p)}",
            r"U_a = \frac{\max(|\sigma_b|, |\sigma_t|) \gamma_{M1}}{f_o}, \quad U_p = \frac{|\sigma_p| \gamma_p}{k_p f_{pk}}, \quad U_g = \frac{|\tau_0| \gamma_g}{\tau_k}",
            r"U = \max(U_a, U_p, U_g), \quad U_0 = \frac{\max(y_b, y_t) M \gamma_{M1}}{I f_o}",
        ],
    },
    "mechanical/A-9610": {
        "group": "aluminium-decks",
        "slug": "a-9610-helideck-plate",
        "featured_case": "A-9610-V1",
        "guidance": (
            "Use this for the first sizes of an aluminium helideck. The landing force is two or three times "
            "the weight of the helicopter. Near welds the metal is soft, so keep them away from places with "
            "high stress."
        ),
        "formulas_latex": [
            r"P_v = C g M, \quad C = 2.0 \text{ or } 3.0, \quad P_h = 0.2 P_v",
            r"p = \frac{f P_v}{a b}",
            r"m_p = \frac{38}{(b/s)^2 - 4.7 b/s + 6.5}",
            r"t_{min} = \frac{62.4 k_a k_{pl} \sqrt{k_w b s p}}{\sqrt{m_p \sigma_f}}",
            r"k_a = 1.1 - 0.25 \frac{s}{l}, \quad 0.85 \le k_a \le 1, \quad k_w = 1.3 - \frac{4.2}{(a/s + 1.8)^2} \le 1",
            r"m_s = \frac{r}{(a/l)^2 - 4.7 a/l + 6.5}, \quad r = 29 \text{ or } 38",
            r"Z_{min} = \frac{1.34 \cdot 10^6 k_z l a b p}{m_s \sigma_f}, \quad k_z = \begin{cases} 1 & b/s \le 0.6 \\ 1.15 - 0.025 \frac{b}{s} & b/s > 0.6 \end{cases}",
            r"U_t = \frac{t_{min}}{t}, \quad U_Z = \frac{Z_{min}}{Z}",
        ],
    },
    "mechanical/A-9701": {
        "group": "aluminium-basis",
        "slug": "a-9701-aluminium-takeoff",
        "featured_case": "A-9701-V1",
        "guidance": (
            "Use this for orders, transport and dead load. Enter each profile with its area from the die "
            "drawing. The coated surface helps to price anodising or powder coating."
        ),
        "formulas_latex": [
            r"m_0 = \rho \sum n A l",
            r"m = m_0 (1 + z)",
            r"G = m g, \quad g = 9.80665 \text{ m/s}^2",
            r"S = \sum n p l, \quad m_A = \frac{m}{A_0}",
        ],
    },
    "mechanical/A-9706": {
        "group": "aluminium-basis",
        "slug": "a-9706-steel-to-aluminium",
        "featured_case": "A-9706-V1",
        "guidance": (
            "Use this for a first idea when a steel part is to become lighter. If stiffness decides, a "
            "section of the same shape saves about two fifths of the mass, and a deeper aluminium profile "
            "saves more."
        ),
        "formulas_latex": [
            r"I_a = I_s \frac{E_s}{E_a}, \quad W_a = W_s \frac{f_s}{f_a}, \quad A_a = A_s \frac{f_s}{f_a}, \quad E_a = 70000 \text{ MPa}",
            r"k = \left( \frac{E_s}{E_a} \right)^{1/4} \text{ (stiffness)}, \quad \max \left( \left( \frac{f_s}{f_a} \right)^{1/3}, \sqrt{\frac{f_s}{f_a}} \right) \text{ (strength)}",
            r"k_t = \left( \frac{E_s}{E_a} \right)^{1/3} \text{ (stiffness)}, \quad \max \left( \sqrt{\frac{f_s}{f_a}}, \frac{f_s}{f_a} \right) \text{ (strength)}",
            r"\frac{m_a}{m_s} = k^2 \frac{\rho_a}{\rho_s}, \quad m_t = k_t \frac{\rho_a}{\rho_s}",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
ALUMINIUM_SYMBOLS = {
    "1−ρ_o": r"1−\rho_o",
    "39·ε": r"39·\varepsilon",
    "A_ch": r"A_{ch}",
    "A_cn": r"A_{cn}",
    "A_eff": r"A_{eff}",
    "A_en": r"A_{en}",
    "A_ep": r"A_{ep}",
    "A_fc": r"A_{fc}",
    "A_fe": r"A_{fe}",
    "A_haz": r"A_{haz}",
    "A_min": r"A_{min}",
    "A_net": r"A_{net}",
    "A_nt": r"A_{nt}",
    "A_nv": r"A_{nv}",
    "A_pe": r"A_{pe}",
    "A_st": r"A_{st}",
    "A_tn": r"A_{tn}",
    "A_w/A": r"A_w/A",
    "B_p,Rd": r"B_{p,Rd}",
    "B_y'": r"B_{y'}",
    "D_Ed": r"D_{Ed}",
    "D_y,eff": r"D_{y,eff}",
    "E_s/E": r"E_s/E",
    "E_s/E_a": r"E_s/E_a",
    "E_t,cr": r"E_{t,cr}",
    "E_θ": r"E_{\theta}",
    "F_15": r"F_{15}",
    "F_16": r"F_{16}",
    "F_2a": r"F_{2a}",
    "F_2b": r"F_{2b}",
    "F_Ed": r"F_{Ed}",
    "F_Rd": r"F_{Rd}",
    "F_ab": r"F_{ab}",
    "F_av": r"F_{av}",
    "F_b,1": r"F_{b,1}",
    "F_b,Rd": r"F_{b,Rd}",
    "F_ba": r"F_{ba}",
    "F_bf": r"F_{bf}",
    "F_bh": r"F_{bh}",
    "F_br": r"F_{br}",
    "F_bt": r"F_{bt}",
    "F_bu": r"F_{bu}",
    "F_by": r"F_{by}",
    "F_cr": r"F_{cr}",
    "F_cy": r"F_{cy}",
    "F_cyw": r"F_{cyw}",
    "F_ec": r"F_{ec}",
    "F_min": r"F_{min}",
    "F_net,Rd": r"F_{net,Rd}",
    "F_o,Rd": r"F_{o,Rd}",
    "F_p,C": r"F_{p,C}",
    "F_p,Rd": r"F_{p,Rd}",
    "F_pw": r"F_{pw}",
    "F_rb": r"F_{rb}",
    "F_rc": r"F_{rc}",
    "F_s,Rd": r"F_{s,Rd}",
    "F_ser": r"F_{ser}",
    "F_sf": r"F_{sf}",
    "F_su": r"F_{su}",
    "F_suw": r"F_{suw}",
    "F_sy": r"F_{sy}",
    "F_syw": r"F_{syw}",
    "F_t,Ed": r"F_{t,Ed}",
    "F_t,Rd": r"F_{t,Rd}",
    "F_tu": r"F_{tu}",
    "F_tuw": r"F_{tuw}",
    "F_ty": r"F_{ty}",
    "F_tyw": r"F_{tyw}",
    "F_v,Ed": r"F_{v,Ed}",
    "F_v,Rd": r"F_{v,Rd}",
    "F_v,red": r"F_{v,red}",
    "F_w,Rd": r"F_{w,Rd}",
    "H_Ed": r"H_{Ed}",
    "H_φ": r"H_{\varphi}",
    "I_ch": r"I_{ch}",
    "I_ef": r"I_{ef}",
    "I_eff": r"I_{eff}",
    "I_eff,ser": r"I_{eff,ser}",
    "I_f,min": r"I_{f,min}",
    "I_gr": r"I_{gr}",
    "I_min": r"I_{min}",
    "I_req": r"I_{req}",
    "I_ser": r"I_{ser}",
    "I_sl": r"I_{sl}",
    "I_st": r"I_{st}",
    "I_u + I_v": r"I_u + I_v",
    "I_ω": r"I_{\omega}",
    "K_MR": r"K_{MR}",
    "K_MV": r"K_{MV}",
    "K_gt": r"K_{gt}",
    "K_yz": r"K_{yz}",
    "L/r": r"L/r",
    "L/δ": r"L/\delta",
    "L_b/r_ye": r"L_b/r_{ye}",
    "L_cr": r"L_{cr}",
    "L_eff": r"L_{eff}",
    "L_max": r"L_{max}",
    "L_req": r"L_{req}",
    "L_w/r": r"L_w/r",
    "M_1/M_2": r"M_1/M_2",
    "M_25": r"M_{25}",
    "M_50": r"M_{50}",
    "M_75": r"M_{75}",
    "M_Ed": r"M_{Ed}",
    "M_II": r"M_{II}",
    "M_Ib": r"M_{Ib}",
    "M_Is": r"M_{Is}",
    "M_Rd": r"M_{Rd}",
    "M_Rx": r"M_{Rx}",
    "M_V,Rd": r"M_{V,Rd}",
    "M_b,0": r"M_{b,0}",
    "M_b,Rd": r"M_{b,Rd}",
    "M_b,fi,Rd": r"M_{b,fi,Rd}",
    "M_c,Rd": r"M_{c,Rd}",
    "M_c,Rd,com": r"M_{c,Rd,com}",
    "M_c,Rd,ten": r"M_{c,Rd,ten}",
    "M_c/M_m": r"M_c/M_m",
    "M_ch": r"M_{ch}",
    "M_cr": r"M_{cr}",
    "M_eq": r"M_{eq}",
    "M_f,Rd": r"M_{f,Rd}",
    "M_fN": r"M_{fN}",
    "M_fi,Ed": r"M_{fi,Ed}",
    "M_fi,Rd": r"M_{fi,Rd}",
    "M_mF": r"M_{mF}",
    "M_max": r"M_{max}",
    "M_mq": r"M_{mq}",
    "M_o,Rd": r"M_{o,Rd}",
    "M_o1": r"M_{o1}",
    "M_o2": r"M_{o2}",
    "M_pl,Rd": r"M_{pl,Rd}",
    "M_sF": r"M_{sF}",
    "M_ser": r"M_{ser}",
    "M_sq": r"M_{sq}",
    "M_tot": r"M_{tot}",
    "M_u,Rd": r"M_{u,Rd}",
    "M_us": r"M_{us}",
    "M_v,Rd": r"M_{v,Rd}",
    "M_w,Rd": r"M_{w,Rd}",
    "M_y,Rd": r"M_{y,Rd}",
    "M_z,Rd": r"M_{z,Rd}",
    "N_Ed": r"N_{Ed}",
    "N_Rd": r"N_{Rd}",
    "N_Rr": r"N_{Rr}",
    "N_V,Rd": r"N_{V,Rd}",
    "N_b,Rd": r"N_{b,Rd}",
    "N_b,fi,Rd": r"N_{b,fi,Rd}",
    "N_c,Ed": r"N_{c,Ed}",
    "N_c,Rd": r"N_{c,Rd}",
    "N_cb": r"N_{cb}",
    "N_ch": r"N_{ch}",
    "N_cr": r"N_{cr}",
    "N_eff": r"N_{eff}",
    "N_f,Rd": r"N_{f,Rd}",
    "N_fi,Ed": r"N_{fi,Ed}",
    "N_fi,Rd": r"N_{fi,Rd}",
    "N_lim": r"N_{lim}",
    "N_max": r"N_{max}",
    "N_min": r"N_{min}",
    "N_o,Rd": r"N_{o,Rd}",
    "N_req": r"N_{req}",
    "N_st": r"N_{st}",
    "N_t,Ed": r"N_{t,Ed}",
    "N_t,Rd": r"N_{t,Rd}",
    "N_tb": r"N_{tb}",
    "N_tpb": r"N_{tpb}",
    "N_u,Rd": r"N_{u,Rd}",
    "N_u,h": r"N_{u,h}",
    "N_u,w": r"N_{u,w}",
    "N_vb": r"N_{vb}",
    "N_w,Rd": r"N_{w,Rd}",
    "Q/F": r"Q/F",
    "R/t": r"R/t",
    "R_Rd": r"R_{Rd}",
    "R_max": r"R_{max}",
    "R_min": r"R_{min}",
    "R_w,Rd": r"R_{w,Rd}",
    "S_req": r"S_{req}",
    "T_Ed": r"T_{Ed}",
    "T_Rd": r"T_{Rd}",
    "T_max": r"T_{max}",
    "T_min": r"T_{min}",
    "U_MV": r"U_{MV}",
    "U_NM": r"U_{NM}",
    "U_eq": r"U_{eq}",
    "U_ser": r"U_{ser}",
    "U_vt": r"U_{vt}",
    "U_σ": r"U_{\sigma}",
    "U_τ": r"U_{\tau}",
    "V_Ed": r"V_{Ed}",
    "V_Rd": r"V_{Rd}",
    "V_T,Rd": r"V_{T,Rd}",
    "V_b,Rd": r"V_{b,Rd}",
    "V_eff,Rd": r"V_{eff,Rd}",
    "V_f,Rd": r"V_{f,Rd}",
    "V_fi,Ed": r"V_{fi,Ed}",
    "V_fi,Rd": r"V_{fi,Rd}",
    "V_in": r"V_{in}",
    "V_max": r"V_{max}",
    "V_w,Rd": r"V_{w,Rd}",
    "V_y,Rd": r"V_{y,Rd}",
    "W_1ex": r"W_{1ex}",
    "W_2ex": r"W_{2ex}",
    "W_T,pl": r"W_{T,pl}",
    "W_eff": r"W_{eff}",
    "W_el": r"W_{el}",
    "W_el,h": r"W_{el,h}",
    "W_es": r"W_{es}",
    "W_ex": r"W_{ex}",
    "W_gr": r"W_{gr}",
    "W_net": r"W_{net}",
    "W_nx": r"W_{nx}",
    "W_ny": r"W_{ny}",
    "W_pl": r"W_{pl}",
    "W_pl,h": r"W_{pl,h}",
    "W_pl,haz": r"W_{pl,haz}",
    "W_req": r"W_{req}",
    "W_x1": r"W_{x1}",
    "W_x2": r"W_{x2}",
    "Y_lim": r"Y_{lim}",
    "a/t": r"a/t",
    "a_al": r"a_{al}",
    "a_lim": r"a_{lim}",
    "a_min": r"a_{min}",
    "a_req": r"a_{req}",
    "b/a": r"b/a",
    "b/t": r"b/t",
    "b_0/t": r"b_0/t",
    "b_e/b": r"b_e/b",
    "b_eff": r"b_{eff}",
    "b_f1": r"b_{f1}",
    "b_f2": r"b_{f2}",
    "b_haz": r"b_{haz}",
    "b_max": r"b_{max}",
    "b_min": r"b_{min}",
    "b_p2": r"b_{p2}",
    "b_w1": r"b_{w1}",
    "c/t": r"c/t",
    "c_al": r"c_{al}",
    "c_max": r"c_{max}",
    "c_min": r"c_{min}",
    "c_α": r"c_{\alpha}",
    "class_20": r"class_{20}",
    "class_θ": r"class_{\theta}",
    "d/a": r"d/a",
    "d/t": r"d/t",
    "d_f,lim": r"d_{f,lim}",
    "d_h,max": r"d_{h,max}",
    "d_lim": r"d_{lim}",
    "d_max": r"d_{max}",
    "d_min": r"d_{min}",
    "d_pore": r"d_{pore}",
    "e_1,max": r"e_{1,max}",
    "e_1,min": r"e_{1,min}",
    "e_1min": r"e_{1min}",
    "e_2,max": r"e_{2,max}",
    "e_2,min": r"e_{2,min}",
    "e_2min": r"e_{2min}",
    "e_lim": r"e_{lim}",
    "e_max": r"e_{max}",
    "e_min": r"e_{min}",
    "f_0.01": r"f_{0.01}",
    "f_02": r"f_{0.2}",
    "f_02haz": r"f_{0.2,haz}",
    "f_2/f_1": r"f_2/f_1",
    "f_2c": r"f_{2c}",
    "f_2t": r"f_{2t}",
    "f_b,max": r"f_{b,max}",
    "f_bc": r"f_{bc}",
    "f_bt": r"f_{bt}",
    "f_bv": r"f_{bv}",
    "f_cb": r"f_{cb}",
    "f_cr": r"f_{cr}",
    "f_eq": r"f_{eq}",
    "f_fi,d": r"f_{fi,d}",
    "f_fw": r"f_{fw}",
    "f_max": r"f_{max}",
    "f_min": r"f_{min}",
    "f_o,T": r"f_{o,T}",
    "f_o,V": r"f_{o,V}",
    "f_o,f": r"f_{o,f}",
    "f_o,haz": r"f_{o,haz}",
    "f_o,haz,T": r"f_{o,haz,T}",
    "f_o,s": r"f_{o,s}",
    "f_o,w": r"f_{o,w}",
    "f_o,θ": r"f_{o,\theta}",
    "f_of": r"f_{of}",
    "f_op": r"f_{op}",
    "f_ow": r"f_{ow}",
    "f_s/f_a": r"f_s/f_a",
    "f_tb": r"f_{tb}",
    "f_tw": r"f_{tw}",
    "f_u,T": r"f_{u,T}",
    "f_u,haz": r"f_{u,haz}",
    "f_u,haz,T": r"f_{u,haz,T}",
    "f_u,s": r"f_{u,s}",
    "f_ub": r"f_{ub}",
    "f_ud": r"f_{ud}",
    "f_uhaz": r"f_{u,haz}",
    "f_uhazr": r"f_{u,haz,r}",
    "f_uk": r"f_{uk}",
    "f_up": r"f_{up}",
    "f_ur": r"f_{ur}",
    "f_uw": r"f_{uw}",
    "f_v,d": r"f_{v,d}",
    "f_v,haz": r"f_{v,haz}",
    "f_v,test": r"f_{v,test}",
    "f_vb": r"f_{vb}",
    "f_vd": r"f_{vd}",
    "f_vhaz": r"f_{v,haz}",
    "f_vhazr": r"f_{v,haz,r}",
    "f_vr": r"f_{vr}",
    "f_vs": r"f_{vs}",
    "f_vw": r"f_{vw}",
    "f_yb": r"f_{yb}",
    "g_θ": r"g_{\theta}",
    "h/t": r"h/t",
    "h_fmin": r"h_{fmin}",
    "h_req": r"h_{req}",
    "i_II": r"i_{II}",
    "i_min": r"i_{min}",
    "k_II": r"k_{II}",
    "k_sh": r"k_{sh}",
    "k_sw": r"k_{sw}",
    "k_σ": r"k_{\sigma}",
    "k_τ": r"k_{\tau}",
    "l/δ": r"l/\delta",
    "l/δ_lim": r"l/\delta_{lim}",
    "l_0u": r"l_{0u}",
    "l_0x": r"l_{0x}",
    "l_0y": r"l_{0y}",
    "l_eff": r"l_{eff}",
    "l_eff,1": r"l_{eff,1}",
    "l_eff,2": r"l_{eff,2}",
    "l_fi": r"l_{fi}",
    "l_g/d": r"l_g/d",
    "l_haz": r"l_{haz}",
    "l_max": r"l_{max}",
    "l_min": r"l_{min}",
    "l_wmax": r"l_{wmax}",
    "l_wmin": r"l_{wmin}",
    "l_ω": r"l_{\omega}",
    "m_a/m_s": r"m_a/m_s",
    "n_AA": r"n_{AA}",
    "n_Ed": r"n_{Ed}",
    "n_br": r"n_{br}",
    "n_max": r"n_{max}",
    "n_req": r"n_{req}",
    "n_st": r"n_{st}",
    "p_1,max": r"p_{1,max}",
    "p_1,min": r"p_{1,min}",
    "p_14": r"p_{14}",
    "p_2,max": r"p_{2,max}",
    "p_2,min": r"p_{2,min}",
    "p_Ed": r"p_{Ed}",
    "p_Rd": r"p_{Rd}",
    "p_Rk": r"p_{Rk}",
    "p_b1": r"p_{b1}",
    "p_bc": r"p_{bc}",
    "p_bt": r"p_{bt}",
    "p_cr": r"p_{cr}",
    "p_eq": r"p_{eq}",
    "p_inc": r"p_{inc}",
    "p_q,av": r"p_{q,av}",
    "p_wc": r"p_{wc}",
    "p_wt": r"p_{wt}",
    "q_Ed": r"q_{Ed}",
    "q_Rd": r"q_{Rd}",
    "q_cr": r"q_{cr}",
    "q_max": r"q_{max}",
    "q_re": r"q_{re}",
    "r/t_lim": r"(r/t)_{lim}",
    "r_HS": r"r_{HS}",
    "r_L/r_req": r"r_L/r_{req}",
    "r_lim": r"r_{lim}",
    "r_max": r"r_{max}",
    "r_min": r"r_{min}",
    "r_req": r"r_{req}",
    "r_ye": r"r_{ye}",
    "r_ε": r"r_{\varepsilon}",
    "r_θ": r"r_{\theta}",
    "r_μ": r"r_{\mu}",
    "r_σ": r"r_{\sigma}",
    "r_τ": r"r_{\tau}",
    "s/h": r"s/h",
    "s_1max": r"s_{1max}",
    "s_2max": r"s_{2max}",
    "s_50": r"s_{50}",
    "s_II": r"s_{II}",
    "s_am": r"s_{am}",
    "s_lm": r"s_{lm}",
    "s_max": r"s_{max}",
    "s_min": r"s_{min}",
    "s_per": r"s_{per}",
    "s_φ": r"s_{\varphi}",
    "t_1/t_2": r"t_1/t_2",
    "t_a,eff": r"t_{a,eff}",
    "t_b,eff": r"t_{b,eff}",
    "t_c,eff": r"t_{c,eff}",
    "t_cr": r"t_{cr}",
    "t_eff": r"t_{eff}",
    "t_eff,haz": r"t_{eff,haz}",
    "t_ehaz": r"t_{e,haz}",
    "t_f1": r"t_{f1}",
    "t_f2": r"t_{f2}",
    "t_max": r"t_{max}",
    "t_min": r"t_{min}",
    "t_red": r"t_{red}",
    "t_req": r"t_{req}",
    "t_s,min": r"t_{s,min}",
    "v_Ed": r"v_{Ed}",
    "v_Rd": r"v_{Rd}",
    "v_f,lim": r"v_{f,lim}",
    "v_lim": r"v_{lim}",
    "v_s,lim": r"v_{s,lim}",
    "w_gr": r"w_{gr}",
    "w_lim": r"w_{lim}",
    "w_min": r"w_{min}",
    "w_n/w": r"w_n/w",
    "y_max": r"y_{max}",
    "y_min": r"y_{min}",
    "y_st": r"y_{st}",
    "Δ": r"\Delta",
    "ΔA": r"\Delta A",
    "ΔA_1": r"\Delta A_1",
    "ΔA_2": r"\Delta A_2",
    "ΔL": r"\Delta L",
    "ΔL_0": r"\Delta L_0",
    "ΔN": r"\Delta N",
    "ΔP": r"\Delta P",
    "ΔT": r"\Delta T",
    "ΔT_s": r"\Delta T_s",
    "Δ_e1": r"\Delta_{e1}",
    "Δ_e2": r"\Delta_{e2}",
    "Δ_f": r"\Delta_f",
    "Δ_max": r"\Delta_{max}",
    "Δ_r1": r"\Delta_{r1}",
    "Δ_r2": r"\Delta_{r2}",
    "Δq": r"\Delta q",
    "Δt": r"\Delta t",
    "Δu": r"\Delta u",
    "Δy": r"\Delta y",
    "Δσ": r"\Delta \sigma",
    "Δσ_5": r"\Delta \sigma_5",
    "Δσ_C": r"\Delta \sigma_C",
    "Δσ_C,R": r"\Delta \sigma_{C,R}",
    "Δσ_C,i": r"\Delta \sigma_{C,i}",
    "Δσ_D": r"\Delta \sigma_D",
    "Δσ_D,i": r"\Delta \sigma_{D,i}",
    "Δσ_E": r"\Delta \sigma_E",
    "Δσ_Ed": r"\Delta \sigma_{Ed}",
    "Δσ_L": r"\Delta \sigma_L",
    "Δσ_L,i": r"\Delta \sigma_{L,i}",
    "Δσ_R": r"\Delta \sigma_R",
    "Δσ_Rd": r"\Delta \sigma_{Rd}",
    "Δσ_ref": r"\Delta \sigma_{ref}",
    "Δσ_tab": r"\Delta \sigma_{tab}",
    "Δτ": r"\Delta \tau",
    "Δτ_C": r"\Delta \tau_C",
    "Δτ_D": r"\Delta \tau_D",
    "Δτ_L": r"\Delta \tau_L",
    "Δτ_Rd": r"\Delta \tau_{Rd}",
    "ΣH": r"\Sigma H",
    "ΣI_s": r"\Sigma I_s",
    "ΣN": r"\Sigma N",
    "ΣN_0": r"\Sigma N_0",
    "ΣN_b": r"\Sigma N_b",
    "Σd": r"\Sigma d",
    "Σr²": r"\sum r^2",
    "Σt": r"\Sigma t",
    "Φ": r"\Phi",
    "α": r"\alpha",
    "α_1": r"\alpha_1",
    "α_10": r"\alpha_{10}",
    "α_2": r"\alpha_2",
    "α_3": r"\alpha_3",
    "α_4": r"\alpha_4",
    "α_5": r"\alpha_5",
    "α_M": r"\alpha_M",
    "α_T": r"\alpha_T",
    "α_b": r"\alpha_b",
    "α_c": r"\alpha_c",
    "α_cr": r"\alpha_{cr}",
    "α_h": r"\alpha_h",
    "α_m": r"\alpha_m",
    "α_pe": r"\alpha_{pe}",
    "α_pp": r"\alpha_{pp}",
    "α_s": r"\alpha_s",
    "α_x": r"\alpha_x",
    "α_y": r"\alpha_y",
    "α_yw": r"\alpha_{yw}",
    "α_z": r"\alpha_z",
    "α_zw": r"\alpha_{zw}",
    "α_θ": r"\alpha_{\theta}",
    "α_τ": r"\alpha_{\tau}",
    "β": r"\beta",
    "β_1": r"\beta_1",
    "β_2": r"\beta_2",
    "β_3": r"\beta_3",
    "β_Lf": r"\beta_{Lf}",
    "β_c": r"\beta_c",
    "β_l": r"\beta_l",
    "β_lim": r"\beta_{lim}",
    "β_m": r"\beta_m",
    "β_p": r"\beta_p",
    "β_s": r"\beta_s",
    "β_w": r"\beta_w",
    "β_y": r"\beta_y",
    "γ": r"\gamma",
    "γ_Ff": r"\gamma_{Ff}",
    "γ_G": r"\gamma_G",
    "γ_M": r"\gamma_M",
    "γ_M,fi": r"\gamma_{M,fi}",
    "γ_M1": r"\gamma_{M1}",
    "γ_M2": r"\gamma_{M2}",
    "γ_M3": r"\gamma_{M3}",
    "γ_M6": r"\gamma_{M6}",
    "γ_Ma": r"\gamma_{Ma}",
    "γ_Mf": r"\gamma_{Mf}",
    "γ_Mp": r"\gamma_{Mp}",
    "γ_Ms": r"\gamma_{Ms}",
    "γ_Mw": r"\gamma_{Mw}",
    "γ_NA": r"\gamma_{NA}",
    "γ_Q": r"\gamma_Q",
    "γ_c": r"\gamma_c",
    "γ_rec": r"\gamma_{rec}",
    "γ_s": r"\gamma_s",
    "γ_x": r"\gamma_x",
    "γ_x1": r"\gamma_{x1}",
    "γ_x2": r"\gamma_{x2}",
    "γ_y": r"\gamma_y",
    "δ": r"\delta",
    "δ_j": r"\delta_j",
    "δ_lim": r"\delta_{lim}",
    "δ_max": r"\delta_{max}",
    "δ_p": r"\delta_p",
    "δ_q": r"\delta_q",
    "δ_r": r"\delta_r",
    "δ_s": r"\delta_s",
    "ε": r"\varepsilon",
    "ε_0x": r"\varepsilon_{0x}",
    "ε_T": r"\varepsilon_T",
    "ε_m": r"\varepsilon_m",
    "ε_max": r"\varepsilon_{max}",
    "ε_o": r"\varepsilon_o",
    "ε_p": r"\varepsilon_p",
    "ε_th": r"\varepsilon_{th}",
    "ε_u": r"\varepsilon_u",
    "ε_u'": r"\varepsilon_{u'}",
    "ζ": r"\zeta",
    "ζ_g": r"\zeta_g",
    "η": r"\eta",
    "η_0": r"\eta_0",
    "η_F": r"\eta_F",
    "η_ax": r"\eta_{ax}",
    "η_ay": r"\eta_{ay}",
    "η_b": r"\eta_b",
    "η_c": r"\eta_c",
    "η_e": r"\eta_e",
    "η_h": r"\eta_h",
    "η_hx": r"\eta_{hx}",
    "η_hy": r"\eta_{hy}",
    "η_s": r"\eta_s",
    "θ": r"\theta",
    "θ_0": r"\theta_0",
    "θ_al": r"\theta_{al}",
    "θ_cr": r"\theta_{cr}",
    "θ_e": r"\theta_e",
    "θ_g": r"\theta_g",
    "θ_i": r"\theta_i",
    "θ_j": r"\theta_j",
    "θ_max": r"\theta_{max}",
    "θ_u": r"\theta_u",
    "θ_v": r"\theta_v",
    "θ_w": r"\theta_w",
    "κ": r"\kappa",
    "κ_N": r"\kappa_N",
    "κ_a,s": r"\kappa_{a,s}",
    "κ_u": r"\kappa_u",
    "κ_w": r"\kappa_w",
    "κ_wt": r"\kappa_{wt}",
    "λ": r"\lambda",
    "λ/λ_el": r"\lambda/\lambda_{el}",
    "λ_0": r"\lambda_0",
    "λ_1": r"\lambda_1",
    "λ_1,max": r"\lambda_{1,max}",
    "λ_F": r"\lambda_F",
    "λ_LT": r"\lambda_{LT}",
    "λ_T": r"\lambda_T",
    "λ_T,rel": r"\lambda_{T,rel}",
    "λ_al": r"\lambda_{al}",
    "λ_b": r"\lambda_b",
    "λ_c": r"\lambda_c",
    "λ_f": r"\lambda_f",
    "λ_fc": r"\lambda_{fc}",
    "λ_g": r"\lambda_g",
    "λ_haz,LT": r"\lambda_{haz,LT}",
    "λ_l": r"\lambda_l",
    "λ_lat": r"\lambda_{lat}",
    "λ_lim": r"\lambda_{lim}",
    "λ_max": r"\lambda_{max}",
    "λ_o": r"\lambda_o",
    "λ_p": r"\lambda_p",
    "λ_r": r"\lambda_r",
    "λ_rel": r"\lambda_{rel}",
    "λ_s": r"\lambda_s",
    "λ_t": r"\lambda_t",
    "λ_w": r"\lambda_w",
    "λ_x": r"\lambda_x",
    "λ_x,max": r"\lambda_{x,max}",
    "λ_y": r"\lambda_y",
    "λ_yω": r"\lambda_{y\omega}",
    "λ_θ": r"\lambda_{\theta}",
    "λ_τ": r"\lambda_{\tau}",
    "λ_ω": r"\lambda_{\omega}",
    "μ": r"\mu",
    "μ_0": r"\mu_0",
    "μ_1": r"\mu_1",
    "μ_L": r"\mu_L",
    "μ_cr": r"\mu_{cr}",
    "μ_t": r"\mu_t",
    "μ_x": r"\mu_x",
    "ν": r"\nu",
    "ξ_0": r"\xi_0",
    "ξ_zc": r"\xi_{zc}",
    "ρ": r"\rho",
    "ρ_A": r"\rho_A",
    "ρ_a": r"\rho_a",
    "ρ_al": r"\rho_{al}",
    "ρ_c": r"\rho_c",
    "ρ_e": r"\rho_e",
    "ρ_f": r"\rho_f",
    "ρ_g": r"\rho_g",
    "ρ_haz": r"\rho_{haz}",
    "ρ_l": r"\rho_l",
    "ρ_o": r"\rho_o",
    "ρ_o,haz": r"\rho_{o,haz}",
    "ρ_p": r"\rho_p",
    "ρ_r": r"\rho_r",
    "ρ_s": r"\rho_s",
    "ρ_u": r"\rho_u",
    "ρ_v": r"\rho_v",
    "ρ_w": r"\rho_w",
    "ρ_z": r"\rho_z",
    "σ": r"\sigma",
    "σ_0": r"\sigma_0",
    "σ_1": r"\sigma_1",
    "σ_1i": r"\sigma_{1i}",
    "σ_1o": r"\sigma_{1o}",
    "σ_2": r"\sigma_2",
    "σ_2i": r"\sigma_{2i}",
    "σ_2o": r"\sigma_{2o}",
    "σ_E": r"\sigma_E",
    "σ_Ed": r"\sigma_{Ed}",
    "σ_HS": r"\sigma_{HS}",
    "σ_HS,ref": r"\sigma_{HS,ref}",
    "σ_Rd1": r"\sigma_{Rd1}",
    "σ_Rd2": r"\sigma_{Rd2}",
    "σ_Rd3": r"\sigma_{Rd3}",
    "σ_Rd4": r"\sigma_{Rd4}",
    "σ_T": r"\sigma_T",
    "σ_a": r"\sigma_a",
    "σ_b": r"\sigma_b",
    "σ_c": r"\sigma_c",
    "σ_com": r"\sigma_{com}",
    "σ_cr": r"\sigma_{cr}",
    "σ_cr,s": r"\sigma_{cr,s}",
    "σ_cr0": r"\sigma_{cr0}",
    "σ_f": r"\sigma_f",
    "σ_g": r"\sigma_g",
    "σ_gr": r"\sigma_{gr}",
    "σ_h": r"\sigma_h",
    "σ_haz": r"\sigma_{haz}",
    "σ_m": r"\sigma_m",
    "σ_max": r"\sigma_{max}",
    "σ_min": r"\sigma_{min}",
    "σ_n": r"\sigma_n",
    "σ_num": r"\sigma_{num}",
    "σ_p": r"\sigma_p",
    "σ_r": r"\sigma_r",
    "σ_res": r"\sigma_{res}",
    "σ_s": r"\sigma_s",
    "σ_t": r"\sigma_t",
    "σ_v": r"\sigma_v",
    "σ_w": r"\sigma_w",
    "σ_x": r"\sigma_x",
    "σ_x,Ed": r"\sigma_{x,Ed}",
    "σ_x,Rd": r"\sigma_{x,Rd}",
    "σ_x,cr": r"\sigma_{x,cr}",
    "σ_y": r"\sigma_y",
    "σ_θ,Ed": r"\sigma_{\theta,Ed}",
    "σ_θ,Rd": r"\sigma_{\theta,Rd}",
    "σ_θ,cr": r"\sigma_{\theta,cr}",
    "σ_⊥": r"\sigma_{\perp}",
    "τ": r"\tau",
    "τ_Ed": r"\tau_{Ed}",
    "τ_Rd": r"\tau_{Rd}",
    "τ_T": r"\tau_T",
    "τ_V": r"\tau_V",
    "τ_cr": r"\tau_{cr}",
    "τ_cr,own": r"\tau_{cr,own}",
    "τ_f": r"\tau_f",
    "τ_haz": r"\tau_{haz}",
    "τ_lim": r"\tau_{lim}",
    "τ_max": r"\tau_{max}",
    "τ_o": r"\tau_o",
    "τ_t": r"\tau_t",
    "τ_w": r"\tau_w",
    "τ_x": r"\tau_x",
    "τ_y": r"\tau_y",
    "τ_∥": r"\tau_{\parallel}",
    "τ_⊥": r"\tau_{\perp}",
    "φ": r"\varphi",
    "φ_0": r"\varphi_0",
    "φ_1": r"\varphi_1",
    "φ_b": r"\varphi_b",
    "φ_tx": r"\varphi_{tx}",
    "φ_ty": r"\varphi_{ty}",
    "φ_tyω": r"\varphi_{ty\omega}",
    "φ_x": r"\varphi_x",
    "φ_y": r"\varphi_y",
    "χ": r"\chi",
    "χ_F": r"\chi_F",
    "χ_LT": r"\chi_{LT}",
    "χ_d": r"\chi_d",
    "χ_w": r"\chi_w",
    "χ_x": r"\chi_x",
    "χ_y": r"\chi_y",
    "χ_z": r"\chi_z",
    "χ_θ": r"\chi_{\theta}",
    "χ_τ": r"\chi_{\tau}",
    "χ·ω_x": r"\chi ·\omega_x",
    "ψ": r"\psi",
    "ψ_M": r"\psi_M",
    "ω": r"\omega",
    "ω_0": r"\omega_0",
    "ω_h": r"\omega_h",
    "ω_x": r"\omega_x",
    "ω_xLT": r"\omega_{xLT}",
    "ω_xy": r"\omega_{xy}",
    "ω_xz": r"\omega_{xz}",
    "ω_x·χ_w": r"\omega_x \chi_w",
}
