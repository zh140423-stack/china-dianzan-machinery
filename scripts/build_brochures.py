#!/usr/bin/env python3
"""
Branded Engineering Flowsheet PDF Brochure Generator for DIANZAN Machinery.

Reads live equipment & plant specifications from data.js (single source of truth)
and builds 8 clean 2-page A4 technical brochures in assets/brochures/:
  1. assets/brochures/dianzan-200tph-granite-crushing-plant.pdf
  2. assets/brochures/dianzan-150tph-mobile-crushing-plant.pdf
  3. assets/brochures/dianzan-150tph-sand-making-plant.pdf
  4. assets/brochures/dianzan-100tpd-gold-processing-plant.pdf
  5. assets/brochures/dianzan-100tph-limestone-crushing-plant.pdf
  6. assets/brochures/dianzan-300tpd-copper-flotation-plant.pdf
  7. assets/brochures/dianzan-dry-sand-making-tower.pdf
  8. assets/brochures/dianzan-iron-ore-magnetic-plant.pdf
"""

import json
import re
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_JS = ROOT / "data.js"
OUT_DIR = ROOT / "assets" / "brochures"
LOGO_PATH = ROOT / "assets" / "logo-dianzan.png"

# Brand palette matching styles.css
NAVY = colors.HexColor("#08101c")
STEEL = colors.HexColor("#0f1b2d")
ACCENT = colors.HexColor("#c83b08")
ACCENT_SOFT = colors.HexColor("#fff7ed")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748b")
BORDER = colors.HexColor("#cbd5e1")
MIST = colors.HexColor("#f8fafc")
WHITE = colors.white


def load_data():
    raw = DATA_JS.read_text(encoding="utf-8")
    m = re.search(r"window\.DIANZAN_DATA\s*=\s*(\{.*\});?\s*$", raw, re.S)
    if not m:
        raise RuntimeError("Could not parse window.DIANZAN_DATA from data.js")
    return json.loads(m.group(1))


def loc(val, lang="en"):
    if val is None:
        return ""
    if isinstance(val, dict):
        return val.get(lang) or val.get("en") or next(iter(val.values()), "")
    return str(val)


def build_styles():
    base = getSampleStyleSheet()
    return {
        "kicker": ParagraphStyle(
            "kicker",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=11,
            textColor=ACCENT,
            spaceAfter=3,
        ),
        "title": ParagraphStyle(
            "title",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=17.5,
            leading=21.5,
            textColor=NAVY,
            spaceAfter=5,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13.5,
            textColor=SLATE,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=12.6,
            textColor=SLATE,
        ),
        "body_bold": ParagraphStyle(
            "body_bold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.8,
            leading=12.2,
            textColor=NAVY,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=10.8,
            textColor=MUTED,
        ),
        "kpi_lbl": ParagraphStyle(
            "kpi_lbl",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.2,
            leading=9.5,
            textColor=MUTED,
        ),
        "kpi_val": ParagraphStyle(
            "kpi_val",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.4,
            leading=12.2,
            textColor=NAVY,
        ),
        "th": ParagraphStyle(
            "th",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.0,
            leading=10.5,
            textColor=WHITE,
        ),
        "td": ParagraphStyle(
            "td",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.9,
            leading=10.6,
            textColor=SLATE,
        ),
        "td_bold": ParagraphStyle(
            "td_bold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.9,
            leading=10.6,
            textColor=NAVY,
        ),
        "td_compact": ParagraphStyle(
            "td_compact",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.0,
            leading=8.8,
            textColor=SLATE,
        ),
        "td_bold_compact": ParagraphStyle(
            "td_bold_compact",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.0,
            leading=8.8,
            textColor=NAVY,
        ),
    }


