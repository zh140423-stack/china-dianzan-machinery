#!/usr/bin/env python3
"""
Static SEO Page & Sitemap Generator for DIANZAN Machinery (https://dianzanmachinery.com).

Reads data.js (single source of truth) and generates:
  - 44 individual equipment landing pages:   equipment/<model-id>.html
  - 12 turnkey plant solution landing pages: solutions/<solution-id>.html
  - 2 multilingual native SEO hubs:          ru/index.html, es/index.html
  - Updated sitemap.xml (61 canonical HTTPS URLs with xhtml:link hreflang)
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
LASTMOD = date.today().isoformat()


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
    # Prefer ending at a sentence boundary if reasonable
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
    .seo-wrap{padding:44px 0 76px;}
    .seo-crumb{font-size:13px;color:#64748b;margin-bottom:18px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;}
    .seo-crumb a{color:#0f172a;text-decoration:none;font-weight:500;}
    .seo-crumb a:hover{color:#c85a17;}
    .seo-hero-grid{display:grid;grid-template-columns:minmax(260px,460px) 1fr;gap:32px;align-items:start;margin-bottom:40px;}
    .seo-hero-img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:14px;border:1px solid #e2e8f0;background:#0f172a;}
    .seo-badge{display:inline-block;padding:4px 10px;border-radius:999px;background:#fff7ed;color:#c2410c;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;margin-bottom:10px;}
    .seo-h1{font-family:var(--font-display,'Space Grotesk',sans-serif);font-size:clamp(1.65rem,3vw,2.4rem);line-height:1.2;margin:0 0 12px;color:#0f172a;}
    .seo-lead{font-size:15.5px;line-height:1.7;color:#334155;margin:0 0 20px;}
    .seo-kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:22px;}
    .seo-kpi{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:12px 14px;}
    .seo-kpi-label{font-size:11.5px;color:#64748b;text-transform:uppercase;letter-spacing:.04em;margin-bottom:4px;}
    .seo-kpi-val{font-size:14.5px;font-weight:700;color:#0f172a;}
    .seo-cta-row{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px;}
    .seo-card{background:#ffffff;border:1px solid #e2e8f0;border-radius:14px;padding:24px;margin-bottom:24px;}
    .seo-card h2{font-size:1.25rem;margin:0 0 14px;color:#0f172a;}
    .seo-list{margin:0;padding-left:20px;color:#334155;line-height:1.75;}
    .seo-table-wrap{overflow-x:auto;}
    .seo-table{width:100%;border-collapse:collapse;font-size:13.5px;}
    .seo-table th,.seo-table td{padding:10px 12px;border-bottom:1px solid #e2e8f0;text-align:left;white-space:nowrap;}
    .seo-table th{background:#f8fafc;color:#0f172a;font-weight:700;}
    .seo-table tr:hover td{background:#f8fafc;}
    .seo-related-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;}
    .seo-rel-card{display:block;padding:14px 16px;border:1px solid #e2e8f0;border-radius:10px;text-decoration:none;color:#0f172a;background:#f8fafc;transition:border-color .15s,transform .15s;}
    .seo-rel-card:hover{border-color:#c85a17;transform:translateY(-2px);}
    .seo-rel-title{font-weight:700;font-size:14.5px;margin-bottom:4px;}
    .seo-rel-meta{font-size:12.5px;color:#64748b;}
    .seo-steps{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0 0;}
    .seo-step{background:#0f172a;color:#f8fafc;padding:8px 14px;border-radius:8px;font-size:13.5px;font-weight:600;}
    .seo-arrow{color:#c85a17;font-weight:700;}
    .seo-faq{display:grid;gap:10px;}
    .seo-faq details{border:1px solid #e2e8f0;border-radius:10px;padding:14px 16px;background:#f8fafc;}
    .seo-faq summary{cursor:pointer;font-weight:700;color:#0f172a;font-size:14.5px;}
    .seo-faq p{margin:8px 0 0;color:#334155;font-size:14px;line-height:1.65;}
    .seo-rfq-card{border-top:3px solid #c83b08;background:linear-gradient(180deg,#ffffff 0%,#f8fafc 100%);scroll-margin-top:84px;}
    .seo-rfq-head{margin-bottom:16px;}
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
    @media (max-width:860px){.seo-hero-grid{grid-template-columns:1fr;}}
    @media (max-width:640px){.seo-card{padding:18px 16px;}.seo-h1{overflow-wrap:break-word;}.quick-rfq-grid{grid-template-columns:1fr;}.quick-rfq-actions{flex-direction:column;align-items:stretch;}.quick-rfq-btn{width:100%;}}
  </style>"""


