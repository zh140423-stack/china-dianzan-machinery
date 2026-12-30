#!/usr/bin/env python3
"""
Static SEO Page & Sitemap Generator for DIANZAN Machinery (https://dianzanmachinery.com).

Reads data.js (single source of truth) and generates:
  - 44 individual equipment landing pages:   equipment/<model-id>.html
  - 12 turnkey plant solution landing pages: solutions/<solution-id>.html
    (with deepened engineering matrices, checklists, 4 FAQs, & PDF CTAs on 8 flagships)
  - 4 multilingual native SEO hubs:          ru/, es/, id/, ar/ (RTL)
  - Updated sitemap.xml (63 canonical HTTPS URLs with 5-way reciprocal xhtml:link hreflang)
  - Clean collapsible static SEO link index inside index.html
"""

import html
import json
import re
from datetime import date
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA_JS = ROOT / "data.js"
INDEX_HTML = ROOT / "index.html"
SITEMAP_XML = ROOT / "sitemap.xml"
BASE_URL = "https://dianzanmachinery.com"
ASSET_VER = "1230c"
ANALYTICS_VER = "1230e"
LASTMOD = date.today().isoformat()

SOLUTION_HERO_IMAGES = {
    "granite-200": "assets/products/plant-aggregate-line.webp",
    "limestone-100": "assets/products/sim-plant-limestone.webp",
    "sand-150": "assets/products/vsi-sand-maker.webp",
    "gold-100": "assets/products/ball-mill.webp",
    "copper-300": "assets/products/flotation-machine.webp",
    "mobile-150": "assets/products/mobile-crusher.webp",
    "dry-sand": "assets/products/dry-tower.webp",
    "recycling": "assets/products/tracked-impact.webp",
    "iron-magnetic": "assets/products/wet-drum.webp",
    "placer": "assets/products/washing-trommel.webp",
    "powder": "assets/products/mtw.webp",
    "hammer-line": "assets/products/hammer-crusher.webp",
}

BROCHURE_CATALOG = [
    {
        "solution_id": "granite-200",
        "slug": "200tph-granite-crushing-plant",
        "file": "dianzan-200tph-granite-crushing-plant.pdf",
        "code": "DZ-FS-GR200",
        "en_title": "200 TPH Granite & Basalt Crushing Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · PE jaw + HPT cone + 4YZS screen + VSI option",
        "id_title": "Flowsheet Stone Crusher Granit 200 TPH (PDF)",
        "id_meta": "Brosur teknis 2 halaman · PE Jaw + HPT Cone + Screen + checklist lokasi",
        "ar_title": "مخطط مصنع كسارة جرانيت وبازلت 200 طن/ساعة (PDF)",
        "ar_meta": "كتيب فني من صفحتين · كسارة فكية PE + مخروطية HPT + غربال اهتزازي",
    },
    {
        "solution_id": "mobile-150",
        "slug": "150tph-mobile-crushing-plant",
        "file": "dianzan-150tph-mobile-crushing-plant.pdf",
        "code": "DZ-FS-MB150",
        "en_title": "150 TPH Mobile Hard Rock Crushing Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · Tracked jaw + mobile cone + 3-deck screen",
        "id_title": "Flowsheet Mobile Crusher Crawler 150 TPH (PDF)",
        "id_meta": "Brosur teknis 2 halaman · Tracked jaw + mobile cone + unit screen",
        "ar_title": "مخطط كسارة حجر متنقلة مجنزرة 150 طن/ساعة (PDF)",
        "ar_meta": "كتيب فني من صفحتين · وحدة فكية مجنزرة + وحدة مخروطية + غربال متنقل",
    },
    {
        "solution_id": "sand-150",
        "slug": "150tph-sand-making-plant",
        "file": "dianzan-150tph-sand-making-plant.pdf",
        "code": "DZ-FS-SD150",
        "en_title": "150 TPH Manufactured Sand Making Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · VSI6X sand maker + wheel washer + fines recovery",
        "id_title": "Flowsheet Pabrik Pasir Buatan VSI 150 TPH (PDF)",
        "id_meta": "Brosur teknis 2 halaman · VSI6X + sand washer + fine sand recovery",
        "ar_title": "مخطط مصنع إنتاج الرمل الصناعي 150 طن/ساعة (PDF)",
        "ar_meta": "كتيب فني من صفحتين · صانعة رمل VSI6X + غسالة رمل + استرجاع الناعم",
    },
    {
        "solution_id": "gold-100",
        "slug": "100tpd-gold-processing-plant",
        "file": "dianzan-100tpd-gold-processing-plant.pdf",
        "code": "DZ-FS-AU100",
        "en_title": "100 TPD Hard-Rock Gold Processing Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · Ball mill + spiral classifier + gravity recovery",
        "id_title": "Flowsheet Pabrik Pengolahan Bijih Emas 100 TPD (PDF)",
        "id_meta": "Brosur teknis 2 halaman · Ball mill MQG + classifier + konsentrator emas",
        "ar_title": "مخطط مصنع معالجة خام الذهب 100 طن/يوم (PDF)",
        "ar_meta": "كتيب فني من صفحتين · مطحنة كرات MQG + مصنف حلزوني + فصل بالجاذبية",
    },
    {
        "solution_id": "limestone-100",
        "slug": "100tph-limestone-crushing-plant",
        "file": "dianzan-100tph-limestone-crushing-plant.pdf",
        "code": "DZ-FS-LS100",
        "en_title": "100 TPH Limestone & Dolomite Crushing Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · PE jaw + PF-1214 impact + 4-deck screen + baghouse",
        "id_title": "Flowsheet Stone Crusher Batu Kapur 100 TPH (PDF)",
        "id_meta": "Brosur teknis 2 halaman · PE Jaw + PF Impact + 4-deck screen + baghouse",
        "ar_title": "مخطط مصنع كسارة حجر جيري 100 طن/ساعة (PDF)",
        "ar_meta": "كتيب فني من صفحتين · كسارة فكية PE + تصادمية PF + غربال + فلتر غبار",
    },
    {
        "solution_id": "copper-300",
        "slug": "300tpd-copper-flotation-plant",
        "file": "dianzan-300tpd-copper-flotation-plant.pdf",
        "code": "DZ-FS-CU300",
        "en_title": "300 TPD Copper Sulfide Flotation Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · Ball mill + cyclones + SF flotation + filter press",
        "id_title": "Flowsheet Pabrik Flotasi Bijih Tembaga 300 TPD (PDF)",
        "id_meta": "Brosur teknis 2 halaman · Ball mill + siklon + flotasi SF + filter press",
        "ar_title": "مخطط مصنع تعويم خام النحاس 300 طن/يوم (PDF)",
        "ar_meta": "كتيب فني من صفحتين · مطحنة كرات + سيكلون + خلايا تعويم SF + مكبس ترشيح",
    },
    {
        "solution_id": "dry-sand",
        "slug": "dry-sand-making-tower",
        "file": "dianzan-dry-sand-making-tower.pdf",
        "code": "DZ-FS-DS100",
        "en_title": "100 TPH Dry Sand Making Tower System (PDF)",
        "en_meta": "2-page A4 flowsheet · Zero-water vertical tower + air classifier + baghouse",
        "id_title": "Flowsheet Menara Pasir Kering Dry Sand Tower (PDF)",
        "id_meta": "Brosur teknis 2 halaman · Tanpa air + air classifier + pulse-jet baghouse",
        "ar_title": "مخطط برج إنتاج الرمل الجاف بدون ماء (PDF)",
        "ar_meta": "كتيب فني من صفحتين · برج رمل جاف + فصل هوائي + فلتر غبار كيسي",
    },
    {
        "solution_id": "iron-magnetic",
        "slug": "iron-ore-magnetic-plant",
        "file": "dianzan-iron-ore-magnetic-plant.pdf",
        "code": "DZ-FS-FE200",
        "en_title": "200 TPD Iron Ore Magnetic Separation Plant (PDF)",
        "en_meta": "2-page A4 flowsheet · Rod/ball mill + CTB wet drum magnetic + filter press",
        "id_title": "Flowsheet Pabrik Pemisahan Magnetik Bijih Besi (PDF)",
        "id_meta": "Brosur teknis 2 halaman · Rod/ball mill + CTB wet drum + filter press",
        "ar_title": "مخطط مصنع الفصل المغناطيسي لخام الحديد (PDF)",
        "ar_meta": "كتيب فني من صفحتين · مطحنة كرات + فاصل مغناطيسي رطب CTB + مكبس ترشيح",
    },
]

BROCHURE_BY_SOLUTION = {b["solution_id"]: b for b in BROCHURE_CATALOG}


