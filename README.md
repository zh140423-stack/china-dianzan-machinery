# DIANZAN Machinery 本地预览

运行 `python3 -m http.server 8090 --bind 127.0.0.1`，打开 http://127.0.0.1:8090/ 。三个页面共用 data.js、app.js 与 styles.css，无后台、无自动发送。询价只生成预览。

- data.js 的 SITE_CONFIG 为联系信息主来源，静态 HTML 的备用链接也须同步。邮箱沿用整机英文单页画册。发布前核实邮箱收件、域名、robots.txt 及 sitemap.xml。
- PRODUCT_SERIES 中每张卡列出系列或型号示例。columns 指向 UI_TEXT 中的多语表头，单元格以 @ 开头时按语言查词。公开样本的来源见 source。订货前确认供应商和技术协议。
- PLANT_SOLUTIONS 定义十二套参考流程和询价映射，materialKey 对应 materials，plantKey 对应 plantTypes。吨/时按砂石进料，吨/天按原矿处理。示意图不作为交付或性能证明。
- 图片来自既有素材、整机单页画册及新增设备示意图。最终以实际供货图纸和照片为准。

生产线通过 equipment[].id 关联产品，variant 对应规格表首列，kind 标记可选、备选或集成，featured 为主图用的设备 ID。新增未定型设备以选型条件替代额定参数。图片含 AI 生成示意，发布前应按实际供应商资料核对。

## 独立站流量统计（GA4 / Yandex Metrica）
- 本站使用独立统计模块 `analytics.js`（默认静默不发请求，避免无 ID 报错）。
- 创建 `dianzanmachinery.com` 专属 GA4 媒体资源后，只需在 `analytics.js` 顶部 `ga4Id: ""` 中填入 `G-XXXXXXXXXX` 即可自动启用全站页面浏览、WhatsApp/Email 点击及 RFQ 表单事件追踪。
