# 23. The four disease categories: analysis, budget and rollout

Last updated: 11 December 2026. **[Founder vision]** The founder grouped the illnesses we serve into four categories.
This file checks each one against real Indian data, what food we'd send, how it maps to what's already built, the
budget, and the challenges. **Draft for the founder.** Prices are the founder's call; menus are drafts until a
Registered Dietitian approves them. No food "cures" or "heals"; it supports recovery alongside the doctor's treatment.

Tags: **[Source]** checked on the web (links at the end). **[Built]** exists in the code. **[Assumption]** our estimate.

## The four categories at a glance

| # | Category | Illnesses | How long people need the food | How often it happens | Willingness to pay | Fit for DocDabba |
|---|---|---|---|---|---|---|
| 1 | **General illness** | Viral fever, cold, cough, mild stomach upset | 2–5 days | Very often (everyone, several times a year) | Low | Good for **single items**, weak for plans |
| 2 | **Postpartum recovery** | After delivery (normal and C-section) | 3–6 weeks | Steady all year | **High** | **Best revenue per family** |
| 3 | **Serious fevers** | Typhoid, malaria, dengue | 1–3 weeks | Seasonal (monsoon peak) | Medium–high | **Our flagship; protocol ready for typhoid** |
| 4 | **Special illnesses** | Diarrhoea, jaundice, chikungunya | Days (diarrhoea) to weeks (jaundice, chikungunya) | Seasonal, outbreaks | Medium | Good, but **three different diets** |

## How it maps to what's already built

| Founder's category | Protocols already drafted in the app [Built] | Package today [Built] | Status |
|---|---|---|---|
| 1. General illness | Viral fever; Loose motions and vomiting; Acidity and gastritis | Viral fever sits in "Fever & Typhoid Care"; stomach items in "Stomach & Liver Care" | Drafts; need RD sign-off. **Single items not built yet.** |
| 2. Postpartum | After delivery | "Maternity & Post-Partum", ₹2,200/week | Draft; needs RD sign-off |
| 3. Serious fevers | Typhoid, Dengue, Malaria | "Fever & Typhoid Care", ₹1,500/week | **Typhoid ready**; dengue and malaria need sign-off |
| 4. Special illnesses | Loose motions and vomiting; Jaundice and hepatitis; Chikungunya | Split: chikungunya in Fever; jaundice and loose motions in "Stomach & Liver" (price on request) | Drafts; need sign-off |

**Two things to fix if the founder adopts these categories:**
- "Stomach upset" is in both category 1 and 4. Suggest: **mild upset for 1–2 days = category 1** (single items);
  **diarrhoea that needed a doctor = category 4** (a short plan).
- Chikungunya moves from the Fever package to category 4. Dev can regroup `PACKAGES` in `backend/protocols.py` once
  the founder decides.

---

## Category 1: General illness (viral fever, cold, cough, mild stomach upset)

**How many people [Source]**
- Children under 5: **2.8%** had a respiratory infection and **7.3%** had diarrhoea in any 2-week period (NFHS-5).
- Adults: national numbers aren't tracked. The common global figure is 2–3 colds per adult a year.
- So this is **the most common category by far**, but most cases are mild and nobody counts them.

**Food we'd send (draft, RD to approve):** rice ganji or kanji, ragi kanji, rasam rice, soft idli, moong dal
khichdi, warm jeera water, a flask of hot water.

**How the idea applies**
- This is the founder's **"single item" idea**: a person in a PG or living alone, with a fever, orders one flask of
  kanji. Nobody plans a week of food for a 3-day cold.
- Best sold as single items or a **3-day mini plan**.
- It's the category that **keeps the delivery route busy all year**, when serious fevers are out of season.

**Challenges**
- Low price and short need, so delivery cost per item is the problem. One item delivered alone at ₹25–40 a drop
  makes a loss. **Fix:** fixed slots only (order by 7 AM for the 8 AM ride), riding on the same route as plan customers.
- Mother cooks this at home for free. Our customer here is the person with **nobody at home** (PG, living alone,
  busy family).
- Red flags: a "cold" can be dengue or pneumonia. The site must say "see a doctor if fever lasts more than 2–3 days",
  and never give advice itself.

---

