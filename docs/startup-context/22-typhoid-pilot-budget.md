# 22. Typhoid pilot: real-cost analysis and budget

Last updated: 11 December 2026. Written from web research plus the playbook numbers in `09-business-model.md`.
**This is a draft for the founder.** Prices, cook pay and rider pay are the founder's decisions; nothing here is decided.

Tags: **[Source]** = checked on the web (links at the end). **[Playbook]** = from the playbook. **[Assumption]** = our
estimate, to be replaced with real quotes or pilot data.

## 1. Is the demand there? (reality check)

| Question | Answer |
|---|---|
| Typhoid cases in India a year | About 4.9 million (2023, modelled) [Source] |
| Rate per person | About 340 cases per lakh people a year [Assumption: 4.9M ÷ 1.43B] |
| Yadgir town (about 74,000 people, Census 2011) | About 250 cases a year, **about 20 a month** [Assumption] |
| Yadgir district (about 11.7 lakh people) | About 4,000 cases a year, about 330 a month [Assumption] |
| All-India, if 0.1% buy one ₹1,500 week | 4,900 plans ≈ ₹73.5 lakh a year [Assumption; needs presence everywhere] |

**What this means:** typhoid alone in Yadgir town is too small for "20 paying families a month". Three ways to fix it
(founder decides):
1. Sell the **Fever & Typhoid** plan (dengue, viral fever, malaria too) from day one, once the dietitian signs off.
2. Take referrals from clinics across the **district**, not only the town (longer delivery routes).
3. Test early in a **Tier-1/2 city**, as the founder suggested on 2026-12-11.

**First real step:** ask 5 Yadgir clinics for their actual monthly typhoid and fever counts. That number replaces
every guess above.

## 2. Unit economics: one patient, one week (₹1,500, 14 boxes)

### Costs per line

