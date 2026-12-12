// DocDabba pitch deck. Run: node build.js  -> DocDabba-Pitch-Deck.pptx
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");
const fs = require("fs");
const path = require("path");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ASSETS = path.join(__dirname, "..", "teaser-two-words", "assets");
const BRAND = path.join(__dirname, "..", "..", "frontend", "public", "brand");
const HEX = { ink: "1F1A17", white: "FFFFFF", green: "0E4B45", cream: "FBF3DF", terra: "B84A27", gold: "F2AE1C", sage: "3D6B59", biro: "1D3A8A", red: "D3312A", muted: "7A7064" };
const THEME = {
  name: "DocDabba",
  headFontFace: "Georgia",
  bodyFontFace: "Calibri",
  colors: { dk1: HEX.ink, lt1: HEX.white, dk2: HEX.green, lt2: HEX.cream, accent1: HEX.terra, accent2: HEX.gold, accent3: HEX.sage, accent4: HEX.biro, accent5: HEX.red, accent6: HEX.muted, hlink: HEX.biro, folHlink: HEX.sage },
};

// ---------- image helpers
async function photo(file, wIn, hIn, radiusIn = 0.18, pos = "centre") {
  const W = Math.round(wIn * 220), H = Math.round(hIn * 220), r = Math.round(radiusIn * 220);
  let img = sharp(path.join(ASSETS, file)).resize(W, H, { fit: "cover", position: pos });
  if (r > 0) {
    const mask = Buffer.from(`<svg width="${W}" height="${H}"><rect width="${W}" height="${H}" rx="${r}" ry="${r}"/></svg>`);
    img = img.composite([{ input: mask, blend: "dest-in" }]).png();
  } else img = img.jpeg({ quality: 86 });
  const buf = await img.toBuffer();
  return (r > 0 ? "image/png;base64," : "image/jpeg;base64,") + buf.toString("base64");
}
async function icon(Comp, hex, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: px }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}
async function svgFile(file, px = 900) {
  return "image/png;base64," + (await sharp(path.join(BRAND, file), { density: 300 }).resize({ width: px }).png().toBuffer()).toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
  pres.title = "DocDabba: pitch deck";
  pres.author = "DocDabba";
  pres.company = "DocDabba";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  const logoDark = await svgFile("docdabba-logo-horizontal.svg");
  const logoLight = await svgFile("docdabba-logo-horizontal-reversed.svg");
  const LOGO_RATIO = 1194.97 / 252;

  // ---------- layouts
  const footer = (logo, numColor) => [
    { image: { data: logo, x: 0.6, y: 5.17, w: 0.2 * LOGO_RATIO, h: 0.2 } },
  ];
  pres.defineSlideMaster({
    title: "LIGHT", background: { color: HEX.cream },
    objects: [...footer(logoDark), { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 8.8, h: 0.85, fontFace: THEME.headFontFace, fontSize: 26, bold: true, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "" } }],
    slideNumber: { x: 9.0, y: 5.13, w: 0.4, h: 0.28, fontFace: THEME.bodyFontFace, fontSize: 10, color: C.accent6, align: "right" },
  });
  pres.defineSlideMaster({
    title: "LIGHT_LEFT", background: { color: HEX.cream },
    objects: [...footer(logoDark), { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 5.0, h: 1.1, fontFace: THEME.headFontFace, fontSize: 26, bold: true, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "" } }],
    slideNumber: { x: 5.0, y: 5.13, w: 0.4, h: 0.28, fontFace: THEME.bodyFontFace, fontSize: 10, color: C.accent6, align: "right" },
  });
  pres.defineSlideMaster({
    title: "DARK", background: { color: HEX.green },
    objects: [...footer(logoLight), { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 8.8, h: 0.85, fontFace: THEME.headFontFace, fontSize: 26, bold: true, color: C.background2, align: "left", valign: "top", margin: 0 }, text: "" } }],
    slideNumber: { x: 9.0, y: 5.13, w: 0.4, h: 0.28, fontFace: THEME.bodyFontFace, fontSize: 10, color: C.background2, align: "right" },
  });
  pres.defineSlideMaster({ title: "COVER", background: { color: HEX.green }, objects: [] });

  const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontFace: THEME.bodyFontFace, ...o });
  const circleIcon = async (s, Comp, x, y, d, fill, iconHex, name) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: name + " circle" });
    s.addImage({ data: await icon(Comp, iconHex), x: x + d * 0.26, y: y + d * 0.26, w: d * 0.48, h: d * 0.48, altText: name });
  };
  const card = (s, x, y, w, h, fill, name) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { type: "none" }, objectName: name,
      shadow: { type: "outer", color: "1F1A17", opacity: 0.12, blur: 8, offset: 2, angle: 90 } });

  // =========================================================== 1. Cover
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "COVER", sectionTitle: "Opening" });
  s.addImage({ data: await photo("p_16052430.jpg", 4.6, 5.625, 0, "north"), x: 5.4, y: 0, w: 4.6, h: 5.625, altText: "Engraved steel tiffin carrier" });
  s.addImage({ data: logoLight, x: 0.6, y: 0.6, w: 0.34 * LOGO_RATIO, h: 0.34, altText: "DocDabba logo" });
  T(s, [{ text: "Not a restaurant.", options: { breakLine: true } }, { text: "A recovery diet.", options: { italic: true, color: C.accent2 } }],
    { x: 0.6, y: 1.55, w: 4.6, h: 1.6, fontFace: THEME.headFontFace, fontSize: 36, bold: true, color: C.background2, valign: "top" });
  T(s, "India’s pathya food platform: home-cooked recovery meals for people who are ill, delivered at fixed times.",
    { x: 0.6, y: 3.25, w: 4.4, h: 0.9, fontSize: 16, color: C.background2, valign: "top" });
  T(s, "Pitch deck · December 2026", { x: 0.6, y: 4.85, w: 4.4, h: 0.3, fontSize: 12, color: C.accent2 });
  s.addNotes("DocDabba is a pathya food platform: the food a sick or recovering person needs, cooked by women at home, delivered at fixed times.");

  // =========================================================== 2. Problem
  pres.addSection({ title: "Problem" });
  s = pres.addSlide({ masterName: "LIGHT_LEFT", sectionTitle: "Problem" });
  s.addText("The doctor says “eat light”. Nobody delivers it", { placeholder: "title" });
  s.addImage({ data: await photo("p_6010789.jpg", 3.9, 5.625, 0, "centre"), x: 6.1, y: 0, w: 3.9, h: 5.625, altText: "Doctor writing on a patient chart" });
  T(s, "Light food", { x: 7.05, y: 3.0, w: 2.4, h: 0.6, fontFace: "Ink Free", fontSize: 30, bold: true, color: C.accent4, rotate: -18 });
  const people = [
    [fa.FaBriefcase, "The busy family", "Everyone works. When one person falls ill, someone has to cook twice: family food, and mild food for the patient."],
    [fa.FaBed, "The student or worker in a PG", "The PG cooks one menu for all. So they take leave and go home just to eat right."],
    [fa.FaUser, "The person living alone", "Too weak to cook, and never learnt Amma’s recovery recipes."],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.75 + i * 1.05;
    await circleIcon(s, people[i][0], 0.6, y, 0.62, HEX.terra, HEX.cream, people[i][1]);
    T(s, people[i][1], { x: 1.42, y: y - 0.02, w: 4.3, h: 0.32, fontSize: 16, bold: true, color: C.text1 });
    T(s, people[i][2], { x: 1.42, y: y + 0.3, w: 4.3, h: 0.6, fontSize: 13, color: C.text1, valign: "top" });
  }
  s.addNotes("Discharge papers give tablets with exact timings, and two words about food. The three people who fall into this gap.");

  // =========================================================== 3. The gap
  s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Problem" });
  s.addText("Biryani is one tap away. Ganji isn’t", { placeholder: "title" });
  const gap = [
    ["p_5410401.jpg", "On every food app", "Biryani, burgers, desserts, even a bag of ice cubes", HEX.terra],
    ["p_32835478.jpg", "On no food app", "Ragi kanji, rice ganji, moong dal khichdi, a flask of hot water", HEX.sage],
  ];
  for (let i = 0; i < 2; i++) {
    const x = 0.6 + i * 4.5;
    s.addImage({ data: await photo(gap[i][0], 4.3, 2.35, 0.15), x, y: 1.4, w: 4.3, h: 2.35, altText: gap[i][1] });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.18, y: 1.58, w: 1.95, h: 0.4, rectRadius: 0.2, fill: { color: gap[i][3] }, line: { type: "none" }, objectName: "label " + i });
    T(s, gap[i][1], { x: x + 0.18, y: 1.58, w: 1.95, h: 0.4, fontSize: 13, bold: true, color: C.background2, align: "center", valign: "middle" });
    T(s, gap[i][2], { x, y: 3.85, w: 4.3, h: 0.55, fontSize: 14, color: C.text1, valign: "top" });
  }
  T(s, [{ text: "Pathya", options: { italic: true, bold: true, color: C.accent1 } }, { text: " food is light, warm and simple, eaten at fixed times. Every Indian grandmother knows it. No restaurant makes it." }],
    { x: 0.6, y: 4.45, w: 8.8, h: 0.5, fontSize: 14, color: C.text1, valign: "top" });

  // =========================================================== 4. Solution
  pres.addSection({ title: "Solution" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Solution" });
  s.addText("A food app, rebuilt for recovery", { placeholder: "title" });
  const hdr = (t, fill, col) => ({ text: t, options: { bold: true, fontSize: 14, color: col, fill: { color: fill }, fontFace: THEME.bodyFontFace } });
  const cell = (t, o = {}) => ({ text: t, options: { fontSize: 13, color: HEX.ink, fontFace: THEME.bodyFontFace, ...o } });
  const rows = [
    ["The restaurant", "A home amma: an Indian woman cooking pathya food in her own kitchen"],
    ["The customer", "A patient recovering from typhoid first, later surgery, pregnancy and more"],
    ["The menu", "Set for the illness and approved by a Registered Dietitian"],
    ["When food comes", "Fixed morning, afternoon and evening slots, chosen once in the plan"],
    ["The delivery", "Same delivery riders, on one route: one ride, many doors"],
  ];
  s.addTable([[hdr("In a food-delivery app", HEX.terra, HEX.cream), hdr("In DocDabba", HEX.gold, HEX.ink)],
    ...rows.map((r, i) => [cell(r[0], { bold: true, fill: { color: i % 2 ? "F3E9D2" : HEX.cream } }), cell(r[1], { fill: { color: i % 2 ? "F3E9D2" : HEX.cream } })])],
    { x: 0.6, y: 1.4, w: 8.8, colW: [2.6, 6.2], rowH: 0.48, border: { type: "solid", pt: 1, color: HEX.green }, valign: "middle", margin: [0.06, 0.14, 0.06, 0.14] });
  T(s, "Families can take a 7- or 15-day plan, or order a single item like ganji or a flask of hot water.",
    { x: 0.6, y: 4.5, w: 8.8, h: 0.4, fontSize: 14, italic: true, color: C.accent2 });

  // =========================================================== 5. How it works
  s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Solution" });
  s.addText("How an order moves", { placeholder: "title" });
  const steps = [
    [fa.FaFileMedical, "Prescription", "Family uploads the discharge note or sends it on WhatsApp"],
    [fa.FaUserMd, "Approved", "A 7-day plan is drafted from our protocol; a Registered Dietitian signs it off"],
    [fa.FaRupeeSign, "Pay first", "UPI before cooking, so groceries are bought with the family’s money"],
    [fa.FaUtensils, "Amma cooks", "Home cook follows the prep sheet and films a short cooking video"],
    [fa.FaMotorcycle, "On time", "One rider, one route, many doors, at the plan’s fixed slots"],
  ];
  for (let i = 0; i < 5; i++) {
    const x = 0.6 + i * 1.78;
    card(s, x, 1.45, 1.62, 3.15, HEX.white, "step " + (i + 1));
    await circleIcon(s, steps[i][0], x + 0.5, 1.68, 0.62, i === 1 ? HEX.gold : HEX.green, i === 1 ? HEX.ink : HEX.cream, steps[i][1]);
    T(s, String(i + 1), { x: x + 0.12, y: 1.55, w: 0.3, h: 0.3, fontSize: 12, bold: true, color: C.accent6 });
    T(s, steps[i][1], { x: x + 0.12, y: 2.45, w: 1.38, h: 0.5, fontSize: 15, bold: true, color: C.text1, align: "center", valign: "top" });
    T(s, steps[i][2], { x: x + 0.12, y: 2.95, w: 1.38, h: 1.55, fontSize: 12, color: C.text1, align: "center", valign: "top" });
  }
  T(s, "Orders close at 8 PM. The app totals every dish into one prep sheet per cook and one route per rider.",
    { x: 0.6, y: 4.72, w: 8.8, h: 0.35, fontSize: 13, italic: true, color: C.text2 });

  // =========================================================== 6. Trust: cooking video
  s = pres.addSlide({ masterName: "LIGHT_LEFT", sectionTitle: "Solution" });
  s.addText("Every order comes with a cooking video", { placeholder: "title" });
  s.addImage({ data: await photo("p_26246231.jpg", 3.9, 5.625, 0, "centre"), x: 6.1, y: 0, w: 3.9, h: 5.625, altText: "Steaming pot on a gas stove" });
  const vid = [
    [fa.FaCheckCircle, "Plan confirmed and paid"],
    [fa.FaVideo, "Amma films her hands and pots while cooking"],
    [fa.FaMotorcycle, "The rider delivers the sealed dabba"],
    [fa.FaWhatsapp, "The video reaches the family on WhatsApp"],
  ];
  for (let i = 0; i < 4; i++) {
    const y = 1.75 + i * 0.68;
    await circleIcon(s, vid[i][0], 0.6, y, 0.5, i === 3 ? HEX.gold : HEX.sage, i === 3 ? HEX.ink : HEX.cream, vid[i][1]);
    T(s, vid[i][1], { x: 1.28, y: y + 0.08, w: 4.4, h: 0.36, fontSize: 15, color: C.text1 });
  }
  card(s, 0.6, 4.5, 5.1, 0.55, HEX.white, "content note");
  T(s, "The same clips become honest social content, only with the cook’s and family’s consent.",
    { x: 0.75, y: 4.5, w: 4.85, h: 0.55, fontSize: 12, color: C.text1, valign: "middle" });

  // =========================================================== 7. Product
  pres.addSection({ title: "Product" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Product" });
  s.addText("The MVP is already built", { placeholder: "title" });
  const tiles = [
    [fa.FaFileMedical, "Prescription reader", "Reads each page twice; images are never stored"],
    [fa.FaShieldAlt, "Rule engine", "Condition protocols, a Red List of foods, allergy and medicine checks"],
    [fa.FaUserMd, "Dietitian dashboard", "Nothing is cooked until a dietitian approves the plan"],
    [fa.FaClipboardList, "Kitchen prep sheet", "Every dish for tomorrow, totalled at 8 PM"],
    [fa.FaRoute, "Delivery sheet", "Names, addresses and slots for one route"],
    [fa.FaExchangeAlt, "Family tracking", "Track orders, swap dishes for safe ones, skip or pause days"],
  ];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + (i % 3) * 2.98, y = 1.4 + Math.floor(i / 3) * 1.6;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.82, h: 1.45, rectRadius: 0.12, fill: { color: HEX.sage }, line: { type: "none" }, objectName: "tile " + tiles[i][1] });
    await circleIcon(s, tiles[i][0], x + 0.18, y + 0.2, 0.5, HEX.gold, HEX.ink, tiles[i][1]);
    T(s, tiles[i][1], { x: x + 0.82, y: y + 0.22, w: 1.9, h: 0.45, fontSize: 15, bold: true, color: C.background2, valign: "middle" });
    T(s, tiles[i][2], { x: x + 0.18, y: y + 0.78, w: 2.5, h: 0.6, fontSize: 12, color: C.background2, valign: "top" });
  }
  T(s, "FastAPI · Next.js · PostgreSQL-ready · OpenAI vision for reading only · UPI · WhatsApp templates",
    { x: 0.6, y: 4.68, w: 8.8, h: 0.3, fontSize: 12, color: C.accent2 });
  s.addNotes("The AI only copies words from the prescription. Fixed rules decide what they mean, and a Registered Dietitian approves every plan.");

  // =========================================================== 8. Market
  pres.addSection({ title: "Market" });
  s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Market" });
  s.addText("Start narrow: typhoid, one town", { placeholder: "title" });
  const stats = [
    ["4.9M", "typhoid cases a year in India (2023 estimate)", C.accent1],
    ["~20", "typhoid cases a month in Yadgir town (our estimate)", C.text2],
    ["20", "paying families: our first pilot goal", C.accent1],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 2.98;
    card(s, x, 1.45, 2.82, 2.0, HEX.white, "stat " + i);
    T(s, stats[i][0], { x: x + 0.2, y: 1.6, w: 2.45, h: 0.95, fontFace: THEME.headFontFace, fontSize: 48, bold: true, color: stats[i][2] });
    T(s, stats[i][1], { x: x + 0.2, y: 2.6, w: 2.45, h: 0.7, fontSize: 13, color: C.text1, valign: "top" });
  }
  T(s, [{ text: "What this tells us: ", options: { bold: true } }, { text: "one town’s typhoid alone is small. To reach 20 families we add the wider fever plan (dengue, viral fever) and nearby clinics, then the next illnesses: jaundice, after surgery, after delivery." }],
    { x: 0.6, y: 3.65, w: 8.8, h: 0.8, fontSize: 14, color: C.text1, valign: "top" });
  T(s, "Source: Lancet Regional Health South-East Asia, 2026 (modelled estimate). Town figure applies the national rate to Yadgir’s population; pilot data will replace it.",
    { x: 0.6, y: 4.6, w: 8.3, h: 0.4, fontSize: 10, color: C.accent6, valign: "top" });

  // =========================================================== 9. Business model
  pres.addSection({ title: "Business" });
  s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Business" });
  s.addText("How we make money", { placeholder: "title" });
  const rev = [
    [fa.FaCalendarCheck, "Plans, paid upfront", "7-day or 15-day recovery plans; we cook only after payment"],
    [fa.FaMugHot, "Single items", "Ganji, ragi kanji, a flask of hot water, when that’s all someone needs"],
    [fa.FaPlusCircle, "Extras", "Caregiver meal, tender coconut water, fruit bowl"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.45 + i * 0.95;
    await circleIcon(s, rev[i][0], 0.6, y, 0.55, HEX.terra, HEX.cream, rev[i][1]);
    T(s, rev[i][1], { x: 1.32, y, w: 3.3, h: 0.32, fontSize: 15, bold: true, color: C.text1 });
    T(s, rev[i][2], { x: 1.32, y: y + 0.32, w: 3.3, h: 0.55, fontSize: 12, color: C.text1, valign: "top" });
  }
  T(s, "The split between cook, rider, clinic and DocDabba is not fixed yet; the pilot will set it.",
    { x: 0.6, y: 4.35, w: 4.1, h: 0.6, fontSize: 12, italic: true, color: C.text2, valign: "top" });
  card(s, 4.95, 1.4, 4.45, 3.6, HEX.white, "chart card");
  s.addChart(pres.charts.BAR, [{ name: "Left per patient-week", labels: ["₹1,500", "₹1,800", "₹2,000"], values: [-115, 155, 335] }], {
    x: 5.1, y: 1.5, w: 4.15, h: 2.85, barDir: "col",
    showTitle: true, title: "Left per patient-week (₹), everyone paid", titleFontSize: 12, titleColor: HEX.ink, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.ink, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "#,##0",
    chartColors: [HEX.sage], invertedColors: [HEX.red], showLegend: false,
    catAxisLabelColor: HEX.ink, catAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisLineShow: true,
  });
  T(s, "Price per 7-day plan. ₹1,500 works only with unpaid family labour; ₹1,800–2,000 pays everyone fairly. Estimates; the pilot will confirm.",
    { x: 5.15, y: 4.35, w: 4.1, h: 0.6, fontSize: 10, color: C.accent6, valign: "top" });

  // =========================================================== 10. Go-to-market
  s = pres.addSlide({ masterName: "LIGHT_LEFT", sectionTitle: "Business" });
  s.addText("Reaching families when they need it", { placeholder: "title" });
  s.addImage({ data: await photo("p_39948199.jpg", 3.9, 5.625, 0, "centre"), x: 6.1, y: 0, w: 3.9, h: 5.625, altText: "Delivery rider on a scooter" });
  const gtm = [
    [fa.FaHospital, "Clinic discharge desks", "A recovery card at discharge. Referral share paid to the clinic under a written agreement."],
    [fa.FaWhatsapp, "WhatsApp and PG groups", "Where students, workers and families already ask for help."],
    [fa.FaVideo, "Cooking-video content", "Real kitchens, real food: posts that cost nothing to make."],
    [fa.FaGift, "Taste box", "One mild box to try before booking a plan."],
  ];
  for (let i = 0; i < 4; i++) {
    const y = 1.65 + i * 0.83;
    await circleIcon(s, gtm[i][0], 0.6, y, 0.52, HEX.green, HEX.cream, gtm[i][1]);
    T(s, gtm[i][1], { x: 1.3, y: y - 0.03, w: 4.4, h: 0.3, fontSize: 15, bold: true, color: C.text1 });
    T(s, gtm[i][2], { x: 1.3, y: y + 0.27, w: 4.4, h: 0.5, fontSize: 12, color: C.text1, valign: "top" });
  }

  // =========================================================== 11. Competition
  s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Business" });
  s.addText("Where we fit", { placeholder: "title" });
  const yes = { text: "Yes", c: HEX.sage }, no = { text: "No", c: HEX.red }, some = { text: "Some", c: HEX.muted };
  const comp = [
    ["Menu set for the illness", yes, no, no, yes],
    ["Dietitian checks each plan", no, no, no, yes],
    ["Fixed delivery times", no, some, some, yes],
    ["Cooked by women at home", no, some, yes, yes],
    ["Works in Tier-2 and Tier-3 towns", some, yes, no, yes],
  ];
  const H = (t, hi) => ({ text: t, options: { bold: true, fontSize: 13, color: hi ? HEX.ink : HEX.cream, fill: { color: hi ? HEX.gold : HEX.green }, align: "center" } });
  const V = (v, hi) => ({ text: v.text, options: { bold: true, fontSize: 13, color: v.c, align: "center", fill: { color: hi ? "FDF1CF" : HEX.white } } });
  s.addTable([
    [{ text: "", options: { fill: { color: HEX.cream } } }, H("Food apps"), H("Tiffin or mess"), H("Healthy home-meal brands"), H("DocDabba", true)],
    ...comp.map((r) => [{ text: r[0], options: { fontSize: 13, bold: true, color: HEX.ink, fill: { color: HEX.white } } }, V(r[1]), V(r[2]), V(r[3]), V(r[4], true)]),
  ], { x: 0.6, y: 1.35, w: 8.8, colW: [2.8, 1.5, 1.5, 1.5, 1.5], rowH: 0.45, border: { type: "solid", pt: 1, color: "E6DCC4" }, valign: "middle", fontFace: THEME.bodyFontFace, margin: [0.05, 0.12, 0.05, 0.12] });
  T(s, "Metro players exist (for example Hypothalamus in Mumbai at about ₹600 a day, doctor-referred), which shows families pay for recovery food. Nobody serves smaller towns at a price they can afford.",
    { x: 0.6, y: 4.2, w: 8.8, h: 0.7, fontSize: 12, color: C.text1, valign: "top" });

  // =========================================================== 12. Status and plan
  pres.addSection({ title: "Plan" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Plan" });
  s.addText("Where we are, honestly", { placeholder: "title" });
  T(s, "Done", { x: 0.6, y: 1.35, w: 3.9, h: 0.35, fontSize: 16, bold: true, color: C.accent2 });
  T(s, [
    { text: "Working MVP: reader, rules, dashboards, tracking", options: { bullet: true, breakLine: true } },
    { text: "Typhoid recovery protocol drafted", options: { bullet: true, breakLine: true } },
    { text: "Pilot kitchen ready (the founder’s home)", options: { bullet: true, breakLine: true } },
    { text: "Launch teaser and posters made", options: { bullet: true } },
  ], { x: 0.6, y: 1.75, w: 3.9, h: 1.55, fontSize: 13, color: C.background2, paraSpaceAfter: 4, valign: "top" });
  T(s, "Not yet", { x: 0.6, y: 3.4, w: 3.9, h: 0.35, fontSize: 16, bold: true, color: C.accent2 });
  T(s, "Paying customers, FSSAI registration, clinic tie-ups, dietitian sign-off.", { x: 0.6, y: 3.78, w: 3.9, h: 0.7, fontSize: 13, color: C.background2, valign: "top" });
  const plan = [
    ["Month 1", "FSSAI registration · dietitian signs off the typhoid menus · talk to 5 clinics"],
    ["Month 2", "First 20 paying families in Yadgir · cooking video with every order"],
    ["Month 3", "Measure reorders, cost per meal, on-time delivery · set the fair price"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.4 + i * 1.12;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 4.9, y, w: 4.5, h: 0.98, rectRadius: 0.12, fill: { color: HEX.sage }, line: { type: "none" }, objectName: "plan " + plan[i][0] });
    s.addShape(pres.shapes.OVAL, { x: 5.07, y: y + 0.24, w: 0.5, h: 0.5, fill: { color: HEX.gold }, line: { type: "none" }, objectName: "plan dot " + i });
    T(s, String(i + 1), { x: 5.07, y: y + 0.24, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: C.text1, align: "center", valign: "middle" });
    T(s, plan[i][0], { x: 5.75, y: y + 0.1, w: 3.5, h: 0.3, fontSize: 14, bold: true, color: C.accent2 });
    T(s, plan[i][1], { x: 5.75, y: y + 0.4, w: 3.5, h: 0.55, fontSize: 12, color: C.background2, valign: "top" });
  }

  // =========================================================== 13. Team and ask
  s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Plan" });
  s.addText("Team and ask", { placeholder: "title" });
  const team = [
    [fa.FaLaptopCode, "Krishna Murthi", "Founder. Product and tech; built the MVP end to end."],
    [fa.FaUtensils, "Home cook", "The founder’s mother runs the pilot kitchen; more ammas join as orders grow."],
    [fa.FaUserMd, "Registered Dietitian", "Being onboarded. Approves every menu and protocol."],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.4 + i * 1.12;
    card(s, 0.6, y, 4.3, 0.98, HEX.white, "team " + i);
    await circleIcon(s, team[i][0], 0.78, y + 0.22, 0.54, HEX.green, HEX.cream, team[i][1]);
    T(s, team[i][1], { x: 1.5, y: y + 0.1, w: 3.3, h: 0.3, fontSize: 15, bold: true, color: C.text1 });
    T(s, team[i][2], { x: 1.5, y: y + 0.42, w: 3.3, h: 0.5, fontSize: 12, color: C.text1, valign: "top" });
  }
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.15, y: 1.4, w: 4.25, h: 2.98, rectRadius: 0.14, fill: { color: HEX.gold }, line: { type: "none" }, objectName: "ask card" });
  T(s, "What we’re asking for", { x: 5.4, y: 1.58, w: 3.8, h: 0.4, fontFace: THEME.headFontFace, fontSize: 18, bold: true, color: C.text1 });
  T(s, [
    { text: "Pilot funding to pay cooks and riders fairly from day one", options: { bullet: true, breakLine: true } },
    { text: "Introductions to clinics and hospitals in Yadgir", options: { bullet: true, breakLine: true } },
    { text: "A Registered Dietitian or doctor as advisor", options: { bullet: true, breakLine: true } },
    { text: "Incubation and mentoring", options: { bullet: true } },
  ], { x: 5.4, y: 2.05, w: 3.8, h: 1.75, fontSize: 13, color: C.text1, paraSpaceAfter: 5, valign: "top" });
  T(s, "Launch budget for the pilot: about ₹25,000 (our estimate).", { x: 5.4, y: 3.7, w: 3.8, h: 0.5, fontSize: 12, italic: true, color: C.text1, valign: "top" });

  // =========================================================== 14. Close
  pres.addSection({ title: "Close" });
  s = pres.addSlide({ masterName: "COVER", sectionTitle: "Close" });
  s.addImage({ data: await photo("p_32835478.jpg", 10, 5.625, 0, "centre"), x: 0, y: 0, w: 10, h: 5.625, altText: "Bowl of rice kanji" });
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 10, h: 5.625, fill: { color: HEX.ink, transparency: 35 }, line: { type: "none" }, objectName: "photo shade" });
  T(s, [{ text: "Something ", options: {} }, { text: "warm", options: { italic: true, color: C.accent2 } }, { text: " is coming." }],
    { x: 0.4, y: 1.75, w: 9.2, h: 1.0, fontFace: THEME.headFontFace, fontSize: 38, bold: true, color: C.background1, align: "center" });
  T(s, "DocDabba · Not a restaurant. A recovery diet.", { x: 0.6, y: 2.95, w: 8.8, h: 0.4, fontSize: 18, color: C.background2, align: "center" });
  T(s, "Krishna Murthi, Founder", { x: 0.6, y: 3.6, w: 8.8, h: 0.35, fontSize: 14, color: C.accent2, align: "center" });
  s.addImage({ data: logoLight, x: 5 - 0.16 * LOGO_RATIO, y: 4.75, w: 0.32 * LOGO_RATIO, h: 0.32, altText: "DocDabba logo" });

  const out = path.join(__dirname, "DocDabba-Pitch-Deck.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})().catch((e) => { console.error(e); process.exit(1); });