def make_flowsheet_drawing(steps, width_pt):
    """Draw a clean vector block flowsheet diagram with 1 or 2 rows."""
    n = len(steps)
    # Use 1 row up to 5 steps, 2 rows for 6-8 steps
    if n <= 5:
        rows = [steps]
    else:
        split = (n + 1) // 2
        rows = [steps[:split], steps[split:]]

    row_h = 34
    row_gap = 20
    pad_y = 10
    total_h = pad_y * 2 + len(rows) * row_h + (len(rows) - 1) * row_gap
    d = Drawing(width_pt, total_h)

    # Subtle background frame
    d.add(
        Rect(
            0,
            0,
            width_pt,
            total_h,
            rx=6,
            ry=6,
            fillColor=MIST,
            strokeColor=BORDER,
            strokeWidth=0.75,
        )
    )

    pad_x = 10
    arrow_w = 16
    step_num = 1

    for r_idx, row in enumerate(rows):
        count = len(row)
        avail_w = width_pt - 2 * pad_x - (count - 1) * arrow_w
        box_w = avail_w / max(count, 1)
        y = total_h - pad_y - (r_idx + 1) * row_h - r_idx * row_gap

        for c_idx, label in enumerate(row):
            x = pad_x + c_idx * (box_w + arrow_w)
            is_first = step_num == 1
            is_last = step_num == n
            fill = NAVY if (is_first or is_last) else WHITE
            stroke = ACCENT if is_last else (NAVY if is_first else BORDER)
            txt_color = WHITE if (is_first or is_last) else NAVY
            badge_color = ACCENT if not is_last else colors.HexColor("#fb923c")

            d.add(
                Rect(
                    x,
                    y,
                    box_w,
                    row_h,
                    rx=4,
                    ry=4,
                    fillColor=fill,
                    strokeColor=stroke,
                    strokeWidth=1.0,
                )
            )
            # Step badge
            d.add(
                String(
                    x + 6,
                    y + row_h - 11,
                    f"STAGE {step_num:02d}",
                    fontName="Helvetica-Bold",
                    fontSize=6.2,
                    fillColor=badge_color,
                )
            )
            # Label (wrap cleanly if longer than box allows)
            max_chars = max(12, int((box_w - 12) / 4.2))
            text = str(label).strip()
            if len(text) <= max_chars:
                d.add(
                    String(
                        x + 6,
                        y + 9,
                        text,
                        fontName="Helvetica-Bold",
                        fontSize=7.4,
                        fillColor=txt_color,
                    )
                )
            else:
                words = text.split()
                line1, line2 = "", ""
                for w in words:
                    if len((line1 + " " + w).strip()) <= max_chars:
                        line1 = (line1 + " " + w).strip()
                    else:
                        line2 = (line2 + " " + w).strip()
                if len(line2) > max_chars:
                    line2 = line2[: max_chars - 1] + "."
                d.add(
                    String(
                        x + 6,
                        y + 14.5,
                        line1,
                        fontName="Helvetica-Bold",
                        fontSize=7.0,
                        fillColor=txt_color,
                    )
                )
                d.add(
                    String(
                        x + 6,
                        y + 5.5,
                        line2,
                        fontName="Helvetica-Bold",
                        fontSize=7.0,
                        fillColor=txt_color,
                    )
                )

            # Horizontal arrow to next box in same row
            if c_idx < count - 1:
                ax1 = x + box_w + 2
                ax2 = x + box_w + arrow_w - 2
                ay = y + row_h / 2
                d.add(Line(ax1, ay, ax2 - 4, ay, strokeColor=ACCENT, strokeWidth=1.4))
                d.add(
                    Polygon(
                        [ax2, ay, ax2 - 5, ay + 3.2, ax2 - 5, ay - 3.2],
                        fillColor=ACCENT,
                        strokeColor=ACCENT,
                    )
                )

            step_num += 1

        # Connector from end of row 0 down to start of row 1
        if r_idx == 0 and len(rows) > 1:
            end_x = pad_x + (count - 1) * (box_w + arrow_w) + box_w / 2
            mid_y = y - row_gap / 2
            next_count = len(rows[1])
            next_box_w = (width_pt - 2 * pad_x - (next_count - 1) * arrow_w) / max(next_count, 1)
            start_x = pad_x + next_box_w / 2
            d.add(Line(end_x, y, end_x, mid_y, strokeColor=ACCENT, strokeWidth=1.2))
            d.add(Line(end_x, mid_y, start_x, mid_y, strokeColor=ACCENT, strokeWidth=1.2))
            d.add(Line(start_x, mid_y, start_x, y - row_gap + 4, strokeColor=ACCENT, strokeWidth=1.2))
            d.add(
                Polygon(
                    [
                        start_x,
                        y - row_gap,
                        start_x - 3.2,
                        y - row_gap + 5,
                        start_x + 3.2,
                        y - row_gap + 5,
                    ],
                    fillColor=ACCENT,
                    strokeColor=ACCENT,
                )
            )

    return d


def header_footer_drawer(doc_code, doc_title):
    def _draw(canvas, doc):
        canvas.saveState()
        w, h = A4
        margin = 16 * mm

        # Top brand bar
        bar_h = 16 * mm
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - bar_h, w, bar_h, fill=1, stroke=0)
        canvas.setFillColor(ACCENT)
        canvas.rect(0, h - bar_h - 1.2 * mm, w, 1.2 * mm, fill=1, stroke=0)

        # Logo in header
        logo_x = margin
        if LOGO_PATH.exists():
            canvas.drawImage(
                str(LOGO_PATH),
                logo_x,
                h - bar_h + 2.8 * mm,
                width=10.4 * mm,
                height=10.4 * mm,
                mask="auto",
                preserveAspectRatio=True,
            )
            text_x = logo_x + 12.5 * mm
        else:
            text_x = logo_x

        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 11.5)
        canvas.drawString(text_x, h - 7.8 * mm, "DIANZAN MACHINERY")
        canvas.setFillColor(colors.HexColor("#cbd5e1"))
        canvas.setFont("Helvetica", 7.3)
        canvas.drawString(
            text_x,
            h - 12.2 * mm,
            "Complete Crushing, Sand Making & Mineral Processing Plant Engineering",
        )

        # Right-side document tag
        canvas.setFillColor(colors.HexColor("#fb923c"))
        canvas.setFont("Helvetica-Bold", 7.8)
        canvas.drawRightString(w - margin, h - 7.8 * mm, doc_code)
        canvas.setFillColor(colors.HexColor("#94a3b8"))
        canvas.setFont("Helvetica", 7.2)
        canvas.drawRightString(w - margin, h - 12.2 * mm, "TECHNICAL FLOWSHEET BROCHURE")

        # Bottom contact footer
        foot_y = 12 * mm
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.7)
        canvas.line(margin, foot_y + 5 * mm, w - margin, foot_y + 5 * mm)

        canvas.setFillColor(NAVY)
        canvas.setFont("Helvetica-Bold", 7.8)
        canvas.drawString(
            margin,
            foot_y + 1.2 * mm,
            "dianzanmachinery.com  |  sales@dianzanmachinery.com  |  WhatsApp: +86 158 3808 8899",
        )
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 7.2)
        canvas.drawString(
            margin,
            foot_y - 3.0 * mm,
            f"{doc_title} — Indicative engineering reference; final sizing confirmed by project test work.",
        )
        canvas.drawRightString(w - margin, foot_y + 1.2 * mm, f"Page {doc.page} of 2")

        canvas.restoreState()

    return _draw


def resolve_token(val, ui_en):
    s = loc(val, "en")
    if s.startswith("@"):
        s = ui_en.get(s[1:], s[1:])
    return s.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))


