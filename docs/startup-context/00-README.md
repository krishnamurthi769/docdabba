# DocDabba: startup context pack

This folder describes the DocDabba startup in enough detail that a person or an AI model can work on it without
asking basic questions. Each file covers one topic. `ALL-IN-ONE.md` joins every file into one document, for pasting
into an AI chat or loading as context.

Last updated: 11 December 2026.

## DocDabba in one paragraph

**Read `00-founder-positioning.md` first. It is the founder's own description and overrides this paragraph.**

DocDabba is an Indian traditional *pathya* (convalescent diet) food platform. Food-delivery apps sell biryani and even
ice cubes, but you can't order ragi kanji, rice ganji or hot water on them, and that's the food a sick or recovering
person needs. DocDabba makes it orderable. It's cooked by Indian women at home who already know this food (to start,
the founder's mother), not by chefs. Food comes on time, not on mood: morning, afternoon and evening slots fixed by
the plan chosen at the start, with one rider route serving many homes ("one ride, many doors"). It starts with basic
diets for a few illnesses (typhoid first), menus verified by a doctor or Registered Dietitian, with zero oil and mild
spice, in sealed steel dabbas, paid upfront by UPI. Patients are found at hospital and clinic discharge desks through a
printed Recovery Diet Card with a QR code.

Tagline: **"Not a Restaurant. A Recovery Diet."**

## Stage: be honest about it

| Area | Where it stands |
|---|---|
| Business | **Idea stage.** No paying customer yet. No clinic tie-up signed yet. No FSSAI registration yet. |
| Product (software) | **MVP built.** Website, prescription reader, rule engine, dietitian dashboard, payments by UPI reference, kitchen and delivery sheets, WhatsApp messages, privacy tools. 886 automated tests pass. |
| Clinical content | Typhoid protocol from the founder's playbook. 19 more protocols drafted from general dietary practice, **not yet signed off by a Registered Dietitian.** |
| Marketing | Launch kit made: teaser campaign, 4 explainer posters, rider poster, story poster, "2 words" prescription poster, short films. Nothing posted yet. |
| Pilot plan | Yadgir, Karnataka (Tier-3), from the founder's home kitchen. |

## How to read the tags in these files

- **[Playbook]**: written in the founder's "Startup Master Playbook & Team Briefing" (7 pages).
- **[Built]**: exists and works in the code in this repository.
- **[Founder vision]**: said by the founder when describing the idea; not yet in the playbook or the code.
- **[Assumption]**: a belief that still needs proof. Treat as unproven.
- **[Recommendation]**: advice from a mentor review. Not a decision until the founder accepts it.

## Files

| # | File | Answers |
|---|---|---|
| 01 | [Problem statement](01-problem-statement.md) | What hurts, and for whom? |
| 02 | [Customer](02-customer.md) | Who exactly is the first buyer? |
| 03 | [Solution](03-solution.md) | What do we build and run first? |
| 04 | [Value proposition](04-value-proposition.md) | Why choose us? |
| 05 | [What is special](05-what-is-special.md) | What is unique or hard to copy? |
| 06 | [What it saves](06-what-it-saves.md) | Time, money and worry saved, for whom |
| 07 | [Market](07-market.md) | Is it big and growing enough? |
| 08 | [Competitors](08-competitors.md) | What do people use today? |
| 09 | [Business model](09-business-model.md) | How do we make money? |
| 10 | [Subscription plans](10-subscription-plans.md) | What exactly does a family buy? |
| 11 | [Validation](11-validation.md) | What evidence do we have, and what do we still need? |
| 12 | [Go-to-market](12-go-to-market.md) | How do we reach customers? |
| 13 | [Roles](13-roles.md) | Who does what? |
| 14 | [Pipelines](14-pipelines.md) | How an order, a day, a cook and a referral move |
| 15 | [Risks](15-risks.md) | What could kill it? |
| 16 | [Challenges](16-challenges.md) | What is hard to do, even if nothing goes wrong? |
| 17 | [Limitations](17-limitations.md) | What we do not do, by design or for now |
| 18 | [Pitch](18-pitch.md) | 30-second, 2-minute and investor versions |
| 19 | [Hackathons](19-hackathons.md) | How to present DocDabba at a hackathon |
| 20 | [Glossary and AI rules](20-glossary-and-ai-rules.md) | Words used, and rules any AI must follow |
| 21 | [Playbook reference](21-playbook-reference.md) | Exact playbook numbers and recipes, and where the founder has since changed the plan |
| 22 | [Typhoid pilot budget](22-typhoid-pilot-budget.md) | Real-cost unit economics, launch budget and 3-month cash plan for the typhoid pilot (draft) |
| 23 | [Disease categories](23-disease-categories.md) | The founder's four illness categories: real data, food, fit, budget, rollout and challenges (draft) |

## Sources

1. The founder's playbook PDF: "DocDabba: Startup Master Playbook & Team Briefing".
2. The code in this repository (`backend/`, `frontend/`, `launch-kit/`), especially `README.md`, `backend/protocols.py`,
   `backend/dates.py`, `backend/fulfilment.py`.
3. The founder's spoken description of the idea (December 2026).
4. A mentor review of the idea (December 2026).

Where these sources disagree, the files say so instead of picking one silently.
