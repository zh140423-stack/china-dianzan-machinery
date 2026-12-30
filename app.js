/* ==========================================================================
   DIANZAN Machinery — Interactive Engine (i18n EN/RU/ES/ZH, Catalog, Modal, RFQ)
   ========================================================================== */
(function () {
  "use strict";

  const DATA = window.DIANZAN_DATA;
  if (!DATA) return;

  const SUPPORTED_LANGS = ["en", "ru", "es", "zh"];
  const PAGE = document.documentElement.getAttribute("data-page") || "home";

  let currentLang = detectInitialLang();
  let activeHomeSeries = DATA.PRODUCT_SERIES[0].id;
  let activeCatalogSeries = "all";
  let catalogQuery = "";
  let currentSlide = 0;
  let slideTimer = null;
  let activeModalModel = null;
  let activeVariant = "";

  function detectInitialLang() {
    const params = new URLSearchParams(window.location.search);
    const urlLang = (params.get("lang") || "").toLowerCase();
    if (SUPPORTED_LANGS.includes(urlLang)) {
      localStorage.setItem("dz_machinery_lang", urlLang);
      return urlLang;
    }
    const saved = (localStorage.getItem("dz_machinery_lang") || "").toLowerCase();
    if (SUPPORTED_LANGS.includes(saved)) return saved;
    return DATA.SITE_CONFIG.defaultLang || "en";
  }

  function t(key) {
    const pack = DATA.UI_TEXT[currentLang] || DATA.UI_TEXT.en;
    return pack[key] !== undefined ? pack[key] : (DATA.UI_TEXT.en[key] || "");
  }

  function loc(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    return obj[currentLang] || obj.en || "";
  }

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function findModelById(id) {
    for (const s of DATA.PRODUCT_SERIES) {
      for (const m of s.models) {
        if (m.id === id) return { series: s, model: m };
      }
    }
    return null;
  }

  /* ---- Language Switching ---- */
  function setLang(lang) {
    if (!SUPPORTED_LANGS.includes(lang)) return;
    currentLang = lang;
    localStorage.setItem("dz_machinery_lang", lang);
    document.documentElement.lang = lang === "zh" ? "zh-CN" : lang;

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-lang") === lang);
    });

    const langCodeEl = document.getElementById("currentLangCode");
    if (langCodeEl) {
      langCodeEl.textContent = lang === "zh" ? "中文" : lang.toUpperCase();
    }
    const langDropdown = document.getElementById("langDropdown");
    if (langDropdown) langDropdown.removeAttribute("open");

    if (PAGE === "home") document.title = t("metaTitleHome");
    if (PAGE === "products") document.title = t("metaTitleProducts");
    if (PAGE === "solutions") document.title = t("metaTitleSolutions");

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      const val = t(key);
      if (typeof val === "string") el.textContent = val;
    });

    const searchInput = document.getElementById("catalogSearchInput");
    if (searchInput) searchInput.placeholder = t("searchPlaceholder");

    renderContactsAndForm();
    renderMegaAndFooter();
    if (PAGE === "home") {
      renderHeroText();
      renderHeroSeriesPanel();
      renderKpiStrip();
      renderScrollDiscovery();
      renderHomeProducts();
      renderApplications();
      renderSolutionsGrid("homeSolutionsGrid", DATA.PLANT_SOLUTIONS.slice(0, 4));
      renderCases();
      renderServices();
    } else if (PAGE === "products") {
      renderCatalogFilters();
      renderCatalog();
    } else if (PAGE === "solutions") {
      renderSolutionsGrid("solutionsFullGrid", DATA.PLANT_SOLUTIONS);
    }

    if (activeModalModel && document.getElementById("specModal")?.classList.contains("open")) {
      openSpecModal(activeModalModel.id, activeVariant);
    }

    window.dispatchEvent(new CustomEvent("dz:langchange", { detail: { lang: currentLang } }));
  }

  /* ---- Shared Header Mega-Menu & Footer Series Links ---- */
  function renderMegaAndFooter() {
    const megaGrid = document.getElementById("megaGrid");
    if (megaGrid) {
      megaGrid.innerHTML = DATA.PRODUCT_SERIES.map((s, idx) => `
        <a href="products.html#${s.id}" class="mega-card">
          <img src="${s.heroImage}" alt="${esc(loc(s.name))}" class="mega-thumb" />
          <div>
            <div class="mega-card-num">0${idx + 1}</div>
            <div class="mega-card-title">${esc(loc(s.name))}</div>
            <div class="mega-card-count">${s.models.length} ${esc(t("itemCount"))}</div>
          </div>
        </a>
      `).join("");
    }

    const footerSeries = document.getElementById("footerSeriesLinks");
    if (footerSeries) {
      footerSeries.innerHTML = DATA.PRODUCT_SERIES.map((s) => `
        <li><a href="products.html#${s.id}">${esc(loc(s.name))}</a></li>
      `).join("");
    }
  }

  /* ---- Hero Header & Optional Legacy Carousel (Home) ---- */
  function renderHeroText() {
    const slides = t("heroSlides");
    if (!Array.isArray(slides) || !slides.length) return;
    const isLegacyCarousel = Boolean(document.getElementById("hero"));
    const s = slides[isLegacyCarousel ? (currentSlide % slides.length) : 0];
    const eyebrow = document.getElementById("heroEyebrow");
    const slogan = document.getElementById("heroSlogan");
    const title = document.getElementById("heroTitle");
    const sub = document.getElementById("heroSubtitle");
    const cta1 = document.getElementById("heroCtaPrimary");
    const cta2 = document.getElementById("heroCtaSecondary");

    const sloganMap = {
      en: "Turn Raw Rock into High-Value Output",
      ru: "Превращаем породу в готовый продукт и прибыль",
      es: "Convertimos roca en valor real",
      zh: "点石成金"
    };

    if (eyebrow) eyebrow.textContent = s.eyebrow;
    if (slogan) slogan.textContent = sloganMap[currentLang] || sloganMap.en;
    if (title) title.textContent = s.title;
    if (sub) sub.textContent = s.subtitle;
    if (cta1) {
      cta1.textContent = s.ctaPrimary;
      if (isLegacyCarousel) {
        cta1.setAttribute("href", currentSlide === 1 ? "solutions.html" : currentSlide === 2 ? "products.html#mineral" : "products.html");
      } else {
        cta1.setAttribute("href", "#products-hub");
      }
    }
    if (cta2) {
      cta2.textContent = s.ctaSecondary;
      cta2.setAttribute("href", "#rfq");
    }

    if (isLegacyCarousel) {
      document.querySelectorAll(".hero-bg-layer").forEach((layer, idx) => {
        layer.classList.toggle("active", idx === currentSlide);
      });
      document.querySelectorAll(".hero-dot").forEach((dot, idx) => {
        dot.classList.toggle("active", idx === currentSlide);
      });
    }
  }

  function startHeroCarousel() {
    if (PAGE !== "home") return;
    const heroEl = document.getElementById("hero");
    if (!heroEl) return;
    const dots = document.querySelectorAll(".hero-dot");
    dots.forEach((dot) => {
      dot.addEventListener("click", () => {
        currentSlide = Number(dot.getAttribute("data-slide")) || 0;
        renderHeroText();
        resetSlideTimer();
      });
    });
    heroEl.addEventListener("mouseenter", () => clearInterval(slideTimer));
    heroEl.addEventListener("mouseleave", resetSlideTimer);
    resetSlideTimer();
  }

  function resetSlideTimer() {
    clearInterval(slideTimer);
    slideTimer = setInterval(() => {
      currentSlide = (currentSlide + 1) % 3;
      renderHeroText();
    }, 6500);
  }

  function renderHeroSeriesPanel() {
    const list = document.getElementById("heroSeriesList");
    if (!list) return;
    list.innerHTML = DATA.PRODUCT_SERIES.map((s, idx) => `
      <a href="products.html#${s.id}" class="hero-series-item">
        <span class="hero-series-left">
          <span class="hero-series-num">0${idx + 1}</span>
          <span class="hero-series-name">${esc(loc(s.name))}</span>
        </span>
        <span class="hero-series-arrow">→</span>
      </a>
    `).join("");
  }

  function renderKpiStrip() {
    const strip = document.getElementById("kpiStrip");
    if (!strip) return;
    const stats = t("stats") || [];
    const targets = ["#products-hub", "#products-hub", "#solutions-preview", "#applications"];
    strip.innerHTML = stats.map((st, idx) => `
      <a href="${targets[idx] || "#products-hub"}" class="kpi-cell kpi-cell-link">
        <div class="kpi-val" data-kpi-val="${esc(st.value)}">${esc(st.value)}</div>
        <div class="kpi-label">${esc(st.label)}</div>
        <span class="kpi-jump-arrow" aria-hidden="true">↓</span>
      </a>
    `).join("");
  }

  function renderScrollDiscovery() {
    const bar = document.getElementById("scrollDiscoveryBar");
    if (!bar) return;
    const copy = {
      en: {
        lead: "Explore below",
        items: [
          { href: "#products-hub", label: "6 Equipment Series" },
          { href: "#applications", label: "4 Applications" },
          { href: "#solutions-preview", label: "12 Plant Flowsheets" },
          { href: "#rfq", label: "Direct RFQ" }
        ]
      },
      ru: {
        lead: "Смотрите ниже",
        items: [
          { href: "#products-hub", label: "6 серий машин" },
          { href: "#applications", label: "4 направления" },
          { href: "#solutions-preview", label: "12 схем линий" },
          { href: "#rfq", label: "Запрос КП" }
        ]
      },
      es: {
        lead: "Explore abajo",
        items: [
          { href: "#products-hub", label: "6 Series de Equipos" },
          { href: "#applications", label: "4 Aplicaciones" },
          { href: "#solutions-preview", label: "12 Diagramas" },
          { href: "#rfq", label: "Cotización Directa" }
        ]
      },
      zh: {
        lead: "向下继续浏览",
        items: [
          { href: "#products-hub", label: "六大设备系列" },
          { href: "#applications", label: "四大应用场景" },
          { href: "#solutions-preview", label: "12 套整线工艺" },
          { href: "#rfq", label: "直接获取报价" }
        ]
      }
    }[currentLang] || {
      lead: "Explore below",
      items: [
        { href: "#products-hub", label: "6 Equipment Series" },
        { href: "#applications", label: "4 Applications" },
        { href: "#solutions-preview", label: "12 Plant Flowsheets" },
        { href: "#rfq", label: "Direct RFQ" }
      ]
    };

    bar.innerHTML = `
      <span class="scroll-discovery-lead">
        <span class="scroll-cue-chevron" aria-hidden="true">↓</span>
        <span>${esc(copy.lead)}</span>
      </span>
      <div class="scroll-discovery-links">
        ${copy.items.map((item) => `<a href="${item.href}" class="scroll-jump-pill">${esc(item.label)}</a>`).join("")}
      </div>
    `;
  }

  /* ---- Product Card Template ---- */
  function matchingLayouts(model) {
    return DATA.PLANT_SOLUTIONS.filter(line => line.equipment.some(item => item.id === model.id));
  }

  function layoutLink(line) {
    return `<a href="solutions.html#${line.id}">${esc(loc(line.short))}</a>`;
  }

  function relatedLinks(model, compact = false) {
    const lines = matchingLayouts(model);
    if (!lines.length) return "";
    const shown = compact ? lines.slice(0, 2) : lines;
    const more = lines.length - shown.length;
    return `<div class="related-lines"><strong>${esc(t("related"))}</strong>
      ${shown.map(layoutLink).join("")}
      ${more ? `<button type="button" data-open-modal="${model.id}" aria-label="${esc(t("related"))}">+${more}</button>` : ""}
    </div>`;
  }

  function productCardHTML(series, model) {
    return `
      <article class="product-card">
        <div class="product-media" data-open-modal="${model.id}">
          <span class="image-tag">${esc(t(model.ai ? "render" : "ref"))}</span>
          <img src="${model.image}" alt="${esc(loc(model.name))}" loading="lazy" />
        </div>
        <div class="product-body">
          <h3 class="product-name" data-open-modal="${model.id}">${esc(loc(model.name))}</h3>
          <p class="product-desc">${esc(loc(model.shortDesc))}</p>
          <div class="product-specs-mini">
            <div>
              <span class="spec-kv-label">${esc(t(model.capKey || "labelCapacity"))}</span>
              <span class="spec-kv-val">${esc(loc(model.capacity))}</span>
            </div>
            <div>
              <span class="spec-kv-label">${esc(t(model.feedKey || "labelFeed"))}</span>
              <span class="spec-kv-val">${esc(loc(model.maxFeed))}</span>
            </div>
          </div>
          ${relatedLinks(model, true)}
          <div class="product-actions">
            <button type="button" class="btn btn-outline btn-sm" data-open-modal="${model.id}">${esc(t(model.specTable.length ? "btnViewSpecs" : "specSel"))}</button>
            <button type="button" class="btn btn-primary btn-sm" data-prefill-model="${model.id}">${esc(t("btnQuickQuote"))}</button>
          </div>
        </div>
      </article>
    `;
  }

  /* ---- Home 6-Series Product Hub ---- */
  function renderHomeProducts() {
    const tabsEl = document.getElementById("homeSeriesTabs");
    const bannerEl = document.getElementById("homeSeriesBanner");
    const gridEl = document.getElementById("homeProductGrid");
    if (!tabsEl || !bannerEl || !gridEl) return;

    tabsEl.innerHTML = DATA.PRODUCT_SERIES.map((s, idx) => `
      <button type="button" class="series-tab ${s.id === activeHomeSeries ? "active" : ""}" data-home-series="${s.id}" role="tab">
        <span class="series-tab-num">0${idx + 1}</span>
        <span>${esc(loc(s.name))}</span>
      </button>
    `).join("");

    const series = DATA.PRODUCT_SERIES.find((s) => s.id === activeHomeSeries) || DATA.PRODUCT_SERIES[0];
    const tags = loc(series.tags) || [];
    bannerEl.innerHTML = `
      <div class="series-banner-bar">
        <div>
          <h3 class="series-banner-title">${esc(loc(series.name))} — ${esc(loc(series.tagline))}</h3>
          <p class="series-banner-desc">${esc(loc(series.description))}</p>
        </div>
        <div class="series-tags">
          ${Array.isArray(tags) ? tags.map((tg) => `<span class="tag-chip">${esc(tg)}</span>`).join("") : ""}
        </div>
      </div>
    `;

    gridEl.innerHTML = series.models.map((m) => productCardHTML(series, m)).join("");

    tabsEl.querySelectorAll("[data-home-series]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeHomeSeries = btn.getAttribute("data-home-series");
        renderHomeProducts();
      });
    });
  }

  /* ---- Applications, Solutions, Cases, Services ---- */
  function renderApplications() {
    const grid = document.getElementById("appsGrid");
    if (!grid) return;
    const lineMap = ["granite", "sand", "mineral", "limestone"];
    const jumpLabel = {
      en: "3D View ↑",
      ru: "3D схема ↑",
      es: "Vista 3D ↑",
      zh: "3D 实景演示 ↑"
    }[currentLang] || "3D View ↑";
    grid.innerHTML = DATA.APPLICATIONS.map((app, idx) => {
      const targetLine = lineMap[idx] || "granite";
      return `
      <article class="app-card">
        <span class="app-index">APP / 0${idx + 1}</span>
        <img src="${app.image}" alt="${esc(loc(app.title))}" loading="lazy" />
        <div class="app-card-content">
          <h3 class="app-title"><a href="${app.link}">${esc(loc(app.title))}</a></h3>
          <p class="app-desc">${esc(loc(app.desc))}</p>
          <div class="app-card-actions">
            <a href="${app.link}" class="app-link-arrow">${esc(t("linePick"))} →</a>
            <button type="button" class="app-3d-btn" data-jump-3d="${targetLine}">${esc(jumpLabel)}</button>
          </div>
        </div>
      </article>
      `;
    }).join("");
  }

  function renderSolutionsGrid(containerId, list) {
    const grid = document.getElementById(containerId);
    if (!grid) return;
    const index = document.getElementById("layoutIndex");
    if (index) {
      index.setAttribute("aria-label", t("allLines"));
      index.innerHTML = list.map(layoutLink).join("");
    }
    grid.innerHTML = list.map((sol) => {
      const steps = loc(sol.flowsheet) || [];
      const equipment = sol.equipment.map(item => ({ ...item, model: findModelById(item.id).model }));
      const image = sol.featured.map(id => {
        const { model, variant } = equipment.find(item => item.id === id);
        return `<button type="button" data-open-modal="${id}" aria-label="${esc(variant || loc(model.name))}" data-variant="${esc(variant)}" title="${esc(loc(model.name))}">
          <img src="${model.image}" alt="${esc(loc(model.name))}" loading="lazy" />
          <span>${esc(variant || loc(model.name))}</span>
        </button>`;
      }).join("");
      return `
        <article class="solution-card" id="${sol.id}">
          <div class="solution-media">
            <span class="image-tag">${esc(t("ref"))}</span><span class="solution-cap-badge">${esc(sol.capacity || t("custom"))}</span>
            <div class="process-lineup">${image}</div>
          </div>
          <div class="solution-body">
            <h3 class="solution-title">${esc(loc(sol.title))}</h3>
            <div class="solution-meta">
              <span><strong>${esc(t("labelMaterials"))}:</strong> ${esc(loc(sol.materials))}</span>
              <span><strong>${esc(t("labelFinalSizes"))}:</strong> ${esc(loc(sol.outputSizes))}</span>
            </div>
            <div class="flowsheet-label">${esc(t("labelFlowsheet"))}</div>
            <div class="flowsheet-steps">
              ${steps.map((st, i) => `<span class="flow-step">${esc(st)}</span>${i < steps.length - 1 ? '<span class="flow-arrow">→</span>' : ""}`).join("")}
            </div>
            <div class="flowsheet-label">${esc(t("labelCoreEquip"))}</div>
            <div class="solution-equip-list">
              ${equipment.map(({ id, model, variant, kind }) => `
                <button type="button" class="unit-link" data-open-modal="${id}" data-variant="${esc(variant)}">
                  <img src="${model.image}" alt="" loading="lazy" />
                  <span>${kind ? `<i>${esc(t(kind))}</i> ` : ""}${esc(loc(model.name))}
                    ${variant ? `<b>${esc(variant)}</b>` : ""}
                  </span>
                </button>`).join("")}
            </div>
            <div class="flowsheet-label">${esc(t("processNote"))}</div><p class="solution-note">${esc(loc(sol.note))}</p>
            <div>
              <button type="button" class="btn btn-primary btn-sm" data-prefill-solution="${sol.id}">${esc(t("btnQuoteThisLine"))}</button>
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  function renderCases() {
    const grid = document.getElementById("casesGrid");
    if (!grid) return;
    grid.innerHTML = DATA.CASES.map((c) => `
      <article class="case-card">
        <img src="${c.image}" alt="${esc(loc(c.title))}" class="case-img" loading="lazy" />
        <div class="case-body">
          <div class="case-region">${esc(loc(c.region))}</div>
          <h3 class="case-title">${esc(loc(c.title))}</h3>
          <div class="case-specs">${esc(c.specs)}</div>
          <div class="related-lines">${layoutLink(DATA.PLANT_SOLUTIONS.find(line => line.id === c.line))}</div>
        </div>
      </article>
    `).join("");
  }

  function renderServices() {
    const grid = document.getElementById("serviceGrid");
    if (!grid) return;
    const services = t("services") || [];
    grid.innerHTML = services.map((sv) => `
      <article class="service-card">
        <div class="service-num">${esc(sv.num)}</div>
        <h3 class="service-title">${esc(sv.title)}</h3>
        <p class="service-desc">${esc(sv.desc)}</p>
      </article>
    `).join("");
  }

  /* ---- Products Page (Hongxing-style 6-Series Catalog + Live Search) ---- */
  function renderCatalogFilters() {
    const pills = document.getElementById("catalogFilterPills");
    if (!pills) return;
    const items = [
      `<button type="button" class="filter-pill ${activeCatalogSeries === "all" ? "active" : ""}" data-cat-filter="all">${esc(t("filterAll"))}</button>`
    ].concat(
      DATA.PRODUCT_SERIES.map((s, idx) => `
        <button type="button" class="filter-pill ${activeCatalogSeries === s.id ? "active" : ""}" data-cat-filter="${s.id}">0${idx + 1} · ${esc(loc(s.name))}</button>
      `)
    );
    pills.innerHTML = items.join("");
    const active = pills.querySelector(".active");
    if (active && pills.scrollWidth > pills.clientWidth) {
      const offset = active.getBoundingClientRect().left - pills.getBoundingClientRect().left;
      pills.scrollLeft += offset + (active.offsetWidth - pills.clientWidth) / 2;
    }
    pills.querySelectorAll("[data-cat-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCatalogSeries = btn.getAttribute("data-cat-filter");
        renderCatalogFilters();
        renderCatalog();
        document.getElementById("catalogCountBar").scrollIntoView({block:"start"});
        if (activeCatalogSeries !== "all") {
          history.replaceState(null, "", "#" + activeCatalogSeries);
        } else {
          history.replaceState(null, "", "products.html");
        }
      });
    });
  }

  function normalize(value) {
    return value.normalize("NFKC").toLowerCase().replace(/[×✕х*]/g, "x").replace(/[\s‐‑‒–—_\-]/g, "");
  }

  function renderCatalog() {
    const container = document.getElementById("catalogContainer");
    const countBar = document.getElementById("catalogCountBar");
    if (!container) return;

    const q = normalize(catalogQuery);
    let totalShown = 0;
    const blocks = [];

    DATA.PRODUCT_SERIES.forEach((s, idx) => {
      if (activeCatalogSeries !== "all" && activeCatalogSeries !== s.id) return;
      const filteredModels = s.models.filter((m) => {
        if (!q) return true;
        const fields = [ ...(m.aliases || []), ...Object.values(m.name), ...Object.values(m.shortDesc),
          ...Object.values(m.materials), ...Object.values(s.name),
          ...matchingLayouts(m).flatMap(line => Object.values(line.short)), ...m.specTable.map(row => row[0].startsWith("@") ? t(row[0].slice(1)) : row[0])];
        return fields.some(field => normalize(field).includes(q));
      });

      if (!filteredModels.length) return;
      totalShown += filteredModels.length;
      const tags = loc(s.tags) || [];
      blocks.push(`
        <section class="catalog-series-block" id="${s.id}">
          <div class="series-banner-bar">
            <div>
              <div class="section-eyebrow" style="margin-bottom:6px;">${esc(loc(s.badge))}</div>
              <h2 class="series-banner-title">0${idx + 1} / ${esc(loc(s.name))}</h2>
              <p class="series-banner-desc">${esc(loc(s.description))}</p>
            </div>
            <div class="series-tags">
              ${Array.isArray(tags) ? tags.map((tg) => `<span class="tag-chip">${esc(tg)}</span>`).join("") : ""}
            </div>
          </div>
          <div class="product-grid">
            ${filteredModels.map((m) => productCardHTML(s, m)).join("")}
          </div>
        </section>
      `);
    });

    if (countBar) {
      countBar.textContent = t("showingCount").replace("{count}", String(totalShown));
    }
    container.innerHTML = blocks.length
      ? blocks.join("")
      : `<div style="padding:56px 24px;text-align:center;color:var(--ink-muted);">${esc(t("noResults"))}</div>`;
  }

  /* ---- Technical Spec Modal ---- */
  function openSpecModal(modelId, variant = "") {
    const found = findModelById(modelId);
    const modal = document.getElementById("specModal");
    if (!found || !modal) return;
    const { series, model } = found;
    activeModalModel = model;
    activeVariant = variant;

    document.getElementById("modalSeriesBadge").textContent = loc(series.badge);
    document.getElementById("modalTitle").textContent = loc(model.name);

    const highlights = loc(model.highlights) || [];
    const columns = model.columns || ["modalColModel", "modalColFeed", "modalColOutput", "modalColCap", "modalColPower"];
    const cell = value => value.replace(/@([a-zA-Z]+)/g, (_, key) => t(key));
    const match = normalize(variant || catalogQuery);
    const body = document.getElementById("modalBody");
    body.innerHTML = `
      <div class="modal-top-grid">
        <div class="modal-img-wrap">
          <img src="${model.image}" alt="${esc(loc(model.name))}" />
          <span class="image-tag">${esc(t(model.ai ? "render" : "ref"))}</span>
        </div>
        <div>
          <p style="margin:0 0 14px;font-size:15px;color:var(--ink-primary);font-weight:500;">${esc(loc(model.shortDesc))}</p>
          <div class="product-specs-mini" style="margin-bottom:14px;">
            <div><span class="spec-kv-label">${esc(t(model.capKey || "labelCapacity"))}</span><span class="spec-kv-val">${esc(loc(model.capacity))}</span></div>
            <div><span class="spec-kv-label">${esc(t(model.feedKey || "labelFeed"))}</span><span class="spec-kv-val">${esc(loc(model.maxFeed))}</span></div>
            ${model.power ? `<div><span class="spec-kv-label">${esc(t(model.powerKey || "labelPower"))}</span><span class="spec-kv-val">${esc(loc(model.power))}</span></div>` : ""}
            <div><span class="spec-kv-label">${esc(t("labelMaterials"))}</span><span class="spec-kv-val">${esc(loc(model.materials))}</span></div>
          </div>
          <ul class="modal-highlights" ${highlights.length ? "" : "hidden"}>
            ${highlights.map((h) => `<li>${esc(h)}</li>`).join("")}
          </ul>
        </div>
      </div>
      <div class="flowsheet-label" style="margin-bottom:10px;">${esc(t(model.specTable.length ? "modalSpecsTitle" : "specSel"))}</div>
      <p class="spec-disclaimer">${esc(t(model.specTable.length ? "specNote" : "sizingNote"))}
        ${model.source ? `<a href="${esc(model.source)}" target="_blank" rel="noopener noreferrer">${esc(t("sourceRef"))} ↗</a>` : ""}
      </p>
      ${model.aliases ? `<p class="spec-disclaimer">${esc(t("otherVariants"))} · ${esc(model.aliases.join(" / "))}</p>` : ""}
      ${relatedLinks(model)}
      <div class="spec-table-wrap" ${model.specTable.length ? "" : "hidden"}>
        <table class="spec-table">
          <thead>
            <tr>
              ${columns.map(key => `<th scope="col">${esc(t(key))}</th>`).join("")}
            </tr>
          </thead>
          <tbody>
            ${model.specTable.map((row) => `<tr class="${match && normalize(row[0]).includes(match) ? "model-hit" : ""}">${row.map((c) => `<td>${esc(cell(c))}</td>`).join("")}</tr>`).join("")}
          </tbody>
        </table>
      </div>
    `;

    const waText = encodeURIComponent(`Hello DIANZAN Machinery, I am interested in ${variant || loc(model.name)}. Please send factory quote & technical catalog.`);
    const waBtn = document.getElementById("modalWaBtn");
    if (waBtn) waBtn.href = `${DATA.SITE_CONFIG.whatsappUrl}?text=${waText}`;

    const quoteBtn = document.getElementById("modalQuoteBtn");
    if (quoteBtn) {
      quoteBtn.onclick = () => {
        closeSpecModal();
        prefillAndScrollToRfq(model.id, variant);
      };
    }

    body.scrollTop = 0;
    modal.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeSpecModal() {
    const modal = document.getElementById("specModal");
    if (!modal) return;
    modal.classList.remove("open");
    document.body.style.overflow = "";
  }

  /* ---- Prefill & Smart Plant Configurator ---- */
  const field = key => document.getElementById("rfq" + key);
  let chosenId = "";
  let automatic = {};

  function clearPreview() {
    field("ResultBox")?.classList.remove("show");
    if (field("PreviewText")) field("PreviewText").textContent = "";
    const directStatus = field("DirectStatus");
    if (directStatus) {
      directStatus.hidden = true;
      directStatus.textContent = "";
      directStatus.classList.remove("is-sending", "is-ok", "is-error");
    }
    for (const key of ["WaBtn", "EmailBtn"]) field(key)?.removeAttribute("href");
  }

  function renderContactsAndForm() {
    const { email, whatsappUrl, whatsappDisplay } = DATA.SITE_CONFIG;
    for (const link of document.querySelectorAll('a[href^="mailto:"],a[href^="https://wa.me/"]')) {
      if (["rfqWaBtn", "rfqEmailBtn", "modalWaBtn"].includes(link.id)) continue;
      const mail = link.protocol === "mailto:";
      link.href = mail ? "mailto:" + email : whatsappUrl;
      if (mail) link.textContent = (link.closest("footer") ? "Email: " : "") + email;
      else if (/\d/.test(link.textContent)) {
        const prefix = link.closest("footer") ? "WhatsApp: " : link.closest(".top-bar") ? "WA: " : "";
        link.textContent = prefix + whatsappDisplay;
      }
    }
    if (!field("Form")) return;
    for (const [key, options] of [["Material", DATA.materials], ["PlantType", DATA.plantTypes]]) {
      const select = field(key);
      const saved = select.value;
      select.replaceChildren(new Option(t("choose"), ""),
        ...Object.entries(options).map(([id, name]) => new Option(loc(name), id)));
      select.value = saved;
    }
    for (const key of ["FeedSize", "Capacity", "Country", "Name", "Contact", "Output", "Notes"]) {
      const hints = { FeedSize: "0–500 mm", Capacity: "150 TPH / 200 TPD", Output: t("hintOutput"), Notes: t("hintNotes") };
      field(key).placeholder = hints[key] || t("form" + key);
    }
    if (chosenId) fillSelection(chosenId, true);
    clearPreview();
  }

  // Keep free text and contact details separate from generated selections.
  function fillSelection(id, translating = false) {
    const line = DATA.PLANT_SOLUTIONS.find(s => s.id === id);
    const model = findModelById(id)?.model;
    if (!line && !model) return;
    const next = {
      Selected: loc(line ? line.title : model.name),
      Material: line?.materialKey || "",
      PlantType: line?.plantKey || "single",
      Capacity: line?.capacity || "",
      Output: line ? loc(line.outputSizes) : ""
    };
    for (const [key, value] of Object.entries(next)) {
      if (!translating || field(key).value === automatic[key]) field(key).value = value;
    }
    automatic = next;
    chosenId = id;
    clearPreview();
  }

  function prefillAndScrollToRfq(id, variant = "") {
    const item = findModelById(id)?.model;
    const exact = item?.specTable.find(row => !row[0].startsWith("@") && normalize(row[0].split(" @")[0]) === normalize(variant || catalogQuery))?.[0].split(" @")[0];
    if (!field("Form")) {
      window.location.href = "index.html?item=" + encodeURIComponent(id) + (exact ? "&variant=" + encodeURIComponent(exact) : "") + "#rfq";
      return;
    }
    fillSelection(id);
    if (exact) field("Selected").value = exact;
    document.getElementById("rfq").scrollIntoView({ behavior: "smooth" });
  }

  function initRfqForm() {
    const form = field("Form");
    if (!form) return;
    const params = new URLSearchParams(window.location.search);
    if (params.has("item")) {
      const id = params.get("item");
      fillSelection(id);
      const variant = params.get("variant");
      if (findModelById(id)?.model.specTable.some(row => !row[0].startsWith("@") && row[0].split(" @")[0] === variant)) {
        field("Selected").value = variant;
      }
    }
    else if (params.has("model")) {
      field("Selected").value = params.get("model");
      field("Capacity").value = params.get("cap") || "";
      field("PlantType").value = "single";
    }
    form.addEventListener("input", clearPreview);
    form.addEventListener("change", clearPreview);
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const material = DATA.materials[field("Material").value].en;
      const capacity = document.getElementById("rfqCapacity").value.trim();
      const feedSize = document.getElementById("rfqFeedSize").value.trim() || "-";
      const output = document.getElementById("rfqOutput").value.trim() || "-";
      const plantType = DATA.plantTypes[field("PlantType").value].en;
      const country = document.getElementById("rfqCountry").value.trim();
      const name = document.getElementById("rfqName").value.trim() || "-";
      const contact = document.getElementById("rfqContact").value.trim();
      const notes = document.getElementById("rfqNotes").value.trim() || "-";

      const summary = [
        "=== DIANZAN MACHINERY RFQ ===",
        `Plant Type: ${plantType}`,
        `Raw Material: ${material}`,
        `Target Capacity: ${capacity}`,
        `Max Feed Size: ${feedSize}`,
        `Output Sizes: ${output}`,
        `Project Country: ${country}`,
        `Name / Company: ${name}`,
        `Contact: ${contact}`,
        `Reference: ${field("Selected").value.trim() || "-"}`,
        `Notes: ${notes}`
      ].join("\n");

      const resultBox = document.getElementById("rfqResultBox");
      const preview = document.getElementById("rfqPreviewText");
      const waBtn = document.getElementById("rfqWaBtn");
      const emailBtn = document.getElementById("rfqEmailBtn");
      const copyBtn = document.getElementById("rfqCopyBtn");
      const directStatus = document.getElementById("rfqDirectStatus");

      preview.textContent = summary;
      waBtn.href = `${DATA.SITE_CONFIG.whatsappUrl}?text=${encodeURIComponent(summary)}`;
      emailBtn.href = `mailto:${DATA.SITE_CONFIG.email}?subject=${encodeURIComponent("Equipment RFQ - " + capacity + " " + material)}&body=${encodeURIComponent(summary)}`;
      resultBox.classList.add("show");
      resultBox.scrollIntoView({ block: "nearest" });

      copyBtn.onclick = () => {
        if (navigator.clipboard) {
          navigator.clipboard.writeText(summary).then(() => {
            copyBtn.textContent = t("rfqCopied");
            setTimeout(() => { copyBtn.textContent = t("rfqCopy"); }, 2200);
          });
        }
      };

      const formCfg = window.DZ_MACHINERY_FORM_CONFIG || {};
      const hasWeb3Key =
        typeof formCfg.web3formsAccessKey === "string" &&
        formCfg.web3formsAccessKey.trim().length > 0 &&
        typeof window.dzMachinerySubmitRfq === "function";

      if (hasWeb3Key) {
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) submitBtn.disabled = true;
        if (directStatus) {
          directStatus.hidden = false;
          directStatus.className = "rfq-direct-status is-sending";
          directStatus.textContent = t("rfqDirectSending");
        }
        window
          .dzMachinerySubmitRfq({
            subject: `Equipment RFQ - ${capacity} ${material}`,
            equipment: field("Selected").value.trim() || plantType,
            plant_type: plantType,
            material,
            capacity,
            feed_size: feedSize,
            output_sizes: output,
            country,
            name,
            contact,
            notes,
            page_url: window.location.href.split("#")[0],
            pageType: PAGE,
            channel: "web3forms",
            message: summary
          })
          .then(() => {
            if (directStatus) {
              directStatus.hidden = false;
              directStatus.className = "rfq-direct-status is-ok";
              directStatus.textContent = t("rfqDirectSent");
            }
          })
          .catch(() => {
            if (directStatus) {
              directStatus.hidden = false;
              directStatus.className = "rfq-direct-status is-error";
              directStatus.textContent = t("rfqDirectFallback");
            }
          })
          .finally(() => {
            if (submitBtn) submitBtn.disabled = false;
          });
      } else if (directStatus) {
        directStatus.hidden = true;
        directStatus.textContent = "";
        directStatus.className = "rfq-direct-status";
      }
    });
  }

  /* ---- Global Event Delegation & Init ---- */
  function bindEvents() {
    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", () => setLang(btn.getAttribute("data-lang")));
    });

    document.addEventListener("click", (e) => {
      document.querySelectorAll(".lang-dropdown[open]").forEach((dd) => {
        if (!dd.contains(e.target)) dd.removeAttribute("open");
      });
    });

    const header = document.getElementById("siteHeader");
    window.addEventListener("scroll", () => {
      if (header) header.classList.toggle("scrolled", window.scrollY > 24);
    }, { passive: true });

    const mobileOpen = document.getElementById("mobileMenuOpen");
    const mobileClose = document.getElementById("mobileMenuClose");
    const mobileDrawer = document.getElementById("mobileDrawer");
    if (mobileOpen && mobileDrawer) {
      mobileOpen.addEventListener("click", () => mobileDrawer.classList.add("open"));
      mobileClose?.addEventListener("click", () => mobileDrawer.classList.remove("open"));
      mobileDrawer.querySelectorAll("a").forEach((a) => {
        a.addEventListener("click", () => mobileDrawer.classList.remove("open"));
      });
    }

    const backTop = document.getElementById("backToTopBtn");
    if (backTop) backTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

    document.addEventListener("click", (e) => {
      if (e.target.closest("#specModal .related-lines a")) closeSpecModal();
      const modalTrigger = e.target.closest("[data-open-modal]");
      if (modalTrigger) {
        openSpecModal(modalTrigger.dataset.openModal, modalTrigger.dataset.variant);
        return;
      }
      const prefillModel = e.target.closest("[data-prefill-model]");
      if (prefillModel) {
        prefillAndScrollToRfq(prefillModel.dataset.prefillModel);
        return;
      }
      const prefillSol = e.target.closest("[data-prefill-solution]");
      if (prefillSol) {
        prefillAndScrollToRfq(prefillSol.dataset.prefillSolution);
        return;
      }
      const jump3d = e.target.closest("[data-jump-3d]");
      if (jump3d && window.DIANZAN_SIM) {
        window.DIANZAN_SIM.loadLine(jump3d.getAttribute("data-jump-3d"));
      }
    });

    const modal = document.getElementById("specModal");
    const modalClose = document.getElementById("modalCloseBtn");
    if (modalClose) modalClose.addEventListener("click", closeSpecModal);
    if (modal) {
      modal.addEventListener("click", (e) => {
        if (e.target === modal) closeSpecModal();
      });
    }
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeSpecModal();
    });

    const searchInput = document.getElementById("catalogSearchInput");
    if (searchInput) {
      searchInput.addEventListener("input", () => {
        catalogQuery = searchInput.value;
        renderCatalog();
        const counter = document.getElementById("catalogCountBar");
        const toolbar = searchInput.closest(".catalog-toolbar-wrap");
        if (counter.getBoundingClientRect().top < toolbar.getBoundingClientRect().bottom) {
          counter.scrollIntoView({block: "start", behavior: "instant"});
        }
      });
    }

    if (PAGE === "products") window.addEventListener("hashchange", () => {
      const id = window.location.hash.slice(1);
      activeCatalogSeries = DATA.PRODUCT_SERIES.some(s => s.id === id) ? id : "all";
      if (searchInput) searchInput.value = catalogQuery = "";
      renderCatalogFilters();
      renderCatalog();
      document.getElementById(id)?.scrollIntoView();
    });
    if (PAGE === "products" && window.location.hash) {
      const hashId = window.location.hash.replace("#", "");
      if (DATA.PRODUCT_SERIES.some((s) => s.id === hashId)) {
        activeCatalogSeries = hashId;
      }
    }
  }

  function prefillCustomLine(payload) {
    const form = document.getElementById("rfqForm");
    if (!form) return;
    if (payload.capacity && document.getElementById("rfqCapacity")) {
      document.getElementById("rfqCapacity").value = payload.capacity;
    }
    if (payload.materialKey && document.getElementById("rfqMaterial")) {
      const sel = document.getElementById("rfqMaterial");
      if (Array.from(sel.options).some((o) => o.value === payload.materialKey)) {
        sel.value = payload.materialKey;
      }
    }
    if (payload.plantTypeKey && document.getElementById("rfqPlantType")) {
      const sel = document.getElementById("rfqPlantType");
      if (Array.from(sel.options).some((o) => o.value === payload.plantTypeKey)) {
        sel.value = payload.plantTypeKey;
      }
    }
    if (payload.selectedSummary && document.getElementById("rfqSelected")) {
      document.getElementById("rfqSelected").value = payload.selectedSummary;
    }
    if (payload.notes && document.getElementById("rfqNotes")) {
      document.getElementById("rfqNotes").value = payload.notes;
    }
    const resBox = document.getElementById("rfqResultBox");
    if (resBox) resBox.classList.remove("show");
    const rfqSec = document.getElementById("rfq");
    if (rfqSec) {
      rfqSec.scrollIntoView({ behavior: "smooth" });
      form.classList.add("rfq-pulse-highlight");
      setTimeout(() => form.classList.remove("rfq-pulse-highlight"), 1400);
    }
  }

  function initScrollEnhancements() {
    const bar = document.getElementById("scrollProgressBar");
    let progressRaf = null;
    if (bar) {
      const syncProgress = () => {
        progressRaf = null;
        const doc = document.documentElement;
        const maxScroll = Math.max(1, doc.scrollHeight - window.innerHeight);
        const ratio = Math.min(1, Math.max(0, window.scrollY / maxScroll));
        bar.style.transform = `scaleX(${ratio.toFixed(4)})`;
      };
      window.addEventListener("scroll", () => {
        if (!progressRaf) progressRaf = requestAnimationFrame(syncProgress);
      }, { passive: true });
      syncProgress();
    }

    const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reducedMotion || typeof IntersectionObserver === "undefined") return;

    const revealEls = document.querySelectorAll(".reveal-block");
    if (revealEls.length) {
      document.documentElement.classList.add("js-reveal");
      const revObs = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revObs.unobserve(entry.target);
          }
        });
      }, { threshold: 0.05, rootMargin: "0px 0px -24px 0px" });

      revealEls.forEach((el) => {
        const rect = el.getBoundingClientRect();
        if (rect.top < window.innerHeight * 0.95) {
          el.classList.add("is-visible");
        } else {
          revObs.observe(el);
        }
      });
    }

    // One-time subtle KPI count-up
    const kpiStrip = document.getElementById("kpiStrip");
    if (kpiStrip) {
      let animated = false;
      const animateValue = (el) => {
        const raw = el.getAttribute("data-kpi-val") || el.textContent || "";
        const rangeMatch = raw.match(/^(\d+)([–-])(\d+)$/);
        const singleMatch = raw.match(/^(\d+)$/);
        if (!rangeMatch && !singleMatch) return;
        const startTime = performance.now();
        const duration = 680;
        const step = (now) => {
          const tNorm = Math.min(1, (now - startTime) / duration);
          const eased = 1 - Math.pow(1 - tNorm, 3);
          if (rangeMatch) {
            const a = Math.round(Number(rangeMatch[1]) * eased);
            const b = Math.round(Number(rangeMatch[3]) * eased);
            el.textContent = `${a}${rangeMatch[2]}${b}`;
          } else {
            el.textContent = String(Math.max(1, Math.round(Number(singleMatch[1]) * eased)));
          }
          if (tNorm < 1) requestAnimationFrame(step);
          else el.textContent = raw;
        };
        requestAnimationFrame(step);
      };

      const kpiObs = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting && !animated) {
            animated = true;
            kpiStrip.querySelectorAll("[data-kpi-val]").forEach(animateValue);
            kpiObs.disconnect();
          }
        });
      }, { threshold: 0.25 });
      kpiObs.observe(kpiStrip);
    }
  }

  window.DIANZAN_APP = {
    getLang: () => currentLang,
    openSpecModal: (id, variant) => openSpecModal(id, variant || ""),
    prefillCustomLine
  };

  bindEvents();
  setLang(currentLang);
  startHeroCarousel();
  initRfqForm();
  initScrollEnhancements();
})();
