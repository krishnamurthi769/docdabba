# DocDabba Design Studio

A 4-person creative team inside the office, working for Meera (Marketing Lead) and the founder. They make promotion
posters in the Zomato and Swiggy school of thinking (human insight, wit, one idea), in DocDabba's own look.

| Who | Role | Agent |
|---|---|---|
| Zoya | Creative Director: owns the idea, picks the concept, final creative call | `creative-director` |
| Kabir | Copywriter: headlines, twists, captions, local language | `copywriter` |
| Ishaan | Visual Designer: builds and renders the poster in every size | `visual-designer` |
| Tara | Design Critic: the anti-generic eye; brand and claims check | `design-critic` |

## How a poster gets made (`/poster`)

1. **Brief** (Meera or the founder): goal, audience, platform, deadline. Template: `briefs/_template.md`.
2. **Insights** (Zoya + Kabir): pick a fresh human truth from `insight-bank.md`, not one in `past-work.md`.
3. **3 concepts** (Kabir writes, Zoya shapes): each with headline, twist, hero visual, why it's human.
4. **Pick** (Zoya recommends one; founder can overrule).
5. **Build** (Ishaan): HTML/SVG in `launch-kit/<name>/`, rendered to 4 sizes.
6. **Critique** (Tara): `anti-generic-checklist.md`, looking at the actual PNGs. Fails go back to step 5 or 3.
7. **Deliver**: PNGs + caption + a line in `past-work.md`. The founder decides whether to post.

## Files

| File | What |
|---|---|
| `brand-book.md` | Colours, type, layout system, sizes, how posters are built |
| `anti-generic-checklist.md` | Kill items and the human-ness score |
| `insight-bank.md` | Human truths waiting for a poster |
| `past-work.md` | Ideas already used: don't repeat |
| `briefs/` | One brief per poster |
