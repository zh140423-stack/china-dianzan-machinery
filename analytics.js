/* ==========================================================================
   DIANZAN Machinery — Privacy-Safe Analytics & Conversion Tracking
   - Independent analytics module for dianzanmachinery.com ONLY.
   - Stays safely dormant (0 network calls, 0 console errors) until you set
     your dedicated Machinery GA4 Measurement ID (ga4Id) or Yandex ID (ymId).
   - Strictly strips/blocks buyer PII (emails, phones, names, notes, queries).
   ========================================================================== */

(function () {
  "use strict";

  const CONFIG = Object.assign(
    {
      // Dedicated DIANZAN Machinery GA4 Measurement ID:
      ga4Id: "G-EFTCPHZ6TN",
      // Dedicated DIANZAN Machinery Yandex Metrica Counter ID (Webvisor OFF):
      ymId: 116433891
    },
    window.DZ_MACHINERY_ANALYTICS_CONFIG || {}
  );

  const ATTR_KEY = "dz_machinery_attr_v1";
  const PII_BLOCKLIST = new Set([
    "email",
    "phone",
    "tel",
    "whatsapp",
    "contact",
    "name",
    "company",
    "notes",
    "message",
    "body",
    "href",
    "url",
    "full_url",
    "query",
    "search"
  ]);

  function sanitizeParams(raw) {
    const clean = {};
    if (!raw || typeof raw !== "object") return clean;
    for (const [k, v] of Object.entries(raw)) {
      const key = String(k).toLowerCase().trim();
      if (!key || PII_BLOCKLIST.has(key)) continue;
      if (v === undefined || v === null || v === "") continue;
      if (typeof v === "boolean" || typeof v === "number") {
        clean[key] = v;
        continue;
      }
      const str = String(v).trim();
      if (/@/.test(str) || /\?\S+=/.test(str) || /\+\d{6,}/.test(str)) continue;
      clean[key] = str.slice(0, 80);
    }
    return clean;
  }

  function classifyChannel(utmSource, utmMedium, refHost) {
    const src = (utmSource || "").toLowerCase();
    const med = (utmMedium || "").toLowerCase();
    const ref = (refHost || "").toLowerCase();

    if (src.includes("whatsapp") || med.includes("whatsapp") || ref.includes("wa.me") || ref.includes("whatsapp")) {
      return "whatsapp";
    }
    if (src.includes("zalo") || med.includes("zalo") || ref.includes("zalo.")) {
      return "zalo";
    }
    if (src.includes("telegram") || med.includes("telegram") || ref.includes("t.me") || ref.includes("telegram")) {
      return "telegram";
    }
    if (src.includes("directory") || med.includes("directory") || src.includes("b2b_dir") || med === "listing") {
      return "directory";
    }
    if (src.includes("email") || med.includes("email") || med === "edm" || src.includes("mail")) {
      return "email";
    }
    if (src.includes("facebook") || src === "fb" || ref.includes("facebook.") || ref.includes("fb.com")) {
      return "social_facebook";
    }
    if (src.includes("youtube") || src === "yt" || ref.includes("youtube.") || ref.includes("youtu.be")) {
      return "social_youtube";
    }
    if (src.includes("linkedin") || ref.includes("linkedin.")) {
      return "social_linkedin";
    }
    if (src.includes("tiktok") || ref.includes("tiktok.")) {
      return "social_tiktok";
    }
    if (ref.includes("google.") || src === "google") {
      return med.includes("cpc") || med.includes("ads") ? "google_ads" : "organic_google";
    }
    if (ref.includes("bing.") || src === "bing") {
      return med.includes("cpc") || med.includes("ads") ? "bing_ads" : "organic_bing";
    }
    if (ref.includes("yandex.") || src === "yandex") {
      return med.includes("cpc") || med.includes("direct") ? "yandex_ads" : "organic_yandex";
    }
    if (ref.includes("chatgpt.") || ref.includes("perplexity.") || ref.includes("claude.")) {
      return "ai_search";
    }
    if (!ref || ref === location.hostname.toLowerCase()) {
      return utmSource ? `campaign_${src.replace(/[^a-z0-9_-]/g, "")}` : "direct";
    }
    return "referral";
  }

  function captureAttribution() {
    let existing = null;
    try {
      const saved = sessionStorage.getItem(ATTR_KEY);
      if (saved) existing = JSON.parse(saved);
    } catch (_) {
      existing = null;
    }

    const params = new URLSearchParams(window.location.search || "");
    const utmSource = params.get("utm_source") || "";
    const utmMedium = params.get("utm_medium") || "";
    const utmCampaign = params.get("utm_campaign") || "";
    const utmContent = params.get("utm_content") || "";

    let refHost = "";
    if (document.referrer) {
      try {
        refHost = new URL(document.referrer).hostname.toLowerCase();
      } catch (_) {
        refHost = "";
      }
    }

    const hasIncoming = Boolean(
      utmSource || utmMedium || utmCampaign || (refHost && refHost !== location.hostname.toLowerCase())
    );
    if (!existing || hasIncoming) {
      const next = sanitizeParams({
        source_channel: classifyChannel(utmSource, utmMedium, refHost),
        utm_source: utmSource || undefined,
        utm_medium: utmMedium || undefined,
        utm_campaign: utmCampaign || undefined,
        utm_content: utmContent || undefined,
        ref_host: refHost && refHost !== location.hostname.toLowerCase() ? refHost : undefined,
        landing_path: location.pathname
      });
      try {
        sessionStorage.setItem(ATTR_KEY, JSON.stringify(next));
      } catch (_) {
        // Ignore restricted storage
      }
      return next;
    }
    return existing;
  }

  const ga4Id = typeof CONFIG.ga4Id === "string" ? CONFIG.ga4Id.trim() : "";
  const ymId = Number(CONFIG.ymId) || 0;

  if (ga4Id && /^G-[A-Z0-9]+$/i.test(ga4Id)) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
    window.gtag("js", new Date());
    window.gtag("config", ga4Id, {
      send_page_view: false,
      anonymize_ip: true,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    const s = document.createElement("script");
    s.async = true;
    s.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(ga4Id)}`;
    document.head.appendChild(s);
  }

  if (ymId > 0 && Number.isFinite(ymId)) {
    window.ym =
      window.ym ||
      function () {
        (window.ym.a = window.ym.a || []).push(arguments);
      };
    window.ym.l = Number(new Date());
    const s = document.createElement("script");
    s.async = true;
    s.src = "https://mc.yandex.ru/metrika/tag.js";
    document.head.appendChild(s);
    window.ym(ymId, "init", {
      clickmap: true,
      trackLinks: false,
      accurateTrackBounce: true,
      webvisor: false
    });
  }

  function track(eventName, extra) {
    const attr = captureAttribution();
    const payload = Object.assign(
      {
        page_path: location.pathname,
        page_lang: document.documentElement.lang || "en"
      },
      attr,
      sanitizeParams(extra)
    );

    if (ga4Id && typeof window.gtag === "function") {
      window.gtag("event", eventName, payload);
    }
    if (ymId > 0 && typeof window.ym === "function") {
      window.ym(ymId, "reachGoal", eventName, payload);
    }
  }

  window.dzMachineryTrack = track;
  window.dzMachineryGetAttribution = captureAttribution;

  window.DZ_MACHINERY_FORM_CONFIG = Object.assign(
    {
      web3formsEndpoint: "https://api.web3forms.com/submit",
      web3formsAccessKey: "3629f83d-63a4-4190-9717-d94a12e46432"
    },
    window.DZ_MACHINERY_FORM_CONFIG || {}
  );

  window.dzMachinerySubmitRfq = async function (payload) {
    const cfg = window.DZ_MACHINERY_FORM_CONFIG || {};
    const accessKey =
      typeof cfg.web3formsAccessKey === "string" ? cfg.web3formsAccessKey.trim() : "";
    if (!accessKey) {
      throw new Error("Web3Forms access key is not configured.");
    }

    const endpoint =
      typeof cfg.web3formsEndpoint === "string" && cfg.web3formsEndpoint.trim()
        ? cfg.web3formsEndpoint.trim()
        : "https://api.web3forms.com/submit";

    const data = payload && typeof payload === "object" ? payload : {};
    const pageType =
      data.pageType ||
      data.page_type ||
      document.documentElement.getAttribute("data-page") ||
      "seo_landing";

    const body = {
      access_key: accessKey,
      subject:
        data.subject ||
        `DIANZAN Machinery RFQ — ${data.equipment || data.item || "Equipment Inquiry"}`,
      from_name: "DIANZAN Machinery Website"
    };

    const fields = [
      "equipment",
      "plant_type",
      "material",
      "capacity",
      "feed_size",
      "output_sizes",
      "country",
      "name",
      "contact",
      "notes",
      "page_url",
      "channel",
      "message"
    ];
    for (let i = 0; i < fields.length; i += 1) {
      const k = fields[i];
      if (data[k] !== undefined && data[k] !== null && String(data[k]).trim() !== "") {
        body[k] = String(data[k]).trim();
      }
    }
    body.page_type = String(pageType);

    const attr = captureAttribution();
    body.source_channel = attr.source_channel || "direct";
    body.utm_source = attr.utm_source || "none";
    body.utm_medium = attr.utm_medium || "none";
    body.utm_campaign = attr.utm_campaign || "none";
    body.utm_content = attr.utm_content || "none";
    body.landing_path = attr.landing_path || location.pathname;
    body.ref_host = attr.ref_host || "direct";
    body.submitted_from_path = location.pathname;

    const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
    const timeoutId = controller
      ? window.setTimeout(function () {
          controller.abort();
        }, 15000)
      : null;

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json"
        },
        body: JSON.stringify(body),
        signal: controller ? controller.signal : undefined
      });

      let json = null;
      try {
        json = await res.json();
      } catch (_) {
        json = null;
      }

      if (!res.ok || !json || json.success !== true) {
        const msg = (json && json.message) || `Submission failed (HTTP ${res.status})`;
        throw new Error(msg);
      }

      track("rfq_direct_submit", {
        channel: "web3forms",
        page_type: pageType
      });

      return json;
    } finally {
      if (timeoutId !== null) {
        window.clearTimeout(timeoutId);
      }
    }
  };

  document.addEventListener("DOMContentLoaded", function () {
    track("page_view", {
      page_type: document.documentElement.getAttribute("data-page") || "seo_landing"
    });

    document.addEventListener("click", function (ev) {
      const target = ev.target && ev.target.closest ? ev.target.closest("a, button") : null;
      if (!target) return;

      const href = target.getAttribute("href") || "";
      if (href.includes("wa.me") || href.includes("whatsapp.com")) {
        const eventName = target.id === "rfqWaBtn" ? "rfq_whatsapp_send" : "contact_click";
        track(eventName, { channel: "whatsapp", element_id: target.id || "link" });
        return;
      }
      if (href.includes("t.me/")) {
        track("contact_click", { channel: "telegram", element_id: target.id || "link" });
        return;
      }
      if (/\.pdf(\?|#|$)/i.test(href)) {
        const fileName = href.split("?")[0].split("#")[0].split("/").pop();
        track("brochure_pdf_download", { brochure: fileName });
        return;
      }
      if (href.startsWith("mailto:")) {
        const eventName = target.id === "rfqEmailBtn" ? "rfq_email_send" : "contact_click";
        track(eventName, { channel: "email", element_id: target.id || "link" });
        return;
      }
      if (target.id === "rfqCopyBtn") {
        track("rfq_copy", { channel: "copy" });
      }
    });

    const rfqForm = document.getElementById("rfqForm");
    if (rfqForm) {
      rfqForm.addEventListener("submit", function () {
        track("rfq_preview", { channel: "form" });
      });
    }
  });
})();