## Category 2: Postpartum recovery (after delivery)

**How many people [Source]**
- **2.55 crore births** registered in India in 2024 (about 1.8% of the population a year). Karnataka: about 7 lakh.
- C-sections: **27.2%** nationally (NFHS-6, 2023–24) and **about 46% in Karnataka**. A C-section means a longer, more
  careful recovery.
- Yadgir town, roughly: about 100 births a month [Assumption: 74,000 people × about 16 births per 1,000 a year].
  That's **5 times the typhoid number** (about 20 a month).

**Food we'd send (draft, RD to approve):** the traditional *bananthi* food Karnataka mothers know: ragi, methi,
dry ginger (shunti), garlic, ghee, jeera, soft rice and dal, dink/gond or methi laddoo, warm water. Extra care after a
C-section (soft, no gas-forming food early on) and for breastfeeding.

**How the idea applies**
- **The strongest fit with "Indian women cooking at home"**: every amma knows bananthi food. It's the most
  "pathya" category of all.
- **Longest plan** (3–6 weeks, often the traditional 40 days), so the most revenue from one family.
- Demand is **steady all year**, not seasonal.
- Channel: maternity hospitals and gynaecologists' clinics; the family books before the delivery date.

**Challenges**
- **The biggest competitor is the mother or mother-in-law.** In Karnataka the new mother often goes to her own
  mother's house. Our customer is the nuclear family in a city, the working couple, or the family where the elder
  can't come.
- Trust bar is the highest: it's two lives, the mother's and the baby's (through breastfeeding). An RD with
  postpartum experience is a must.
- Food varies by community and family; expect many "my mother-in-law says no garlic" requests. Swaps must stay
  within the RD's rules.
- **No claims** like "increases breast milk". Say "traditional food for new mothers".
- Richer ingredients (ghee, dry fruits, dink) cost more.

---

## Category 3: Serious fevers (typhoid, malaria, dengue)

**How many people [Source]**
- Typhoid: **about 4.9 million cases** in 2023 (about 0.34% of people a year).
- Dengue: cases **rose 83% from 2019 to 2023**. Check full-year 2024–25 totals on the NCVBDC site before quoting.
- Malaria: **64,245 cases from January to May 2025**, up 18% on the same months of 2024 (NCVBDC interim report).
- All three peak in the monsoon (about July to October).

**Food we'd send (draft; typhoid protocol ready):** plenty of fluids (rice kanji, moong soup, tender coconut water,
barley water), soft low-fibre food (idli, khichdi, curd rice later), step-by-step return to normal food by recovery
stage. Zero oil, mild spice.

**How the idea applies**
- This is **today's flagship**: "Fever & Typhoid Care", 7 days, ₹1,500 [Built].
- Clear doctor instructions ("eat light, soft food") make the doctor's prescription our best sales channel.
- The Yadgir check in file 07 showed **typhoid alone is about 20 cases a month in the town**, so this category must
  launch with **dengue and malaria together**, not typhoid alone.

**Challenges**
- **Seasonality:** demand jumps in the monsoon and falls in summer. Plan for idle months; that's where categories 1
  and 2 help.
- Dengue patients are often admitted to hospital. Food starts after discharge, so the discharge desk is the key moment.
- **Myths:** families ask for papaya-leaf juice "for platelets". We never claim any food raises platelets. Only the
  doctor or RD decides.
- At ₹1,500 the plan loses money once the cook and rider are paid (file 22). Suggested ₹1,800–2,000.

---

## Category 4: Special illnesses (diarrhoea, jaundice, chikungunya)

