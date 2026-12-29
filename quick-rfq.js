/* ==========================================================================
   DIANZAN Machinery — Inline Quick RFQ Form Handler
   - Standalone, zero external dependencies.
   - Binds .quick-rfq-form across equipment, solution, language hub, and catalog pages.
   - Supports direct online Web3Forms submission (via window.dzMachinerySubmitRfq)
     plus instant zero-lost-lead WhatsApp, Email, and Clipboard Copy actions.
   ========================================================================== */

(function () {
  "use strict";

  const WA_NUMBER = "8615838088899";
  const SALES_EMAIL = "sales@dianzanmachinery.com";

  window.DZ_MACHINERY_FORM_CONFIG = Object.assign(
    {
      web3formsEndpoint: "https://api.web3forms.com/submit",
      web3formsAccessKey: ""
    },
    window.DZ_MACHINERY_FORM_CONFIG || {}
  );

  const I18N = {
    en: {
      needContact: "Please enter your Email or WhatsApp so our engineering team can reply.",
      sendingBtn: "Sending...",
      sendingStatus: "Sending your enquiry directly to sales@dianzanmachinery.com...",
      directSent: "Enquiry sent directly to sales@dianzanmachinery.com. Our engineering team will review your parameters and reply soon.",
      directFailed: "Online delivery could not be completed right now. Please click WhatsApp, Email, or Copy RFQ beside this button so your enquiry is sent immediately.",
      waOpened: "WhatsApp inquiry opened. If it did not open automatically, click again or use Email / Copy.",
      emailOpened: "Email draft opened in your mail client. You can also copy the RFQ summary below.",
      copied: "Copied! Paste this RFQ summary into WhatsApp, Email, or WeChat.",
      copyFailed: "Could not access clipboard automatically. Please select and copy manually.",
      copiedBtn: "Copied!",
      header: "DIANZAN Machinery — Engineering RFQ",
      item: "Equipment / Plant",
      material: "Raw Material",
      capacity: "Target Capacity",
      country: "Country / Port",
      contact: "Buyer Contact",
      notes: "Notes",
      page: "Source Page",
      subjectPrefix: "RFQ Inquiry"
    },
    ru: {
      needContact: "Укажите ваш Email или WhatsApp, чтобы инженеры могли отправить расчёт.",
      sendingBtn: "Отправка...",
      sendingStatus: "Отправляем заявку напрямую на sales@dianzanmachinery.com...",
      directSent: "Заявка успешно отправлена на sales@dianzanmachinery.com. Наши инженеры изучат параметры и свяжутся с вами.",
      directFailed: "Не удалось выполнить прямую отправку. Нажмите WhatsApp, Email или Копировать рядом, чтобы сразу отправить готовую заявку.",
      waOpened: "Окно WhatsApp открыто. Если переход не сработал, нажмите ещё раз или используйте Email / Копировать.",
      emailOpened: "Черновик письма открыт в почтовом клиенте. Вы также можете скопировать текст заявки.",
      copied: "Скопировано! Вставьте заявку в WhatsApp, Email или WeChat.",
      copyFailed: "Не удалось скопировать автоматически. Пожалуйста, отправьте через WhatsApp или Email.",
      copiedBtn: "Скопировано!",
      header: "DIANZAN Machinery — Инженерный запрос (RFQ)",
      item: "Оборудование / Линия",
      material: "Сырьё / Материал",
      capacity: "Производительность",
      country: "Страна / Порт",
      contact: "Контакт заказчика",
      notes: "Примечания",
      page: "Страница",
      subjectPrefix: "Запрос КП"
    },
    es: {
      needContact: "Ingrese su Email o WhatsApp para que nuestro equipo de ingeniería responda.",
      sendingBtn: "Enviando...",
      sendingStatus: "Enviando su solicitud directamente a sales@dianzanmachinery.com...",
      directSent: "Solicitud enviada directamente a sales@dianzanmachinery.com. Nuestro equipo de ingeniería revisará su proyecto y responderá pronto.",
      directFailed: "No se pudo completar el envío en línea. Haga clic en WhatsApp, Email o Copiar RFQ al lado para enviar su solicitud de inmediato.",
      waOpened: "Se abrió WhatsApp. Si no se abrió automáticamente, haga clic de nuevo o use Email / Copiar.",
      emailOpened: "Borrador de correo abierto. También puede copiar el resumen de cotización.",
      copied: "¡Copiado! Pegue este resumen en WhatsApp, Email o WeChat.",
      copyFailed: "No se pudo copiar automáticamente. Por favor use WhatsApp o Email.",
      copiedBtn: "¡Copiado!",
      header: "DIANZAN Machinery — Solicitud de Cotización (RFQ)",
      item: "Equipo / Planta",
      material: "Material",
      capacity: "Capacidad Objetivo",
      country: "País / Puerto",
      contact: "Contacto",
      notes: "Notas",
      page: "Página",
      subjectPrefix: "Cotización"
    },
    id: {
      needContact: "Masukkan Email atau WhatsApp Anda agar tim teknik kami dapat membalas.",
      sendingBtn: "Mengirim...",
      sendingStatus: "Mengirim permintaan langsung ke sales@dianzanmachinery.com...",
      directSent: "Permintaan berhasil dikirim ke sales@dianzanmachinery.com. Tim teknik kami akan meninjau parameter proyek Anda dan segera menghubungi Anda.",
      directFailed: "Pengiriman online belum dapat diselesaikan saat ini. Silakan klik WhatsApp, Email, atau Salin RFQ di samping agar permintaan segera terkirim.",
      waOpened: "WhatsApp dibuka. Jika tidak terbuka otomatis, klik lagi atau gunakan Email / Salin RFQ.",
      emailOpened: "Draf email dibuka di aplikasi email Anda. Anda juga dapat menyalin ringkasan RFQ.",
      copied: "Tersalin! Tempelkan ringkasan RFQ ini ke WhatsApp, Email, atau WeChat.",
      copyFailed: "Tidak dapat menyalin otomatis. Silakan gunakan tombol WhatsApp atau Email.",
      copiedBtn: "Tersalin!",
      header: "DIANZAN Machinery — Permintaan Penawaran Teknik (RFQ)",
      item: "Mesin / Pabrik",
      material: "Material Baku",
      capacity: "Target Kapasitas",
      country: "Negara / Pelabuhan",
      contact: "Kontak Pembeli",
      notes: "Catatan",
      page: "Halaman Sumber",
      subjectPrefix: "Permintaan Penawaran"
    },
    ar: {
      needContact: "يرجى إدخال البريد الإلكتروني أو رقم واتساب ليتمكن فريقنا الهندسي من الرد عليكم.",
      sendingBtn: "جارٍ الإرسال...",
      sendingStatus: "جارٍ إرسال طلبكم مباشرة إلى sales@dianzanmachinery.com...",
      directSent: "تم إرسال الطلب مباشرة إلى sales@dianzanmachinery.com. سيراجع فريقنا الهندسي مواصفات مشروعكم ويتواصل معكم قريباً.",
      directFailed: "تعذّر الإرسال الإلكتروني المباشر حالياً. يرجى الضغط على واتساب أو البريد الإلكتروني أو نسخ الطلب بجانب هذا الزر لإرسال طلبكم فوراً.",
      waOpened: "تم فتح واتساب. إذا لم يفتح تلقائياً، اضغط مرة أخرى أو استخدم البريد الإلكتروني أو النسخ.",
      emailOpened: "تم فتح مسودة البريد الإلكتروني. يمكنك أيضاً نسخ ملخص الطلب أدناه.",
      copied: "تم النسخ! الصق ملخص الطلب في واتساب أو البريد الإلكتروني أو ويتشات.",
      copyFailed: "تعذّر النسخ التلقائي. يرجى استخدام زر واتساب أو البريد الإلكتروني.",
      copiedBtn: "تم النسخ!",
      header: "DIANZAN Machinery — طلب عرض فني وسعر (RFQ)",
      item: "المعدة / المصنع",
      material: "المادة الخام",
      capacity: "الطاقة الإنتاجية المطلوبة",
      country: "الدولة / الميناء",
      contact: "بيانات التواصل",
      notes: "ملاحظات إضافية",
      page: "صفحة المصدر",
      subjectPrefix: "طلب عرض سعر"
    }
  };

  function getLang(form) {
    const raw = (form.getAttribute("data-lang") || document.documentElement.lang || "en")
      .toLowerCase()
      .slice(0, 2);
    return I18N[raw] ? raw : "en";
  }

  function getPageType(form) {
    const explicit = form.getAttribute("data-page-type");
    if (explicit) return explicit;
    const p = (window.location.pathname || "").toLowerCase();
    if (p.includes("/equipment/")) return "equipment_detail";
    if (p.includes("/solutions/")) return "solution_detail";
    if (p.endsWith("/products.html") || p.endsWith("products.html")) return "products_catalog";
    if (p.includes("/ru/")) return "lang_hub_ru";
    if (p.includes("/es/")) return "lang_hub_es";
    if (p.includes("/id/")) return "lang_hub_id";
    if (p.includes("/ar/")) return "lang_hub_ar";
    return "seo_landing";
  }

  function hasDirectKey() {
    const cfg = window.DZ_MACHINERY_FORM_CONFIG || {};
    return (
      typeof cfg.web3formsAccessKey === "string" &&
      cfg.web3formsAccessKey.trim().length > 0 &&
      typeof window.dzMachinerySubmitRfq === "function"
    );
  }

  function val(form, name) {
    const el = form.elements[name];
    return el ? String(el.value || "").trim() : "";
  }

  function setStatus(form, message, state) {
    const box = form.querySelector(".quick-rfq-status");
    if (!box) return;
    box.textContent = message;
    box.classList.remove("is-error", "is-ok", "is-sending");
    if (message) {
      if (state === "error") box.classList.add("is-error");
      else if (state === "sending") box.classList.add("is-sending");
      else box.classList.add("is-ok");
    }
  }

  function collectData(form) {
    const defaultItem = form.getAttribute("data-item-name") || document.title || "Mining & Aggregate Equipment";
    return {
      item: val(form, "item") || defaultItem,
      material: val(form, "material"),
      capacity: val(form, "capacity"),
      country: val(form, "country"),
      contact: val(form, "contact"),
      notes: val(form, "notes"),
      pageUrl: window.location.href.split("#")[0]
    };
  }

  function buildSummary(data, t) {
    const lines = [
      t.header,
      "--------------------------------",
      `${t.item}: ${data.item}`
    ];
    if (data.material) lines.push(`${t.material}: ${data.material}`);
    if (data.capacity) lines.push(`${t.capacity}: ${data.capacity}`);
    if (data.country) lines.push(`${t.country}: ${data.country}`);
    lines.push(`${t.contact}: ${data.contact}`);
    if (data.notes) lines.push(`${t.notes}: ${data.notes}`);
    lines.push(`${t.page}: ${data.pageUrl}`);
    return lines.join("\n");
  }

  function validateContact(form, t) {
    const contactEl = form.elements["contact"];
    const contactVal = contactEl ? String(contactEl.value || "").trim() : "";
    if (!contactVal) {
      setStatus(form, t.needContact, "error");
      if (contactEl) {
        contactEl.classList.add("is-invalid");
        contactEl.focus();
      }
      return false;
    }
    if (contactEl) {
      contactEl.classList.remove("is-invalid");
    }
    return true;
  }

  function fireTrack(eventName, channel, pageType) {
    if (typeof window.dzMachineryTrack === "function") {
      window.dzMachineryTrack(eventName, {
        channel: channel,
        page_type: pageType
      });
    }
  }

  function copyText(text) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      try {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.top = "-9999px";
        document.body.appendChild(ta);
        ta.select();
        const ok = document.execCommand("copy");
        document.body.removeChild(ta);
        if (ok) resolve();
        else reject(new Error("execCommand copy failed"));
      } catch (err) {
        reject(err);
      }
    });
  }

  function bindForm(form) {
    if (form.dataset.quickRfqBound === "1") return;
    form.dataset.quickRfqBound = "1";

    const lang = getLang(form);
    const t = I18N[lang];
    const pageType = getPageType(form);

    const itemEl = form.elements["item"];
    const defaultItem = form.getAttribute("data-item-name");
    if (itemEl && !itemEl.value && defaultItem) {
      itemEl.value = defaultItem;
    }

    const contactEl = form.elements["contact"];
    if (contactEl) {
      contactEl.addEventListener("input", function () {
        if (String(contactEl.value || "").trim()) {
          contactEl.classList.remove("is-invalid");
          const box = form.querySelector(".quick-rfq-status");
          if (box && box.classList.contains("is-error")) {
            setStatus(form, "", "ok");
          }
        }
      });
    }

    function handleWhatsApp() {
      if (!validateContact(form, t)) return;
      const data = collectData(form);
      const summary = buildSummary(data, t);
      const waUrl = `https://wa.me/${WA_NUMBER}?text=${encodeURIComponent(summary)}`;
      fireTrack("rfq_whatsapp_send", "whatsapp", pageType);
      window.open(waUrl, "_blank", "noopener,noreferrer");
      setStatus(form, t.waOpened, "ok");
    }

    function handleEmail() {
      if (!validateContact(form, t)) return;
      const data = collectData(form);
      const summary = buildSummary(data, t);
      const subject = `${t.subjectPrefix} - ${data.item}`;
      const mailtoUrl = `mailto:${SALES_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(summary)}`;
      fireTrack("rfq_email_send", "email", pageType);
      window.location.href = mailtoUrl;
      setStatus(form, t.emailOpened, "ok");
    }

    function handleCopy(btn) {
      if (!validateContact(form, t)) return;
      const data = collectData(form);
      const summary = buildSummary(data, t);
      fireTrack("rfq_copy", "copy", pageType);
      copyText(summary)
        .then(function () {
          setStatus(form, t.copied, "ok");
          if (btn) {
            const orig = btn.dataset.origLabel || btn.textContent;
            btn.dataset.origLabel = orig;
            btn.textContent = t.copiedBtn;
            window.setTimeout(function () {
              btn.textContent = orig;
            }, 2200);
          }
        })
        .catch(function () {
          setStatus(form, t.copyFailed, "error");
        });
    }

    function handleDirectSubmit() {
      if (!validateContact(form, t)) return;
      if (!hasDirectKey()) {
        handleWhatsApp();
        return;
      }

      const data = collectData(form);
      const summary = buildSummary(data, t);
      const submitBtn = form.querySelector('button[type="submit"]');
      const origLabel = submitBtn ? submitBtn.dataset.origLabel || submitBtn.textContent : "";

      if (submitBtn) {
        submitBtn.dataset.origLabel = origLabel;
        submitBtn.disabled = true;
        submitBtn.textContent = t.sendingBtn;
      }
      setStatus(form, t.sendingStatus, "sending");

      window
        .dzMachinerySubmitRfq({
          subject: `${t.subjectPrefix} - ${data.item}`,
          equipment: data.item,
          material: data.material,
          capacity: data.capacity,
          country: data.country,
          contact: data.contact,
          notes: data.notes,
          page_url: data.pageUrl,
          pageType: pageType,
          channel: "web3forms",
          message: summary
        })
        .then(function () {
          setStatus(form, t.directSent, "ok");
        })
        .catch(function () {
          setStatus(form, t.directFailed, "error");
        })
        .finally(function () {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = origLabel;
          }
        });
    }

    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      handleDirectSubmit();
    });

    const waBtn = form.querySelector('[data-rfq-action="whatsapp"]');
    if (waBtn && waBtn.type !== "submit") {
      waBtn.addEventListener("click", function () {
        handleWhatsApp();
      });
    }

    const emailBtn = form.querySelector('[data-rfq-action="email"]');
    if (emailBtn) {
      emailBtn.addEventListener("click", function () {
        handleEmail();
      });
    }

    const copyBtn = form.querySelector('[data-rfq-action="copy"]');
    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        handleCopy(copyBtn);
      });
    }
  }

  function init() {
    const forms = document.querySelectorAll(".quick-rfq-form");
    for (let i = 0; i < forms.length; i += 1) {
      bindForm(forms[i]);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
