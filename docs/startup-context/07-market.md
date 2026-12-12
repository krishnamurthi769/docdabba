# 07. Market

**Important:** there is no researched market-size number in our sources yet. This file gives a method and clearly
labelled example numbers. Before using any figure in a pitch, replace the [Assumption] values with real data
(hospital discharge counts from partner clinics, census population, district health data).

## The market in words

- **Category:** post-hospitalisation and clinical recovery nutrition (HealthTech / B2B2C food service). [Playbook]
- **Where the gap is:** affordable post-discharge recovery food, and anything organised at all in Tier-2 and Tier-3
  districts. [Playbook]
- **Proof that people pay:** Hypothalamus (Mumbai) sells doctor-referred recovery meals at about ₹600 a day; Wellfed
  (Bengaluru) scaled home-style steel-dabba meals at ₹269–289 a meal. [Playbook]
- **Why now:** UPI makes upfront payment easy; WhatsApp is how families already talk to clinics; more nuclear and
  working households in growing towns; families now pay for convenience.

## How to size it (bottom-up)

Size from the beds near us, not from "India's food market".

```
Patients a month in one town  = discharges a month from clinics we can reach
                                × share whose condition we serve
Paying families a month       = patients a month × share who buy a plan
Monthly revenue               = paying families × average plan price
```

### Worked example for one district town [Assumption, replace with real counts]

| Input | Example value | How to get the real number |
|---|---|---|
| Nursing homes and clinics within 3–4 km | 25 | Walk the area; Google Maps; ask chemists |
| Discharges per clinic per month | 40 | Ask the clinic admin |
| Share with a condition we serve (fever, stomach, surgery, maternity) | 50% | Ask clinics which illnesses are common |
| Share who buy a plan (conversion) | 5% | Measure in the pilot |
| Average plan price | ₹1,500 | Our price |

Example result: 25 × 40 = 1,000 discharges; 500 relevant; 25 paying families; about ₹37,500 a month from one town.
That is roughly the playbook's Phase 1 range (1–15 patients a day). Growth comes from more clinics, higher conversion,
longer plans (maternity, chronic care) and more towns.

### Ladder of market sizes (to fill in)

| Level | Definition | Fill in |
|---|---|---|
| TAM (total) | All post-discharge and chronic-care patients in India who could use prepared recovery food | Needs research |
| SAM (serviceable) | Those in Tier-2/3 districts and metro zones we can reach with the home-cook model | Needs research |
| SOM (obtainable in 2 years) | Patients from our partner clinics in our first 1–2 cities | From pilot data |

## Real numbers from web research (11 December 2026)

| Fact | Number | Source |
|---|---|---|
| Typhoid cases in India, 2023 | About **4.9 million** cases and about 7,850 deaths (modelled estimate) | [Lancet RH-SEA, 2026](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12808886/) |
| Typhoid cases, other model | 3.7 million (GBD 2021); 4.5 million (earlier geospatial model) | Same study's comparison |
| India clinical nutrition market, 2025 | USD 0.5–2.2 billion, growing about 7–8% a year | [IMARC](https://www.imarcgroup.com/india-clinical-nutrition-market), [Coherent](https://www.coherentmarketinsights.com/press-release/india-medical-nutrition-market-3762) |

**Careful:** the "clinical nutrition market" counts supplements and tube feeds, not cooked meals. Don't use it as our
market size. Typhoid case counts are the better starting point.

### Typhoid: what the 4.9 million means for us

- Typhoid has about 4.9 million cases a year, so the need is real. But nobody knows what share of families would pay.
- **[Assumption]** If 0.1% bought a one-week ₹1,500 plan, that's 4,900 × ₹1,500 ≈ **₹73.5 lakh a year** from typhoid
  alone. That is an all-India number: it assumes we're in every town. Pilot data has to replace this guess.
- **Per town, it's small.** 4.9 million ÷ about 1.43 billion people ≈ 340 cases per lakh people a year. Yadgir town
  (about 74,000 people, Census 2011) → about 250 typhoid cases a year, **about 20 a month**. Yadgir district (about
  11.7 lakh) → about 4,000 a year. [Assumption: the national rate applied locally; the real local rate may differ.]
- So **"20 paying families from typhoid alone in Yadgir town" would mean almost every typhoid patient in town buying.**
  To reach 20, we need either the district's clinics, or the wider Fever & Typhoid plan (dengue, viral fever, malaria)
  from day one, or a bigger town. Ask Yadgir clinics for their real monthly typhoid and fever counts to check this.
- Full pilot budget: `22-typhoid-pilot-budget.md`.

## Growth plan [Playbook]

| Phase | When | Volume | Setup | Focus |
|---|---|---|---|---|
| 1. Pilot | Months 1–2 | 1–15 patients a day | Home kitchen, founder delivers | Taste, timing, SOPs, first 3 clinics |
| 2. Upgrade | Months 3–6 | 15–50 a day | 2–3 vetted partner home chefs or a shared kitchen | Post-surgery and maternity plans; grants |
| 3. City-wide | Months 6–18 | 50–250+ a day | Managed Broker network (5–10 zone kitchens) or a central hub | Many hospitals; chronic-care retention |
| 4. Multi-city | Month 18+ | 500+ a day | Repeatable city-partner kitchen playbook | Tier-2/3 districts and metro clusters |

## Where the founder's view and the playbook differ

- Founder: biggest demand in Tier-1/2, where busy families have nobody at home.
- Playbook: start in Yadgir (Tier-3); "zero organised competition" there.
- Both can be true: Tier-3 is the easier place to start; Tier-1/2 may be the bigger market. Pilot data should decide.