def page_header(prefix="../", lang="en", active="products"):
    nav_labels = {
        "en": ("Home", "Products", "Plant Solutions", "Get Quote", "Direct China Mining & Aggregate Equipment Supply | Complete Plant Engineering & Commissioning"),
        "ru": ("Главная", "Оборудование", "Линии под ключ", "Запрос цены", "Прямые поставки дробильно-сортировочного и обогатительного оборудования из Китая"),
        "es": ("Inicio", "Equipos", "Plantas Completas", "Cotizar", "Suministro Directo desde China | Plantas de Trituración, Arena y Beneficio Mineral"),
    }[lang]
    return f"""  <div class="top-bar">
    <div class="container top-bar-inner">
      <div class="top-bar-tag">
        <span class="top-bar-dot"></span>
        <span>{esc(nav_labels[4])}</span>
      </div>
      <div class="top-bar-right">
        <a class="top-contact-link" href="https://wa.me/8615838088899" target="_blank" rel="noopener">WA: +86 158 3808 8899</a>
        <a class="top-contact-link top-contact-email" href="mailto:sales@dianzanmachinery.com">sales@dianzanmachinery.com</a>
        <div class="lang-switcher" role="group" aria-label="Language switcher">
          <a class="lang-btn{' active' if lang=='en' else ''}" href="{prefix}index.html" style="text-decoration:none;display:inline-flex;align-items:center;">EN</a>
          <a class="lang-btn{' active' if lang=='ru' else ''}" href="{prefix}ru/" style="text-decoration:none;display:inline-flex;align-items:center;">RU</a>
          <a class="lang-btn{' active' if lang=='es' else ''}" href="{prefix}es/" style="text-decoration:none;display:inline-flex;align-items:center;">ES</a>
        </div>
      </div>
    </div>
  </div>
  <header class="site-header">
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
        <div class="nav-item"><a href="{prefix}ru/" class="nav-link{' active' if active=='ru' else ''}">Русский</a></div>
        <div class="nav-item"><a href="{prefix}es/" class="nav-link{' active' if active=='es' else ''}">Español</a></div>
      </nav>
      <div class="nav-actions">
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
        <span style="font-family:var(--font-mono);font-size:11.5px;"><a href="{prefix}index.html" style="color:inherit;">EN</a> · <a href="{prefix}ru/" style="color:inherit;">RU</a> · <a href="{prefix}es/" style="color:inherit;">ES</a></span>
      </div>
    </div>
  </footer>
  <script defer src="{prefix}analytics.js?v=1230a"></script>
  <script defer src="{prefix}quick-rfq.js?v=1230a"></script>"""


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

            # Spec table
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
  <link rel="stylesheet" href="../styles.css?v=1230a" />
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
          <a class="btn btn-wa" href="{wa_href}" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>
          <a class="btn btn-outline-dark" href="mailto:sales@dianzanmachinery.com?subject=Quote%20Request%20-%20{esc(name_en)}">Email Engineering Team</a>
        </div>
        <p style="font-size:12.5px;color:#64748b;margin-top:14px;">Multilingual Reference: <strong>RU:</strong> {esc(name_ru)} · <strong>ES:</strong> {esc(name_es)}</p>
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

        flow_summary = " → ".join(flow_en) if flow_en else "Feeding → Crushing → Screening"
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
  <link rel="stylesheet" href="../styles.css?v=1230a" />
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

    <section class="seo-card">
      <span class="seo-badge">Turnkey Plant Flowsheet</span>
      <h1 class="seo-h1">{esc(title_en)}</h1>
      <p class="seo-lead">{esc(note_en)}</p>
      <div class="seo-kpi-grid">
        <div class="seo-kpi"><div class="seo-kpi-label">Design Capacity</div><div class="seo-kpi-val">{esc(cap)}</div></div>
        <div class="seo-kpi"><div class="seo-kpi-label">Feed Materials</div><div class="seo-kpi-val">{esc(mats_en)}</div></div>
        <div class="seo-kpi"><div class="seo-kpi-label">Output Fractions</div><div class="seo-kpi-val">{esc(out_sizes)}</div></div>
      </div>
      <div class="seo-cta-row">
        <a class="btn btn-primary" href="../solutions.html#live-simulator">Open 3D Interactive Flowsheet</a>
        <a class="btn btn-wa" href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>
        <a class="btn btn-outline-dark" href="#quick-rfq">Configure &amp; Request Quote</a>
      </div>
      <p style="font-size:12.5px;color:#64748b;margin-top:14px;">Multilingual Reference: <strong>RU:</strong> {esc(title_ru)} · <strong>ES:</strong> {esc(title_es)}</p>
    </section>

    <section class="seo-card">
      <h2>Process Flowsheet</h2>
      <div class="seo-steps">{flow_html}</div>
    </section>

    <section class="seo-card">
      <h2>Core Equipment Configuration</h2>
      <div class="seo-related-grid">{''.join(eq_cards)}</div>
    </section>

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


