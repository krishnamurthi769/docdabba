# 19. Hackathons

How to present DocDabba at hackathons, ideathons and startup challenges. Check each event's own rules and themes; this
file does not list specific events or dates.

## Themes DocDabba fits

| Theme | Angle to lead with |
|---|---|
| HealthTech / digital health | Prescription to recovery plan; dietitian approval; safety rules in software |
| AI for good / responsible AI | The AI only reads; fixed rules and a human decide; photos deleted; two readings compared |
| Social impact / women empowerment | Home cooks, mostly women, earn from cooking skills at home |
| Food and nutrition / agri-food | Traditional recovery foods; standard recipes; zero-waste batch cooking |
| Smart cities / logistics | "One ride, many doors" batch routes at fixed times |
| Rural and Tier-2/3 innovation | First organised recovery-food service in district towns |
| Privacy and data protection | Health data minimised, erased after 90 days, never in messages |

## What to demo (already built)

A 3-minute live demo path:

1. **Home page** (10 s): "Not a Restaurant. A Recovery Diet."
2. **Upload a sample prescription** (40 s): use the mock AI server (`backend/tests/mock_openai.py`), which returns
   a typhoid patient. Never use a real patient's prescription without consent.
3. **The draft plan** (40 s): 7 days, stages 1–3, Red List applied, warnings shown.
4. **Dietitian dashboard** (30 s): approve the plan; show a Red List food being refused.
5. **Family page** (30 s): pay by UPI reference; swap a dish (only safe options appear); skip a day.
6. **Kitchen prep sheet and delivery sheet** (30 s): tomorrow's totals and the 8 AM / 7 PM route list.

How to run it: see the repository `README.md` ("Run it" and "Test it"). Have a screen recording ready in case the
venue Wi-Fi fails.

## Judging criteria and how we answer

| Usual criterion | Our answer |
|---|---|
| Problem significance | Every discharged patient hears "eat light" with no plan; caregiver burnout |
| Innovation | Prescription → staged protocol → dietitian approval → batch delivery; AI kept to reading only |
| Technical depth | FastAPI + Next.js; double-read AI with comparison; rule engine with medicine-food rules; 886 tests |
| Feasibility | Pilot budget ₹5,000–25,000; home kitchen; UPI; WhatsApp |
| Business viability | Unit economics: 40% pilot, about 33% scaled |
| Impact | Women's income; safer food for patients; less caregiver burden |
| Scalability | Managed Broker model: recipe manual + home cooks per 3–4 km zone |
| Ethics and safety | No cure claims; human approval; privacy by design |

## Team roles for a hackathon

- **Presenter:** problem story and business.
- **Demo driver:** runs the live flow.
- **Tech explainer:** answers architecture and AI-safety questions.
- **Q&A backup:** numbers, risks and competitors (files 08, 09, 15).

## Hackathon-sized features to build (if the event needs new code)

Pick one that also helps the real business:
1. **Clinic referral QR + referral report** (each clinic's card records where families came from).
2. **Weekly metrics page:** paying families, completion rate, margin, on-time percentage.
3. **Route grouping** for the delivery sheet by zone.
4. **Kannada and Hindi** versions of the family pages.
5. **Recipe batch calculator:** scale one-portion recipes to N patients (the playbook's 5-patient batch).

## Pitfalls

- Do not over-claim the AI. Judges reward responsible AI.
- Do not show real patient data.
- Do not claim traction you don't have. Say "idea stage with a working MVP".
- Keep the clinical story to typhoid; mention the other 19 protocols as drafts awaiting dietitian sign-off.
