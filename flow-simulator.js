/* ==========================================================================
   DIANZAN Machinery — Photorealistic 3D Interactive Plant Simulator
   First-Screen Hero Edition: Flicker-Free Updates + Telemetry HUD + 5-Step Pipeline
   ========================================================================== */
(function () {
  "use strict";

  const ROOT = document.getElementById("liveSimulatorRoot");
  const DATA = window.DIANZAN_DATA;
  if (!ROOT || !DATA) return;

  const I18N = {
    en: {
      capLabel: "Capacity",
      play: "Resume",
      pause: "Pause",
      reset: "Reset",
      tourStart: "Auto Tour",
      tourStop: "Stop Tour",
      clickHint: "Click to switch models",
      viewBadge: "3D REALISTIC PLANT · LIVE FLOW",
      legendRaw: "Raw Rock",
      legendCrushed: "Crushed Stream",
      legendReturn: "Return Loop",
      legendFinal: "Graded Output",
      hudCap: "CAPACITY",
      hudActive: "ACTIVE UNIT",
      hudPower: "HOST POWER",
      activeStage: "SELECTED MACHINE",
      altMachines: "Switch Machine Type:",
      selectModelTitle: "Click Model to Update 3D Plant",
      selectedTag: "Selected",
      btnFullSheet: "Full Specs",
      summaryLabel: "MY CONFIGURED PLANT",
      estPower: "Host Units (Excl. Aux/Belts)",
      btnQuoteLine: "Quote This Custom Line →",
      engNoteTitle: "ENGINEERING SIZING NOTE",
      colFeed: "Feed / Size",
      colCap: "Capacity",
      colPower: "Power",
      customSized: "Sized to plant feed stream"
    },
    ru: {
      capLabel: "Мощность",
      play: "Пуск",
      pause: "Пауза",
      reset: "Сброс",
      tourStart: "Авто-обзор",
      tourStop: "Стоп обзор",
      clickHint: "Нажмите для выбора модели",
      viewBadge: "3D ВИЗУАЛИЗАЦИЯ · ЖИВОЙ ПОТОК",
      legendRaw: "Исходная порода",
      legendCrushed: "Дробленый поток",
      legendReturn: "Цикл возврата",
      legendFinal: "Готовая фракция",
      hudCap: "ПРОИЗВ.",
      hudActive: "АКТИВ. УЗЕЛ",
      hudPower: "МОЩНОСТЬ",
      activeStage: "ВЫБРАННАЯ МАШИНА",
      altMachines: "Тип оборудования:",
      selectModelTitle: "Нажмите модель для обновления линии",
      selectedTag: "Выбрано",
      btnFullSheet: "Спецификация",
      summaryLabel: "МОЯ КОНФИГУРАЦИЯ ЛИНИИ",
      estPower: "Главн. узлы (без конв./вспом.)",
      btnQuoteLine: "Запросить КП на эту линию →",
      engNoteTitle: "ИНЖЕНЕРНОЕ ПРИМЕЧАНИЕ",
      colFeed: "Питание",
      colCap: "Произв.",
      colPower: "Мощность",
      customSized: "Подбирается под поток линии"
    },
    es: {
      capLabel: "Capacidad",
      play: "Reanudar",
      pause: "Pausar",
      reset: "Reiniciar",
      tourStart: "Tour Guiado",
      tourStop: "Detener Tour",
      clickHint: "Clic para cambiar modelo",
      viewBadge: "PLANTA 3D REALISTA · FLUJO VIVO",
      legendRaw: "Roca Bruta",
      legendCrushed: "Flujo Triturado",
      legendReturn: "Retorno Cerrado",
      legendFinal: "Producto Final",
      hudCap: "CAPACIDAD",
      hudActive: "EQUIPO ACTIVO",
      hudPower: "POTENCIA",
      activeStage: "MÁQUINA SELECCIONADA",
      altMachines: "Tipo de máquina:",
      selectModelTitle: "Seleccione el modelo en la planta",
      selectedTag: "Elegido",
      btnFullSheet: "Ficha Técnica",
      summaryLabel: "MI PLANTA CONFIGURADA",
      estPower: "Equipos Principales (Sin Aux./Bandas)",
      btnQuoteLine: "Cotizar Esta Línea →",
      engNoteTitle: "NOTA DE INGENIERÍA",
      colFeed: "Alim.",
      colCap: "Capacidad",
      colPower: "Potencia",
      customSized: "Dimensionado según flujo"
    },
    zh: {
      capLabel: "目标产能",
      play: "继续",
      pause: "暂停",
      reset: "重置",
      tourStart: "自动导览",
      tourStop: "停止导览",
      clickHint: "点此展开全部型号",
      viewBadge: "3D 实景产线 · 石料动态流",
      legendRaw: "原石进料",
      legendCrushed: "破碎传送",
      legendReturn: "闭路返料",
      legendFinal: "成品出料",
      hudCap: "目标产能",
      hudActive: "当前真机",
      hudPower: "主机参考功率",
      activeStage: "当前选中真机",
      altMachines: "切换同工段机型：",
      selectModelTitle: "点击切换具体型号（实时同步到 3D 热点）",
      selectedTag: "已选",
      btnFullSheet: "完整参数表",
      summaryLabel: "当前已选整线清单",
      estPower: "已选主机参考功率（不含皮带/辅机）",
      btnQuoteLine: "按此配置获取报价 →",
      engNoteTitle: "工艺选型工程提示",
      colFeed: "进料 / 规格",
      colCap: "处理能力",
      colPower: "电机功率",
      customSized: "按整线流量匹配规格"
    }
  };

  const TIER_SPEED_SCALE = [0.82, 1.0, 1.24];
  const TIER_SIZE_SCALE = [0.92, 1.0, 1.12];

  // Visually calibrated coordinates (0..100%) measured directly from the 4 generated 1344x756 panoramas
  const LINES = [
    {
      id: "granite",
      image: "assets/products/sim-plant-granite.webp",
      materialKey: "granite",
      plantTypeKey: "stationary",
      rockColors: ["#787f87", "#949ca6", "#5e646c", "#b0b7c0"],
      name: { en: "Hard Rock Crushing", ru: "Дробление гранита", es: "Trituración de Granito", zh: "花岗岩硬岩破碎线" },
      tiers: ["80–120 TPH", "150–250 TPH", "300–500 TPH"],
      stages: [
        { x: 13.5, y: 46, dir: "top", role: { en: "Vibrating Feeder", ru: "Вибропитатель", es: "Alimentador", zh: "振动给料机" }, machines: ["gzd-tsw-feeder"], defaults: ["GZD-960×3800", "GZD-1100×4200", "TSW-1348"] },
        { x: 25, y: 52, dir: "bottom", role: { en: "Primary Jaw Crusher", ru: "Щековая дробилка", es: "Mandíbula Primaria", zh: "粗碎颚式破碎机" }, machines: ["pe-cj-jaw-crusher", "cj-european-jaw-crusher"], tierMachines: ["pe-cj-jaw-crusher", "pe-cj-jaw-crusher", "cj-european-jaw-crusher"], defaults: ["PE-600×900", "PE-750×1060", "CJ-125"] },
        { x: 49.5, y: 45, dir: "bottom", role: { en: "Hydraulic Cone Crusher", ru: "Конусная дробилка", es: "Cono Hidráulico", zh: "液压圆锥破碎机" }, machines: ["hpt-cone-crusher"], defaults: ["HPT-200", "HPT-300 (C)", "HPT-500"], engNote: { en: "Secondary cone uses Coarse (C) chamber (≤210–295 mm feed) to accept primary jaw discharge cleanly without bridging.", ru: "Вторичный конус с камерой C (питание ≤210–295 мм) принимает продукт щековой дробилки без заклинивания.", es: "El cono secundario con cámara C (≤210–295 mm) recibe la descarga de la mandíbula sin atascos.", zh: "二破圆锥破默认匹配粗腔（C腔，进料≤210–295 mm），顺畅承接前级颚破排料，避免卡腔。" } },
        { x: 70, y: 31, dir: "top", role: { en: "Multi-Deck Screen", ru: "Виброгрохот", es: "Criba Vibratoria", zh: "多层圆振动筛" }, machines: ["yzs-s5x-screen"], defaults: ["3YZS-1860", "4YZS-2160", "S5X-2460-3"] },
        { x: 78, y: 53, dir: "bottom", role: { en: "Optional VSI Shaper (+Rescreen)", ru: "VSI кубовизация (+грохот)", es: "Moldeo VSI (+Recribado)", zh: "选配 VSI 整形（需配成品筛）" }, machines: ["vsi6x-sand-maker", "hvi-sand-maker"], defaults: ["VSI6X-8018", "VSI6X-9026", "VSI6X-1150"], engNote: { en: "Optional shaping/sand branch: VSI discharges mixed 0–25 mm material and routes to a final sizing screen (or returns to screen) before stockpiling.", ru: "Опциональная ветка VSI: продукт 0–25 мм после VSI направляется на финишный грохот для разделения на фракции.", es: "Rama opcional VSI: el material 0–25 mm pasa por una criba final antes de los acopios calibrados.", zh: "选配整形/制砂支路：VSI 排料为 0–25 mm 混合料，实际建厂须经成品筛分机（或返筛）分级后再分堆。" } }
      ],
      streams: [
        { from: 0, to: 1, kind: "raw", size: 7.5, count: 5, speed: 0.28, pts: [[10, 41], [18, 45], [24, 46]] },
        { from: 1, to: 2, kind: "crushed", size: 5.5, count: 10, speed: 0.22, pts: [[31, 57], [48.5, 32], [49.5, 38]] },
        { from: 2, to: 3, kind: "crushed", size: 4.2, count: 10, speed: 0.22, pts: [[53.5, 48], [71, 21]] },
        { from: 3, to: 2, kind: "return", size: 4.5, count: 7, speed: 0.19, pts: [[69, 20], [52, 26], [49.5, 36]] },
        { from: 3, to: 4, kind: "final", size: 3.4, count: 6, speed: 0.24, pts: [[64, 47], [76.5, 45.5]] },
        { from: 4, to: 4, kind: "final", size: 2.8, count: 6, speed: 0.26, pts: [[74, 61], [66.5, 61], [66, 66]] },
        { from: 4, to: 4, kind: "final", size: 3.0, count: 6, speed: 0.25, pts: [[81, 61], [90, 62], [90.5, 68]] },
        { from: 4, to: 4, kind: "final", size: 3.0, count: 6, speed: 0.24, pts: [[82, 58], [91, 47.5], [92, 52]] }
      ],
      dust: [
        { x: 24, y: 45, type: "dust" },
        { x: 49.5, y: 38, type: "dust" },
        { x: 70, y: 26, type: "dust" },
        { x: 66, y: 65, type: "dust" },
        { x: 90.5, y: 67, type: "dust" }
      ]
    },
    {
      id: "limestone",
      image: "assets/products/sim-plant-limestone.webp",
      materialKey: "limestone",
      plantTypeKey: "stationary",
      rockColors: ["#d4d1c7", "#bfbba9", "#e5e2d9", "#9e9a8d"],
      name: { en: "Limestone Crushing", ru: "Линия известняка", es: "Planta de Caliza", zh: "石灰石破碎生产线" },
      tiers: ["50–100 TPH", "150–250 TPH", "300–500 TPH"],
      stages: [
        { x: 13.5, y: 52, dir: "top", role: { en: "Vibrating Feeder", ru: "Вибропитатель", es: "Alimentador", zh: "振动给料机" }, machines: ["gzd-tsw-feeder"], defaults: ["GZD-960×3800", "GZD-1100×4200", "TSW-1348"] },
        { x: 25, y: 55, dir: "bottom", role: { en: "Primary Jaw Crusher", ru: "Щековая дробилка", es: "Mandíbula Primaria", zh: "头破颚式破碎机" }, machines: ["pe-cj-jaw-crusher", "cj-european-jaw-crusher"], tierMachines: ["pe-cj-jaw-crusher", "pe-cj-jaw-crusher", "cj-european-jaw-crusher"], defaults: ["PE-600×900", "PE-750×1060", "CJ-125"] },
        { x: 48.5, y: 49, dir: "bottom", role: { en: "Impact / Hammer Crusher", ru: "Роторная / Молотковая", es: "Impacto / Martillos", zh: "反击破 / 重锤破" }, machines: ["pf-impact-crusher", "pcz-hammer-crusher"], defaults: ["PF-1214", "PF-1315", "CI5X-1520"] },
        { x: 69, y: 36, dir: "top", role: { en: "Circular Vibrating Screen", ru: "Круговой грохот", es: "Criba Circular", zh: "多层圆振动筛" }, machines: ["yzs-s5x-screen"], defaults: ["3YZS-1860", "4YZS-2160", "S5X-2460-3"] },
        { x: 82.5, y: 26, dir: "top", role: { en: "Conveyors & Dust Control", ru: "Конвейеры и пылеулавливание", es: "Bandas y Control de Polvo", zh: "成品输送与除尘系统" }, machines: ["b6x-belt-conveyor", "baghouse"], defaults: ["B6X-650", "B6X-800", "B6X-1000"], engNote: { en: "Discharge belt conveyors carry graded stone to stockpiles, while the pulse-jet baghouse extracts airborne dust via ducts from crushers and screen.", ru: "Конвейеры отводят готовый щебень в штабели, а рукавный фильтр отбирает пыль по воздуховодам от дробилок и грохота.", es: "Las bandas descargan el árido a los acopios, mientras el filtro de mangas captura el polvo por ductos.", zh: "成品皮带机负责将分级石子送往料堆，脉冲布袋除尘器通过风管连接破碎机与筛分点抽尘（石料不进入除尘器）。" } }
      ],
      streams: [
        { from: 0, to: 1, kind: "raw", size: 7.5, count: 5, speed: 0.28, pts: [[11, 49], [20, 52], [25, 53]] },
        { from: 1, to: 2, kind: "crushed", size: 5.5, count: 9, speed: 0.22, pts: [[31, 59], [45, 42], [48.5, 44]] },
        { from: 2, to: 3, kind: "crushed", size: 4.2, count: 9, speed: 0.23, pts: [[53, 50], [66.5, 33]] },
        { from: 3, to: 2, kind: "return", size: 4.5, count: 8, speed: 0.18, pts: [[71.5, 25], [45, 26], [58, 39], [50, 44]] },
        { from: 3, to: 3, kind: "final", size: 3.0, count: 6, speed: 0.24, pts: [[66, 51], [61.5, 53], [61.5, 62]] },
        { from: 3, to: 3, kind: "final", size: 3.0, count: 7, speed: 0.24, pts: [[71, 49], [86, 48], [87.5, 56]] },
        { from: 3, to: 3, kind: "final", size: 3.0, count: 7, speed: 0.24, pts: [[71, 47], [91.5, 36], [92.5, 42]] }
      ],
      dust: [
        { x: 25, y: 51, type: "dust" },
        { x: 48.5, y: 44, type: "dust" },
        { x: 69, y: 32, type: "dust" },
        { x: 61.5, y: 60, type: "dust" },
        { x: 87.5, y: 55, type: "dust" }
      ]
    },
    {
      id: "sand",
      image: "assets/products/sim-plant-sand.webp",
      materialKey: "pebble",
      plantTypeKey: "sand",
      rockColors: ["#c9b99b", "#a8987c", "#dfd3be", "#8c7f6a"],
      name: { en: "River Pebble Sand", ru: "Песок из гальки", es: "Arena de Canto Rodado", zh: "河卵石制砂洗砂线" },
      tiers: ["60–120 TPH", "150–250 TPH", "300–450 TPH"],
      stages: [
        { x: 16, y: 42, dir: "top", role: { en: "Grizzly Feeder", ru: "Питатель", es: "Alimentador", zh: "振动给料机" }, machines: ["gzd-tsw-feeder"], defaults: ["GZD-960×3800", "GZD-1100×4200", "TSW-1348"] },
        { x: 23.5, y: 63, dir: "bottom", role: { en: "Cone / Jaw Pre-Crush", ru: "Конусная / Щековая", es: "Pre-trituración", zh: "圆锥破 / 前置颚破" }, machines: ["hpt-cone-crusher", "pe-cj-jaw-crusher", "cj-european-jaw-crusher"], defaults: ["HPT-200", "HPT-300 (M)", "HPT-300 (C)"], engNote: { en: "Direct cone feeding applies to pebbles ≤150 mm (M chamber). If raw cobbles exceed 150 mm, install a primary Jaw Crusher (PE-600×900 / PE-750×1060) ahead of the cone.", ru: "Прямая подача в конус — только для гальки ≤150 мм. При крупности >150 мм перед конусом обязательна щековая дробилка.", es: "Alimentación directa al cono solo para canto ≤150 mm. Para >150 mm instale mandíbula primaria antes del cono.", zh: "河卵石 ≤150 mm 可直接进圆锥破（中腔/粗腔）；若原料 >150 mm，必须在圆锥破前加装一台颚破防止卡腔。" } },
        { x: 50, y: 46, dir: "bottom", role: { en: "VSI / HVI Sand Maker", ru: "Дробилка VSI / HVI", es: "Molino VSI / HVI", zh: "VSI / HVI 制砂主机" }, machines: ["vsi6x-sand-maker", "hvi-sand-maker", "dry-sand-tower"], defaults: ["VSI6X-8018", "VSI6X-9026", "VSI6X-1150"] },
        { x: 67, y: 31, dir: "top", role: { en: "Sizing Screen", ru: "Виброгрохот", es: "Criba Clasificadora", zh: "机制砂分级筛" }, machines: ["yzs-s5x-screen"], defaults: ["3YZS-1860", "4YZS-2160", "S5X-2460-3"] },
        { x: 78, y: 51, dir: "bottom", role: { en: "Sand Washer & Recovery", ru: "Мойка и рекуперация", es: "Lavadora y Finos", zh: "洗砂与细砂回收" }, machines: ["xs-wheel-sand-washer", "xl-spiral-washer", "sand-recovery"], defaults: ["XS-2600", "XS-3020", "XS-3220"], engNote: { en: "Washes only the 0–5 mm sand stream (typically 50–65% of plant feed). Size 1–2 washers + fine sand recovery by actual sand output and clay content.", ru: "Промывается только фракция 0–5 мм (50–65% от питания). Число моек (1–2 шт.) подбирается по выходу песка и глине.", es: "Lava solo la fracción 0–5 mm (50–65% del total). Dimensione 1–2 lavadoras según producción de arena y arcilla.", zh: "仅清洗 0–5 mm 成品砂（通常占整线喂料 50%–65%）；高产能或高含泥工况按出砂量配 1–2 台洗砂机+细砂回收。" } }
      ],
      streams: [
        { from: 0, to: 1, kind: "raw", size: 6.5, count: 6, speed: 0.25, pts: [[13, 31], [19, 46], [23, 55]] },
        { from: 1, to: 2, kind: "crushed", size: 4.8, count: 10, speed: 0.22, pts: [[28, 65], [49, 34], [50, 40]] },
        { from: 2, to: 3, kind: "crushed", size: 3.6, count: 9, speed: 0.23, pts: [[55, 48], [70, 21]] },
        { from: 3, to: 2, kind: "return", size: 4.2, count: 8, speed: 0.18, pts: [[69, 21], [49.5, 25], [58, 38], [51, 40]] },
        { from: 3, to: 4, kind: "final", size: 3.0, count: 6, speed: 0.23, pts: [[68, 41], [73, 53], [78, 50]] },
        { from: 4, to: 4, kind: "final", size: 2.8, count: 9, speed: 0.25, pts: [[82, 46], [93, 28], [93.5, 36]] }
      ],
      dust: [
        { x: 23, y: 54, type: "dust" },
        { x: 50, y: 39, type: "dust" },
        { x: 67, y: 29, type: "dust" },
        { x: 77, y: 51, type: "mist" },
        { x: 93.5, y: 35, type: "mist" }
      ]
    },
    {
      id: "mineral",
      image: "assets/products/sim-plant-mineral.webp",
      materialKey: "gold",
      plantTypeKey: "mineral",
      rockColors: ["#9a7b4f", "#b8965d", "#6f5d44", "#d4b475"],
      name: { en: "Gold / Copper Beneficiation", ru: "Обогащение золота/меди", es: "Beneficio Oro / Cobre", zh: "金矿/铜矿选矿线" },
      tiers: ["50–120 TPD", "150–300 TPD", "400–600 TPD"],
      stages: [
        { x: 13, y: 41, dir: "top", role: { en: "2-Stage Closed Crushing", ru: "2-стадийное дробление", es: "Trituración 2 Etapas", zh: "两段闭路破碎" }, machines: ["pe-cj-jaw-crusher", "pex-fine-jaw-crusher", "cj-european-jaw-crusher", "hpt-cone-crusher"], defaults: ["PE-400×600", "PE-600×900", "PE-750×1060"], displayOverride: ["PE-400×600 + PEX-250×1000", "PE-600×900 + HPT-200", "PE-750×1060 + HPT-300"], engNote: { en: "Ball mills require ≤20 mm feed. Always pair primary jaw with secondary fine jaw (PEX) or fine cone + pre-mill screen in closed circuit.", ru: "Для шаровой мельницы нужно питание ≤20 мм: обязательна 2-я стадия (мелкая щековая PEX или конус) + грохот.", es: "El molino exige alimentación ≤20 mm: combine mandíbula primaria con mandíbula fina (PEX) o cono + criba.", zh: "球磨机要求入磨粒度 ≤20 mm，单台粗颚破无法直接喂磨，必须配两段闭路破碎（PE粗破 + PEX细破/圆锥破 + 筛分）。" } },
        { x: 34, y: 48, dir: "bottom", role: { en: "Wet Ball / Rod Mill", ru: "Шаровая мельница", es: "Molino de Bolas", zh: "湿式球磨 / 棒磨机" }, machines: ["mqg-ball-mill", "mby-rod-mill"], defaults: ["MQG-1500×3000", "MQG-1830×3000", "MQG-2400×3600"] },
        { x: 46, y: 55, dir: "bottom", role: { en: "Classifier / Cyclone", ru: "Классификатор / Циклон", es: "Clasificador / Ciclón", zh: "螺旋分级 / 旋流器组" }, machines: ["fl-classifier-thickener", "cyclone-cluster"], tierMachines: ["fl-classifier-thickener", "fl-classifier-thickener", "cyclone-cluster"], defaults: ["FG-10", "FG-12", "Hydrocyclone Cluster"], engNote: { en: "FG spiral classifiers suit 50–250 TPD lines; ≥300 TPD plants switch to a Hydrocyclone Cluster + slurry pumps for closed-circuit grinding.", ru: "Спиральные классификаторы FG рассчитаны на 50–250 т/сут; от 300 т/сут применяются гидроциклоны с шламовыми насосами.", es: "Clasificadores FG para 50–250 TPD; desde 300 TPD se emplea batería de hidrociclones en circuito cerrado.", zh: "FG 螺旋分级机适用于 50–250 TPD 中小选厂；400–600 TPD 档位自动切换为水力旋流器组+渣浆泵闭路分级。" } },
        { x: 66, y: 54, dir: "bottom", role: { en: "Gravity / Flotation Bank", ru: "Гравитация / Флотация", es: "Gravedad / Flotación", zh: "重选 / 多槽浮选机组" }, machines: ["centrifugal-gold", "6s-shaking-table", "sf-flotation-machine", "ctb-magnetic-separator"], tierMachines: ["centrifugal-gold", "sf-flotation-machine", "sf-flotation-machine"], defaults: ["STLB-60", "SF-2.8", "SF-4"], engNote: { en: "In gravity gold lines, 6S shaking tables clean only the centrifugal concentrate. Flotation lines use multi-cell banks (typically 8–16 cells sized by retention time).", ru: "Столы 6S перечищают только концентрат центрифуги. Флотация комплектуется батареей из 8–16 камер по времени флотации.", es: "Las mesas 6S limpian solo el concentrado centrífugo. Flotación requiere bancos multicelda (8–16 celdas según flujo).", zh: "重选金矿线中 6S 摇床仅用于精选离心机粗精矿；铜/硫化矿浮选为多槽串联机组（通常 8–16 槽，按矿浆停留时间核槽数）。" } },
        { x: 82, y: 36, dir: "top", role: { en: "Concentrate Dewatering", ru: "Обезвоживание концентрата", es: "Deshidratación Concentrado", zh: "精矿浓缩与压滤脱水" }, machines: ["nzs-thickener", "filter-press"], defaults: ["NZS-6", "NZS-9", "NZS-12"], engNote: { en: "Thickener + filter press shown are sized for concentrate dewatering. Full tailings thickening or dry-stacking is sized separately by water balance.", ru: "Сгуститель и фильтр-пресс указаны для обезвоживания концентрата; хвостовое хозяйство рассчитывается отдельно.", es: "Espesador y filtro prensa dimensionados para concentrado; relaves y recirculación de agua se diseñan aparte.", zh: "此工段浓缩机与压滤机按精矿脱水配置；全尾矿浓缩回水或干排系统需按实际水平衡另行核型。" } }
      ],
      streams: [
        { from: 0, to: 1, kind: "raw", size: 5.5, count: 10, speed: 0.20, pts: [[19, 43], [44, 19], [45, 31], [40, 39]] },
        { from: 1, to: 2, kind: "crushed", size: 3.6, count: 6, speed: 0.25, pts: [[36, 46], [46, 52]] },
        { from: 2, to: 1, kind: "return", size: 3.8, count: 5, speed: 0.22, pts: [[49, 45], [41, 41]] },
        { from: 2, to: 3, kind: "crushed", size: 3.2, count: 8, speed: 0.22, pts: [[51, 51], [60, 52], [73, 57]] },
        { from: 3, to: 4, kind: "final", size: 3.0, count: 9, speed: 0.21, pts: [[71, 46], [82, 34], [91, 56]] }
      ],
      dust: [
        { x: 13, y: 35, type: "dust" },
        { x: 44, y: 24, type: "dust" },
        { x: 61, y: 50, type: "mist" },
        { x: 82, y: 34, type: "mist" }
      ]
    }
  ];

  const state = {
    lang: window.DIANZAN_APP ? window.DIANZAN_APP.getLang() : (localStorage.getItem("dz_machinery_lang") || "en"),
    lineId: "granite",
    tierIdx: 1,
    activeStageIdx: 1,
    paused: false,
    tourActive: false,
    hasInteracted: false,
    selections: []
  };

  let rafId = null;
  let tourTimer = null;
  let parallaxRaf = null;
  let particles = [];
  let dustPuffs = [];
  let lastTs = 0;

  function tr(key) {
    return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
  }

  function loc(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    return obj[state.lang] || obj.en || "";
  }

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function findMachine(machineId) {
    for (const s of DATA.PRODUCT_SERIES) {
      for (const m of s.models) {
        if (m.id === machineId) return m;
      }
    }
    return null;
  }

  function getLine() {
    return LINES.find((l) => l.id === state.lineId) || LINES[0];
  }

  function cleanSpecLabel(raw) {
    if (!raw) return "";
    const s = String(raw).split(" @")[0].trim();
    if (s.startsWith("@")) {
      const map = { "@coarseSand": "6S Coarse Sand", "@fineSand": "6S Fine Sand", "@slimes": "6S Slimes" };
      return map[s] || s.replace("@", "");
    }
    return s;
  }

  function parsePowerKw(str) {
    if (!str) return 0;
    const s = String(str);
    const mult = s.match(/(\d+)\s*[×xX]\s*(\d+(?:\.\d+)?)/);
    if (mult) return Math.round(Number(mult[1]) * Number(mult[2]));
    const nums = s.match(/\d+(?:\.\d+)?/g);
    if (!nums) return 0;
    return Math.round(Number(nums[0]));
  }

  function getMachineVariants(machine) {
    if (!machine) return [];
    const rows = Array.isArray(machine.specTable) ? machine.specTable : [];
    if (!rows.length) {
      const feedStr = loc(machine.maxFeed) || "-";
      const capStr = loc(machine.capacity) || "-";
      const powStr = loc(machine.power) || "-";
      return [{
        code: loc(machine.name),
        rawCode: loc(machine.name),
        feed: feedStr,
        output: tr("customSized"),
        cap: capStr,
        power: powStr,
        kw: parsePowerKw(powStr)
      }];
    }
    const seenCount = {};
    return rows.map((r) => {
      const baseCode = cleanSpecLabel(r[0]);
      seenCount[baseCode] = (seenCount[baseCode] || 0) + 1;
      const clean = (val) => String(val || "-").replace(/@\w+/g, "").trim() || "-";
      const isSixCol = r.length >= 6;
      const feed = clean(isSixCol ? r[2] : r[1]);
      const output = clean(isSixCol ? r[3] : r[2]);
      const cap = clean(isSixCol ? r[4] : r[3]);
      const power = clean(isSixCol ? r[5] : r[4]);
      const variantSuffix = isSixCol ? clean(r[1]) : output;
      const displayCode = seenCount[baseCode] > 1 ? `${baseCode} (${variantSuffix})` : baseCode;
      return { code: displayCode, rawCode: baseCode, feed, output, cap, power, kw: parsePowerKw(power) };
    });
  }

  function initLineSelections() {
    const line = getLine();
    state.selections = line.stages.map((st) => {
      const machineId = (st.tierMachines && st.tierMachines[state.tierIdx]) || st.machines[0];
      const machine = findMachine(machineId);
      const variants = getMachineVariants(machine);
      const preferred = st.defaults[state.tierIdx] || st.defaults[0];
      const match = variants.find((v) => v.code === preferred)
        || variants.find((v) => v.rawCode === preferred)
        || variants[Math.min(state.tierIdx, Math.max(0, variants.length - 1))]
        || variants[0];
      const label = (st.displayOverride && st.displayOverride[state.tierIdx]) || (match ? match.code : preferred);
      return {
        machineId,
        modelCode: label,
        matchCode: match ? match.code : label,
        powerKw: match ? match.kw : 0
      };
    });
  }

  function stopTour() {
    state.tourActive = false;
    if (tourTimer) {
      clearInterval(tourTimer);
      tourTimer = null;
    }
    const tourBtn = document.getElementById("simTourBtn");
    if (tourBtn) {
      tourBtn.classList.remove("active");
      tourBtn.textContent = tr("tourStart");
    }
  }

  function startTour() {
    stopTour();
    state.tourActive = true;
    state.hasInteracted = true;
    const tourBtn = document.getElementById("simTourBtn");
    if (tourBtn) {
      tourBtn.classList.add("active");
      tourBtn.textContent = tr("tourStop");
    }
    tourTimer = setInterval(() => {
      const line = getLine();
      state.activeStageIdx = (state.activeStageIdx + 1) % line.stages.length;
      updateInteractiveState();
    }, 3600);
  }

  /* ---- Realistic Faceted Rock & Dust Particle Engine ---- */
  function buildParticlesForLine(line) {
    particles = [];
    line.streams.forEach((st, sIdx) => {
      for (let i = 0; i < st.count; i++) {
        const verts = [];
        const n = 6;
        for (let k = 0; k < n; k++) {
          const ang = (Math.PI * 2 * k) / n + (Math.random() - 0.5) * 0.35;
          const rad = 0.72 + Math.random() * 0.42;
          verts.push([Math.cos(ang) * rad, Math.sin(ang) * rad]);
        }
        particles.push({
          streamIdx: sIdx,
          t: (i / st.count) + Math.random() * (0.6 / st.count),
          jitter: (Math.random() - 0.5) * 4.5,
          rot: Math.random() * Math.PI * 2,
          rotSpeed: (Math.random() - 0.5) * 2.4,
          scale: 0.85 + Math.random() * 0.35,
          color: line.rockColors[i % line.rockColors.length],
          verts
        });
      }
    });

    dustPuffs = [];
    line.dust.forEach((d, idx) => {
      for (let j = 0; j < 4; j++) {
        dustPuffs.push({
          srcIdx: idx,
          x: d.x,
          y: d.y,
          type: d.type,
          age: (j / 4) + Math.random() * 0.25,
          driftX: (Math.random() - 0.5) * 1.6,
          maxR: 12 + Math.random() * 14
        });
      }
    });
  }

  function samplePolyline(pts, t, w, h) {
    if (pts.length < 2) return { x: 0, y: 0 };
    const segs = [];
    let total = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const dx = (pts[i + 1][0] - pts[i][0]) * w / 100;
      const dy = (pts[i + 1][1] - pts[i][1]) * h / 100;
      const len = Math.hypot(dx, dy);
      segs.push({ i, len });
      total += len;
    }
    let dist = (t % 1) * total;
    for (const seg of segs) {
      if (dist <= seg.len || seg === segs[segs.length - 1]) {
        const u = seg.len > 0 ? dist / seg.len : 0;
        const p0 = pts[seg.i];
        const p1 = pts[seg.i + 1];
        return {
          x: (p0[0] + (p1[0] - p0[0]) * u) * w / 100,
          y: (p0[1] + (p1[1] - p0[1]) * u) * h / 100
        };
      }
      dist -= seg.len;
    }
    return { x: pts[0][0] * w / 100, y: pts[0][1] * h / 100 };
  }

  function drawFrame(ts) {
    const canvas = document.getElementById("simPhysicsCanvas");
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) {
      rafId = requestAnimationFrame(drawFrame);
      return;
    }
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const targetW = Math.round(rect.width * dpr);
    const targetH = Math.round(rect.height * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }

    const ctx = canvas.getContext("2d");
    const w = rect.width;
    const h = rect.height;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const dt = lastTs ? Math.min((ts - lastTs) / 1000, 0.06) : 0.016;
    lastTs = ts;
    const line = getLine();
    const scaleFactor = Math.max(0.65, w / 860);
    const speedMult = TIER_SPEED_SCALE[state.tierIdx] || 1.0;
    const sizeMult = TIER_SIZE_SCALE[state.tierIdx] || 1.0;

    // 1. Subtle luminous conveyor flow guides (highlight streams connected to selected stage)
    line.streams.forEach((st) => {
      const isConnected = st.from === state.activeStageIdx || st.to === state.activeStageIdx;
      ctx.save();
      ctx.beginPath();
      st.pts.forEach((pt, idx) => {
        const px = pt[0] * w / 100;
        const py = pt[1] * h / 100;
        if (idx === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      });
      const dashSpeed = state.paused ? 0 : ts * 0.036 * speedMult;
      if (st.kind === "return") {
        ctx.strokeStyle = isConnected ? "rgba(249, 115, 22, 0.88)" : "rgba(249, 115, 22, 0.44)";
        ctx.lineWidth = isConnected ? 3.2 : 2.1;
        ctx.setLineDash([7, 7]);
        ctx.lineDashOffset = -dashSpeed * 0.9;
      } else if (st.kind === "final") {
        ctx.strokeStyle = isConnected ? "rgba(74, 222, 128, 0.85)" : "rgba(74, 222, 128, 0.36)";
        ctx.lineWidth = isConnected ? 3 : 2;
        ctx.setLineDash([6, 8]);
        ctx.lineDashOffset = -dashSpeed;
      } else {
        ctx.strokeStyle = isConnected ? "rgba(251, 191, 36, 0.90)" : "rgba(255, 255, 255, 0.30)";
        ctx.lineWidth = isConnected ? 3.2 : 2;
        ctx.setLineDash([6, 8]);
        ctx.lineDashOffset = -dashSpeed * 1.05;
      }
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.stroke();
      ctx.restore();
    });

    // 2. Subtle crushing dust / water-mist puffs
    dustPuffs.forEach((p) => {
      if (!state.paused) {
        p.age += dt * 0.36 * speedMult;
        if (p.age > 1) p.age -= 1;
      }
      const alpha = Math.sin(p.age * Math.PI) * (p.type === "mist" ? 0.30 : 0.24);
      if (alpha <= 0.01) return;
      const cx = (p.x + p.driftX * p.age) * w / 100;
      const cy = (p.y - p.age * 3.8) * h / 100;
      const rad = (5 + p.age * p.maxR) * scaleFactor;
      const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, rad);
      if (p.type === "mist") {
        grad.addColorStop(0, `rgba(219, 244, 255, ${alpha})`);
        grad.addColorStop(1, "rgba(219, 244, 255, 0)");
      } else {
        grad.addColorStop(0, `rgba(226, 218, 205, ${alpha})`);
        grad.addColorStop(1, "rgba(226, 218, 205, 0)");
      }
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, rad, 0, Math.PI * 2);
      ctx.fill();
    });

    // 3. Faceted tumbling stones / ore chunks riding the real belt conveyors
    particles.forEach((pt) => {
      const st = line.streams[pt.streamIdx];
      if (!st) return;
      if (!state.paused) {
        pt.t = (pt.t + dt * st.speed * speedMult) % 1;
        pt.rot += dt * pt.rotSpeed * speedMult;
      }
      const pos = samplePolyline(st.pts, pt.t, w, h);
      const r = st.size * pt.scale * scaleFactor * sizeMult;
      const x = pos.x + pt.jitter * scaleFactor * 0.5;
      const y = pos.y + pt.jitter * scaleFactor * 0.35;

      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(pt.rot);

      ctx.fillStyle = "rgba(0, 0, 0, 0.42)";
      ctx.beginPath();
      ctx.ellipse(1.2, 2.2, r * 0.95, r * 0.55, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.beginPath();
      pt.verts.forEach((v, idx) => {
        if (idx === 0) ctx.moveTo(v[0] * r, v[1] * r);
        else ctx.lineTo(v[0] * r, v[1] * r);
      });
      ctx.closePath();

      if (st.kind === "return") {
        ctx.fillStyle = "#fb923c";
        ctx.strokeStyle = "#7c2d12";
      } else {
        ctx.fillStyle = pt.color;
        ctx.strokeStyle = "rgba(15, 23, 42, 0.65)";
      }
      ctx.lineWidth = 0.9;
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "rgba(255, 255, 255, 0.32)";
      ctx.beginPath();
      ctx.arc(-r * 0.25, -r * 0.25, r * 0.32, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    });

    // 4. Subtle active-stage focus pulse halo on canvas
    const activeStage = line.stages[state.activeStageIdx];
    if (activeStage) {
      const ax = activeStage.x * w / 100;
      const ay = activeStage.y * h / 100;
      const pulse = 0.5 + 0.5 * Math.sin(ts * 0.004);
      const rad = (28 + pulse * 10) * scaleFactor;
      const glow = ctx.createRadialGradient(ax, ay, 4, ax, ay, rad);
      glow.addColorStop(0, "rgba(224, 72, 16, 0.28)");
      glow.addColorStop(1, "rgba(224, 72, 16, 0)");
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(ax, ay, rad, 0, Math.PI * 2);
      ctx.fill();
    }

    rafId = requestAnimationFrame(drawFrame);
  }

  function startAnimationLoop() {
    if (rafId) cancelAnimationFrame(rafId);
    lastTs = 0;
    buildParticlesForLine(getLine());
    rafId = requestAnimationFrame(drawFrame);
  }

  /* ---- Shell Mount (runs on init and language change only) ---- */
  function mountShell() {
    const line = getLine();
    ROOT.innerHTML = `
      <!-- Command Control Strip: 4 Visual Lines + Capacity Tiers + Playback -->
      <div class="sim-controls">
        <div class="sim-line-tabs" id="simLineTabs" role="tablist">
          ${LINES.map((l, idx) => `
            <button type="button" class="sim-line-tab ${l.id === state.lineId ? "active" : ""}" data-sim-line="${l.id}" role="tab" aria-selected="${l.id === state.lineId}">
              <img src="${l.image}" alt="" class="sim-tab-thumb" />
              <span class="sim-tab-meta">
                <span class="sim-tab-idx">0${idx + 1}</span>
                <span class="sim-tab-name">${esc(loc(l.name))}</span>
              </span>
            </button>
          `).join("")}
        </div>
        <div class="sim-controls-right">
          <div class="sim-tier-group">
            <span class="sim-tier-label">${esc(tr("capLabel"))}</span>
            <div class="sim-tier-pills" id="simTierPills"></div>
          </div>
          <div class="sim-action-btns">
            <button type="button" class="sim-ctrl-btn ${state.tourActive ? "active" : ""}" id="simTourBtn">${esc(state.tourActive ? tr("tourStop") : tr("tourStart"))}</button>
            <button type="button" class="sim-ctrl-btn" id="simPauseBtn">${esc(state.paused ? tr("play") : tr("pause"))}</button>
            <button type="button" class="sim-ctrl-btn" id="simResetBtn">${esc(tr("reset"))}</button>
          </div>
        </div>
      </div>

      <!-- Main Split Workspace: Photorealistic 3D Viewport + Stepper | Multi-Model Inspector -->
      <div class="sim-workspace">
        <div class="sim-stage-column">
          <div class="sim-photo-stage ${state.paused ? "sim-paused" : ""}" id="simPhotoStage">
            <div class="sim-scene-wrap" id="simSceneWrap">
              <div class="sim-scene-stage-inner" id="simSceneStageInner">
                <img src="${line.image}" alt="${esc(loc(line.name))}" class="sim-scene-img" id="simSceneImg" />
                <div class="sim-scene-vignette"></div>
                <canvas class="sim-physics-canvas" id="simPhysicsCanvas" aria-hidden="true"></canvas>
                <div id="simHotspotsLayer"></div>
              </div>

              <!-- Top-Left Live Telemetry HUD -->
              <div class="sim-hud-telemetry" id="simTelemetryHud"></div>

              <!-- Top-Right View Badge -->
              <div class="sim-hud-badge">
                <span class="sim-pulse-dot"></span>
                <span>${esc(tr("viewBadge"))}</span>
              </div>

              <!-- Bottom-Left Live Stream Legend -->
              <div class="sim-hud-legend">
                <span><i class="sim-dot sim-dot-raw"></i>${esc(tr("legendRaw"))}</span>
                <span><i class="sim-dot sim-dot-crushed"></i>${esc(tr("legendCrushed"))}</span>
                <span><i class="sim-dot sim-dot-return"></i>${esc(tr("legendReturn"))}</span>
                <span><i class="sim-dot sim-dot-final"></i>${esc(tr("legendFinal"))}</span>
              </div>
            </div>
          </div>

          <!-- 5-Step Interactive Pipeline Stepper -->
          <div class="sim-stepper" id="simStepper" role="tablist" aria-label="Production stages"></div>
        </div>

        <!-- Right Interactive Multi-Model Inspector Panel -->
        <aside class="sim-inspector" id="simInspector"></aside>
      </div>

      <!-- Bottom Live Bill-of-Equipment Summary Bar -->
      <div class="sim-summary-bar" id="simSummaryBar"></div>
    `;

    bindShellEvents();
    updateLineScene(true);
    startAnimationLoop();
  }

  /* ---- Update Line Scene (runs only when switching production line or initial mount) ---- */
  function updateLineScene(immediate) {
    const line = getLine();
    const sceneImg = document.getElementById("simSceneImg");
    if (sceneImg) {
      if (immediate) {
        sceneImg.src = line.image;
        sceneImg.alt = loc(line.name);
      } else {
        sceneImg.classList.add("is-fading");
        setTimeout(() => {
          sceneImg.src = line.image;
          sceneImg.alt = loc(line.name);
          sceneImg.classList.remove("is-fading");
        }, 120);
      }
    }

    // Rebuild Tier Pills for this line (TPH vs TPD)
    const tierPills = document.getElementById("simTierPills");
    if (tierPills) {
      tierPills.innerHTML = line.tiers.map((tier, idx) => `
        <button type="button" class="sim-tier-pill ${idx === state.tierIdx ? "active" : ""}" data-sim-tier="${idx}">${esc(tier)}</button>
      `).join("");
    }

    // Rebuild 5 Calibrated Real-Machine Hotspots
    const hotspotsLayer = document.getElementById("simHotspotsLayer");
    if (hotspotsLayer) {
      hotspotsLayer.innerHTML = line.stages.map((st, idx) => {
        const sel = state.selections[idx] || { machineId: st.machines[0], modelCode: st.defaults[0] };
        const isActive = idx === state.activeStageIdx;
        return `
          <button type="button"
            class="sim-hotspot ${isActive ? "active" : ""} sim-hotspot--${st.dir || "top"}"
            style="left:${st.x}%;top:${st.y}%;"
            data-sim-stage="${idx}"
            aria-label="${esc(loc(st.role))} ${esc(sel.modelCode)}">
            <span class="sim-pin-ring"></span>
            <span class="sim-pin-core">0${idx + 1}</span>
            <span class="sim-pin-card">
              <span class="sim-pin-role">${esc(loc(st.role))}</span>
              <span class="sim-pin-model" data-hotspot-model="${idx}">${esc(sel.modelCode)}</span>
            </span>
            ${isActive && !state.hasInteracted ? `<span class="sim-click-callout" id="simClickCallout">${esc(tr("clickHint"))}</span>` : ""}
          </button>
        `;
      }).join("");
    }

    // Rebuild 5-Step Pipeline Stepper
    const stepper = document.getElementById("simStepper");
    if (stepper) {
      stepper.innerHTML = line.stages.map((st, idx) => {
        const sel = state.selections[idx] || { modelCode: st.defaults[0] };
        const isActive = idx === state.activeStageIdx;
        return `
          <button type="button" class="sim-step-btn ${isActive ? "active" : ""}" data-sim-stage="${idx}" role="tab" aria-selected="${isActive}">
            <span class="sim-step-head">
              <span class="sim-step-num">0${idx + 1}</span>
              <span class="sim-step-role">${esc(loc(st.role))}</span>
            </span>
            <span class="sim-step-model" data-stepper-model="${idx}">${esc(sel.modelCode)}</span>
          </button>
        `;
      }).join("");
    }

    buildParticlesForLine(line);
    // Preload stage equipment thumbnails so inspector imagery appears immediately
    line.stages.forEach((st) => {
      (st.machines || []).forEach((mid) => {
        const m = findMachine(mid);
        if (m && m.image) {
          const preload = new Image();
          preload.src = m.image;
        }
      });
    });
    updateInteractiveState();
  }

  /* ---- Flicker-Free Partial Update (runs on stage/model/tier click without resetting canvas) ---- */
  function updateInteractiveState() {
    const line = getLine();
    const activeStage = line.stages[state.activeStageIdx] || line.stages[0];
    const activeSel = state.selections[state.activeStageIdx] || { machineId: activeStage.machines[0], modelCode: "" };
    const activeMachine = findMachine(activeSel.machineId);
    const variants = getMachineVariants(activeMachine);
    const totalKw = state.selections.reduce((acc, s) => acc + (s.powerKw || 0), 0);

    // 1. Line tabs & tier pills active state
    ROOT.querySelectorAll("[data-sim-line]").forEach((btn) => {
      const isMatch = btn.getAttribute("data-sim-line") === state.lineId;
      btn.classList.toggle("active", isMatch);
      btn.setAttribute("aria-selected", String(isMatch));
    });
    ROOT.querySelectorAll("[data-sim-tier]").forEach((btn) => {
      btn.classList.toggle("active", Number(btn.getAttribute("data-sim-tier")) === state.tierIdx);
    });

    // 2. Photo stage paused state & buttons
    const photoStage = document.getElementById("simPhotoStage");
    if (photoStage) photoStage.classList.toggle("sim-paused", state.paused);
    const pauseBtn = document.getElementById("simPauseBtn");
    if (pauseBtn) pauseBtn.textContent = state.paused ? tr("play") : tr("pause");
    const tourBtn = document.getElementById("simTourBtn");
    if (tourBtn) {
      tourBtn.classList.toggle("active", state.tourActive);
      tourBtn.textContent = state.tourActive ? tr("tourStop") : tr("tourStart");
    }

    // 3. Hotspots & Stepper sync (without destroying DOM)
    ROOT.querySelectorAll(".sim-hotspot").forEach((el) => {
      const idx = Number(el.getAttribute("data-sim-stage"));
      const sel = state.selections[idx];
      el.classList.toggle("active", idx === state.activeStageIdx);
      const modelEl = el.querySelector(`[data-hotspot-model="${idx}"]`);
      if (modelEl && sel) modelEl.textContent = sel.modelCode;
    });
    if (state.hasInteracted) {
      const callout = document.getElementById("simClickCallout");
      if (callout) callout.remove();
    }

    ROOT.querySelectorAll(".sim-step-btn").forEach((el) => {
      const idx = Number(el.getAttribute("data-sim-stage"));
      const sel = state.selections[idx];
      const isAct = idx === state.activeStageIdx;
      el.classList.toggle("active", isAct);
      el.setAttribute("aria-selected", String(isAct));
      const modelEl = el.querySelector(`[data-stepper-model="${idx}"]`);
      if (modelEl && sel) modelEl.textContent = sel.modelCode;
    });

    // 4. Live Telemetry HUD
    const hud = document.getElementById("simTelemetryHud");
    if (hud) {
      hud.innerHTML = `
        <div class="sim-hud-item">
          <span class="sim-hud-k">${esc(tr("hudCap"))}</span>
          <strong class="sim-hud-v">${esc(line.tiers[state.tierIdx])}</strong>
        </div>
        <div class="sim-hud-item">
          <span class="sim-hud-k">${esc(tr("hudActive"))}</span>
          <strong class="sim-hud-v sim-hud-accent">${esc(activeSel.modelCode)}</strong>
        </div>
        ${totalKw > 0 ? `
        <div class="sim-hud-item sim-hud-power">
          <span class="sim-hud-k">${esc(tr("hudPower"))}</span>
          <strong class="sim-hud-v">~${totalKw} kW</strong>
        </div>` : ""}
      `;
    }

    // 5. Right Multi-Model Inspector
    const inspector = document.getElementById("simInspector");
    if (inspector) {
      inspector.innerHTML = `
        <div class="sim-insp-inner sim-insp-enter">
          <div class="sim-insp-head">
            <div>
              <div class="sim-insp-kicker">${esc(tr("activeStage"))} · 0${state.activeStageIdx + 1}</div>
              <h2 class="sim-insp-title">${esc(loc(activeStage.role))}</h2>
            </div>
            <button type="button" class="btn btn-outline-light btn-sm" id="simOpenFullSpecBtn">${esc(tr("btnFullSheet"))}</button>
          </div>

          ${activeStage.machines.length > 1 ? `
            <div class="sim-alt-row">
              <span class="sim-alt-label">${esc(tr("altMachines"))}</span>
              <div class="sim-alt-pills">
                ${activeStage.machines.map((mid) => {
                  const m = findMachine(mid);
                  return `<button type="button" class="sim-alt-pill ${mid === activeSel.machineId ? "active" : ""}" data-sim-alt="${mid}">${esc(m ? loc(m.name) : mid)}</button>`;
                }).join("")}
              </div>
            </div>
          ` : ""}

          <div class="sim-insp-preview">
            <img src="${esc((activeMachine && activeMachine.image) ? activeMachine.image : "assets/products/jaw-crusher.webp")}" alt="${esc(activeMachine ? loc(activeMachine.name) : "")}" class="sim-insp-img" width="84" height="64" loading="eager" decoding="async" onerror="this.onerror=null;this.src='assets/products/jaw-crusher.webp';" />
            <div>
              <div class="sim-insp-mname">${esc(activeMachine ? loc(activeMachine.name) : "")}</div>
              <p class="sim-insp-mdesc">${esc(activeMachine ? loc(activeMachine.shortDesc) : "")}</p>
            </div>
          </div>

          ${activeStage.engNote ? `
            <div class="sim-eng-note">
              <div class="sim-eng-note-kicker">${esc(tr("engNoteTitle"))}</div>
              <p>${esc(loc(activeStage.engNote))}</p>
            </div>
          ` : ""}

          <div class="sim-models-heading">${esc(tr("selectModelTitle"))}</div>
          <div class="sim-models-list">
            ${variants.map((v) => {
              const isChosen = v.code === activeSel.modelCode || v.code === activeSel.matchCode;
              return `
                <button type="button" class="sim-model-row ${isChosen ? "active" : ""}" data-sim-pick-model="${esc(v.code)}" data-sim-pick-kw="${v.kw}">
                  <div class="sim-model-main">
                    <span class="sim-model-code">${esc(v.code)}</span>
                    <span class="sim-model-badge">${isChosen ? esc(tr("selectedTag")) : esc(v.cap)}</span>
                  </div>
                  <div class="sim-model-meta">
                    <span>${esc(tr("colFeed"))}: <strong>${esc(v.feed)}</strong></span>
                    <span>${esc(tr("colCap"))}: <strong>${esc(v.cap)}</strong></span>
                    <span>${esc(tr("colPower"))}: <strong>${esc(v.power)}</strong></span>
                  </div>
                </button>
              `;
            }).join("")}
          </div>
        </div>
      `;
    }

    // 6. Bottom Live Bill-of-Equipment Summary Bar
    const summaryBar = document.getElementById("simSummaryBar");
    if (summaryBar) {
      summaryBar.innerHTML = `
        <div class="sim-summary-left">
          <span class="sim-summary-kicker">${esc(tr("summaryLabel"))} · ${esc(line.tiers[state.tierIdx])}</span>
          <div class="sim-summary-chips">
            ${state.selections.map((s, i) => `
              <button type="button" class="sim-summary-chip ${i === state.activeStageIdx ? "active" : ""}" data-sim-stage="${i}">
                <span class="sim-chip-num">0${i + 1}</span>
                <span>${esc(s.modelCode)}</span>
              </button>
            `).join("")}
          </div>
        </div>
        <div class="sim-summary-right">
          ${totalKw > 0 ? `<div class="sim-power-box"><span>${esc(tr("estPower"))}</span><strong>~${totalKw} kW</strong></div>` : ""}
          <button type="button" class="btn btn-primary" id="simQuoteLineBtn">${esc(tr("btnQuoteLine"))}</button>
        </div>
      `;
    }
  }

  /* ---- Delegated Shell Events (bound once per mountShell) ---- */
  function bindShellEvents() {
    ROOT.onclick = (e) => {
      const lineBtn = e.target.closest("[data-sim-line]");
      if (lineBtn) {
        const nextLine = lineBtn.getAttribute("data-sim-line");
        if (nextLine && nextLine !== state.lineId) {
          stopTour();
          state.hasInteracted = true;
          state.lineId = nextLine;
          state.tierIdx = 1;
          state.activeStageIdx = 1;
          initLineSelections();
          updateLineScene(false);
        }
        return;
      }

      const tierBtn = e.target.closest("[data-sim-tier]");
      if (tierBtn) {
        stopTour();
        state.hasInteracted = true;
        state.tierIdx = Number(tierBtn.getAttribute("data-sim-tier")) || 0;
        initLineSelections();
        updateInteractiveState();
        return;
      }

      const stageBtn = e.target.closest("[data-sim-stage]");
      if (stageBtn) {
        stopTour();
        state.hasInteracted = true;
        state.activeStageIdx = Number(stageBtn.getAttribute("data-sim-stage")) || 0;
        updateInteractiveState();
        return;
      }

      const altBtn = e.target.closest("[data-sim-alt]");
      if (altBtn) {
        stopTour();
        state.hasInteracted = true;
        const newMid = altBtn.getAttribute("data-sim-alt");
        const mach = findMachine(newMid);
        const variants = getMachineVariants(mach);
        const pick = variants[Math.min(state.tierIdx, Math.max(0, variants.length - 1))] || variants[0];
        state.selections[state.activeStageIdx] = {
          machineId: newMid,
          modelCode: pick ? pick.code : newMid,
          matchCode: pick ? pick.code : newMid,
          powerKw: pick ? pick.kw : 0
        };
        updateInteractiveState();
        return;
      }

      const modelBtn = e.target.closest("[data-sim-pick-model]");
      if (modelBtn) {
        stopTour();
        state.hasInteracted = true;
        const code = modelBtn.getAttribute("data-sim-pick-model");
        const kw = Number(modelBtn.getAttribute("data-sim-pick-kw")) || 0;
        state.selections[state.activeStageIdx].modelCode = code;
        state.selections[state.activeStageIdx].matchCode = code;
        state.selections[state.activeStageIdx].powerKw = kw;
        updateInteractiveState();
        return;
      }

      if (e.target.closest("#simTourBtn")) {
        if (state.tourActive) stopTour();
        else startTour();
        return;
      }

      if (e.target.closest("#simPauseBtn")) {
        state.paused = !state.paused;
        updateInteractiveState();
        return;
      }

      if (e.target.closest("#simResetBtn")) {
        stopTour();
        state.paused = false;
        initLineSelections();
        updateInteractiveState();
        return;
      }

      if (e.target.closest("#simOpenFullSpecBtn")) {
        stopTour();
        const sel = state.selections[state.activeStageIdx];
        if (sel && window.DIANZAN_APP) {
          window.DIANZAN_APP.openSpecModal(sel.machineId, sel.modelCode);
        }
        return;
      }

      if (e.target.closest("#simQuoteLineBtn")) {
        stopTour();
        const line = getLine();
        const cap = line.tiers[state.tierIdx];
        const modelList = state.selections.map((s, i) => `0${i + 1} ${loc(line.stages[i].role)}: ${s.modelCode}`).join(" | ");
        const summary = `${loc(line.name)} (${cap})`;
        if (window.DIANZAN_APP) {
          window.DIANZAN_APP.prefillCustomLine({
            materialKey: line.materialKey,
            plantTypeKey: line.plantTypeKey,
            capacity: cap,
            selectedSummary: summary,
            notes: `3D Interactive Plant Selection:\n${summary}\n${modelList}`
          });
        }
      }
    };

    // Subtle pointer parallax on desktop hover (respects reduced motion)
    const sceneWrap = document.getElementById("simSceneWrap");
    const stageInner = document.getElementById("simSceneStageInner");
    const canParallax = window.matchMedia && window.matchMedia("(hover: hover) and (prefers-reduced-motion: no-preference)").matches;
    if (sceneWrap && stageInner && canParallax) {
      sceneWrap.addEventListener("pointermove", (ev) => {
        const rect = sceneWrap.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const nx = (ev.clientX - rect.left) / rect.width - 0.5;
        const ny = (ev.clientY - rect.top) / rect.height - 0.5;
        const px = (-nx * 8).toFixed(2);
        const py = (-ny * 6).toFixed(2);
        if (parallaxRaf) cancelAnimationFrame(parallaxRaf);
        parallaxRaf = requestAnimationFrame(() => {
          stageInner.style.setProperty("--px", `${px}px`);
          stageInner.style.setProperty("--py", `${py}px`);
          stageInner.style.setProperty("--ps", "1.018");
        });
      });
      sceneWrap.addEventListener("pointerleave", () => {
        if (parallaxRaf) cancelAnimationFrame(parallaxRaf);
        stageInner.style.setProperty("--px", "0px");
        stageInner.style.setProperty("--py", "0px");
        stageInner.style.setProperty("--ps", "1");
      });
    }
  }

  // Keyboard arrow stepping when focus is inside the simulator section
  document.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const tag = (document.activeElement && document.activeElement.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    const simSec = document.getElementById("live-simulator");
    if (!simSec || !simSec.contains(document.activeElement)) return;
    e.preventDefault();
    stopTour();
    state.hasInteracted = true;
    const len = getLine().stages.length;
    state.activeStageIdx = e.key === "ArrowRight"
      ? (state.activeStageIdx + 1) % len
      : (state.activeStageIdx - 1 + len) % len;
    updateInteractiveState();
  });

  window.addEventListener("dz:langchange", (e) => {
    if (e.detail && e.detail.lang) {
      state.lang = e.detail.lang;
      mountShell();
    }
  });

  // Public API for cross-linking from below-the-fold cards
  window.DIANZAN_SIM = {
    loadLine(lineId) {
      if (!LINES.some((l) => l.id === lineId)) return;
      stopTour();
      state.hasInteracted = true;
      state.lineId = lineId;
      state.tierIdx = 1;
      state.activeStageIdx = 1;
      initLineSelections();
      updateLineScene(false);
      const sec = document.getElementById("live-simulator");
      if (sec) sec.scrollIntoView({ behavior: "smooth", block: "start" });
      const photoStage = document.getElementById("simPhotoStage");
      if (photoStage) {
        photoStage.classList.add("rfq-pulse-highlight");
        setTimeout(() => photoStage.classList.remove("rfq-pulse-highlight"), 1200);
      }
    }
  };

  initLineSelections();
  mountShell();
})();
