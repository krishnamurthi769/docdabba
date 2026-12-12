---
name: poster
description: Run DocDabba's design studio to create a promotion poster end to end - brief, human insight, three concepts, build, render in all platform sizes, critique and fix. Use when the founder asks for a poster, campaign creative, social post design, or "ask the design team".
---
Run the DocDabba Design Studio (see `office/design-studio/README.md`). Use the studio agents in order, passing each
one the previous step's output. Arguments, if given, are the brief.

1. **Brief.** Create `office/design-studio/briefs/<YYYY-MM-DD>-<short-name>.md` from `_template.md`. Fill it from the
   founder's request; for anything missing, use sensible defaults (audience: caregiver; platforms: all four sizes;
   action: "WhatsApp the prescription · docdabba.in") and note the assumption. Ask the founder only if the goal itself
   is unclear.
2. **Concepts.** `creative-director` (Zoya) with `copywriter` (Kabir): 5 insights → 3 distinct concepts (headline,
   twist, hero visual, why it's human) → a recommended pick. Check `past-work.md` so nothing repeats.
3. **Show the founder the 3 concepts** in a short table with Zoya's pick, and continue with the pick unless they
   choose another. (If the founder said "just make it", continue without waiting.)
4. **Build.** `visual-designer` (Ishaan): build `launch-kit/<short-name>/`, render all four sizes, look at every PNG,
   fix obvious issues.
5. **Critique.** `design-critic` (Tara): review the PNGs with `anti-generic-checklist.md`. If Rework, send the fixes
   back to Ishaan (or Kabir for copy) and repeat steps 4–5, at most 3 rounds. If Kill, return to step 2 once.
6. **Deliver.** Send the founder the PNGs (all sizes), the caption from Kabir, Tara's score, and anything to check
   before posting (native-language spelling, claims). Add the poster to `office/design-studio/past-work.md`, mark
   the insight USED in `insight-bank.md`, and log the work on each studio member's desk.

Nothing is posted by the studio; the founder decides.
