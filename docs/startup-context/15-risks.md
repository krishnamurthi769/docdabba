# 15. Risks

Risks are things that could seriously hurt or end the business. Ranked roughly by how likely and how bad.

| # | Risk | Why it matters | Mitigation |
|---|---|---|---|
| 1 | **Nobody pays** | Families may cook at home or ask relatives instead of paying ₹1,500 upfront | Test before building more; interviews, smoke tests, first 20 paying families (file 11) |
| 2 | **Food safety incident** | Patients have weak immunity; one food-poisoning case spreads through family WhatsApp groups and ends trust in a small town | Boiled RO water, salt-washed produce, hot-water-sanitised dabbas, no reheating, time-stamped seals, cooking video, audits, FSSAI for every kitchen, product liability insurance later [Playbook] |
| 3 | **Churn after 7 days** | Typhoid patients recover in 1–2 weeks and stop ordering | Add 30-day maternity, diabetic, senior-care plans; offer a "next stage" plan at day 7 [Playbook] |
| 4 | **Clinics don't refer, or stop** | Clinics protect their reputation; distrust unknown kitchens | Free Doctor Tasting Box, live FSSAI number, dietitian's name, clean website, written agreement, regular visits [Playbook] |
| 5 | **Unethical or illegal referral payments** | Paying nurses or doctors per patient looks like a kickback and may breach hospital rules; staff passing patient details breaches privacy | Pay only the institution, under a written agreement; the family contacts us via QR [Playbook, Recommendation] |
| 6 | **Medical claims** | Saying food "cures" disease breaks advertising and food-safety rules and invites complaints | Always "doctor-aligned recovery nutrition"; automated checks block cure words in recipes [Playbook, Built] |
| 7 | **Wrong food for a patient** | Allergy, diabetes or a medicine-food clash could harm someone | Dietitian approves every plan; rule engine forbids tagged foods; manual review for anything uncertain; kidney, cancer, pregnancy and children are never auto-drafted [Built] |
| 8 | **AI misreads a prescription** | A wrong condition or missed medicine | Read twice and compared; a person checks; AI never chooses food; test on real prescriptions with consent before relying on it [Built] |
| 9 | **Late delivery** | Patients need food before morning and night medicines | Lock count at 8 PM; fixed routes in a 3–4 km radius; on-time tracking [Playbook] |
| 10 | **Founder and mother burnout** | Beyond 15 patients a day home cooking causes burnout and late drops | Move to partner home cooks in Phase 2 [Playbook] |
| 11 | **Quality drops with partner cooks** | Taste and hygiene vary between homes | Recipe Manual with exact weights; blind trial cooks; audits; videos; removal rules |
| 12 | **Health data leak** | The database holds health data | Photos deleted after reading; 90-day erasure; HTTPS; encrypted disk; backups handled carefully; DPDP Act duties from 13 May 2027; lawyer to check the privacy page [Built, README] |
| 13 | **A bigger competitor enters** | Hypothalamus or a delivery app moves into Tier-2/3 | Move fast; lock in clinic relationships; local trust |
| 14 | **Price too low to scale** | ₹1,500 leaves little room once cooks, riders and clinics are paid | Higher metro price (₹3,500); longer plans; extras |
| 15 | **Third delivery adds cost** | 3 drops a day raises cost and complexity | Start with 2 drops; add a third only as a paid premium option |

## Kill criteria [Recommendation]

Stop or rethink if, after a fair 60-day pilot with real outreach:
- fewer than 5 families pay, or
- fewer than half of paying patients finish 7 days, or
- no clinic refers again without being asked, or
- margin stays below 15% after fixing obvious waste.