FLAGSHIP_ENRICHMENTS = {
    "granite-200": {
        "matrix_title": "Engineering Selection Matrix: 2-Stage vs. 3-Stage & Cone vs. Impact Wear Cost",
        "matrix_intro": (
            "Granite, basalt, and diabase carry high silica content (typically 60–75% SiO2) and uniaxial compressive strength "
            "above 180 MPa. Selecting the correct crushing stages and secondary crusher chamber directly governs liner wear cost per ton, "
            "flakiness index, and plant uptime."
        ),
        "matrix_headers": ["Comparison Criterion", "2-Stage (Jaw + HPT Cone)", "3-Stage (Jaw + Cone + VSI6X)", "Impact Secondary (PF / CI5X)"],
        "matrix_rows": [
            ("Target Product Shape", "Standard roadbase & structural stone (0–31.5 mm)", "High-spec cubical asphalt & concrete chips (<10% flakiness)", "Cubical stone, suited only to low-silica rock"),
            ("Best Rock Hardness", "Hard & abrasive granite, basalt, quartzite", "Hard abrasive rock requiring shaping + 0–5 mm sand", "Soft-to-medium limestone (<150 MPa, low SiO2)"),
            ("Wear Cost per Ton (Hard Rock)", "Lowest — laminated compression on manganese liners", "Low-to-moderate — VSI shapes only sized <40 mm feed", "High — rapid high-chrome blow-bar wear in granite"),
            ("Installed Power & CAPEX", "Compact footprint (~560–620 kW); lowest CAPEX", "Adds 180–264 kW VSI6X + return screen for premium spec", "Lower initial purchase price, higher OPEX on hard rock"),
            ("Recommended Quarry Duty", "Bulk roadbase, railway ballast, ready-mix aggregate", "Expressway asphalt, precast concrete, manufactured sand", "Limestone quarry & concrete recycling lines"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (200 TPH Granite Line)",
        "checklist_intro": "Confirm these five quarry parameters before finalizing general arrangement (GA) drawings and foundation loads:",
        "checklist": [
            ("Max Feed Lump Size", "Confirm blasted quarry boulder size (PE-750×1060 accepts up to 630 mm; specify PE-900×1200 or CJ-106 if blasting yields >700 mm lumps)."),
            ("Rock Moisture & Clay Content", "Report topsoil/clay percentage and seasonal rain moisture so grizzly bar spacing and scalping bypass conveyors prevent screen blinding."),
            ("Power Supply & Transformer kVA", "Verify 3-phase grid voltage/frequency (380V/50Hz or 440V/60Hz) and dedicate an 800–1,000 kVA transformer with soft-start MCC panels."),
            ("Dust Control & Water Points", "Specify pulse-jet baghouse dust collectors at transfer chutes, cone discharge, and screens, or enclosed spray-bar suppression where permitted."),
            ("Target Output Gradation", "Define exact finished fractions (e.g., 0–5, 5–13, 13–19, 19–25 mm) and tonnage split needed to balance closed-circuit return load."),
        ],
        "faqs": [
            (
                "Why is an HPT hydraulic cone crusher recommended over an impact crusher for 200 TPH granite?",
                "Granite and basalt are highly abrasive hard rocks. An HPT hydraulic cone crusher uses laminated inter-particle compression with manganese mantles and concaves, cutting wear-part consumption dramatically compared to impact blow bars while maintaining consistent throughput at tight closed-side settings.",
            ),
            (
                "When should I add a VSI6X tertiary shaper to a 200 TPH granite crushing plant?",
                "Add a VSI6X shaper in the third stage when your quarry supplies highway asphalt wearing courses, high-strength precast concrete, or manufactured sand that requires low flakiness index (<10%) and cubical 5–13 mm / 13–19 mm chips.",
            ),
            (
                "How much power and land area does a 150–250 TPH granite crushing line require?",
                "A standard 2-stage PE-750×1060 + HPT-300 + 4YZS-2160 closed circuit draws roughly 560–680 kW (requiring an 800–1,000 kVA transformer) and fits on a level quarry pad of approximately 65 × 35 meters, excluding raw stockpiles.",
            ),
            (
                "What details are needed for a complete 200 TPH granite plant layout and factory quote?",
                "Share your rock type, maximum blasted feed lump size (mm), target finished aggregate sizes, power supply voltage/frequency, dust control preference, and destination port so our engineers can size every conveyor, screen deck, and surge bin.",
            ),
        ],
    },
    "mobile-150": {
        "matrix_title": "Engineering Selection Matrix: Tracked Mobile vs. Stationary Plant Trade-Offs",
        "matrix_intro": (
            "Choosing between a tracked mobile hard-rock train (DZ-MJ106 + DZ-MC200 + mobile screen), a tire-mounted station, "
            "and a fixed quarry plant depends on project duration, civil foundation permits, haulage distance, and relocation frequency."
        ),
        "matrix_headers": ["Engineering Factor", "Tracked Mobile Train (Crawler)", "Tire-Type Mobile Station", "Stationary Quarry Plant"],
        "matrix_rows": [
            ("Civil Foundation & Permits", "Zero poured concrete; deploys directly on compacted pad", "Minimal pad leveling; hydraulic support legs", "Full concrete foundations, retaining walls & steelwork"),
            ("Commissioning Lead Time", "1–3 days from unloading to first crushed stone", "3–7 days including inter-unit belt alignment", "4–10 weeks civil curing, erection & wiring"),
            ("Relocation Mobility", "Self-propelled wireless remote across quarry benches", "Towed by prime mover tractor between road sites", "Fixed; relocation requires full dismantling"),
            ("Power Architecture", "Dual-power diesel-electric genset or direct grid plug-in", "Grid electric or external diesel generator set", "Dedicated utility transformer (lowest kWh cost)"),
            ("Best Project Fit", "Highway corridors, multi-bench quarries, rental contractors", "Urban aggregate hubs & paved-road contract jobs", "Permanent 10+ year quarries with 300+ TPH demand"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (150 TPH Mobile Plant)",
        "checklist_intro": "Provide these five operational parameters so our engineers match chassis tonnage, power pack, and return conveyors:",
        "checklist": [
            ("Max Feed Lump Size", "Match excavator bucket width and rock lump size to the primary mobile jaw (DZ-MJ106 accepts up to 630 mm; DZ-MJ116 up to 720 mm)."),
            ("Moisture, Clay & Scalping", "Indicate clay or wet fines content so an integrated grizzly pre-screen and side dirt conveyor remove waste before secondary cone crushing."),
            ("Power & Fuel Configuration", "Specify on-board diesel-electric generator (standalone remote operation), direct 380V/440V grid plug-in, or dual-power hybrid drive."),
            ("Dust Suppression & Site Access", "Confirm water tank/spray-bar requirements, noise limits near roads, and low-loader transport weight/width limits for site entry."),
            ("Target Output Gradation", "Define required stockpiles (e.g., 0–5, 5–15, 15–32 mm) and whether closed-circuit +32 mm oversize returns directly to the mobile cone."),
        ],
        "faqs": [
            (
                "How fast can a 100–200 TPH tracked mobile crushing plant start production on site?",
                "Because crawler mobile units arrive pre-wired on heavy tracked chassis with folding conveyors and hydraulic leveling legs, a 2-unit or 3-unit train typically unfolds, aligns, and begins crushing within 1 to 3 days on a compacted level pad.",
            ),
            (
                "Can the 150 TPH mobile hard rock plant run on both diesel and grid electricity?",
                "Yes. Our tracked mobile jaw (DZ-MJ106) and tracked cone (DZ-MC200) units can be configured with dual-power diesel-electric drives so you can start immediately on diesel at remote sites and switch to lower-cost grid power whenever a transformer is connected.",
            ),
            (
                "When should I choose a tire-type mobile station instead of crawler tracks?",
                "Choose crawler tracks when moving frequently inside active quarry benches or unpaved construction corridors. Choose tire-type mobile stations (DZ-TW200) when towing between separate project sites over paved highways with lower capital cost.",
            ),
            (
                "What information do you need to configure a 150 TPH mobile crushing train?",
                "Share your rock hardness (granite, basalt, river stone), maximum feed size (mm), target output sizes, preferred chassis (tracked vs. tire), power preference (diesel-electric vs. grid), and destination port.",
            ),
        ],
    },
    "sand-150": {
        "matrix_title": "Engineering Selection Matrix: Wet Sand Washing vs. Dry Air-Classification",
        "matrix_intro": (
            "Producing specification-grade 0–5 mm concrete sand from river pebble or granite chips requires controlling both particle cubicity "
            "(via VSI6X) and ultra-fine stone powder (<0.075 mm). Compare wet washing against dry air-classification before finalizing site utilities."
        ),
        "matrix_headers": ["Process Parameter", "Wet Washing (XS Wheel + Fine Recovery)", "Dry Air-Classification (Dry Sand Tower)", "Hybrid (Dry Scalping + Partial Wash)"],
        "matrix_rows": [
            ("Water Consumption", "Moderate (~80–150 m³/h loop; >85% recycled with thickener)", "Zero process water — ideal for arid & GCC desert sites", "Reduced water draw; washes only muddy natural fines"),
            ("Stone Powder (<0.075 mm) Control", "Washes silt & clay to <3%; hydrocyclone recovers 0.075–0.3 mm", "Adjustable air classifier holds exact 5–10% stone powder", "Balances clean concrete sand with low sludge volume"),
            ("Feed Clay & Moisture Tolerance", "Handles muddy river pebble and high-moisture quarry feed", "Requires dry feed (<3–5% moisture) and low clay content", "Suitable for seasonal wet quarries with pre-scalping"),
            ("Product Moisture & Storage", "12–15% moisture off dewatering screen; drains on stockpile", "Dry bagged/silo-ready sand (0.5–2% moisture), zero freezing", "Low-moisture blended concrete sand"),
            ("Environmental & Tailings", "Requires settling pond or thickener + filter press cake", "Closed pulse-jet baghouse collects dry marketable filler", "Compact sludge handling with dust enclosure"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (150 TPH Sand Making Plant)",
        "checklist_intro": "Review these five site inputs so we balance VSI6X rotor speed, washer sizing, and water or dust handling:",
        "checklist": [
            ("Raw Feed Size & Abrasion", "Specify whether feed is raw 0–200 mm river pebble (requiring primary/secondary cone crushing) or pre-crushed 5–35 mm quarry chips."),
            ("Clay, Silt & Feed Moisture", "Estimate mud/clay percentage and feed moisture to select between wet XS/XL washing, dry air-classification, or pre-washing screens."),
            ("Power Supply & Transformer kVA", "Confirm industrial 3-phase power (typically 750–900 kVA transformer for cone crusher, dual-motor VSI6X-9026, screens, and slurry pumps)."),
            ("Water Availability & Tailings", "State available make-up water (m³/h) and whether closed-loop thickener + recessed filter press is required for zero-discharge water reuse."),
            ("Target Concrete Sand Standard", "Confirm local grading standard (ASTM C33, BS 882, or EN 12620), target fineness modulus (2.4–2.9), and max allowable silt percentage."),
        ],
        "faqs": [
            (
                "Why must feed size to the VSI6X-9026 sand maker be kept at or below 35 mm?",
                "Feeding oversized stone (>35–40 mm) into a VSI6X rotor accelerates tungsten-carbide tip wear, increases vibration, and reduces sand yield. Screening HPT cone discharge to 5–35 mm before the VSI keeps rotor wear low and sand gradation consistent.",
            ),
            (
                "Why is a fine sand recovery unit paired with the XS-3020 wheel sand washer?",
                "Standard bucket wheel washers naturally flush 10–20% of valuable 0.075–0.3 mm fine sand into overflow wastewater. Adding a hydrocyclone fine sand recovery unit recaptures those fines, improving concrete workability and cutting settling pond sludge.",
            ),
            (
                "Should I choose wet washing or a dry sand making tower for 150 TPH output?",
                "Choose wet washing (XS wheel washer + fine sand recovery) if your feed contains natural clay/mud and water is available. Choose a dry air-classification sand tower in arid regions, cold climates, or sites without tailings pond permits.",
            ),
            (
                "What parameters do you need to quote a 100–200 TPH sand making line?",
                "Share your raw material (river pebble, granite, basalt, limestone), initial lump size, clay/moisture level, water availability, target sand standard (0–5 mm plus aggregate fractions), and destination port.",
            ),
        ],
    },
    "gold-100": {
        "matrix_title": "Engineering Selection Matrix: Gravity vs. Flotation vs. CIL Ore-Type Guide",
        "matrix_intro": (
            "Hard-rock gold metallurgy varies sharply by gold grain size and sulfide association. Use this selection matrix to evaluate "
            "when standalone gravity concentration suffices and when sulfide flotation or CIL cyanidation should follow gravity recovery."
        ),
        "matrix_headers": ["Selection Criterion", "Gravity Concentration (Centrifuge + Table)", "Gravity + Sulfide Flotation", "Gravity + CIL Cyanidation"],
        "matrix_rows": [
            ("Best Ore Mineralogy", "Free-milling coarse gold (>0.074 mm) in quartz veins", "Gold locked in pyrite, chalcopyrite, or arsenopyrite", "Fine disseminated gold (<0.037 mm) in oxidized/sulfide ore"),
            ("Chemical / Reagent Use", "100% chemical-free — water only (easiest permitting)", "Standard flotation collectors, frothers & pH modifiers", "Sodium cyanide, lime, activated carbon & elution circuit"),
            ("Target Grind Fineness", "Coarser grind (60–70% passing -200 mesh / 0.074 mm)", "Medium-fine grind (70–80% passing -200 mesh)", "Fine grind (80–90% passing -200 mesh for leach kinetics)"),
            ("CAPEX & Commissioning Speed", "Lowest CAPEX; fastest modular installation & startup", "Moderate CAPEX; yields high-grade sulfide concentrate", "Higher CAPEX; produces direct doré bullion on site"),
            ("Typical Gold Recovery", "50–85% on free-milling coarse-gold ores", "80–92% combined gravity + sulfide concentrate recovery", "88–95% on free-milling & leachable fine-gold ores"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (100 TPD Gold Processing Plant)",
        "checklist_intro": "Share these five metallurgical and site inputs so our mineral processing engineers size crushing, milling, and tailings:",
        "checklist": [
            ("Ore Grade & Mineralogy", "Provide head grade (g/t Au), free-gold vs. sulfide association, and any lab gravity/flotation/leach test report or Bond Work Index (BWi)."),
            ("Feed Lump Size & Shift Schedule", "Confirm run-of-mine lump size (≤340 mm for PE-400×600) and daily schedule (e.g., crushing 8–12 hours/day, ball mill 24 hours/day)."),
            ("Power Supply & Continuous kVA", "Verify stable 24-hour grid or diesel genset capacity (~350–450 kVA) to handle MQG-1500×3000 ball mill starting torque and slurry pumps."),
            ("Process Water & Tailings Dewatering", "Confirm freshwater make-up supply (m³/h) and whether NZS thickener + recessed filter press is required for dry-stack tailings and >80% water reuse."),
            ("Final Product & Downstream Route", "Specify whether you want high-grade gravity concentrate for direct smelting, sulfide concentrate for toll sale, or downstream CIL leaching."),
        ],
        "faqs": [
            (
                "Why use two-stage closed crushing before the MQG-1500×3000 ball mill?",
                "Crushing hard gold ore down to ≤15–20 mm with a PE-400×600 jaw, PEX-250×1000 fine jaw, and closed-circuit vibrating screen lowers ball mill specific energy consumption and grinding media wear significantly compared to feeding coarser ore.",
            ),
            (
                "Can a 100 TPD gold gravity plant be expanded later to flotation or CIL?",
                "Yes. Gravity recovery (STLB centrifugal concentrator + 6S shaking table) is positioned right after ball mill grinding and spiral classification. You can route gravity tailings directly into a future SF/JJF flotation bank or CIL leach tanks without replacing the crushing or grinding circuit.",
            ),
            (
                "How much water and power does a 50–150 TPD hard-rock gold gravity plant use?",
                "A 100 TPD circuit draws roughly 220–290 kW continuously (350–450 kVA genset or transformer). Adding an NZS-6/NZS-9 thickener and recessed plate filter press recycles over 80% of process water and produces low-moisture dry-stack tailings.",
            ),
            (
                "What test data should I send to get a tailored 100 TPD gold plant proposal?",
                "Send your ore type (quartz vein, oxide, or sulfide), gold grain size or lab metallurgical test summary, target daily tonnage (TPD), power source, water availability, and destination port.",
            ),
        ],
    },
    "limestone-100": {
        "matrix_title": "Engineering Selection Matrix: Jaw + Impact vs. Single-Stage Hammer vs. Cone Circuit",
        "matrix_intro": (
            "Limestone, dolomite, and calcite are soft-to-medium compressive-strength rocks (<150 MPa) with low silica abrasion. "
            "Selecting the right primary and secondary combination balances capital investment, cubical particle shape, and fine-powder ratio."
        ),
        "matrix_headers": ["Engineering Criterion", "2-Stage (PE Jaw + PF Impact)", "Single-Stage Heavy Hammer (PCZ)", "2-Stage (PE Jaw + HPT Cone)"],
        "matrix_rows": [
            ("Finished Aggregate Shape", "Excellent cubical 0–31.5 mm concrete & road stone", "Good cubical shape, higher 0–5 mm fines yield", "More flaky on soft limestone unless VSI added"),
            ("Feed Size & Clay Handling", "Handles up to 500–630 mm lumps cleanly", "Accepts large dry lumps; sensitive to wet clay", "Handles hard rock; higher CAPEX for limestone"),
            ("Fines (<5 mm) Generation", "Controlled 20–28% — balanced for ready-mix", "Higher 30–40% — suited to cement kiln / mortar", "Lowest fines (15–22%) — best for railway ballast"),
            ("Wear Cost on Limestone", "Low — high-chrome blow bars last long on low SiO2", "Moderate — hammer tips need regular rotation", "Very low, but unnecessary CAPEX for pure limestone"),
            ("Recommended Quarry Duty", "50–150 TPH commercial aggregate & roadbase", "Dry low-silica cement-plant & lime-kiln feed", "High-silica dolomitic limestone or mixed hard rock"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (100 TPH Limestone Line)",
        "checklist_intro": "Confirm these five quarry parameters so our engineers size the jaw, PF-1214 impact chamber, screen decks, and baghouse:",
        "checklist": [
            ("Max Feed Lump Size", "Confirm blasted quarry boulder size (PE-600×900 accepts ≤500 mm; upgrade to PE-750×1060 if feed lumps reach 630 mm)."),
            ("Silica Content & Moisture", "Report SiO2 % (verifying low abrasion for PF impact blow bars) and clay/rain moisture to set grizzly scalping bar spacing."),
            ("Power Supply & Transformer kVA", "Verify 3-phase grid voltage/frequency (380V/50Hz or 440V/60Hz) and dedicate a 450–550 kVA transformer with soft-start MCC panels."),
            ("Dust Control & Baghouse Points", "Specify pulse-jet bag filter suction hoods at PF-1214 discharge, vibrating screen decks, and transfer chutes for clean operation."),
            ("Target Output Gradation", "Define exact finished fractions (e.g., 0–5, 5–10, 10–20, 20–31.5 mm) and percentage split needed for concrete or asphalt buyers."),
        ],
        "faqs": [
            (
                "Why choose a PF-1214 impact crusher instead of a cone crusher for a 100 TPH limestone plant?",
                "Limestone and dolomite have low silica abrasion and compressive strength under 150 MPa. A PF-1214 impact crusher produces superior cubical aggregate shape in one secondary pass at significantly lower capital cost than a hydraulic cone crusher.",
            ),
            (
                "When is a 2-stage jaw + impact plant better than a single-stage PCZ hammer crusher?",
                "A 2-stage PE-600×900 jaw plus PF-1214 impact line generates fewer excess fines, handles slightly damp quarry stone more reliably, and gives tighter control over 5–10, 10–20, and 20–31.5 mm commercial concrete stone grades.",
            ),
            (
                "How much power and land area does a 50–100 TPH limestone crushing plant need?",
                "A complete 100 TPH closed-circuit limestone plant (feeder, PE-600×900, PF-1214, 4-deck screen, conveyors, and pulse-jet baghouse) draws roughly 280–360 kW (450–550 kVA transformer) and fits on a 55 × 28 meter level pad.",
            ),
            (
                "What parameters are needed to prepare a 100 TPH limestone plant GA layout and quote?",
                "Share your rock type (limestone, dolomite, calcite), max blasted feed lump size (mm), target output fractions, electrical voltage/frequency, dust control preference, and destination port.",
            ),
        ],
    },
    "copper-300": {
        "matrix_title": "Engineering Selection Matrix: Sulfide Flotation vs. Oxide Leaching vs. Bulk-Selective Circuit",
        "matrix_intro": (
            "Copper beneficiation flowsheet selection depends strictly on ore mineralogy (chalcopyrite/bornite sulfides vs. malachite/azurite oxides) "
            "and associated pyrite or gold/silver credits. Review this matrix before finalizing grinding fineness and flotation cell volume."
        ),
        "matrix_headers": ["Process Criterion", "Direct Sulfide Flotation (SF/JJF)", "Sulfidization Flotation (Mixed Ore)", "Bulk Cu-Pyrite + Selective Regrind"],
        "matrix_rows": [
            ("Target Ore Mineralogy", "Primary copper sulfides (chalcopyrite, bornite, chalcocite)", "Mixed sulfide-oxide ore (chalcopyrite + malachite)", "Complex fine-grained Cu-Fe-S polymetallic ore"),
            ("Target Grind Liberation", "75–85% passing -200 mesh (0.074 mm) via cyclones", "70–80% passing -200 mesh; careful slime control", "Primary 70% -200 mesh + cleaner regrind 90% -325 mesh"),
            ("Reagent Regime", "Lime (pH 10–11.5), xanthate collector, MIBC/pine oil", "Controlled Na2S sulfidizer + xanthate + frother", "Bulk collector followed by lime/depressant separation"),
            ("Concentrate Grade & Form", "20–26% Cu concentrate filter cake (10–14% H2O)", "15–22% Cu concentrate depending on oxide ratio", "High-grade Cu concentrate + separate pyrite stream"),
            ("Water & Tailings Circuit", "NZS thickener + recessed filter press (>80% water reuse)", "Thickener + filter press; avoid excess sulfide buildup", "Dedicated concentrate & tailings thickeners + filter press"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (300 TPD Copper Flotation Plant)",
        "checklist_intro": "Provide these five metallurgical and site parameters so our engineers balance crushing, MQG-2400×3600 milling, and SF-4 flotation banks:",
        "checklist": [
            ("Ore Grade & Mineralogy Report", "Share Cu head grade (%), sulfide vs. oxide breakdown, pyrite/gangue content, and any lab bench flotation test or Bond Work Index."),
            ("ROM Lump Size & Shift Schedule", "Confirm run-of-mine lump size (≤500 mm for PE-600×900) and daily operating plan (crushing 8–12 h/day; milling & flotation 24 h/day)."),
            ("Power Supply & Continuous kVA", "Verify continuous 24-hour grid or heavy-duty genset capacity (~850–1,000 kVA) to start the MQG-2400×3600 ball mill and run slurry pumps."),
            ("Process Water & Tailings Loop", "Confirm freshwater supply (m³/h), water pH/salinity, reagent mixing area, and whether tailings dry-stack filtration is mandated."),
            ("Target Smelter Concentrate Spec", "Specify required concentrate grade (e.g., 20–26% Cu), maximum shipping moisture limit, and smelter penalty element limits."),
        ],
        "faqs": [
            (
                "Why pair an MQG-2400×3600 ball mill with a hydrocyclone cluster in a 300 TPD copper plant?",
                "Hydrocyclone classification provides a sharper particle-size cut than spiral classifiers at fine liberation targets (75–85% -200 mesh), returning coarse +0.074 mm underflow for regrinding while preventing copper over-grinding and slime losses.",
            ),
            (
                "How are SF-4 flotation cells staged for copper sulfide roughing, cleaning, and scavenging?",
                "Conditioned slurry enters rougher SF-4 cells to pull bulk copper sulfides, rougher concentrate advances through 2–3 cleaner stages to hit 20–26% Cu grade, and rougher tailings pass through scavenger cells to maximize overall copper recovery.",
            ),
            (
                "How is copper concentrate dewatered for transport and smelter delivery?",
                "Final cleaner concentrate is thickened in an NZS thickener and pumped to a recessed plate filter press, producing a low-moisture filter cake (typically 10–14% H2O) while returning clarified overflow water to the grinding circuit.",
            ),
            (
                "What data should I send for a 200–500 TPD copper flotation plant proposal?",
                "Send your copper ore grade and sulfide/oxide mineralogy, lab flotation test summary (if available), daily throughput (TPD), power source, water availability, and destination port.",
            ),
        ],
    },
    "dry-sand": {
        "matrix_title": "Engineering Selection Matrix: Dry Sand Making Tower vs. Wet Sand Washing vs. Mobile Sand Unit",
        "matrix_intro": (
            "In arid regions, cold climates, or quarries with strict zero-discharge environmental rules, a vertical dry sand making tower "
            "replaces wet washing and settling ponds with precision air classification and pulse-jet baghouse dust recovery."
        ),
        "matrix_headers": ["Comparison Factor", "Dry Sand Making Tower (Air-Classified)", "Wet Sand Washing Line (XS + Recovery)", "Mobile VSI Sand Plant"],
        "matrix_rows": [
            ("Process Water Requirement", "Zero process water (optional 2–3% spray for loading)", "High (80–150 m³/h loop; needs thickener/pond)", "Dry or external wet washer module"),
            ("Stone Powder (<0.075 mm) Control", "Precision air-vane adjustment (holds exact 5–10%)", "Washes silt to <3%; hydrocyclone saves 0.075–0.3 mm", "Fixed screen separation; limited fine-powder tuning"),
            ("Feed Moisture & Clay Limit", "Best on dry crushed chips (<3–5% H2O); dryer optional", "Handles muddy river pebble & wet quarry feed", "Handles dry-to-damp pre-crushed quarry chips"),
            ("Footprint & Dust Emission", "Compact vertical tower (~22 × 18 m), fully enclosed", "Larger horizontal footprint + sludge/settling area", "Compact mobile pad; open-air spray suppression"),
            ("By-Product Value", "Collects dry bagged stone filler for asphalt/dry-mortar", "Produces wet filter-press cake for landfill/fill", "Produces stockpile concrete sand & chips"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (Dry Sand Making Tower)",
        "checklist_intro": "Confirm these five feed and site parameters before sizing the tower capacity, air classifier, and pulse-jet baghouse:",
        "checklist": [
            ("Pre-Crushed Chip Feed Size", "Confirm incoming chip gradation (typically 5–35 mm or 0–40 mm from upstream cone/impact crushing) and rock type (limestone, granite, basalt)."),
            ("Feed Moisture & Clay Content", "Report incoming chip moisture (%) and clay content; specify if an upstream rotary drum dryer is required for damp seasonal quarry stock."),
            ("Power Supply & Transformer kVA", "Verify 3-phase industrial power (~500–650 kVA for 100 TPH tower) covering bucket elevator, vertical shaper, air classifier fan, and baghouse."),
            ("Silo Storage & Truck Loading", "Confirm finished sand silo capacity, dry stone-powder filler silo discharge, and optional humidifying mixer for dust-free bulk loading."),
            ("Target Concrete Sand Standard", "Provide required fineness modulus (2.4–2.9), allowable <0.075 mm stone powder %, and local standard (ASTM C33, EN 12620, or BS 882)."),
        ],
        "faqs": [
            (
                "How does a dry sand making tower control stone powder without using any washing water?",
                "Crushed chips are shaped inside the vertical tower impact chamber, screened into controlled fractions, and passed through an adjustable air classifier. Air velocity lifts excess <0.075 mm stone powder into a pulse-jet baghouse while keeping desired 5–10% filler in the concrete sand.",
            ),
            (
                "What feed moisture limit applies to a dry sand making tower, and what if chips are damp?",
                "Air classification operates cleanly when pre-crushed chip feed has under 3–5% moisture and low sticky clay. If quarry feed gets damp during rainy seasons, an upstream industrial rotary drum dryer stabilizes moisture before the bucket elevator.",
            ),
            (
                "Can the dry stone powder collected by the baghouse be sold or reused?",
                "Yes. Because the pulse-jet baghouse collects clean, dry mineral powder (<0.075 mm) into a dedicated filler silo, quarries regularly sell it as mineral filler for asphalt plants, dry-mix mortar, or concrete batching instead of paying for wet sludge disposal.",
            ),
            (
                "What inputs do you need to configure a 60–250 TPH dry sand making tower?",
                "Share your rock type, pre-crushed chip size (mm), feed moisture percentage, target capacity (TPH), desired concrete sand fineness modulus, power supply specs, and destination port.",
            ),
        ],
    },
    "iron-magnetic": {
        "matrix_title": "Engineering Selection Matrix: Wet Drum Magnetite vs. Dry Pre-Concentration vs. Hematite WHIMS",
        "matrix_intro": (
            "Iron ore beneficiation depends on magnetic susceptibility and liberation mesh size. Strongly magnetic magnetite (Fe3O4) "
            "separates cleanly in low-intensity CTB wet drums without chemicals, whereas weakly magnetic hematite requires high-gradient circuits."
        ),
        "matrix_headers": ["Engineering Factor", "Wet Drum Magnetic (CTB — Magnetite)", "Dry Magnetic Cobbing + Wet CTB", "High-Gradient / Gravity (Hematite)"],
        "matrix_rows": [
            ("Target Iron Mineralogy", "Strongly magnetic magnetite (Fe3O4)", "Coarse-grained low-grade magnetite (20–35% Fe)", "Weakly magnetic hematite (Fe2O3) or limonite"),
            ("Magnetic Field Intensity", "Low intensity (1,200–3,000 Gauss) permanent drum", "Dry cobbing pulley + wet CTB rougher/cleaner", "High-gradient WHIMS (8,000–14,000 Gauss) / spirals"),
            ("Grinding Circuit", "Closed MQG ball mill (+ optional MBS rod pre-grind)", "Rejects 20–35% waste rock BEFORE ball milling", "Staged grinding to avoid fine hematite slimes"),
            ("Chemical Reagents", "100% chemical-free — water & magnetic force only", "100% chemical-free; cuts milling kWh per ton", "Chemical-free (WHIMS/gravity) or reverse flotation"),
            ("Target Concentrate Output", "63–66% Fe magnetite filter cake (9–12% H2O)", "63–66% Fe concentrate with lower OPEX per ton", "60–64% Fe concentrate depending on silica locking"),
        ],
        "checklist_title": "Site Pre-Design & Utility Checklist (Iron Ore Magnetic Plant)",
        "checklist_intro": "Share these five ore and site inputs so our engineers size crushing, rod/ball milling, CTB wet drums, and concentrate filtration:",
        "checklist": [
            ("Ore Grade & Davis Tube Assay", "Provide total Fe (%), magnetic Fe (mFe %), liberation mesh size (Davis Tube test if available), and SiO2 / P / S gangue percentages."),
            ("ROM Lump Size & Shift Schedule", "Confirm run-of-mine lump size (≤500 mm for PE-600×900) and daily schedule (crushing 8–12 h/day; milling & magnetic separation 24 h/day)."),
            ("Power Supply & Continuous kVA", "Verify continuous 24-hour grid or genset capacity (~650–850 kVA for 200 TPD line) covering crushing, rod/ball mill startup, and slurry pumps."),
            ("Process Water & Tailings Loop", "Confirm freshwater supply (m³/h) and tailings dewatering requirements (NZS thickener + filter press for >80% closed-loop water reuse)."),
            ("Concentrate Moisture & Drying", "Specify target concentrate grade (e.g., 63–66% Fe), max transport moisture limit, and whether an optional rotary drum dryer is needed."),
        ],
        "faqs": [
            (
                "Why is an optional MBS rod mill placed ahead of the MQG ball mill on coarse magnetite ores?",
                "An MBS rod mill grinds coarse -25 mm crushed ore by line contact, producing a uniform 1–3 mm discharge with minimal over-grinding. This stabilizes downstream ball mill feed and improves magnetic liberation efficiency.",
            ),
            (
                "How many CTB wet drum magnetic separation stages are needed to reach >63% Fe concentrate?",
                "Most hard-rock magnetite plants use two to three CTB wet drum stages: a concurrent rougher drum to reject coarse barren gangue, followed by counter-current or semi-counter-current cleaner drums (often after hydrocyclone regrinding) to upgrade concentrate to 63–66% Fe.",
            ),
            (
                "Can this wet CTB magnetic separation circuit process weakly magnetic hematite ore?",
                "No. Standard CTB permanent wet drum separators (1,200–3,000 Gauss) are engineered for strongly magnetic magnetite (Fe3O4). Weakly magnetic hematite or limonite ores require lab testing and high-gradient magnetic (WHIMS), spiral gravity, or flotation stages.",
            ),
            (
                "What ore data should I share for a 200–500 TPD iron ore magnetic plant layout and quote?",
                "Provide your total Fe and magnetic Fe (mFe) grades, liberation size or Davis Tube test summary, target daily tonnage (TPD), power source, water availability, and destination port.",
            ),
        ],
    },
}


def load_data():
    raw = DATA_JS.read_text(encoding="utf-8")
    m = re.search(r"window\.DIANZAN_DATA\s*=\s*(\{.*\});?\s*$", raw, re.S)
    if not m:
        raise RuntimeError("Could not parse window.DIANZAN_DATA from data.js")
    return json.loads(m.group(1))


def loc(val, lang="en", fallback="en"):
    if val is None:
        return ""
    if isinstance(val, dict):
        return val.get(lang) or val.get(fallback) or next(iter(val.values()), "")
    return str(val)


def esc(text):
    return html.escape(str(text or ""), quote=True)


def join_meta(*parts):
    return " · ".join(p for p in parts if p)


def smart_truncate(text, max_len, ellipsis=""):
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= max_len:
        return s
    limit = max_len - len(ellipsis)
    cut = s[:limit].rstrip(" ,;:-/|(")
    if " " in cut and len(cut) > 15:
        cut = cut.rsplit(" ", 1)[0].rstrip(" ,;:-/|(")
    return cut + ellipsis


def smart_title(base, suffix=" | DIANZAN", max_len=60):
    base = re.sub(r"\s+", " ", str(base or "")).strip()
    if len(base) + len(suffix) <= max_len:
        return base + suffix
    avail = max_len - len(suffix)
    return smart_truncate(base, avail) + suffix


def smart_desc(text, max_len=155):
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= max_len:
        return s
    cut = s[: max_len - 1]
    last_dot = cut.rfind(". ")
    if last_dot >= 85:
        return cut[: last_dot + 1].strip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0].rstrip(" ,;:-/|(")
    return cut + "."


def image_dims(rel_path):
    p = ROOT / rel_path
    if p.exists():
        try:
            with Image.open(p) as im:
                return im.size
        except Exception:
            pass
    return (1152, 864)


def jsonld_script(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n</script>"


def column_label(ui_text, col_key, lang="en"):
    labels = ui_text.get(lang, {})
    en_labels = ui_text.get("en", {})
    if col_key in labels:
        return labels[col_key]
    if col_key in en_labels:
        return en_labels[col_key]
    fallback_map = {
        "modalColModel": "Model",
        "modalColFeed": "Max Feed",
        "modalColCap": "Capacity",
        "modalColPower": "Power",
        "jawGap": "Discharge Gap",
        "coneCss": "CSS Range",
        "rotor": "Rotor / Chamber",
        "chamber": "Chamber",
        "screenArea": "Screen Area",
        "beltWidth": "Belt Width",
    }
    return fallback_map.get(col_key, col_key)


def common_styles_inline():
    return """<style>
    body{background:#f8fafc;}
    .seo-wrap{padding:36px 0 80px;}
    .seo-crumb{font-size:13px;color:#64748b;margin-bottom:20px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;}
    .seo-crumb a{color:#0f172a;text-decoration:none;font-weight:500;}
    .seo-crumb a:hover{color:#c83b08;}
    .seo-hero-grid{display:grid;grid-template-columns:minmax(260px,460px) 1fr;gap:36px;align-items:start;margin-bottom:36px;background:#ffffff;border:1px solid #e8edf3;border-radius:16px;padding:32px;}
    .seo-hero-img{width:100%;height:auto;aspect-ratio:4/3;object-fit:contain;border-radius:12px;border:1px solid #e8edf3;background:#f8fafc;padding:12px;}
    .seo-dark-hero{display:grid;grid-template-columns:1.15fr 0.85fr;gap:36px;align-items:center;background:radial-gradient(ellipse 60% 70% at 10% 0%,rgba(200,59,8,.16),transparent 60%),#0b111b;color:#f8fafc;border-radius:16px;padding:36px;margin-bottom:32px;border:1px solid rgba(255,255,255,.08);}
    .seo-dark-hero-media{position:relative;}
    .seo-dark-hero-img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:12px;border:1px solid rgba(255,255,255,.12);background:#111c2d;display:block;}
    .seo-dark-badge{display:inline-block;padding:4px 10px;border-radius:999px;background:rgba(200,59,8,.20);color:#fb923c;font-family:var(--font-mono,monospace);font-size:11.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin-bottom:12px;}
    .seo-dark-h1{font-family:var(--font-display,'Space Grotesk',sans-serif);font-size:clamp(1.7rem,3vw,2.45rem);line-height:1.14;letter-spacing:-.02em;margin:0 0 14px;color:#ffffff;text-wrap:balance;}
    .seo-dark-lead{font-size:15.5px;line-height:1.68;color:#cbd5e1;margin:0 0 22px;max-width:62ch;}
    .seo-dark-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:22px;}
    .seo-dark-kpi{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.10);border-radius:10px;padding:11px 13px;}
    .seo-dark-kpi-label{font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px;}
    .seo-dark-kpi-val{font-size:14px;font-weight:700;color:#ffffff;}
    .seo-dark-hero .btn-outline-light{background:rgba(255,255,255,.06);border:1.5px solid rgba(255,255,255,.32);color:#ffffff;}
    .seo-dark-hero .btn-outline-light:hover{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.68);color:#ffffff;}
    .seo-hero-utility{margin-top:14px;font-size:13px;color:#94a3b8;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;}
    .seo-hero-utility a{color:#cbd5e1;text-decoration:none;border-bottom:1px solid rgba(203,213,225,.28);padding-bottom:1px;transition:color .15s,border-color .15s;}
    .seo-hero-utility a:hover{color:#ffffff;border-color:#fb923c;}
    .seo-hero-utility-light{margin-top:12px;font-size:13px;color:#64748b;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;}
    .seo-hero-utility-light a{color:#334155;text-decoration:none;border-bottom:1px solid #cbd5e1;padding-bottom:1px;}
    .seo-hero-utility-light a:hover{color:#c83b08;border-color:#c83b08;}
    .seo-badge{display:inline-block;padding:4px 10px;border-radius:999px;background:#fff7ed;color:#c2410c;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;margin-bottom:10px;}
    .seo-h1{font-family:var(--font-display,'Space Grotesk',sans-serif);font-size:clamp(1.65rem,3vw,2.35rem);line-height:1.18;margin:0 0 12px;color:#0f172a;letter-spacing:-.02em;}
    .seo-lead{font-size:15.5px;line-height:1.7;color:#334155;margin:0 0 20px;}
    .seo-kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:22px;}
    .seo-kpi{background:#f8fafc;border:1px solid #e8edf3;border-radius:10px;padding:12px 14px;}
    .seo-kpi-label{font-size:11.5px;color:#64748b;text-transform:uppercase;letter-spacing:.04em;margin-bottom:4px;}
    .seo-kpi-val{font-size:14.5px;font-weight:700;color:#0f172a;}
    .seo-cta-row{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px;}
    .seo-card{background:#ffffff;border:1px solid #e8edf3;border-radius:14px;padding:32px;margin-bottom:32px;}
    .seo-card h2{font-size:1.28rem;margin:0 0 16px;color:#0f172a;letter-spacing:-.01em;}
    .seo-list{margin:0;padding-left:20px;color:#334155;line-height:1.78;}
    .seo-table-wrap{overflow-x:auto;}
    .seo-table{width:100%;border-collapse:collapse;font-size:13.5px;}
    .seo-table th,.seo-table td{padding:11px 12px;border-bottom:1px solid #e8edf3;text-align:left;white-space:nowrap;}
    .seo-table.seo-matrix-table th,.seo-table.seo-matrix-table td{white-space:normal;vertical-align:top;min-width:150px;line-height:1.55;}
    .seo-table th{background:#f8fafc;color:#0f172a;font-weight:700;}
    .seo-table tr:hover td{background:#f8fafc;}
    .seo-related-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;}
    .seo-rel-card{display:block;padding:15px 17px;border:1px solid #e8edf3;border-radius:10px;text-decoration:none;color:#0f172a;background:#f8fafc;transition:border-color .15s,transform .15s,background .15s;}
    .seo-rel-card:hover{border-color:#c83b08;background:#ffffff;transform:translateY(-2px);}
    .seo-rel-title{font-weight:700;font-size:14.5px;margin-bottom:4px;}
    .seo-rel-meta{font-size:12.5px;color:#64748b;}
    .seo-drawer{background:#ffffff;border:1px solid #e8edf3;border-radius:14px;padding:0;margin-bottom:24px;overflow:hidden;}
    .seo-drawer > summary{list-style:none;cursor:pointer;padding:22px 28px;display:flex;align-items:center;justify-content:space-between;gap:16px;font-family:var(--font-display,'Space Grotesk',sans-serif);font-size:1.18rem;font-weight:700;color:#0f172a;transition:background .15s;}
    .seo-drawer > summary::-webkit-details-marker{display:none;}
    .seo-drawer > summary:hover{background:#f8fafc;}
    .seo-drawer > summary::after{content:"▾";font-size:14px;color:#64748b;transition:transform .18s;}
    .seo-drawer[open] > summary{border-bottom:1px solid #e8edf3;}
    .seo-drawer[open] > summary::after{transform:rotate(180deg);color:#c83b08;}
    .seo-drawer-body{padding:24px 28px 28px;}
    .seo-series-drawer{border:1px solid #e8edf3;border-radius:12px;margin-bottom:14px;background:#ffffff;overflow:hidden;}
    .seo-series-drawer:last-child{margin-bottom:0;}
    .seo-series-drawer > summary{list-style:none;cursor:pointer;padding:18px 22px;display:flex;align-items:center;justify-content:space-between;gap:16px;background:#f8fafc;transition:background .15s;}
    .seo-series-drawer > summary::-webkit-details-marker{display:none;}
    .seo-series-drawer > summary:hover{background:#f1f5f9;}
    .seo-series-drawer[open] > summary{background:#ffffff;border-bottom:1px solid #e8edf3;}
    .seo-series-head{display:flex;flex-direction:column;gap:3px;min-width:0;}
    .seo-series-title{font-size:1.04rem;font-weight:700;color:#0f172a;}
    .seo-series-tag{font-size:13px;color:#64748b;line-height:1.45;}
    .seo-series-right{display:inline-flex;align-items:center;gap:10px;flex-shrink:0;}
    .seo-count-badge{display:inline-flex;align-items:center;padding:3px 10px;border-radius:999px;background:#eef2f6;color:#334155;font-family:var(--font-mono,monospace);font-size:11.5px;font-weight:600;white-space:nowrap;}
    .seo-series-caret{font-size:13px;color:#64748b;transition:transform .18s;}
    .seo-series-drawer[open] .seo-series-caret{transform:rotate(180deg);color:#c83b08;}
    .seo-series-body{padding:20px 22px 22px;}
    .seo-checklist-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:14px;}
    .seo-checklist-item{background:#f8fafc;border:1px solid #e8edf3;border-radius:10px;padding:15px 17px;}
    .seo-checklist-item strong{display:block;font-size:13.8px;color:#0f172a;margin-bottom:5px;}
    .seo-checklist-item p{margin:0;font-size:13.2px;line-height:1.6;color:#334155;}
    .seo-steps{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0 0;}
    .seo-step{background:#0f172a;color:#f8fafc;padding:8px 14px;border-radius:8px;font-size:13.5px;font-weight:600;}
    .seo-arrow{color:#c83b08;font-weight:700;}
    .seo-faq{display:grid;gap:10px;}
    .seo-faq details{border:1px solid #e8edf3;border-radius:10px;padding:15px 18px;background:#f8fafc;}
    .seo-faq summary{cursor:pointer;font-weight:700;color:#0f172a;font-size:14.5px;}
    .seo-faq p{margin:8px 0 0;color:#334155;font-size:14px;line-height:1.65;}
    .seo-rfq-card{border-top:3px solid #c83b08;background:#ffffff;scroll-margin-top:88px;}
    .seo-rfq-head{margin-bottom:18px;}
    .seo-rfq-sub{margin:0;font-size:14px;color:#475569;line-height:1.6;}
    .quick-rfq-form{display:block;max-width:100%;}
    .quick-rfq-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;}
    .quick-rfq-field{display:flex;flex-direction:column;gap:6px;min-width:0;}
    .quick-rfq-field-full{grid-column:1 / -1;}
    .quick-rfq-field label{font-size:12.5px;font-weight:700;color:#0f172a;letter-spacing:.01em;}
    .quick-rfq-req{color:#c83b08;}
    .quick-rfq-field input,.quick-rfq-field select,.quick-rfq-field textarea{width:100%;max-width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #cbd5e1;border-radius:8px;background:#ffffff;color:#0f172a;font-size:14px;line-height:1.45;transition:border-color .15s,box-shadow .15s;}
    .quick-rfq-field input:focus,.quick-rfq-field select:focus,.quick-rfq-field textarea:focus{outline:none;border-color:#c83b08;box-shadow:0 0 0 3px rgba(200,59,8,.14);}
    .quick-rfq-field input.is-invalid{border-color:#dc2626;box-shadow:0 0 0 3px rgba(220,38,38,.14);}
    .quick-rfq-field textarea{resize:vertical;min-height:68px;}
    .quick-rfq-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px;align-items:center;}
    .quick-rfq-btn{cursor:pointer;border-radius:8px;font-weight:700;font-size:14px;padding:11px 18px;display:inline-flex;align-items:center;justify-content:center;gap:8px;white-space:nowrap;}
    .quick-rfq-btn:disabled{opacity:.68;cursor:wait;}
    .btn-outline-dark{background:#ffffff;color:#0f172a;border:1.5px solid #cbd5e1;}
    .btn-outline-dark:hover{background:#f8fafc;border-color:#0f172a;color:#0f172a;}
    .quick-rfq-status{margin-top:12px;font-size:13.5px;font-weight:600;min-height:20px;line-height:1.5;}
    .quick-rfq-status.is-sending{color:#1d4ed8;}
    .quick-rfq-status.is-error{color:#b91c1c;}
    .quick-rfq-status.is-ok{color:#15803d;}
    [dir="rtl"] .seo-wrap,[dir="rtl"] .seo-card,[dir="rtl"] .seo-dark-hero,[dir="rtl"] .seo-faq summary,[dir="rtl"] .seo-faq p,[dir="rtl"] .seo-series-head{text-align:right;}
    [dir="rtl"] .seo-list{padding-left:0;padding-right:20px;}
    [dir="rtl"] .seo-table th,[dir="rtl"] .seo-table td{text-align:right;}
    [dir="rtl"] .seo-crumb,[dir="rtl"] .seo-cta-row,[dir="rtl"] .quick-rfq-actions,[dir="rtl"] .seo-hero-utility{direction:rtl;}
    [dir="rtl"] .seo-arrow{display:inline-block;transform:scaleX(-1);}
    @media (max-width:900px){.seo-hero-grid,.seo-dark-hero{grid-template-columns:1fr;gap:24px;padding:24px;}}
    @media (max-width:640px){.seo-card{padding:22px 18px;margin-bottom:22px;}.seo-drawer > summary{padding:18px;}.seo-drawer-body{padding:18px;}.seo-series-drawer > summary{padding:15px 16px;}.seo-series-body{padding:16px;}.seo-h1,.seo-dark-h1{overflow-wrap:break-word;}.quick-rfq-grid{grid-template-columns:1fr;}.quick-rfq-actions{flex-direction:column;align-items:stretch;}.quick-rfq-btn{width:100%;}}
  </style>"""


def page_header(prefix="../", lang="en", active="products"):
    nav_labels = {
        "en": ("Home", "Products", "Plant Solutions", "Get Quote"),
        "ru": ("Главная", "Оборудование", "Линии под ключ", "Запрос цены"),
        "es": ("Inicio", "Equipos", "Plantas Completas", "Cotizar"),
        "id": ("Beranda", "Produk", "Solusi Pabrik", "Minta Penawaran"),
        "ar": ("الرئيسية", "المعدات", "حلول المصانع", "اطلب عرض سعر"),
    }[lang]
    return f"""  <header class="site-header">
    <div class="container nav-inner">
      <a href="{prefix}index.html" class="brand-link">
        <img src="{prefix}assets/logo-dianzan.png" alt="DIANZAN Machinery Logo" class="brand-logo" width="40" height="40" />
        <span class="brand-text">
          <span class="brand-name">DIANZAN</span>
          <span class="brand-sub">MACHINERY</span>
        </span>
      </a>
      <nav class="main-nav" aria-label="Main navigation">
        <div class="nav-item"><a href="{prefix}index.html" class="nav-link{' active' if active=='home' else ''}">{esc(nav_labels[0])}</a></div>
        <div class="nav-item"><a href="{prefix}products.html" class="nav-link{' active' if active=='products' else ''}">{esc(nav_labels[1])}</a></div>
        <div class="nav-item"><a href="{prefix}solutions.html" class="nav-link{' active' if active=='solutions' else ''}">{esc(nav_labels[2])}</a></div>
      </nav>
      <div class="nav-actions">
        <details class="lang-dropdown">
          <summary class="lang-dropdown-trigger" aria-label="Select language">
            <span>{lang.upper()}</span> <span class="lang-caret" aria-hidden="true">▾</span>
          </summary>
          <div class="lang-dropdown-menu" role="menu">
            <a class="lang-menu-item{' active' if lang=='en' else ''}" href="{prefix}index.html">EN · English</a>
            <a class="lang-menu-item{' active' if lang=='ru' else ''}" href="{prefix}ru/">RU · Русский</a>
            <a class="lang-menu-item{' active' if lang=='es' else ''}" href="{prefix}es/">ES · Español</a>
            <a class="lang-menu-item{' active' if lang=='id' else ''}" href="{prefix}id/">ID · Indonesia</a>
            <a class="lang-menu-item{' active' if lang=='ar' else ''}" href="{prefix}ar/">AR · العربية</a>
          </div>
        </details>
        <a class="nav-wa" href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp</a>
        <a href="#quick-rfq" class="btn btn-primary btn-sm btn-desktop-only">{esc(nav_labels[3])}</a>
      </div>
    </div>
  </header>"""


def page_footer(prefix="../"):
    return f"""  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <a href="{prefix}index.html" class="brand-link" style="margin-bottom:14px;">
            <img src="{prefix}assets/logo-dianzan.png" alt="DIANZAN Machinery" class="brand-logo" width="40" height="40" />
            <span class="brand-text">
              <span class="brand-name">DIANZAN</span>
              <span class="brand-sub">MACHINERY</span>
            </span>
          </a>
          <p style="font-size:13.5px;line-height:1.65;margin:0;">China-based supplier of complete stone crushing, sand making, mobile crushing, and mineral processing equipment with engineering and commissioning support.</p>
        </div>
        <div>
          <h4 class="footer-heading">Quick Navigation</h4>
          <ul class="footer-links">
            <li><a href="{prefix}index.html">Home (EN)</a></li>
            <li><a href="{prefix}products.html">All 44 Equipment Models</a></li>
            <li><a href="{prefix}solutions.html">12 Turnkey Plant Solutions</a></li>
            <li><a href="{prefix}ru/">Оборудование (RU)</a></li>
            <li><a href="{prefix}es/">Equipos y Plantas (ES)</a></li>
            <li><a href="{prefix}id/">Stone Crusher &amp; Tambang (ID)</a></li>
            <li><a href="{prefix}ar/">كسارات الحجر والمناجم (AR)</a></li>
          </ul>
        </div>
        <div>
          <h4 class="footer-heading">Direct Contact</h4>
          <ul class="footer-links">
            <li><a href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp: +86 158 3808 8899</a></li>
            <li><a href="mailto:sales@dianzanmachinery.com">Email: sales@dianzanmachinery.com</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 DIANZAN Machinery. All rights reserved. Complete Mining &amp; Aggregate Equipment Supply.</span>
        <span style="font-family:var(--font-mono);font-size:11.5px;"><a href="{prefix}index.html" style="color:inherit;">EN</a> · <a href="{prefix}ru/" style="color:inherit;">RU</a> · <a href="{prefix}es/" style="color:inherit;">ES</a> · <a href="{prefix}id/" style="color:inherit;">ID</a> · <a href="{prefix}ar/" style="color:inherit;">AR</a></span>
      </div>
    </div>
  </footer>
  <script defer src="{prefix}analytics.js?v={ANALYTICS_VER}"></script>
  <script defer src="{prefix}quick-rfq.js?v={ASSET_VER}"></script>"""


def quick_rfq_block(lang="en", item_name="", page_type="seo_landing"):
    cfg = {
        "en": {
            "heading": "Quick Engineering Quote Request",
            "sub": "Share your raw material, target capacity, and contact details to receive a tailored equipment sizing proposal from our engineers.",
            "item_lbl": "Equipment / Plant",
            "item_ph": "e.g. PE Jaw Crusher / 200 TPH Crushing Line",
            "mat_lbl": "Raw Material",
            "mat_opt0": "Select raw material...",
            "mats": ["Granite", "Basalt", "Limestone", "Gold Ore", "Copper Ore", "River Pebble", "Other"],
            "cap_lbl": "Target Capacity",
            "cap_ph": "e.g. 150 TPH / 200 TPD",
            "country_lbl": "Project Country / Port",
            "country_ph": "e.g. Chile / Callao Port",
            "contact_lbl": "Your Email or WhatsApp",
            "contact_ph": "name@company.com or +1 555...",
            "notes_lbl": "Optional Notes",
            "notes_ph": "Max feed size (mm), target output sizes, voltage/frequency, or site notes...",
            "btn_direct": "Send Direct Enquiry",
            "btn_wa": "WhatsApp",
            "btn_email": "Email",
            "btn_copy": "Copy RFQ",
        },
        "ru": {
            "heading": "Быстрый запрос расчёта и КП",
            "sub": "Укажите сырьё, требуемую производительность и контакт — наши инженеры подготовят подбор оборудования и технологическую схему.",
            "item_lbl": "Оборудование / Линия",
            "item_ph": "Напр.: Щековая дробилка PE / ДСК 200 т/ч",
            "mat_lbl": "Сырьё / Материал",
            "mat_opt0": "Выберите материал...",
            "mats": ["Гранит", "Базальт", "Известняк", "Золотая руда", "Медная руда", "Речная галька", "Другое"],
            "cap_lbl": "Производительность",
            "cap_ph": "Напр.: 150 т/ч / 200 т/сут",
            "country_lbl": "Страна / Порт доставки",
            "country_ph": "Напр.: Казахстан / Новороссийск",
            "contact_lbl": "Ваш Email или WhatsApp",
            "contact_ph": "name@company.com или +7...",
            "notes_lbl": "Примечания (необязательно)",
            "notes_ph": "Макс. крупность питания (мм), требуемые фракции, напряжение или особенности площадки...",
            "btn_direct": "Отправить заявку",
            "btn_wa": "WhatsApp",
            "btn_email": "Email",
            "btn_copy": "Копировать",
        },
        "es": {
            "heading": "Solicitud Rápida de Cotización",
            "sub": "Indique el material, la capacidad objetivo y su contacto para recibir una propuesta técnica y configuración de equipos.",
            "item_lbl": "Equipo / Planta",
            "item_ph": "Ej.: Trituradora de Mandíbula PE / Planta 200 TPH",
            "mat_lbl": "Material",
            "mat_opt0": "Seleccione el material...",
            "mats": ["Granito", "Basalto", "Piedra Caliza", "Mineral de Oro", "Mineral de Cobre", "Canto Rodado", "Otro"],
            "cap_lbl": "Capacidad Objetivo",
            "cap_ph": "Ej.: 150 TPH / 200 TPD",
            "country_lbl": "País / Puerto de Destino",
            "country_ph": "Ej.: Perú / Puerto del Callao",
            "contact_lbl": "Su Email o WhatsApp",
            "contact_ph": "nombre@empresa.com o +51...",
            "notes_lbl": "Notas Opcionales",
            "notes_ph": "Tamaño máx. de alimentación (mm), granulometría requerida, voltaje o detalles del sitio...",
            "btn_direct": "Enviar Solicitud",
            "btn_wa": "WhatsApp",
            "btn_email": "Email",
            "btn_copy": "Copiar RFQ",
        },
        "id": {
            "heading": "Permintaan Penawaran Teknik Cepat (RFQ)",
            "sub": "Sampaikan jenis material, target kapasitas, dan kontak Anda agar tim teknik kami menyusun flowsheet dan daftar mesin yang sesuai.",
            "item_lbl": "Mesin / Pabrik",
            "item_ph": "Contoh: Stone Crusher Plant 200 TPH / Mobile Crusher Crawler",
            "mat_lbl": "Material Baku",
            "mat_opt0": "Pilih jenis material...",
            "mats": ["Batu Andesit / Granit", "Basalt", "Batu Kapur (Limestone)", "Bijih Emas", "Bijih Nikel / Tembaga", "Batu Kali (River Pebble)", "Lainnya"],
            "cap_lbl": "Target Kapasitas",
            "cap_ph": "Contoh: 150 TPH / 200 TPH / 100 TPD",
            "country_lbl": "Lokasi Proyek / Pelabuhan",
            "country_ph": "Contoh: Jakarta / Surabaya / Makassar / Balikpapan",
            "contact_lbl": "Email atau WhatsApp Anda",
            "contact_ph": "nama@perusahaan.co.id atau +62 812...",
            "notes_lbl": "Catatan Tambahan (Opsional)",
            "notes_ph": "Ukuran umpan maks. (mm), fraksi output (0-5, 10-20 mm), tegangan listrik 380V/50Hz, atau kondisi lokasi...",
            "btn_direct": "Kirim Permintaan Langsung",
            "btn_wa": "WhatsApp",
            "btn_email": "Email",
            "btn_copy": "Salin RFQ",
        },
        "ar": {
            "heading": "طلب عرض سعر وتصميم فني سريع (RFQ)",
            "sub": "شاركنا نوع الصخر أو الخام، الطاقة الإنتاجية المطلوبة، وبيانات التواصل ليقوم مهندسونا بإعداد مخطط المصنع وقائمة المعدات المناسبة.",
            "item_lbl": "المعدة / المصنع",
            "item_ph": "مثال: مصنع كسارة حجر 200 طن/ساعة / كسارة متنقلة",
            "mat_lbl": "المادة الخام",
            "mat_opt0": "اختر نوع المادة الخام...",
            "mats": ["جرانيت", "بازلت", "حجر جيري (كالسيت)", "خام الذهب", "خام النحاس / الحديد", "حصى وادي / رمل", "أخرى"],
            "cap_lbl": "الطاقة الإنتاجية المطلوبة",
            "cap_ph": "مثال: 200 طن/ساعة أو 150 طن/ساعة",
            "country_lbl": "الدولة / ميناء الوصول",
            "country_ph": "مثال: السعودية (جدة / الدمام) / الإمارات / عُمان",
            "contact_lbl": "البريد الإلكتروني أو رقم واتساب",
            "contact_ph": "name@company.com أو +966 5...",
            "notes_lbl": "ملاحظات إضافية (اختياري)",
            "notes_ph": "أقصى حجم للتغذية (مم)، المقاسات النهائية المطلوبة، الجهد الكهربائي (380V/60Hz)، أو تفاصيل الموقع...",
            "btn_direct": "إرسال الطلب مباشرة",
            "btn_wa": "واتساب",
            "btn_email": "البريد الإلكتروني",
            "btn_copy": "نسخ الطلب",
        },
    }[lang]
    mat_options = [f'<option value="">{esc(cfg["mat_opt0"])}</option>'] + [
        f'<option value="{esc(m)}">{esc(m)}</option>' for m in cfg["mats"]
    ]
    return f"""      <section class="seo-card seo-rfq-card" id="quick-rfq">
        <div class="seo-rfq-head">
          <h2>{esc(cfg["heading"])}</h2>
          <p class="seo-rfq-sub">{esc(cfg["sub"])}</p>
        </div>
        <form class="quick-rfq-form" data-lang="{esc(lang)}" data-item-name="{esc(item_name)}" data-page-type="{esc(page_type)}" novalidate>
          <div class="quick-rfq-grid">
            <div class="quick-rfq-field">
              <label for="qrfq-item">{esc(cfg["item_lbl"])}</label>
              <input id="qrfq-item" name="item" type="text" value="{esc(item_name)}" placeholder="{esc(cfg["item_ph"])}" />
            </div>
            <div class="quick-rfq-field">
              <label for="qrfq-material">{esc(cfg["mat_lbl"])}</label>
              <select id="qrfq-material" name="material">
                {"".join(mat_options)}
              </select>
            </div>
            <div class="quick-rfq-field">
              <label for="qrfq-capacity">{esc(cfg["cap_lbl"])}</label>
              <input id="qrfq-capacity" name="capacity" type="text" placeholder="{esc(cfg["cap_ph"])}" />
            </div>
            <div class="quick-rfq-field">
              <label for="qrfq-country">{esc(cfg["country_lbl"])}</label>
              <input id="qrfq-country" name="country" type="text" placeholder="{esc(cfg["country_ph"])}" />
            </div>
            <div class="quick-rfq-field quick-rfq-field-full">
              <label for="qrfq-contact">{esc(cfg["contact_lbl"])} <span class="quick-rfq-req">*</span></label>
              <input id="qrfq-contact" name="contact" type="text" required placeholder="{esc(cfg["contact_ph"])}" />
            </div>
            <div class="quick-rfq-field quick-rfq-field-full">
              <label for="qrfq-notes">{esc(cfg["notes_lbl"])}</label>
              <textarea id="qrfq-notes" name="notes" rows="2" placeholder="{esc(cfg["notes_ph"])}"></textarea>
            </div>
          </div>
          <div class="quick-rfq-actions">
            <button type="submit" class="btn btn-primary quick-rfq-btn" data-rfq-action="direct">{esc(cfg["btn_direct"])}</button>
            <button type="button" class="btn btn-wa quick-rfq-btn" data-rfq-action="whatsapp">{esc(cfg["btn_wa"])}</button>
            <button type="button" class="btn btn-outline-dark quick-rfq-btn" data-rfq-action="email">{esc(cfg["btn_email"])}</button>
            <button type="button" class="btn btn-outline-dark quick-rfq-btn" data-rfq-action="copy">{esc(cfg["btn_copy"])}</button>
          </div>
          <div class="quick-rfq-status" role="status" aria-live="polite"></div>
        </form>
      </section>"""


def faq_html_block(faqs, heading="Frequently Asked Questions"):
    items = []
    for idx, (q, a) in enumerate(faqs):
        open_attr = " open" if idx == 0 else ""
        items.append(
            f"        <details{open_attr}>\n"
            f"          <summary>{esc(q)}</summary>\n"
            f"          <p>{esc(a)}</p>\n"
            f"        </details>"
        )
    return f"""      <section class="seo-card">
        <h2>{esc(heading)}</h2>
        <div class="seo-faq">
{chr(10).join(items)}
        </div>
      </section>"""


def build_equipment_pages(data):
    out_dir = ROOT / "equipment"
    out_dir.mkdir(exist_ok=True)
    ui_text = data.get("UI_TEXT", {})
    solutions = data.get("PLANT_SOLUTIONS", [])
    urls = []

    for series in data["PRODUCT_SERIES"]:
        series_en = loc(series["name"], "en")
        models = series["models"]
        for m in models:
            mid = m["id"]
            name_en = loc(m["name"], "en")
            name_ru = loc(m["name"], "ru")
            name_es = loc(m["name"], "es")
            desc_en = loc(m["shortDesc"], "en")
            cap = loc(m.get("capacity"), "en") or "Custom"
            max_feed = loc(m.get("maxFeed"), "en") or "On request"
            power = loc(m.get("power"), "en") or "Matched to model"
            mats_en = loc(m.get("materials"), "en") or "mining and aggregate operations"
            img_rel = m.get("image") or "assets/hero-banner.webp"
            img_abs = f"{BASE_URL}/{img_rel}"
            img_w, img_h = image_dims(img_rel)
            canonical = f"{BASE_URL}/equipment/{mid}.html"
            urls.append((canonical, "0.8"))

            spec_rows = m.get("specTable") or []
            cols = m.get("columns") or ["modalColModel", "modalColFeed", "modalColCap", "modalColPower"]
            if spec_rows:
                n_cols = len(spec_rows[0])
                headers = [column_label(ui_text, c, "en") for c in cols[:n_cols]]
                while len(headers) < n_cols:
                    headers.append(f"Spec {len(headers)+1}")
            else:
                headers = []

            model_codes = [loc(r[0], "en") for r in spec_rows if r][:12]
            kw_list = [name_en, series_en, f"{name_en} manufacturer", f"{name_en} specs", mats_en, name_ru, name_es] + model_codes
            keywords = ", ".join(k for k in kw_list if k)

            title = smart_title(f"{name_en} Specs & Quote", suffix=" | DIANZAN", max_len=60)
            if len(title) > 60:
                title = smart_title(name_en, suffix=" | DIANZAN", max_len=60)
            meta_desc = smart_desc(
                f"{name_en} for {mats_en}. Capacity: {cap}; Power: {power}. {desc_en}",
                max_len=155,
            )

            faqs = [
                (
                    f"What are the capacity and power range of the {name_en}?",
                    f"The {name_en} covers a reference capacity of {cap} with maximum feed size {max_feed} and motor power {power}. Exact throughput depends on feed rock hardness, moisture, and operating settings.",
                ),
                (
                    f"What materials is the {name_en} suitable for?",
                    f"This machine is engineered for {mats_en} within {series_en.lower()} circuits and can be configured as a standalone unit or integrated into a complete stationary or mobile plant.",
                ),
                (
                    f"What details are required for a {name_en} quotation?",
                    f"Provide your raw material type, feed lump size (mm), target discharge gradation, required capacity (TPH or TPD), power voltage/frequency, and destination port so our engineers can size the exact model.",
                ),
            ]

            jsonld = {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "ItemPage",
                        "url": canonical,
                        "name": title,
                        "description": meta_desc,
                        "primaryImageOfPage": {
                            "@type": "ImageObject",
                            "url": img_abs,
                            "width": img_w,
                            "height": img_h,
                        },
                        "mainEntity": {
                            "@type": "Service",
                            "name": f"{name_en} Industrial Supply",
                            "serviceType": series_en,
                            "description": meta_desc,
                            "provider": {
                                "@type": "Organization",
                                "name": "DIANZAN Machinery",
                                "url": BASE_URL,
                            },
                        },
                    },
                    {
                        "@type": "BreadcrumbList",
                        "itemListElement": [
                            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                            {"@type": "ListItem", "position": 2, "name": "Products", "item": f"{BASE_URL}/products.html"},
                            {"@type": "ListItem", "position": 3, "name": name_en, "item": canonical},
                        ],
                    },
                    {
                        "@type": "FAQPage",
                        "mainEntity": [
                            {
                                "@type": "Question",
                                "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": a},
                            }
                            for q, a in faqs
                        ],
                    },
                ],
            }

            hl_en = (m.get("highlights") or {}).get("en") or []
            hl_html = ""
            if hl_en:
                items_li = "\n".join(f"            <li>{esc(x)}</li>" for x in hl_en)
                hl_html = f"""      <section class="seo-card">
        <h2>Key Engineering Highlights</h2>
        <ul class="seo-list">
{items_li}
        </ul>
      </section>"""

            table_html = ""
            if spec_rows:
                th_html = "".join(f"<th>{esc(h)}</th>" for h in headers)
                tr_list = []
                for row in spec_rows:
                    tds = "".join(f"<td>{esc(loc(cell, 'en'))}</td>" for cell in row)
                    tr_list.append(f"<tr>{tds}</tr>")
                table_html = f"""      <section class="seo-card">
        <h2>Technical Specifications ({len(spec_rows)} Models)</h2>
        <div class="seo-table-wrap">
          <table class="seo-table">
            <thead><tr>{th_html}</tr></thead>
            <tbody>
              {''.join(tr_list)}
            </tbody>
          </table>
        </div>
        <p style="font-size:12.5px;color:#64748b;margin:12px 0 0;">Data are indicative and vary by feed rock hardness, moisture, and closed-side setting. Contact our engineering team to confirm exact sizing.</p>
      </section>"""

            used_in = [s for s in solutions if any(eq.get("id") == mid for eq in s.get("equipment", []))]
            sol_html = ""
            if used_in:
                sol_cards = "".join(
                    f'<a class="seo-rel-card" href="../solutions/{esc(s["id"])}.html">'
                    f'<div class="seo-rel-title">{esc(loc(s["title"], "en"))}</div>'
                    f'<div class="seo-rel-meta">{esc(join_meta(loc(s.get("capacity"), "en"), loc(s.get("materials"), "en")))}</div></a>'
                    for s in used_in
                )
                sol_html = f"""      <section class="seo-card">
        <h2>Complete Plant Lines Using {esc(name_en)}</h2>
        <div class="seo-related-grid">{sol_cards}</div>
      </section>"""

            siblings = [x for x in models if x["id"] != mid][:6]
            sib_cards = "".join(
                f'<a class="seo-rel-card" href="{esc(x["id"])}.html">'
                f'<div class="seo-rel-title">{esc(loc(x["name"], "en"))}</div>'
                f'<div class="seo-rel-meta">{esc(join_meta(loc(x.get("capacity"), "en"), loc(x.get("power"), "en")))}</div></a>'
                for x in siblings
            )
            sib_html = f"""      <section class="seo-card">
        <h2>More in {esc(series_en)}</h2>
        <div class="seo-related-grid">{sib_cards}</div>
      </section>""" if sib_cards else ""

            wa_text = f"Hello DIANZAN Machinery, please send quotation and specs for {name_en}."
            wa_href = "https://wa.me/8615838088899?text=" + html.escape(re.sub(r"\s+", "%20", wa_text), quote=True)

            doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="keywords" content="{esc(keywords)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="en" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="x-default" href="{esc(canonical)}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="DIANZAN Machinery" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{esc(img_abs)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{esc(img_abs)}" />
  <link rel="icon" type="image/png" href="../assets/logo-dianzan.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../styles.css?v={ASSET_VER}" />
  {common_styles_inline()}
  {jsonld_script(jsonld)}
</head>
<body>
{page_header(prefix="../", lang="en", active="products")}
  <main class="container seo-wrap">
    <nav class="seo-crumb" aria-label="Breadcrumb">
      <a href="../index.html">Home</a> <span>/</span>
      <a href="../products.html">Products</a> <span>/</span>
      <a href="../products.html#{esc(series['id'])}">{esc(series_en)}</a> <span>/</span>
      <span>{esc(name_en)}</span>
    </nav>

    <div class="seo-hero-grid">
      <img class="seo-hero-img" src="../{esc(img_rel)}" alt="{esc(name_en)} — DIANZAN Machinery" width="{img_w}" height="{img_h}" fetchpriority="high" decoding="async" />
      <div>
        <span class="seo-badge">{esc(series_en)}</span>
        <h1 class="seo-h1">{esc(name_en)}</h1>
        <p class="seo-lead">{esc(desc_en)}</p>
        <div class="seo-kpi-grid">
          <div class="seo-kpi"><div class="seo-kpi-label">Capacity</div><div class="seo-kpi-val">{esc(cap)}</div></div>
          <div class="seo-kpi"><div class="seo-kpi-label">Max Feed Size</div><div class="seo-kpi-val">{esc(max_feed)}</div></div>
          <div class="seo-kpi"><div class="seo-kpi-label">Motor Power</div><div class="seo-kpi-val">{esc(power)}</div></div>
          <div class="seo-kpi"><div class="seo-kpi-label">Suitable Materials</div><div class="seo-kpi-val">{esc(mats_en)}</div></div>
        </div>
        <div class="seo-cta-row">
          <a class="btn btn-primary" href="#quick-rfq">Request Factory Quote</a>
          <a class="btn btn-outline-dark" href="{wa_href}" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>
        </div>
        <div class="seo-hero-utility-light">
          <a href="mailto:sales@dianzanmachinery.com?subject=Quote%20Request%20-%20{esc(name_en)}">sales@dianzanmachinery.com</a>
        </div>
      </div>
    </div>

{hl_html}
{table_html}
{quick_rfq_block(lang="en", item_name=name_en, page_type="equipment_detail")}
{sol_html}
{faq_html_block(faqs)}
{sib_html}
  </main>
{page_footer(prefix="../")}
</body>
</html>
"""
            (out_dir / f"{mid}.html").write_text(doc, encoding="utf-8")
    return urls


def build_solution_pages(data):
    out_dir = ROOT / "solutions"
    out_dir.mkdir(exist_ok=True)
    model_map = {m["id"]: m for s in data["PRODUCT_SERIES"] for m in s["models"]}
    urls = []

    for sol in data["PLANT_SOLUTIONS"]:
        sid = sol["id"]
        title_en = loc(sol["title"], "en")
        title_ru = loc(sol["title"], "ru")
        title_es = loc(sol["title"], "es")
        cap = loc(sol.get("capacity"), "en") or "Custom by Project"
        mats_en = loc(sol.get("materials"), "en")
        out_sizes = loc(sol.get("outputSizes"), "en")
        note_en = loc(sol.get("note"), "en")
        flow_en = (sol.get("flowsheet") or {}).get("en") or []
        canonical = f"{BASE_URL}/solutions/{sid}.html"
        urls.append((canonical, "0.85"))

        page_title = smart_title(f"{title_en} Flowsheet", suffix=" | DIANZAN", max_len=60)
        if len(page_title) > 60:
            page_title = smart_title(title_en, suffix=" | DIANZAN", max_len=60)
        out_part = f" Output: {out_sizes}." if out_sizes else ""
        meta_desc = smart_desc(
            f"{title_en} ({cap}) for {mats_en}.{out_part} Complete process flowsheet and equipment list from China.",
            max_len=155,
        )
        flow_kw = f"{cap} plant flowsheet" if cap else "turnkey plant flowsheet"
        keywords = f"{title_en}, {mats_en} crushing plant, {flow_kw}, {title_ru}, {title_es}, DIANZAN Machinery"

        flagship = FLAGSHIP_ENRICHMENTS.get(sid)
        brochure = BROCHURE_BY_SOLUTION.get(sid)

        flow_summary = " → ".join(flow_en) if flow_en else "Feeding → Crushing → Screening"
        if flagship:
            faqs = flagship["faqs"]
        else:
            faqs = [
                (
                    f"What is the typical process flowsheet for the {title_en}?",
                    f"The reference circuit follows: {flow_summary}. Equipment sizing is adjusted to your feed lump size, material hardness, and target output gradation ({out_sizes or 'project specification'}).",
                ),
                (
                    f"How can I customize the {title_en} for my site capacity?",
                    f"Share your target throughput ({cap} reference), raw feed characteristics ({mats_en}), power availability, and destination port to receive a tailored equipment list and layout.",
                ),
            ]

        jsonld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Service",
                    "name": title_en,
                    "serviceType": "Complete Crushing & Mineral Processing Plant Configuration",
                    "provider": {"@type": "Organization", "name": "DIANZAN Machinery", "url": BASE_URL},
                    "description": meta_desc,
                    "url": canonical,
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                        {"@type": "ListItem", "position": 2, "name": "Plant Solutions", "item": f"{BASE_URL}/solutions.html"},
                        {"@type": "ListItem", "position": 3, "name": title_en, "item": canonical},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a},
                        }
                        for q, a in faqs
                    ],
                },
            ],
        }

        flow_html = '<span class="seo-arrow">→</span>'.join(f'<span class="seo-step">{esc(step)}</span>' for step in flow_en)

        eq_cards = []
        for eq in sol.get("equipment", []):
            eid = eq.get("id")
            variant = eq.get("variant")
            if eid in model_map:
                mm = model_map[eid]
                mname = loc(mm["name"], "en")
                vtxt = f"Recommended: {loc(variant, 'en')}" if variant else loc(mm.get("capacity"), "en")
                eq_cards.append(
                    f'<a class="seo-rel-card" href="../equipment/{esc(eid)}.html">'
                    f'<div class="seo-rel-title">{esc(mname)}</div>'
                    f'<div class="seo-rel-meta">{esc(vtxt)}</div></a>'
                )
            else:
                label = eid.replace("-", " ").title()
                eq_cards.append(
                    f'<div class="seo-rel-card">'
                    f'<div class="seo-rel-title">{esc(label)}</div>'
                    f'<div class="seo-rel-meta">Auxiliary / Plant Integration Module</div></div>'
                )

        sol_img_rel = SOLUTION_HERO_IMAGES.get(sid, "assets/products/plant-aggregate-line.webp")
        sol_img_w, sol_img_h = image_dims(sol_img_rel)

        if brochure:
            secondary_cta_html = (
                f'<a class="btn btn-outline-light" href="../assets/brochures/{esc(brochure["file"])}" '
                f'download data-track-event="brochure_download" data-track-target="{esc(brochure["slug"])}">'
                f'Download Flowsheet (PDF)</a>'
            )
            utility_links_html = (
                '<a href="../solutions.html#live-simulator">Open 3D Flowsheet</a>'
                '<span aria-hidden="true">·</span>'
                '<a href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>'
                '<span aria-hidden="true">·</span>'
                '<a href="mailto:sales@dianzanmachinery.com">sales@dianzanmachinery.com</a>'
            )
        else:
            secondary_cta_html = '<a class="btn btn-outline-light" href="../solutions.html#live-simulator">Open 3D Flowsheet</a>'
            utility_links_html = (
                '<a href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>'
                '<span aria-hidden="true">·</span>'
                '<a href="mailto:sales@dianzanmachinery.com">sales@dianzanmachinery.com</a>'
            )

        flagship_sections_html = ""
        if flagship:
            m_th = "".join(f"<th>{esc(h)}</th>" for h in flagship["matrix_headers"])
            m_trs = []
            for row in flagship["matrix_rows"]:
                cells = f"<td><strong>{esc(row[0])}</strong></td>" + "".join(
                    f"<td>{esc(c)}</td>" for c in row[1:]
                )
                m_trs.append(f"            <tr>{cells}</tr>")
            chk_items = "\n".join(
                f'        <div class="seo-checklist-item"><strong>{esc(k)}</strong><p>{esc(v)}</p></div>'
                for k, v in flagship["checklist"]
            )
            flagship_sections_html = f"""
    <details class="seo-drawer" open>
      <summary>{esc(flagship["matrix_title"])}</summary>
      <div class="seo-drawer-body">
        <p class="seo-lead" style="font-size:14.5px;margin-bottom:16px;">{esc(flagship["matrix_intro"])}</p>
        <div class="seo-table-wrap">
          <table class="seo-table seo-matrix-table">
            <thead><tr>{m_th}</tr></thead>
            <tbody>
{chr(10).join(m_trs)}
            </tbody>
          </table>
        </div>
      </div>
    </details>

    <details class="seo-drawer">
      <summary>{esc(flagship["checklist_title"])}</summary>
      <div class="seo-drawer-body">
        <p style="margin:0 0 8px;font-size:14px;color:#475569;line-height:1.6;">{esc(flagship["checklist_intro"])}</p>
        <div class="seo-checklist-grid">
{chk_items}
        </div>
      </div>
    </details>"""

        other_sols = [s for s in data["PLANT_SOLUTIONS"] if s["id"] != sid][:6]
        other_cards = "".join(
            f'<a class="seo-rel-card" href="{esc(s["id"])}.html">'
            f'<div class="seo-rel-title">{esc(loc(s["title"], "en"))}</div>'
            f'<div class="seo-rel-meta">{esc(join_meta(loc(s.get("capacity"), "en"), loc(s.get("materials"), "en")))}</div></a>'
            for s in other_sols
        )

        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="keywords" content="{esc(keywords)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="en" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="x-default" href="{esc(canonical)}" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="DIANZAN Machinery" />
  <meta property="og:title" content="{esc(page_title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{BASE_URL}/assets/products/plant-aggregate-line.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{BASE_URL}/assets/products/plant-aggregate-line.jpg" />
  <link rel="icon" type="image/png" href="../assets/logo-dianzan.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../styles.css?v={ASSET_VER}" />
  {common_styles_inline()}
  {jsonld_script(jsonld)}
</head>
<body>
{page_header(prefix="../", lang="en", active="solutions")}
  <main class="container seo-wrap">
    <nav class="seo-crumb" aria-label="Breadcrumb">
      <a href="../index.html">Home</a> <span>/</span>
      <a href="../solutions.html">Plant Solutions</a> <span>/</span>
      <span>{esc(title_en)}</span>
    </nav>

    <section class="seo-dark-hero">
      <div>
        <span class="seo-dark-badge">Turnkey Plant Flowsheet</span>
        <h1 class="seo-dark-h1">{esc(title_en)}</h1>
        <p class="seo-dark-lead">{esc(note_en)}</p>
        <div class="seo-dark-kpis">
          <div class="seo-dark-kpi"><div class="seo-dark-kpi-label">Design Capacity</div><div class="seo-dark-kpi-val">{esc(cap)}</div></div>
          <div class="seo-dark-kpi"><div class="seo-dark-kpi-label">Feed Materials</div><div class="seo-dark-kpi-val">{esc(mats_en)}</div></div>
          <div class="seo-dark-kpi"><div class="seo-dark-kpi-label">Output Fractions</div><div class="seo-dark-kpi-val">{esc(out_sizes)}</div></div>
        </div>
        <div class="seo-cta-row">
          <a class="btn btn-primary" href="#quick-rfq">Request Plant Quote</a>
          {secondary_cta_html}
        </div>
        <div class="seo-hero-utility">
          {utility_links_html}
        </div>
      </div>
      <div class="seo-dark-hero-media">
        <img class="seo-dark-hero-img" src="../{esc(sol_img_rel)}" alt="{esc(title_en)} — DIANZAN Machinery" width="{sol_img_w}" height="{sol_img_h}" fetchpriority="high" decoding="async" />
      </div>
    </section>

    <section class="seo-card">
      <h2>Process Flowsheet</h2>
      <div class="seo-steps">{flow_html}</div>
    </section>

    <section class="seo-card">
      <h2>Core Equipment Configuration</h2>
      <div class="seo-related-grid">{''.join(eq_cards)}</div>
    </section>
{flagship_sections_html}

{quick_rfq_block(lang="en", item_name=title_en, page_type="solution_detail")}

{faq_html_block(faqs)}

    <section class="seo-card">
      <h2>Other Complete Plant Solutions</h2>
      <div class="seo-related-grid">{other_cards}</div>
    </section>
  </main>
{page_footer(prefix="../")}
</body>
</html>
"""
        (out_dir / f"{sid}.html").write_text(doc, encoding="utf-8")
    return urls


SERIES_LOCALIZED = {
    "id": {
        "crushing": ("Seri Pemecah Batu Primer & Sekunder", "Jaw crusher PE/CJ, cone crusher hidrolik HPT/HST, dan impact crusher untuk batu andesit, granit, basalt, dan batu kapur."),
        "sand": ("Seri Pembuatan & Pencucian Pasir Buatan", "Mesin pembuat pasir VSI6X/HVI, menara pasir kering, sand washer roda/spiral, dan unit fine sand recovery."),
        "mobile": ("Seri Mobile Crusher Crawler & Roda Ban", "Unit mobile crusher crawler dan tipe ban untuk proyek jalan tol, tambang kuari berpindah, dan daur ulang beton."),
        "mineral": ("Seri Pengolahan Bijih & Pertambangan", "Ball mill MQG/MQY, sel flotasi, konsentrator emas sentrifugal, shaking table, classifier, thickener, dan filter press."),
        "grinding": ("Seri Penggilingan Bubuk & Pengering Industri", "MTW trapezium mill, Raymond mill, ultrafine mill, dan rotary drum dryer untuk kalsium karbonat dan mineral industri."),
        "auxiliary": ("Seri Pengumpan, Ayakan & Pengendali Debu", "Grizzly feeder GZD/TSW, vibrating screen YZS/S5X, belt conveyor, bucket elevator, dan baghouse dust collector."),
    },
    "ar": {
        "crushing": ("سلسلة الكسارات الأولية والثانوية", "كسارات فكية PE/CJ، كسارات مخروطية هيدروليكية HPT/HST، وكسارات تصادمية للجرانيت والبازلت والحجر الجيري."),
        "sand": ("سلسلة صناعة وغسيل الرمل الصناعي", "صانعات الرمل VSI6X/HVI، أبراج الرمل الجاف للمناطق الصحراوية، غسالات الرمل، ووحدات استرجاع الرمل الناعم."),
        "mobile": ("سلسلة الكسارات المتنقلة المجنزرة والمقطورة", "كسارات حجر متنقلة على جنازير وإطارات لمشاريع الطرق والمحاجر متعددة المواقع وإعادة تدوير الخرسانة."),
        "mineral": ("سلسلة معالجة المعادن واستخلاص الخامات", "مطاحن الكرات MQG/MQY، خلايا التعويم، مركزات الذهب بالطرد المركزي، طاولات الهز، المصنفات، والمكثفات."),
        "grinding": ("سلسلة الطحن الصناعي والتجفيف", "مطاحن MTW، مطاحن ريموند، مطاحن البودرة فائقة النعومة، ومجففات الأسطوانة الدوارة الصناعية."),
        "auxiliary": ("سلسلة التغذية والغربلة ومكافحة الغبار", "مغذيات اهتزازية GZD/TSW، غرابيل اهتزازية YZS/S5X، سيور ناقلة، وفلاتر غبار كيسية للتحكم البيئي."),
    },
}


def build_lang_hub(data, lang):
    out_dir = ROOT / lang
    out_dir.mkdir(exist_ok=True)
    canonical = f"{BASE_URL}/{lang}/"
    is_rtl = lang == "ar"

    if lang == "ru":
        title = "Дробильные и обогатительные линии из Китая | DIANZAN"
        desc = "Прямые поставки ДСК 50–600 т/ч, щековых дробилок PE/CJ, конусных HPT, линий песка VSI, мобильных ДСК и ЗИФ (золото/медь) из Китая."
        keywords = "дробильно-сортировочный комплекс, щековая дробилка купить, конусная дробилка HPT, мобильная дробильная установка, линия производства песка VSI, шаровая мельница, золотоизвлекательная фабрика, флотация медной руды, оборудование для карьера Китай"
        h1 = "Дробильно-сортировочные комплексы, производство песка и обогащение руд"
        lead = "Комплектные линии дробления 50–600 т/ч, стационарные и мобильные ДСК, установки для гранита, базальта, известняка, речной гальки, а также линии обогащения золота и меди напрямую с заводов Китая."
        sec_eq = "Каталог оборудования — 6 серий (44 модели)"
        sec_sol = "Готовые технологические линии под ключ (12 решений)"
        sec_pdf = "Технические брошюры и схемы линий (PDF)"
        sec_faq = "Часто задаваемые вопросы"
        cta_sim = "Открыть 3D-симулятор линии"
        cta_rfq = "Запросить расчёт и КП"
        rfq_item = "Дробильно-сортировочный комплекс / Оборудование"
        faqs = []
    elif lang == "es":
        title = "Plantas de Trituración y Equipos Mineros | DIANZAN"
        desc = "Plantas completas de trituración (50–600 TPH), trituradoras de mandíbula PE/CJ, cono HPT, arena VSI, estaciones móviles y plantas de oro y cobre."
        keywords = "planta de trituración de piedra, trituradora de mandíbula PE, trituradora de cono HPT, máquina de arena VSI, planta móvil de trituración, molino de bolas, planta de procesamiento de oro, planta de flotación de cobre, maquinaria minera China"
        h1 = "Plantas de Trituración, Producción de Arena y Procesamiento de Minerales"
        lead = "Líneas completas de trituración de 50 a 600 TPH, plantas móviles, fabricación de arena VSI y plantas de beneficio de oro, cobre y hierro directamente desde China con soporte técnico."
        sec_eq = "Catálogo de Equipos — 6 Series (44 Modelos)"
        sec_sol = "Soluciones de Plantas Completas (12 Configuraciones)"
        sec_pdf = "Folletos Técnicos y Diagramas de Flujo (PDF)"
        sec_faq = "Preguntas Frecuentes"
        cta_sim = "Abrir Simulador 3D"
        cta_rfq = "Solicitar Cotización"
        rfq_item = "Planta de Trituración / Equipos Mineros"
        faqs = []
    elif lang == "id":
        title = "Stone Crusher Plant 100–300 TPH & Tambang | DIANZAN"
        desc = "Pabrik stone crusher 100–300 TPH, mobile crusher crawler, ball mill & pabrik pengolahan bijih emas langsung dari pabrik Tiongkok untuk kuari Indonesia."
        keywords = "stone crusher plant 100-300 tph, mobile crusher crawler, ball mill, pabrik pengolahan bijih emas, jaw crusher PE, cone crusher HPT, mesin pembuat pasir VSI, pabrik pemecah batu andesit granit Indonesia"
        h1 = "Stone Crusher Plant 100–300 TPH, Mobile Crusher Crawler & Pabrik Pengolahan Bijih Emas"
        lead = "DIANZAN Machinery memasok lini stone crusher plant industri 50–600 TPH, mobile crusher crawler untuk batu andesit dan granit, mesin pasir buatan VSI6X, ball mill MQG, serta pabrik pengolahan bijih emas dan tembaga skala komersial lengkap dengan desain flowsheet dan dukungan komisioning."
        sec_eq = "Katalog Mesin Industri — 6 Seri (44 Model)"
        sec_sol = "12 Solusi Pabrik Lengkap Turnkey (Flowsheet & Daftar Mesin)"
        sec_pdf = "Unduh Brosur Flowsheet Teknik (PDF)"
        sec_faq = "Pertanyaan Umum (FAQ) — Stone Crusher & Pabrik Tambang"
        cta_sim = "Buka Simulator 3D Pabrik"
        cta_rfq = "Minta Proposal & Penawaran"
        rfq_item = "Stone Crusher Plant 100-300 TPH / Mobile Crusher Crawler"
        faqs = [
            (
                "Berapa kapasitas stone crusher plant industri yang tersedia di DIANZAN Machinery?",
                "Kami merancang dan memasok stone crusher plant skala industri mulai dari 50 TPH hingga 600+ TPH, dengan konfigurasi paling populer di rentang 100–300 TPH untuk batu andesit, granit, basalt, dan batu kapur guna memenuhi kebutuhan proyek infrastruktur dan beton ready-mix.",
            ),
            (
                "Kapan sebaiknya memilih mobile crusher crawler dibanding stone crusher stasioner?",
                "Pilih mobile crusher crawler (seperti DZ-MJ106 dan DZ-MC200) jika lokasi tambang sering berpindah, memiliki kontur berbukit, atau proyek jalan tol yang membutuhkan instalasi cepat tanpa pondasi beton permanen. Untuk kuari tetap berkapasitas besar jangka panjang, lini stasioner memberikan efisiensi daya lebih optimal.",
            ),
            (
                "Bagaimana konfigurasi pabrik pengolahan bijih emas dan ball mill yang direkomendasikan?",
                "Untuk bijih emas batuan keras (hard-rock) 50–500 TPD, kami menyusun sirkuit tertutup jaw crusher + fine jaw/cone crusher, ball mill MQG dengan spiral classifier, lalu pemisahan konsentrator emas sentrifugal STLB dan shaking table 6S — dapat diperluas ke flotasi sulfida atau CIL sesuai uji mineralogi.",
            ),
            (
                "Data apa yang dibutuhkan untuk mendapatkan desain flowsheet dan penawaran CIF pelabuhan Indonesia?",
                "Kirimkan jenis batu atau bijih, ukuran umpan maksimum (mm), fraksi output yang diinginkan (misalnya 0–5, 10–20, 20–30 mm), target kapasitas (TPH atau TPD), ketersediaan listrik/genset, serta pelabuhan tujuan seperti Tanjung Priok, Tanjung Perak, Makassar, atau Balikpapan.",
            ),
        ]
    else:  # ar (RTL)
        title = "مصنع كسارة حجر 200 طن/ساعة وكسارات متنقلة | DIANZAN"
        desc = "توريد مصانع كسارات الحجر 50–600 طن/ساعة، كسارة حجر متنقلة، خطوط الرمل الصناعي VSI، ومطاحن الكرات ومعالجة الذهب للسعودية والخليج."
        keywords = "مصنع كسارة حجر 200 طن في الساعة, كسارة حجر متنقلة, كسارة فكية PE, كسارة مخروطية HPT, خط إنتاج رمل صناعي VSI, مطحنة كرات, مصنع معالجة خام الذهب, معدات محاجر وتعدين السعودية والخليج"
        h1 = "مصنع كسارة حجر 200 طن في الساعة، كسارة حجر متنقلة وخطوط الرمل والتعدين"
        lead = "توفر DIANZAN Machinery مصانع كسارات الحجر المتكاملة بطاقات 50 إلى 600 طن في الساعة للجرانيت والبازلت والحجر الجيري، وكسارات حجر متنقلة مجنزرة، وأنظمة إنتاج الرمل الصناعي الجاف والرطب VSI6X، ومصانع معالجة خامات الذهب والنحاس والحديد مباشرة من الصين مع التصميم الهندسي ودعم التشغيل."
        sec_eq = "دليل المعدات الصناعية — 6 سلاسل رئيسية (44 موديلاً)"
        sec_sol = "12 حلاً متكاملاً لمصانع التكسير والتعدين (مخططات التشغيل)"
        sec_pdf = "تحميل الكتيبات الفنية ومخططات المصانع (PDF)"
        sec_faq = "الأسئلة الشائعة حول مصانع الكسارات والكسارات المتنقلة"
        cta_sim = "افتح المحاكي ثلاثي الأبعاد"
        cta_rfq = "اطلب عرض سعر ومخططاً فنياً"
        rfq_item = "مصنع كسارة حجر 200 طن في الساعة / كسارة حجر متنقلة"
        faqs = [
            (
                "ما هي المكونات الأساسية لمصنع كسارة حجر 200 طن في الساعة للجرانيت والبازلت؟",
                "يتكون مصنع كسارة حجر 200 طن في الساعة عادةً من مغذٍّ اهتزازي GZD، وكسارة فكية أولية PE-750×1060، وصومعة موازنة، وكسارة مخروطية هيدروليكية HPT-300 للجرانيت والبازلت الصلب، وغربال اهتزازي رباعي الطبقات 4YZS-2160 مع سيور ناقلة وفلاتر غبار، مع خيار إضافة صانعة رمل VSI6X لتشكيل البحص.",
            ),
            (
                "متى يفضل اختيار كسارة حجر متنقلة مجنزرة مقارنة بالمصنع الثابت؟",
                "تعد الكسارة المتنقلة المجنزرة (مثل DZ-MJ106 وDZ-MC200) الخيار الأمثل لمشاريع الطرق والبنية التحتية والمحاجر متعددة المواقع في السعودية والخليج لأنها لا تتطلب أساسات خرسانية وتبدأ الإنتاج خلال أيام مع خيار التشغيل المزدوج بالديزل والكهرباء.",
            ),
            (
                "هل تتوفر خطوط إنتاج رمل صناعي بدون ماء للمناطق الصحراوية؟",
                "نعم، نوفر أبراج الرمل الصناعي الجاف (Dry Sand Making Tower) بتقنية الفصل الهوائي وفلاتر الغبار الكيسية لإنتاج رمل خرساني مطابق للمواصفات بمحتوى بودرة مضبوط دون استهلاك مياه، بالإضافة إلى خطوط الغسيل الرطب مع استرجاع الرمل الناعم وتدوير المياه.",
            ),
            (
                "ما البيانات المطلوبة لإعداد مخطط المصنع وعرض السعر إلى ميناء جدة أو الدمام أو جبل علي؟",
                "يرجى تزويدنا بنوع الصخر أو الخام (جرانيت، بازلت، حجر جيري، خام ذهب)، وأقصى حجم للتغذية بالمليمتر، والمقاسات النهائية المطلوبة، والطاقة الإنتاجية (طن/ساعة أو طن/يوم)، ومواصفات الكهرباء (380V/60Hz أو مولد ديزل)، وميناء الوصول.",
            ),
        ]

    model_unit = {
        "ru": "мод.",
        "es": "modelos",
        "id": "model",
        "ar": "موديل",
    }.get(lang, "models")

    series_blocks = []
    for idx, s in enumerate(data["PRODUCT_SERIES"]):
        sid = s["id"]
        if lang in SERIES_LOCALIZED and sid in SERIES_LOCALIZED[lang]:
            sname, stag = SERIES_LOCALIZED[lang][sid]
        else:
            sname = loc(s["name"], lang)
            stag = loc(s.get("tagline"), lang)
        cards = "".join(
            f'<a class="seo-rel-card" href="../equipment/{esc(m["id"])}.html">'
            f'<div class="seo-rel-title">{esc(loc(m["name"], lang))}</div>'
            f'<div class="seo-rel-meta">{esc(join_meta(loc(m.get("capacity"), lang), loc(m.get("materials"), lang)))}</div></a>'
            for m in s["models"]
        )
        open_attr = " open" if idx == 0 else ""
        series_blocks.append(
            f'<details class="seo-series-drawer"{open_attr}>'
            f'<summary>'
            f'<span class="seo-series-head"><span class="seo-series-title">{esc(sname)}</span>'
            f'<span class="seo-series-tag">{esc(stag)}</span></span>'
            f'<span class="seo-series-right"><span class="seo-count-badge">{len(s["models"])} {esc(model_unit)}</span>'
            f'<span class="seo-series-caret" aria-hidden="true">▾</span></span>'
            f'</summary>'
            f'<div class="seo-series-body"><div class="seo-related-grid">{cards}</div></div>'
            f'</details>'
        )

    sol_cards = "".join(
        f'<a class="seo-rel-card" href="../solutions/{esc(sol["id"])}.html">'
        f'<div class="seo-rel-title">{esc(loc(sol["title"], lang))}</div>'
        f'<div class="seo-rel-meta">{esc(join_meta(loc(sol.get("capacity"), lang), loc(sol.get("materials"), lang)))}</div></a>'
        for sol in data["PLANT_SOLUTIONS"]
    )

    brochure_cards = []
    for b in BROCHURE_CATALOG:
        b_title = b.get(f"{lang}_title", b["en_title"])
        b_meta = b.get(f"{lang}_meta", b["en_meta"])
        brochure_cards.append(
            f'<a class="seo-rel-card" href="../assets/brochures/{esc(b["file"])}" download '
            f'data-track-event="brochure_download" data-track-target="{esc(b["slug"])}">'
            f'<div class="seo-rel-title">{esc(b_title)}</div>'
            f'<div class="seo-rel-meta">{esc(b_meta)}</div></a>'
        )
    brochure_section_html = f"""    <section class="seo-card">
      <h2>{esc(sec_pdf)}</h2>
      <div class="seo-related-grid">{''.join(brochure_cards)}</div>
    </section>"""

    faq_section_html = faq_html_block(faqs, heading=sec_faq) if faqs else ""

    graph = [
        {
            "@type": "WebPage",
            "name": title,
            "url": canonical,
            "inLanguage": lang,
            "description": desc,
            "publisher": {"@type": "Organization", "name": "DIANZAN Machinery", "url": BASE_URL},
        }
    ]
    if faqs:
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faqs
                ],
            }
        )
    jsonld = {"@context": "https://schema.org", "@graph": graph}

    html_open = f'<html lang="{lang}" dir="rtl">' if is_rtl else f'<html lang="{lang}">'
    fonts_href = (
        "https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap"
        if is_rtl
        else "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap"
    )
    sim_lang = lang if lang in ("en", "ru", "es") else "en"

    hub_img_w, hub_img_h = image_dims("assets/products/plant-aggregate-line.webp")

    doc = f"""<!DOCTYPE html>
{html_open}
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="keywords" content="{esc(keywords)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{esc(canonical)}" />
  <link rel="alternate" hreflang="en" href="{BASE_URL}/" />
  <link rel="alternate" hreflang="ru" href="{BASE_URL}/ru/" />
  <link rel="alternate" hreflang="es" href="{BASE_URL}/es/" />
  <link rel="alternate" hreflang="id" href="{BASE_URL}/id/" />
  <link rel="alternate" hreflang="ar" href="{BASE_URL}/ar/" />
  <link rel="alternate" hreflang="x-default" href="{BASE_URL}/" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="DIANZAN Machinery" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:image" content="{BASE_URL}/assets/hero-banner.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{BASE_URL}/assets/hero-banner.jpg" />
  <link rel="icon" type="image/png" href="../assets/logo-dianzan.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{fonts_href}" rel="stylesheet" />
  <link rel="stylesheet" href="../styles.css?v={ASSET_VER}" />
  {common_styles_inline()}
  {jsonld_script(jsonld)}
</head>
<body>
{page_header(prefix="../", lang=lang, active=lang)}
  <main class="container seo-wrap">
    <section class="seo-dark-hero">
      <div>
        <span class="seo-dark-badge">DIANZAN MACHINERY · {lang.upper()}</span>
        <h1 class="seo-dark-h1">{esc(h1)}</h1>
        <p class="seo-dark-lead">{esc(lead)}</p>
        <div class="seo-cta-row">
          <a class="btn btn-primary" href="#quick-rfq">{esc(cta_rfq)}</a>
          <a class="btn btn-outline-light" href="../solutions.html?lang={sim_lang}#live-simulator">{esc(cta_sim)}</a>
        </div>
        <div class="seo-hero-utility">
          <a href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>
          <span aria-hidden="true">·</span>
          <a href="mailto:sales@dianzanmachinery.com">sales@dianzanmachinery.com</a>
        </div>
      </div>
      <div class="seo-dark-hero-media">
        <img class="seo-dark-hero-img" src="../assets/products/plant-aggregate-line.webp" alt="{esc(h1)} — DIANZAN Machinery" width="{hub_img_w}" height="{hub_img_h}" fetchpriority="high" decoding="async" />
      </div>
    </section>

{quick_rfq_block(lang=lang, item_name=rfq_item, page_type=f"lang_hub_{lang}")}

{brochure_section_html}

    <section class="seo-card">
      <h2>{esc(sec_sol)}</h2>
      <div class="seo-related-grid">{sol_cards}</div>
    </section>

    <section class="seo-card">
      <h2>{esc(sec_eq)}</h2>
      {''.join(series_blocks)}
    </section>

{faq_section_html}
  </main>
{page_footer(prefix="../")}
</body>
</html>
"""
    (out_dir / "index.html").write_text(doc, encoding="utf-8")
    return (canonical, "0.95")


def inject_index_directory(data):
    txt = INDEX_HTML.read_text(encoding="utf-8")
    eq_links = " · ".join(
        f'<a href="equipment/{esc(m["id"])}.html" style="color:#94a3b8;text-decoration:none;">{esc(loc(m["name"], "en"))}</a>'
        for s in data["PRODUCT_SERIES"]
        for m in s["models"]
    )
    sol_links = " · ".join(
        f'<a href="solutions/{esc(sol["id"])}.html" style="color:#94a3b8;text-decoration:none;">{esc(loc(sol["title"], "en"))}</a>'
        for sol in data["PLANT_SOLUTIONS"]
    )
    block = (
        '<!-- SEO_STATIC_INDEX_START -->\n'
        '      <details style="margin-top:16px;border-top:1px solid rgba(148,163,184,0.16);padding-top:12px;font-size:12px;color:#64748b;">\n'
        '        <summary style="cursor:pointer;color:#94a3b8;font-family:var(--font-mono);">Full Equipment &amp; Plant Solutions Directory (44 Models · 12 Plants · EN / RU / ES / ID / AR)</summary>\n'
        '        <div style="margin-top:10px;line-height:1.8;"><strong>Languages:</strong> <a href="index.html" style="color:#cbd5e1;">English</a> · <a href="ru/" style="color:#cbd5e1;">Русский (RU)</a> · <a href="es/" style="color:#cbd5e1;">Español (ES)</a> · <a href="id/" style="color:#cbd5e1;">Bahasa Indonesia (ID)</a> · <a href="ar/" style="color:#cbd5e1;">العربية (AR)</a></div>\n'
        f'        <div style="margin-top:8px;line-height:1.8;"><strong>Plant Solutions (12):</strong> {sol_links}</div>\n'
        f'        <div style="margin-top:8px;line-height:1.8;"><strong>Equipment Models (44):</strong> {eq_links}</div>\n'
        '      </details>\n'
        '      <!-- SEO_STATIC_INDEX_END -->'
    )
    new_txt, n = re.subn(
        r"<!-- SEO_STATIC_INDEX_START -->.*?<!-- SEO_STATIC_INDEX_END -->",
        block,
        txt,
        flags=re.S,
    )
    if n != 1:
        raise RuntimeError("Could not find SEO_STATIC_INDEX markers in index.html")
    INDEX_HTML.write_text(new_txt, encoding="utf-8")


def write_sitemap(url_entries):
    hub_urls = {
        f"{BASE_URL}/",
        f"{BASE_URL}/ru/",
        f"{BASE_URL}/es/",
        f"{BASE_URL}/id/",
        f"{BASE_URL}/ar/",
    }
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for url, prio in url_entries:
        lines.append("  <url>")
        lines.append(f"    <loc>{esc(url)}</loc>")
        lines.append(f"    <lastmod>{LASTMOD}</lastmod>")
        lines.append(f"    <priority>{prio}</priority>")
        if url in hub_urls:
            lines.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}/"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="ru" href="{BASE_URL}/ru/"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="es" href="{BASE_URL}/es/"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="id" href="{BASE_URL}/id/"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="ar" href="{BASE_URL}/ar/"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}/"/>')
        lines.append("  </url>")
    lines.append("</urlset>")
    SITEMAP_XML.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    data = load_data()
    all_urls = [
        (f"{BASE_URL}/", "1.0"),
        (f"{BASE_URL}/products.html", "0.9"),
        (f"{BASE_URL}/solutions.html", "0.9"),
    ]
    for lang in ("ru", "es", "id", "ar"):
        all_urls.append(build_lang_hub(data, lang))
    eq_urls = build_equipment_pages(data)
    sol_urls = build_solution_pages(data)
    all_urls.extend(eq_urls)
    all_urls.extend(sol_urls)
    inject_index_directory(data)
    write_sitemap(all_urls)
    print(f"Generated {len(eq_urls)} equipment pages, {len(sol_urls)} solution pages, 4 language hubs (ru/es/id/ar).")
    print(f"Updated sitemap.xml with {len(all_urls)} canonical HTTPS URLs.")


if __name__ == "__main__":
    main()