def extract_equipment_rows(sol, model_map, ui_en):
    rows = []
    for idx, eq in enumerate(sol.get("equipment", []), start=1):
        eid = eq.get("id")
        variant = resolve_token(eq.get("variant"), ui_en)
        m = model_map.get(eid)
        if m:
            name = loc(m["name"], "en")
            ref_model = variant or (
                resolve_token(m["specTable"][0][0], ui_en) if m.get("specTable") else "Project sizing"
            )
            cap = resolve_token(m.get("capacity"), ui_en) or "Project sizing"
            pwr = resolve_token(m.get("power"), ui_en) or "Matched"
            feed = resolve_token(m.get("maxFeed"), ui_en) or "By circuit"
            rows.append((f"{idx:02d}", name, ref_model, feed, cap, pwr))
        else:
            rows.append((f"{idx:02d}", eid.replace("-", " ").title(), "Custom", "By layout", "Project sizing", "Matched"))
    return rows


BROCHURE_SPECS = [
    {
        "solution_id": "granite-200",
        "filename": "dianzan-200tph-granite-crushing-plant.pdf",
        "doc_code": "DZ-FS-GR200",
        "kicker": "TURNKEY AGGREGATE CRUSHING LINE · HARD ROCK",
        "headline": "200 TPH Granite & Basalt Stone Crushing Plant",
        "subtitle": (
            "Three-stage closed-circuit crushing and screening configuration engineered for high-abrasion "
            "granite, basalt, and diabase quarry operations supplying roadbase and concrete aggregates."
        ),
        "est_power": "560–680 kW (excl. optional VSI)",
        "footprint": "Approx. 65 × 35 m (level quarry pad)",
        "engineering_notes": [
            (
                "2-Stage vs. 3-Stage Circuit Selection",
                "Use a 2-stage Jaw + Hydraulic Cone circuit when producing 0–31.5 mm roadbase or standard concrete stone. "
                "Add a 3rd-stage VSI6X shaper when highway asphalt or high-strength concrete requires low flakiness index (<10%) and cubical 5–13 / 13–19 mm chips.",
            ),
            (
                "Cone vs. Impact Secondary Crusher for Hard Rock",
                "For abrasive rock with SiO2 > 60% (granite, basalt, quartzite), laminated HPT hydraulic cone crushers "
                "significantly reduce liner wear cost per ton compared to blow-bar impact crushers, which are best reserved for soft limestone.",
            ),
            (
                "Surge Bin & Closed-Circuit Balancing",
                "Placing a surge bin between the PE-750×1060 primary jaw and HPT-300 cone stabilizes choke-feeding, "
                "improves particle shape, and protects the secondary chamber during quarry truck dumping surges.",
            ),
        ],
        "checklist": [
            ("Max Feed Lump Size", "Confirm blasted quarry lump size (typically ≤630 mm for PE-750×1060; specify if >750 mm requires PE-900×1200 or CJ series)."),
            ("Rock Hardness & Moisture", "Provide rock type (UCS MPa, SiO2 content) and clay/moisture % to size grizzly scalping bars and screen mesh aperture."),
            ("Power Supply & kVA", "Verify grid voltage/frequency (e.g., 380V/50Hz or 440V/60Hz) and transformer capacity (~800–1,000 kVA with soft-start cabinets)."),
            ("Water & Dust Control", "Specify dry pulse-jet baghouse dust collectors at transfer chutes and cone discharge, or water spray suppression points."),
            ("Target Output Gradation", "Confirm required finished fractions (e.g., 0–5, 5–13, 13–19, 19–25 mm) and percentage split needed for local road/concrete standards."),
        ],
        "scope": [
            "Complete mechanical equipment package (feeder, jaw, cone, screen, conveyors, optional VSI & baghouse)",
            "MCC electrical control cabinets with interlock sequence and motor soft-starters",
            "Civil foundation load drawings, general arrangement (GA) layout, and commissioning wear-parts kit",
            "Pre-shipment test-run records, export seaworthy packing, and optional on-site commissioning engineer",
        ],
    },
    {
        "solution_id": "mobile-150",
        "filename": "dianzan-150tph-mobile-crushing-plant.pdf",
        "doc_code": "DZ-FS-MB150",
        "kicker": "TRACKED & TIRE MOBILE CRUSHING STATION · HARD ROCK",
        "headline": "150 TPH Mobile Hard Rock Crushing & Screening Plant",
        "subtitle": (
            "Modular multi-unit tracked or tire-mounted crushing train combining primary mobile jaw, "
            "secondary mobile hydraulic cone, and multi-deck mobile screening for rapid site deployment."
        ),
        "est_power": "Dual-Power Diesel-Electric / 480–580 kW",
        "footprint": "Compact linear train (~45 × 18 m)",
        "engineering_notes": [
            (
                "Tracked Mobile vs. Stationary Plant Trade-Offs",
                "Tracked mobile plants eliminate poured concrete foundations and shorten commissioning from months to days, "
                "ideal for highway corridors, contract crushing, and multi-bench quarries with frequent relocation.",
            ),
            (
                "Tracked Crawler vs. Tire-Mounted Chassis",
                "Choose crawler tracks (DZ-MJ106 + DZ-MC200) for steep quarry benches and unpaved terrain where self-propelled movement is required. "
                "Choose tire-type stations (DZ-TW200) when towing between sites on paved highways.",
            ),
            (
                "Dual-Power Diesel-Electric Drive",
                "On-board diesel generator sets enable immediate startup at remote sites without grid power, while "
                "grid plug-in capability cuts energy cost per ton once utility transformers are available.",
            ),
        ],
        "checklist": [
            ("Max Feed Lump Size", "Verify excavator bucket size and feed lump limit (≤630 mm for DZ-MJ106; ≤720 mm for DZ-MJ116) to prevent hopper bridging."),
            ("Site Terrain & Relocation", "State bench slope gradient, ground bearing conditions, and planned relocation frequency (weekly bench move vs. quarterly site move)."),
            ("Power & Fuel Supply", "Confirm preference for on-board diesel-electric genset, direct grid power (380V/400V/440V), or dual-power hybrid configuration."),
            ("Dust Suppression & Noise", "Specify integrated spray-bar water tank connections and acoustic enclosures if operating near urban or highway zones."),
            ("Target Output Gradation", "Define required stockpiles (e.g., 0–5, 5–15, 15–32 mm) and whether closed-circuit return conveyor is mounted on the screen chassis."),
        ],
        "scope": [
            "Self-contained primary mobile jaw unit, secondary mobile cone unit, and 3-deck mobile screening unit",
            "Integrated folding discharge conveyors, hydraulic leveling legs, and wireless remote track control",
            "PLC automation panel with overload protection, fuel/power telemetry, and emergency stop interlocks",
            "Initial commissioning spares kit, operator training documentation, and optional site commissioning",
        ],
    },
    {
        "solution_id": "sand-150",
        "filename": "dianzan-150tph-sand-making-plant.pdf",
        "doc_code": "DZ-FS-SD150",
        "kicker": "MANUFACTURED SAND & AGGREGATE SHAPING LINE",
        "headline": "150 TPH River Pebble & Granite Sand Making Plant",
        "subtitle": (
            "High-efficiency VSI6X vertical shaft impact sand production and washing circuit engineered "
            "for cubical concrete sand (0–5 mm) with controlled fineness modulus and minimal ultra-fine loss."
        ),
        "est_power": "520–650 kW (incl. cone, VSI & washing)",
        "footprint": "Approx. 60 × 32 m + settling pond",
        "engineering_notes": [
            (
                "Wet Sand Washing vs. Dry Air-Classification",
                "Wet washing (XS wheel washer + fine sand recovery unit) delivers ultra-clean sand with low silt (<3%) when water and settling ponds are available. "
                "Dry air-classification towers suit arid regions (GCC, desert quarries) where water is scarce and stone powder must be collected dry.",
            ),
            (
                "Controlling VSI Feed Size & Rotor Wear",
                "Limit feed to the VSI6X-9026 to ≤35 mm (screened cone discharge) using rock-on-rock cavity mode for abrasive river pebble "
                "to extend tungsten-carbide rotor tip life and maintain consistent 2.4–2.9 fineness modulus.",
            ),
            (
                "Fine Sand Recovery & Water Recycling",
                "Pairing the XS-3020 wheel washer with a hydrocyclone fine sand recovery unit captures 0.075–0.3 mm fines "
                "that would otherwise wash into tailings, improving concrete workability and reducing pond sludge buildup.",
            ),
        ],
        "checklist": [
            ("Raw Feed Size & Abrasion", "Confirm river pebble or quarry chip size distribution (0–200 mm vs. pre-crushed 5–35 mm) and silica hardness."),
            ("Clay, Silt & Moisture Content", "Estimate natural mud/clay percentage in feed to size pre-washing screens, wheel/spiral washers, and dewatering screens."),
            ("Power Supply & kVA", "Verify 3-phase industrial supply (~750–900 kVA transformer) for cone crusher, dual-motor VSI6X, and slurry pumps."),
            ("Water Supply & Tailings Loop", "Confirm make-up water availability (m³/h) and whether thickener + filter press is needed for closed-loop zero-discharge water recycling."),
            ("Target Sand Standard", "Specify ASTM C33 / BS / local concrete sand grading curve, max allowable <0.075 mm powder %, and moisture target."),
        ],
        "scope": [
            "Feeding, primary/secondary crushing (as required), VSI6X-9026 sand maker, vibrating screens, and conveyors",
            "XS-3020 wheel washer (or XL spiral washer) + hydrocyclone fine sand recovery & dewatering module",
            "Optional closed-loop water recycling package (thickener + filter press) or dry air-classifier alternative",
            "Foundation drawings, flowsheet balance sheet, MCC panels, and commissioning wear-parts kit",
        ],
    },
    {
        "solution_id": "gold-100",
        "filename": "dianzan-100tpd-gold-processing-plant.pdf",
        "doc_code": "DZ-FS-AU100",
        "kicker": "MINERAL BENEFICIATION · HARD-ROCK GOLD RECOVERY",
        "headline": "100 TPD Hard-Rock Gold Gravity Processing Plant",
        "subtitle": (
            "Two-stage closed crushing, ball mill grinding-classification, centrifugal gravity concentration, "
            "and shaking table upgrading circuit for free-milling hard-rock gold ores."
        ),
        "est_power": "220–290 kW (24 h/day continuous)",
        "footprint": "Approx. 50 × 28 m + tailings area",
        "engineering_notes": [
            (
                "Gravity vs. Flotation vs. CIL Process Selection",
                "Gravity concentration (centrifugal concentrator + 6S shaking table) is chemical-free and lowest CAPEX for coarse free gold (>0.074 mm). "
                "Add sulfide flotation when gold is locked in pyrite/chalcopyrite, or CIL cyanidation for fine disseminated gold (<0.037 mm).",
            ),
            (
                "Closed-Circuit Crushing Before Grinding",
                "Crushing ore to ≤15–20 mm via PE-400×600 + PEX-250×1000 in closed circuit with a vibrating screen "
                "reduces ball mill power consumption and steel ball wear by up to 25% compared to feeding coarse ore directly.",
            ),
            (
                "Grinding Liberation & Tailings Dewatering",
                "The MQG-1500×3000 ball mill paired with an FG-12 spiral classifier maintains target grind fineness (typically 65–75% -200 mesh). "
                "NZS thickener + recessed filter press enable dry-stack tailings and >80% process water reuse.",
            ),
        ],
        "checklist": [
            ("Ore Mineralogy & Test Work", "Provide head grade (g/t Au), free-gold vs. sulfide association, and Bond Work Index (BWi) or lab metallurgical report if available."),
            ("Feed Lump Size & Shift Plan", "Confirm run-of-mine lump size (≤340 mm for PE-400×600) and operating schedule (e.g., crushing 8–12 h/day, milling 24 h/day)."),
            ("Power Supply & kVA", "Verify continuous grid or diesel genset capacity (~350–450 kVA) to support 24-hour ball mill startup and continuous slurry pumping."),
            ("Process Water & Tailings", "Confirm freshwater make-up source (m³/h) and environmental requirement for tailings pond vs. thickener + filter press dry stacking."),
            ("Target Concentrate & Smelting", "Specify whether final output is high-grade gravity concentrate for direct smelting or flotation/CIL feed for downstream recovery."),
        ],
        "scope": [
            "Complete crushing section (GZD feeder, PE jaw, PEX fine jaw, screen, surge bin, dosing feeder)",
            "Grinding & classification section (MQG ball mill, FG spiral classifier, heavy-duty slurry pumps)",
            "Gravity recovery section (STLB centrifugal concentrator, 6S shaking table) + optional flotation/CIL modules",
            "Water & tailings dewatering (NZS thickener, filter press), MCC cabinets, layout drawings, and commissioning support",
        ],
    },
    {
        "solution_id": "limestone-100",
        "filename": "dianzan-100tph-limestone-crushing-plant.pdf",
        "doc_code": "DZ-FS-LS100",
        "kicker": "TURNKEY AGGREGATE CRUSHING LINE · SOFT-TO-MEDIUM ROCK",
        "headline": "100 TPH Limestone & Dolomite Crushing Plant",
        "subtitle": (
            "Two-stage closed-circuit jaw and impact crushing configuration engineered for cubical "
            "limestone, dolomite, and calcite aggregates with low capital cost and dry dust control."
        ),
        "est_power": "280–360 kW (incl. PF-1214 & baghouse)",
        "footprint": "Approx. 55 × 28 m (level quarry pad)",
        "engineering_notes": [
            (
                "Jaw + Impact Circuit vs. Single-Stage Hammer Crusher",
                "A 2-stage PE-600×900 jaw + PF-1214 impact circuit handles larger quarry feed lumps (up to 500 mm) "
                "with lower over-crushing of fines and superior cubical shape compared to a single-stage hammer crusher, "
                "which is best reserved for dry, low-silica cement-kiln limestone.",
            ),
            (
                "Impact Crusher Advantage on Soft-to-Medium Rock",
                "Because limestone and dolomite typically exhibit compressive strength below 150 MPa and low silica abrasion, "
                "high-chrome blow bars in the PF-1214 impact crusher deliver excellent cubical gradation (0–5, 5–10, 10–20, 20–31.5 mm) "
                "without requiring a separate tertiary cone or VSI shaper.",
            ),
            (
                "Closed-Circuit Screening & Baghouse Dust Control",
                "Returning +31.5 mm oversize from the 4-deck YZS vibrating screen back to the PF-1214 stabilizes product split. "
                "Pulse-jet baghouse dust collectors at transfer points and impact discharge capture fine limestone powder cleanly.",
            ),
        ],
        "checklist": [
            ("Max Feed Lump Size", "Confirm blasted limestone lump size (≤500 mm for PE-600×900; specify PE-750×1060 if feed reaches 630 mm)."),
            ("Silica Content & Moisture", "Report SiO2 % (confirm low abrasion for impact blow bars) and clay/rain moisture for grizzly scalping bar spacing."),
            ("Power Supply & kVA", "Verify 3-phase grid voltage/frequency (380V/50Hz or 440V/60Hz) and transformer sizing (~450–550 kVA with MCC starters)."),
            ("Dust Control & Enclosures", "Specify pulse-jet bag filter airflow points at crusher discharge, screen decks, and surge bin transfer chutes."),
            ("Target Output Gradation", "Confirm required aggregate splits (e.g., 0–5, 5–10, 10–20, 20–31.5 mm) and whether 0–5 mm fines go to concrete or lime kiln."),
        ],
        "scope": [
            "Primary & secondary crushing (GZD feeder, PE-600×900 jaw, surge bin, PF-1214 impact crusher)",
            "Screening & conveying (4-deck YZS/S5X vibrating screen, B6X belt conveyors, closed-circuit return belt)",
            "Environmental dust control (pulse-jet baghouse collector with ducting and suction hoods)",
            "MCC electrical cabinets, civil foundation load drawings, GA layout, and commissioning wear-parts kit",
        ],
    },
    {
        "solution_id": "copper-300",
        "filename": "dianzan-300tpd-copper-flotation-plant.pdf",
        "doc_code": "DZ-FS-CU300",
        "kicker": "MINERAL BENEFICIATION · COPPER SULFIDE FLOTATION",
        "headline": "300 TPD Copper Sulfide Flotation Plant",
        "subtitle": (
            "Closed-circuit two-stage crushing, ball mill and hydrocyclone grinding-classification, "
            "multi-stage SF flotation (roughing, cleaning, scavenging), and concentrate dewatering circuit."
        ),
        "est_power": "580–720 kW (24 h/day continuous milling)",
        "footprint": "Approx. 65 × 38 m + tailings area",
        "engineering_notes": [
            (
                "Closed-Circuit Crushing & Hydrocyclone Grinding Liberation",
                "Crushing copper sulfide ore to ≤15–25 mm via PE-600×900 jaw and HPT cone in closed circuit minimizes ball mill "
                "specific energy. Pairing the MQG-2400×3600 ball mill with a hydrocyclone cluster delivers sharp liberation (typically 75–85% -200 mesh).",
            ),
            (
                "Rougher–Cleaner–Scavenger Flotation Staging",
                "Conditioning slurry density and pH (lime, xanthate collector, pine-oil/MIBC frother) before SF-4 flotation banks "
                "maximizes chalcopyrite recovery while depressing pyrite. Multi-stage cleaning upgrades final copper concentrate grade.",
            ),
            (
                "Concentrate Dewatering & Process Water Recycling",
                "NZS thickener underflow feeds a recessed plate filter press to produce low-moisture, transport-ready copper filter cake "
                "(10–14% H2O), while clarified thickener overflow recirculates back to grinding and flotation.",
            ),
        ],
        "checklist": [
            ("Ore Mineralogy & Assay", "Provide Cu head grade (%), sulfide vs. oxide ratio (chalcopyrite/bornite vs. malachite), pyrite content, and lab flotation test report."),
            ("Crushing & Milling Schedule", "Confirm ROM lump size (≤500 mm) and shift plan (e.g., crushing 8–12 h/day into fine-ore surge bin; milling/flotation 24 h/day)."),
            ("Power Supply & kVA", "Verify continuous 24-hour grid or heavy-duty genset capacity (~850–1,000 kVA) for MQG-2400×3600 mill startup and flotation blowers."),
            ("Water Quality & Reagents", "Confirm freshwater supply (m³/h), pH/salinity, reagent storage requirements, and tailings thickener + dry-stack filter press needs."),
            ("Concentrate Smelter Spec", "Specify target copper concentrate grade (e.g., 20–26% Cu), max moisture limit for shipping, and penalty element thresholds."),
        ],
        "scope": [
            "Crushing & fine-ore storage (GZD feeder, PE-600×900 jaw, HPT cone, YZS screen, conveyors, surge bin, dosing feeder)",
            "Grinding & classification (MQG-2400×3600 ball mill, heavy-duty slurry pumps, hydrocyclone cluster)",
            "Conditioning & flotation (conditioning tanks, SF-4 rougher/cleaner/scavenger flotation banks, reagent dosing)",
            "Dewatering & controls (NZS thickener, recessed plate filter press, MCC panels, GA drawings, commissioning support)",
        ],
    },
    {
        "solution_id": "dry-sand",
        "filename": "dianzan-dry-sand-making-tower.pdf",
        "doc_code": "DZ-FS-DS100",
        "capacity_override": "60–250 TPH (100 TPH ref.)",
        "kicker": "ZERO-WATER MANUFACTURED SAND · AIR CLASSIFICATION",
        "headline": "100 TPH Dry Sand Making Tower System",
        "subtitle": (
            "Closed vertical-tower impact shaping, vibrating screening, air classification, and pulse-jet "
            "baghouse dust collection producing specification-grade concrete sand without process water."
        ),
        "est_power": "340–460 kW (excl. optional rotary dryer)",
        "footprint": "Compact vertical tower (~22 × 18 m)",
        "engineering_notes": [
            (
                "Zero-Water Air Classification for Arid & Urban Sites",
                "Unlike wet wheel-washing circuits that require 80–150 m³/h water loops and settling ponds, the vertical dry sand tower "
                "uses precision air classification to separate excess <0.075 mm stone powder dry — ideal for GCC desert and cold-climate quarries.",
            ),
            (
                "Adjustable Fineness Modulus & Marketable Stone Filler",
                "Independent air-classifier vanes and multi-deck tower screens hold concrete sand fineness modulus within 2.5–2.9 "
                "and stone powder at 5–10% per ASTM C33 / EN 12620, while collecting dry mineral filler for asphalt or dry-mortar sale.",
            ),
            (
                "Feed Moisture Control & Baghouse Dust Sizing",
                "Dry air-classification performs best when crushed chip feed (≤40 mm) has <3–5% moisture. For seasonal wet quarry chips, "
                "an upstream rotary drum dryer stabilizes moisture, while the matched pulse-jet baghouse maintains zero fugitive dust.",
            ),
        ],
        "checklist": [
            ("Pre-Crushed Chip Feed Size", "Confirm incoming quarry chip gradation (typically 5–35 mm or 0–40 mm from upstream cone/impact crushing) and rock hardness."),
            ("Feed Moisture & Clay Level", "Report feed moisture (%) and clay content; specify whether an optional rotary drum dryer is needed for damp seasonal feed."),
            ("Power Supply & kVA", "Verify 3-phase industrial supply (~500–650 kVA transformer) for bucket elevator, VSI tower rotor, air classifier fan, and baghouse."),
            ("Silo & Bulk Loading Layout", "Confirm finished sand silo capacity, dry stone-powder filler silo discharge, and optional humidifying mixer for dust-free truck loading."),
            ("Target Concrete Sand Spec", "Provide required fineness modulus (2.4–2.9), max <0.075 mm powder %, and local ready-mix / dry-mortar grading standard."),
        ],
        "scope": [
            "Feed handling (NE plate-chain bucket elevator, surge buffer bin, optional rotary drum dryer for wet chips)",
            "Integrated vertical dry sand tower (high-efficiency impact shaper, multi-deck screen, adjustable air classifier)",
            "Closed dust & filler recovery (pulse-jet baghouse filter, induced-draft fan, dry filler silo & optional humidifying mixer)",
            "PLC central automation cabinet, structural tower steelwork drawings, foundation loads, and commissioning spares kit",
        ],
    },
    {
        "solution_id": "iron-magnetic",
        "filename": "dianzan-iron-ore-magnetic-plant.pdf",
        "doc_code": "DZ-FS-FE200",
        "capacity_override": "200–500 TPD (200 TPD ref.)",
        "kicker": "MINERAL BENEFICIATION · WET MAGNETITE CONCENTRATION",
        "headline": "200 TPD Iron Ore Wet Magnetic Separation Plant",
        "subtitle": (
            "Two-stage closed crushing, rod/ball mill closed-circuit grinding, multi-stage CTB wet drum "
            "magnetic separation, and concentrate dewatering for high-grade magnetite iron ore."
        ),
        "est_power": "460–620 kW (24 h/day continuous)",
        "footprint": "Approx. 60 × 35 m + tailings area",
        "engineering_notes": [
            (
                "Magnetite vs. Weakly Magnetic Hematite Flowsheet",
                "Low-intensity CTB wet drum magnetic separators (1,200–3,000 Gauss) efficiently recover strongly magnetic magnetite (Fe3O4) "
                "with zero chemical reagents. Weakly magnetic hematite/limonite ores require high-gradient magnetic (WHIMS) or gravity/flotation circuits.",
            ),
            (
                "Optional Rod Mill Pre-Grinding & Cyclone Liberation",
                "Adding an MBS rod mill ahead of the MQG ball mill prevents over-grinding of coarse magnetite grains, while "
                "hydrocyclone closed-circuit classification achieves clean liberation (typically 80–90% -200 mesh) for >62–65% Fe concentrate.",
            ),
            (
                "Multi-Stage Wet Drum Cleaning & Dry-Stack Dewatering",
                "Running rougher + cleaner CTB wet drums rejects silica gangue early and maximizes iron recovery. "
                "NZS thickener + recessed filter press (plus optional rotary dryer) yield transport-ready iron concentrate filter cake.",
            ),
        ],
        "checklist": [
            ("Ore Grade & Magnetic Assay", "Provide total Fe (%), magnetic Fe (mFe %), liberation mesh size (Davis Tube test if available), and gangue silica/phosphorus/sulfur levels."),
            ("ROM Lump Size & Shift Plan", "Confirm run-of-mine lump size (≤500 mm for PE-600×900) and daily schedule (e.g., crushing 8–12 h/day; milling & magnetic separation 24 h/day)."),
            ("Power Supply & Continuous kVA", "Verify stable 24-hour grid or genset capacity (~650–850 kVA) for crushing, ball/rod mill starting load, and slurry pumps."),
            ("Water Recycling & Tailings", "Confirm freshwater supply (m³/h) and tailings dewatering requirement (NZS thickener + filter press for >80% closed-loop water reuse)."),
            ("Concentrate Moisture & Grade", "Specify target iron concentrate grade (e.g., 63–66% Fe), max cake moisture for port shipping, and whether a rotary dryer is required."),
        ],
        "scope": [
            "Crushing & fine-ore storage (GZD feeder, PE-600×900 jaw, HPT cone, YZS screen, B6X conveyors, surge bin, dosing feeder)",
            "Grinding & classification (optional MBS rod mill, MQG ball mill, heavy-duty slurry pumps, hydrocyclone cluster)",
            "Wet magnetic concentration (multi-stage CTB wet drum magnetic separators — concurrent/counter-current tank designs)",
            "Dewatering & controls (NZS thickener, recessed plate filter press, optional rotary dryer, MCC panels, GA layout drawings)",
        ],
    },
]