**How many people [Source]**
- Diarrhoea: **7.3%** of children under 5 in any 2-week period (NFHS-5). Adult numbers aren't tracked well.
- Jaundice (viral hepatitis): about **2.9 lakh cases notified** in 2013; true numbers are much higher. One community
  study found **2.76 cases per 1,000 people a year**, mostly June to September. Yadgir town → about 17 a month
  [Assumption: one study's rate applied locally].
- Chikungunya: **rose in 2024** compared with 2023 (IndiaSpend, NCVBDC). Cases were reported in Yadgir district
  (Hunsagi taluk).

**Food we'd send (draft, RD to approve):**

| Illness | Food | How long |
|---|---|---|
| Diarrhoea | Rice kanji, curd rice, banana, soft khichdi, plenty of fluids (ORS is the doctor's call) | 3–5 days |
| Jaundice | Very low fat, boiled vegetables, rice, dal water, fruit; no fried food | 2–6 weeks |
| Chikungunya | Soft, balanced food, plenty of fluids; joint pain can last weeks | 1–3 weeks |

**How the idea applies**
- **Jaundice is a strong fit:** long plans, very strict food (no oil) that busy families find hard to cook, and
  families already believe strongly in "pathya" for jaundice.
- Diarrhoea fits as a **3-day mini plan**, like category 1.

**Challenges**
- **Three different diets in one category.** Each needs its own RD-approved protocol. This is the most work for the
  nutrition side.
- **Infection control:** hepatitis A/E and many diarrhoeas spread through food and water. Dabbas from these homes need a
  strict washing SOP, or use disposable boxes for these patients. Our own cooks' hygiene must be strict too.
- **Jaundice myths** (no turmeric, only sugarcane juice, etc.). We follow the RD, not the WhatsApp group, and explain
  politely.
- Many diarrhoea patients are children. Children under 12 are "Personal Plan, manual only" today [Built]. Keep it so.

---

## Budget by category

### Unit economics per family [Assumption, everyone paid: cook ₹30/box, rider ₹25/drop, 10% clinic share]

Food baseline from the playbook: about ₹46 a box plus gas.

| | Cat 1: 3-day mini plan | Cat 2: Postpartum week | Cat 3: Serious fever week | Cat 4: Jaundice week | Cat 4: Diarrhoea 3-day |
|---|---|---|---|---|---|
| Boxes | 6 | 21 (3 a day, 2 drops) | 14 | 14 | 6 |
| Food + gas | 310 | 970 (ghee, dry fruits) | 650 | 600 (no ghee/oil) | 310 |
| Cook pay | 180 | 630 | 420 | 420 | 180 |
| Delivery | 150 | 350 | 350 | 350 | 150 |
| Packaging | 20 | 40 | 40 | 140 (disposable, infection control) | 60 (disposable) |
| Clinic share (10%) | 75 | 220 | 150 | 150 | 75 |
| **Total cost** | **735** | **2,210** | **1,610** | **1,660** | **775** |
| Price today | Not set | ₹2,200 | ₹1,500 | Price on request | Not set |
| **Suggested price** | **₹750–900** | **₹2,800–3,000** | **₹1,800–2,000** | **₹1,900–2,100** | **₹800–950** |
| Left at the suggested price | ₹15–150 | ₹530–710 | ₹160–340 | ₹200–380 | ₹20–155 |

What this shows:
- **Postpartum makes the most money per family**: about ₹530–710 a week, × 4–6 weeks = **₹2,100–4,300 per family**.
- **Short plans (cat 1, diarrhoea) barely make money.** Their job is to fill the route and bring families in. Many
  will come back for a bigger plan later.
- At today's prices (₹1,500 and ₹2,200), every category loses money once people are paid fairly.

### One-time launch cost per category [Assumption except where marked]

| | Cost | What it buys |
|---|---|---|
| **Shared base** (FSSAI, dabbas, bag, hygiene, printing, tasting boxes) | ₹16,500–37,600 (middle about ₹25,000) | From file 22 |
| Cat 1 extra | ₹4,000–7,000 | RD sign-off for single items (₹1,000–2,000), 10 insulated flasks for hot water and kanji |
| Cat 2 extra | ₹9,000–11,000 | RD with postpartum experience (₹2,000–4,000), recipe trials for laddoos, bigger dabbas, gynaecologist clinic material |
| Cat 3 extra | ₹1,000–3,000 | RD sign-off for dengue and malaria (typhoid already done) |
| Cat 4 extra | ₹3,000–6,000 | RD for 3 protocols, disposable boxes, washing SOP supplies |
| **All four categories** | **about ₹45,000–55,000** | |

RD fees: ₹500–2,000 a session [Source]. Steel dabbas: ₹265–580 each [Source].

### What each category could bring in Yadgir town [Assumption; replace with clinic counts]

| | Cases a month (town) | If 10% buy | Revenue a month | Left for DocDabba a month |
|---|---|---|---|---|
| Cat 2 postpartum (4-week plan at ₹2,900/week) | about 100 births | 10 families | about ₹1,16,000 | about ₹25,000 |
| Cat 3 serious fevers (typhoid; dengue and malaria add more in monsoon) | about 20+ | 2+ | about ₹3,800 | about ₹500 |
| Cat 4 jaundice (3-week plan at ₹2,000/week) | about 17 | 2 | about ₹12,000 | about ₹1,700 |
| Cat 1 + diarrhoea | Not tracked | ? | Pilot will tell | Small |

The 10% is a guess to show the size, not a forecast. Postpartum looks like the biggest prize by far, because there are
more births than typhoid cases and the plans last longer.

---

## Recommended rollout (for the founder to decide)

| Phase | When | Categories | Why |
|---|---|---|---|
| 1 | Months 1–3 | **Cat 3** (typhoid + dengue + malaria) and **Cat 1** single items on the same route | Typhoid protocol is ready; adding dengue and malaria fixes the "only 20 cases a month" problem; single items fill the route |
| 2 | Months 3–6 | **Cat 2 postpartum** | Biggest revenue and year-round, but needs the right RD and trust from phase 1 first |
| 3 | Months 6+ | **Cat 4** (jaundice first, then diarrhoea, then chikungunya) | Three diets and infection control; do it after the kitchen SOPs are solid |

**Push-back to consider:** postpartum may deserve to come *first*. It has 5× more cases than typhoid in Yadgir,
year-round demand and about 6× the revenue per family. The case against: it needs a postpartum RD and the highest trust,
and the office rule says "typhoid first". The founder should decide this, ideally after talking to 3 gynaecologists
and 5 new-mother families.

## Challenges common to all four

1. **RD sign-off is the bottleneck.** Only typhoid is ready. Every other protocol is waiting for a Registered Dietitian.
2. **Seasonality:** categories 3 and 4 peak in the monsoon. Categories 1 and 2 keep the kitchen busy the rest of the
   year.
3. **No medical claims** anywhere: "supports recovery alongside the doctor's treatment" only.
4. **FSSAI first** (₹100, online) before any category goes live.
5. **The home is the real competitor** in every category. Our customer is the family with nobody free to cook.

## Decisions for the founder

1. Adopt these four categories as the public package names (and regroup chikungunya and stomach upset)?
2. Phase order: fevers first (current rule), or postpartum first?
3. Prices for the 3-day mini plan and single items, and whether to raise ₹1,500 and ₹2,200.
4. Which Registered Dietitian, and whether one RD covers all four or we need a postpartum specialist.

## Sources

- Births 2024: [Outlook (CRS 2024 report)](https://www.outlookindia.com/national/india-registered-over-25-crore-births-in-2024-what-the-civil-registration-system-report-reveals)
- C-sections: [Medical Dialogues](https://medicaldialogues.in/news/health/india-records-over-27-per-cent-c-section-deliveries-in-2024-25-govt-166385), [Deccan Herald (Karnataka 46%)](https://www.deccanherald.com/amp/story/india%2Fkarnataka%2Fbengaluru%2Fsurgical-births-surge-in-bengaluru-49-of-all-deliveries-are-c-sections-3322001)
- Typhoid: [Lancet RH-SEA](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12808886/)
- Dengue, malaria, chikungunya: [IndiaSpend](https://www.indiaspend.com/health/how-india-fared-in-battling-vector-borne-diseases-in-2024-936565), [NCVBDC malaria report (to May 2025)](https://ncvbdc.mohfw.gov.in/WriteReadData/l892s/67257180221754378128.pdf), [Yadgir dengue/chikungunya report](https://inkl.com/news/health-officials-rush-to-bailapur-tanda-as-dengue-chikungunya-cases-are-reported)
- Diarrhoea and ARI in children: [NFHS-5 analysis (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11555863/), [Down To Earth](https://www.downtoearth.org.in/news/health/diarrhoea-in-children-under-5-more-prevalent-in-rural-india-nfhs-5-75058)
- Jaundice and hepatitis: [CDC MMWR on India IDSP data](https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6428a3.htm), [PMC review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4584861)
- Costs: see `22-typhoid-pilot-budget.md`