def build_lang_hub(data, lang):
    out_dir = ROOT / lang
    out_dir.mkdir(exist_ok=True)
    canonical = f"{BASE_URL}/{lang}/"

    if lang == "ru":
        title = "Дробильные и обогатительные линии из Китая | DIANZAN"
        desc = "Прямые поставки ДСК 50–600 т/ч, щековых дробилок PE/CJ, конусных HPT, линий песка VSI, мобильных ДСК и ЗИФ (золото/медь) из Китая."
        keywords = "дробильно-сортировочный комплекс, щековая дробилка купить, конусная дробилка HPT, мобильная дробильная установка, линия производства песка VSI, шаровая мельница, золотоизвлекательная фабрика, флотация медной руды, оборудование для карьера Китай"
        h1 = "Дробильно-сортировочные комплексы, производство песка и обогащение руд"
        lead = "Комплектные линии дробления 50–600 т/ч, стационарные и мобильные ДСК, установки для гранита, базальта, известняка, речной гальки, а также линии обогащения золота и меди напрямую с заводов Китая."
        sec_eq = "Каталог оборудования — 6 серий (44 модели)"
        sec_sol = "Готовые технологические линии под ключ (12 решений)"
        cta_sim = "Открыть 3D-симулятор линии"
        cta_rfq = "Запросить расчёт и КП"
    else:
        title = "Plantas de Trituración y Equipos Mineros | DIANZAN"
        desc = "Plantas completas de trituración (50–600 TPH), trituradoras de mandíbula PE/CJ, cono HPT, arena VSI, estaciones móviles y plantas de oro y cobre."
        keywords = "planta de trituración de piedra, trituradora de mandíbula PE, trituradora de cono HPT, máquina de arena VSI, planta móvil de trituración, molino de bolas, planta de procesamiento de oro, planta de flotación de cobre, maquinaria minera China"
        h1 = "Plantas de Trituración, Producción de Arena y Procesamiento de Minerales"
        lead = "Líneas completas de trituración de 50 a 600 TPH, plantas móviles, fabricación de arena VSI y plantas de beneficio de oro, cobre y hierro directamente desde China con soporte técnico."
        sec_eq = "Catálogo de Equipos — 6 Series (44 Modelos)"
        sec_sol = "Soluciones de Plantas Completas (12 Configuraciones)"
        cta_sim = "Abrir Simulador 3D"
        cta_rfq = "Solicitar Cotización"

    series_blocks = []
    for s in data["PRODUCT_SERIES"]:
        sname = loc(s["name"], lang)
        stag = loc(s.get("tagline"), lang)
        cards = "".join(
            f'<a class="seo-rel-card" href="../equipment/{esc(m["id"])}.html">'
            f'<div class="seo-rel-title">{esc(loc(m["name"], lang))}</div>'
            f'<div class="seo-rel-meta">{esc(join_meta(loc(m.get("capacity"), lang), loc(m.get("materials"), lang)))}</div></a>'
            for m in s["models"]
        )
        series_blocks.append(
            f'<div style="margin-bottom:24px;"><h3 style="margin:0 0 6px;font-size:1.08rem;color:#0f172a;">{esc(sname)}</h3>'
            f'<p style="margin:0 0 12px;font-size:13.5px;color:#64748b;">{esc(stag)}</p>'
            f'<div class="seo-related-grid">{cards}</div></div>'
        )

    sol_cards = "".join(
        f'<a class="seo-rel-card" href="../solutions/{esc(sol["id"])}.html">'
        f'<div class="seo-rel-title">{esc(loc(sol["title"], lang))}</div>'
        f'<div class="seo-rel-meta">{esc(join_meta(loc(sol.get("capacity"), lang), loc(sol.get("materials"), lang)))}</div></a>'
        for sol in data["PLANT_SOLUTIONS"]
    )

    jsonld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title,
        "url": canonical,
        "inLanguage": lang,
        "description": desc,
        "publisher": {"@type": "Organization", "name": "DIANZAN Machinery", "url": BASE_URL},
    }

    doc = f"""<!DOCTYPE html>
<html lang="{lang}">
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
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../styles.css?v=1230a" />
  {common_styles_inline()}
  {jsonld_script(jsonld)}
</head>
<body>
{page_header(prefix="../", lang=lang, active=lang)}
  <main class="container seo-wrap">
    <section class="seo-card">
      <span class="seo-badge">DIANZAN MACHINERY · {lang.upper()}</span>
      <h1 class="seo-h1">{esc(h1)}</h1>
      <p class="seo-lead">{esc(lead)}</p>
      <div class="seo-cta-row">
        <a class="btn btn-primary" href="#quick-rfq">{esc(cta_rfq)}</a>
        <a class="btn btn-outline-dark" href="../solutions.html?lang={lang}#live-simulator">{esc(cta_sim)}</a>
        <a class="btn btn-wa" href="https://wa.me/8615838088899" target="_blank" rel="noopener">WhatsApp +86 158 3808 8899</a>
        <a class="btn btn-outline-dark" href="mailto:sales@dianzanmachinery.com">sales@dianzanmachinery.com</a>
      </div>
    </section>

{quick_rfq_block(lang=lang, item_name=("Дробильно-сортировочный комплекс / Оборудование" if lang == "ru" else "Planta de Trituración / Equipos Mineros"), page_type=f"lang_hub_{lang}")}

    <section class="seo-card">
      <h2>{esc(sec_sol)}</h2>
      <div class="seo-related-grid">{sol_cards}</div>
    </section>

    <section class="seo-card">
      <h2>{esc(sec_eq)}</h2>
      {''.join(series_blocks)}
    </section>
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
        '        <summary style="cursor:pointer;color:#94a3b8;font-family:var(--font-mono);">Full Equipment &amp; Plant Solutions Directory (44 Models · 12 Plants · EN / RU / ES)</summary>\n'
        f'        <div style="margin-top:10px;line-height:1.8;"><strong>Languages:</strong> <a href="index.html" style="color:#cbd5e1;">English</a> · <a href="ru/" style="color:#cbd5e1;">Русский (RU)</a> · <a href="es/" style="color:#cbd5e1;">Español (ES)</a></div>\n'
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
    hub_urls = {f"{BASE_URL}/", f"{BASE_URL}/ru/", f"{BASE_URL}/es/"}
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
    all_urls.append(build_lang_hub(data, "ru"))
    all_urls.append(build_lang_hub(data, "es"))
    eq_urls = build_equipment_pages(data)
    sol_urls = build_solution_pages(data)
    all_urls.extend(eq_urls)
    all_urls.extend(sol_urls)
    inject_index_directory(data)
    write_sitemap(all_urls)
    print(f"Generated {len(eq_urls)} equipment pages, {len(sol_urls)} solution pages, 2 language hubs.")
    print(f"Updated sitemap.xml with {len(all_urls)} canonical HTTPS URLs.")


if __name__ == "__main__":
    main()