| Line | Cost | Basis |
|---|---|---|
| Food (grains, vegetables, fruit, dairy) | ₹580 | [Playbook] |
| Cooking gas | ₹70 | [Playbook] |
| Packaging, disposable (first weeks) | ₹120 | [Playbook] |
| Packaging, steel dabbas (after) | about ₹40 | 2 dabbas per patient at about ₹300 each [Source], used about 20 weeks, plus washing [Assumption] |
| Delivery, founder on bike, 1 patient | about ₹230 | Petrol about ₹106–111/litre in Karnataka (2026) [Source]; 40 km/litre, 12 km a day [Assumption] |
| Delivery, founder on bike, 5 patients on one route | about ₹120 per patient | 30 km a day shared by 5 [Assumption] (close to the playbook's ₹130) |
| Delivery, paid rider | ₹350–560 | App riders get about ₹15–100 an order [Source]; ₹25–40 a drop × 14 [Assumption] |
| WhatsApp (free Business app) | ₹0 | |
| WhatsApp (Business API, later) | about ₹5 | Utility message about ₹0.115 + GST [Source]; about 28 messages a week |
| UPI payment | ₹0 | No merchant fee on UPI today [Assumption: recheck before launch] |
| Clinic share (only if the clinic referred them) | ₹150 | 10% to the clinic, under a written agreement [Playbook] |
| Cook pay | ₹0 / ₹280 / ₹420 | Not decided. Options: mother cooks free (pilot) / ₹20 a box / ₹30 a box [Assumption] |

### Three scenarios

| | A. Pilot (mother cooks, founder delivers, 5 patients) | B. Pilot + clinic referral + cook paid ₹20/box | C. Everyone paid (cook ₹30/box, rider ₹25/drop, steel dabbas, clinic referral) |
|---|---|---|---|
| Price | 1,500 | 1,500 | 1,500 |
| Food + gas | −650 | −650 | −650 |
| Packaging | −120 | −120 | −40 |
| Delivery | −120 | −120 | −350 |
| WhatsApp | 0 | 0 | −5 |
| Clinic share | 0 | −150 | −150 |
| Cook pay | 0 | −280 | −420 |
| **Left for DocDabba** | **₹610 (41%)** | **₹180 (12%)** | **−₹115 (loss)** |

**The honest finding:** ₹1,500 works only while the founder's family gives its labour for free. Once the amma and the
rider are paid fairly, ₹1,500 makes a loss.

| Price for scenario C | Left for DocDabba |
|---|---|
| ₹1,500 | −₹115 |
| ₹1,800 | about ₹155 (9%) |
| ₹2,000 | about ₹335 (17%) |
| ₹3,500 (metro price, playbook) | about ₹1,685 (48%) |

Other things that help without raising the price: 15-day plans (same setup cost spread over more days), 8–10 drops per
route, steel dabbas from week 2, and the amma cooking for several patients in one batch.

## 3. One-time launch budget (3-month pilot, up to 10 patients at a time)

| Item | Low | High | Basis |
|---|---|---|---|
| FSSAI basic registration (yearly govt fee) | ₹100 | ₹100 | [Source] |
| Help with the FSSAI form (optional) | ₹0 | ₹1,500 | [Assumption] |
| Dietitian review: typhoid + fever plans (about 3 sessions) | ₹1,500 | ₹6,000 | ₹500–2,000 a session [Source] |
| Insulated steel dabbas, 20 sets (10 patients × 2) | ₹5,300 | ₹11,600 | ₹265–580 each on IndiaMART [Source] |
| Insulated delivery bag | ₹1,000 | ₹1,500 | [Assumption] |
| Hygiene kit for 3 months (gloves, caps, aprons, sanitiser) | ₹1,500 | ₹2,500 | [Assumption] |
| Printing: Recovery Diet Cards, labels, clinic QR stands | ₹2,000 | ₹4,000 | [Assumption] |
| Doctor tasting boxes for 10 clinics | ₹1,000 | ₹1,000 | about ₹100 food each [Assumption] |
| Extra vessels and kitchen basics | ₹2,000 | ₹3,000 | [Assumption] |
| Website hosting and domain | ₹0 | ₹1,500 | [Assumption: check the real bill] |
| Contingency (15%) | ₹2,160 | ₹4,910 | |
| **Total** | **about ₹16,500** | **about ₹37,600** | Middle: **about ₹25,000** (matches the playbook's ₹20–25k) |

### Monthly running costs (fixed)

| Item | Per month | Basis |
|---|---|---|
| Phone data (videos), calls | ₹500 | [Assumption] |
| Petrol for clinic visits | ₹1,000 | [Assumption] |
| Printing refills | ₹500 | [Assumption] |
| Dietitian follow-up (optional) | ₹0–1,000 | [Assumption] |
| **Total** | **about ₹2,000–3,000** | |

## 4. 3-month cash plan (scenario A, ₹500 left per patient-week on average)

| | Month 1 | Month 2 | Month 3 | Total |
|---|---|---|---|---|
| Paying families (target) | 5 | 10 | 20 | 35 |
| Revenue (₹1,500 each) | 7,500 | 15,000 | 30,000 | 52,500 |
| Left after food, packaging, petrol | 2,500 | 5,000 | 10,000 | 17,500 |
| Launch spend | −25,000 | 0 | 0 | −25,000 |
| Fixed running costs | −3,000 | −3,000 | −3,000 | −9,000 |
| **Cash after the month** | **−25,500** | **−23,500** | **−16,500** | |

- **Founder cash needed: about ₹25,000–30,000** (peak in month 1). Families pay upfront, so groceries need no extra cash.
- **Month 3 itself is profitable** (+₹7,000), so the launch money comes back in about 2–3 more months at 20 families.
- **Month 3's "20 families" needs the demand fix from section 1.** At typhoid-only in Yadgir town, it's unlikely.
- This uses the founder's family labour for free. It proves demand, not a business. Scenario C prices must be decided
  before hiring any amma or rider outside the family.

## 5. Decisions for the founder

1. Keep ₹1,500 for the pilot only, and decide the price once cooks and riders are paid (₹1,800–2,000 makes it work)?
2. Launch the Fever & Typhoid plan (not typhoid only), or take referrals across the district, to reach 20 families?
3. Cook pay: per box (₹20 or ₹30), or another option from Farhan's commission drafts?
4. Which Registered Dietitian, and by when (blocks the fever plans)?
5. File the FSSAI basic registration now (₹100, done online)?

## Sources

- Typhoid: [Lancet RH-SEA modelling study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12808886/)
- FSSAI fee and limits: [TaxAj](https://www.taxaj.com/learn/fssai-registration-fees-basic-state-central/), [Tally](https://tallysolutions.com/business-guides/fssai-license-fees-cost-of-food-business-registration/), check [FoSCoS](https://foscos.fssai.gov.in/) before filing
- Dietitian fees: [SurveyHeart](https://surveyheart.com/explore/dietitian-consultation-cost-india-healthy-diet-2026), [WhatClinic](https://www.whatclinic.com/doctors/india/diets)
- Petrol: [Business Today](https://www.businesstoday.in/fuel-price/petrol-price-in-karnataka-today), [Goodreturns](https://www.goodreturns.in/petrol-price-in-karnataka-s17.html) (sources disagree; check locally)
- Steel dabbas: [IndiaMART insulated lunch boxes](https://m.indiamart.com/impcat/insulated-lunch-box.html)
- Rider pay: [India.com](https://www.india.com/business/zomato-swiggy-zepto-delivery-boys-earn-this-much-on-every-order-incentives-include-if-they-meet-an-accident-then-7582449/), [Shriram Finance](https://www.shriramfinance.in/two-wheeler-loan/articles/monthly-earnings-with-bike-on-zomato-swiggy-blinkit)
- WhatsApp rates: [Meta pricing](https://developers.facebook.com/docs/whatsapp/pricing), [Free Press Journal](https://www.freepressjournal.in/tech/how-much-does-india-have-to-pay-for-whatsapp-messages-from-october-1)