def build_brochure(spec, data, model_map, styles):
    sol = next(s for s in data["PLANT_SOLUTIONS"] if s["id"] == spec["solution_id"])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / spec["filename"]

    margin = 16 * mm
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=22 * mm,
        bottomMargin=21 * mm,
        title=f"{spec['headline']} — DIANZAN Machinery",
        author="DIANZAN Machinery",
        subject="Technical Process Flowsheet Brochure",
    )
    content_w = A4[0] - 2 * margin

    cap = spec.get("capacity_override") or loc(sol.get("capacity"), "en") or "Custom"
    mats = loc(sol.get("materials"), "en")
    out_sizes = loc(sol.get("outputSizes"), "en")
    flow_steps = (sol.get("flowsheet") or {}).get("en") or []

    ui_en = (data.get("UI_TEXT") or {}).get("en") or {}
    eq_rows = extract_equipment_rows(sol, model_map, ui_en)
    compact_tbl = len(eq_rows) >= 11

    story = []

    # ---------------- PAGE 1 ----------------
    story.append(Paragraph(spec["kicker"], styles["kicker"]))
    story.append(Paragraph(spec["headline"], styles["title"]))
    story.append(Paragraph(spec["subtitle"], styles["subtitle"]))

    # KPI summary strip (4 cards)
    kpi_data = [
        [
            Paragraph("DESIGN CAPACITY", styles["kpi_lbl"]),
            Paragraph("FEED MATERIALS", styles["kpi_lbl"]),
            Paragraph("TARGET OUTPUT", styles["kpi_lbl"]),
            Paragraph("EST. INSTALLED POWER", styles["kpi_lbl"]),
        ],
        [
            Paragraph(cap, styles["kpi_val"]),
            Paragraph(mats, styles["kpi_val"]),
            Paragraph(out_sizes, styles["kpi_val"]),
            Paragraph(spec["est_power"], styles["kpi_val"]),
        ],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[content_w * 0.21, content_w * 0.28, content_w * 0.25, content_w * 0.26])
    kpi_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), MIST),
                ("BOX", (0, 0), (-1, -1), 0.75, BORDER),
                ("LINEBEFORE", (1, 0), (-1, -1), 0.6, BORDER),
                ("LINEABOVE", (0, 0), (-1, 0), 2.2, ACCENT),
                ("TOPPADDING", (0, 0), (-1, 0), 5 if compact_tbl else 6),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
                ("TOPPADDING", (0, 1), (-1, 1), 1),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 5 if compact_tbl else 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(kpi_tbl)
    story.append(Spacer(1, (2.5 if compact_tbl else 5) * mm))

    # Vector Process Flowsheet Diagram
    story.append(Paragraph("1. Reference Process Flowsheet Diagram", styles["h2"]))
    story.append(make_flowsheet_drawing(flow_steps, content_w))
    story.append(Spacer(1, (1.8 if compact_tbl else 2.5) * mm))
    story.append(
        Paragraph(
            f"<b>Process Routing Note:</b> {loc(sol.get('note'), 'en')} Reference footprint: {spec['footprint']}.",
            styles["small"],
        )
    )
    story.append(Spacer(1, (2.0 if compact_tbl else 4) * mm))

    # Core Equipment Table pulled from data.js
    story.append(Paragraph(f"2. Core Equipment Configuration ({len(eq_rows)} Reference Units)", styles["h2"]))

    td_style = styles["td_compact"] if compact_tbl else styles["td"]
    td_bold_style = styles["td_bold_compact"] if compact_tbl else styles["td_bold"]
    tbl_data = [
        [
            Paragraph("#", styles["th"]),
            Paragraph("Equipment Unit", styles["th"]),
            Paragraph("Ref. Model", styles["th"]),
            Paragraph("Max Feed / Duty", styles["th"]),
            Paragraph("Ref. Capacity", styles["th"]),
            Paragraph("Motor Power", styles["th"]),
        ]
    ]
    for r in eq_rows:
        tbl_data.append(
            [
                Paragraph(r[0], td_bold_style),
                Paragraph(r[1], td_bold_style),
                Paragraph(r[2], td_style),
                Paragraph(r[3], td_style),
                Paragraph(r[4], td_style),
                Paragraph(r[5], td_style),
            ]
        )

    col_w = [
        content_w * 0.06,
        content_w * 0.29,
        content_w * 0.16,
        content_w * 0.16,
        content_w * 0.18,
        content_w * 0.15,
    ]
    eq_tbl = Table(tbl_data, colWidths=col_w, repeatRows=1)
    cell_vpad = 2.1 if compact_tbl else 4.2
    row_styles = [
        ("BACKGROUND", (0, 0), (-1, 0), STEEL),
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), cell_vpad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), cell_vpad),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    for i in range(1, len(tbl_data)):
        if i % 2 == 0:
            row_styles.append(("BACKGROUND", (0, i), (-1, i), MIST))
    eq_tbl.setStyle(TableStyle(row_styles))
    story.append(eq_tbl)
    story.append(Spacer(1, 2.5 * mm))
    story.append(
        Paragraph(
            "Note: Capacities and motor ratings are indicative reference ranges from DIANZAN Machinery catalog data. "
            "Final model selection is balanced for recirculating loads, rock hardness, and closed-side setting.",
            styles["small"],
        )
    )

    # ---------------- PAGE 2 ----------------
    story.append(PageBreak())

    story.append(Paragraph("3. Engineering Selection & Process Guidance", styles["h2"]))
    for heading, text in spec["engineering_notes"]:
        card = Table(
            [[Paragraph(f"<b>{heading}:</b> {text}", styles["body"])]],
            colWidths=[content_w],
        )
        card.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), MIST),
                    ("LINEBEFORE", (0, 0), (0, -1), 2.5, ACCENT),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        story.append(card)
        story.append(Spacer(1, 2.8 * mm))

    story.append(Spacer(1, 1.5 * mm))
    story.append(Paragraph("4. Site Pre-Design & Quotation Checklist", styles["h2"]))
    story.append(
        Paragraph(
            "Share the five site parameters below with DIANZAN Machinery engineers to receive a project-specific "
            "general arrangement (GA) drawing, balanced equipment list, and FOB/CIF factory quotation:",
            styles["body"],
        )
    )
    story.append(Spacer(1, 2.5 * mm))

    chk_data = [
        [
            Paragraph("Parameter", styles["th"]),
            Paragraph("Engineering Input Needed Before Final Sizing", styles["th"]),
        ]
    ]
    for param, detail in spec["checklist"]:
        chk_data.append([Paragraph(param, styles["td_bold"]), Paragraph(detail, styles["td"])])

    chk_tbl = Table(chk_data, colWidths=[content_w * 0.27, content_w * 0.73])
    chk_styles = [
        ("BACKGROUND", (0, 0), (-1, 0), STEEL),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    for i in range(1, len(chk_data)):
        if i % 2 == 0:
            chk_styles.append(("BACKGROUND", (0, i), (-1, i), MIST))
    chk_tbl.setStyle(TableStyle(chk_styles))
    story.append(chk_tbl)

    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("5. Typical Supply Scope & Commissioning Support", styles["h2"]))
    scope_rows = [[Paragraph(f"•  {item}", styles["body"])] for item in spec["scope"]]
    scope_tbl = Table(scope_rows, colWidths=[content_w])
    scope_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(scope_tbl)

    story.append(Spacer(1, 5 * mm))
    cta_tbl = Table(
        [
            [
                Paragraph(
                    "<b>Request Your Custom Plant Flowsheet &amp; Factory Quotation</b><br/>"
                    "Direct Engineering Desk: <b>sales@dianzanmachinery.com</b>  |  "
                    "WhatsApp: <b>+86 158 3808 8899</b>  |  Web: <b>https://dianzanmachinery.com</b>",
                    styles["body"],
                )
            ]
        ],
        colWidths=[content_w],
    )
    cta_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT),
                ("BOX", (0, 0), (-1, -1), 1.0, ACCENT),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(cta_tbl)

    drawer = header_footer_drawer(spec["doc_code"], spec["headline"])
    doc.build(story, onFirstPage=drawer, onLaterPages=drawer)
    return out_path


def main():
    data = load_data()
    model_map = {m["id"]: m for s in data["PRODUCT_SERIES"] for m in s["models"]}
    styles = build_styles()
    for spec in BROCHURE_SPECS:
        p = build_brochure(spec, data, model_map, styles)
        size_kb = p.stat().st_size / 1024.0
        print(f"Built {p.name} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
