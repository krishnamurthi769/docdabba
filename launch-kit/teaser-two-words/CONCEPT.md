# Teaser film v4: "Two words" (real photos, voice-over, music)

Design Studio round 4. The founder said v3 still felt AI-made: drawn phone screens and code-made music. v4 uses
**real photographs** (free licence), a **human voice-over**, a **real music track** (free licence), and sound effects
mixed at **-8 dB** under the voice. Style: photo-collage motion graphics (cut-out photos, paper, tape, handwritten
notes, slow camera moves), the look Indian food brands use on Instagram.

Teaser rules: no name, no wordmark, no website, no price, no town, no date.

## Voice-over (about 26 seconds, slow and warm, Indian English)
> When you leave the hospital, they give you two things.
> Tablets… with exact timings.
> And two words. *"Light food."*
> *(beat)*
> At 2 AM, your phone can bring you biryani.
> But not one bowl of ganji.
> Because ganji isn't made in restaurants.
> It's made by someone who loves you.
> Soon… she'll make it for you too.
> Something warm is coming.

**Best voice:** the founder (or a family member) recording on a phone in a quiet room with clothes and curtains
around. A real Indian voice beats any computer voice. Until then, a temporary guide voice (Windows "Heera",
Indian English) can be used to time the edit.

## Shot list (real photos from Pexels, free for commercial use, no credit required)
| # | VO line | Photo (Pexels ID) | Motion |
|---|---|---|---|
| 1 | "When you leave the hospital…" | Hospital corridor, wheelchair by the exit doors (11781911) | Slow push toward the doors |
| 2 | "Tablets… with exact timings." | Hand holding a tablet strip (3923166), cut out | Strip slides in; handwritten "8 AM · 2 PM · 8 PM" ticks appear by each tablet |
| 3 | "And two words. 'Light food.'" | Doctor's hand writing on a chart (6010789) | Zoom into the pen; "Light food." writes itself in blue ink, red circle |
| 4 | "At 2 AM… biryani." | Delivery scooter at speed (39948199) then biryani pan top view (5410401) | Whip-pan; a sticker "2:04 AM · arriving in 18 min" |
| 5 | "But not one bowl of ganji." | Empty bowl with spoon (951334) | Everything stops. Slow push. Silence in the music |
| 6 | "…isn't made in restaurants. It's made by someone who loves you." | Woman cooking in a home kitchen (29784226, black and white) → steaming pot (26246231) | Black-and-white photo blooms into warm colour; steam rises |
| 7 | "Soon… she'll make it for you too." | Rice kanji in a bowl (32835478) | Gentle rotate and push; handwritten "ganji · kanji · bisi neeru" |
| 8 | "Something warm is coming." | Man walking with a steel food carrier (17736978) → steel tiffin in dark (16052430) | Match cut; steam; end card "Not a restaurant. Coming soon." |

## Music (Pixabay, free for commercial use) — shortlist, the founder picks by ear
1. "Chai At Dawn – Indian Lo-fi Fusion" (pixabay.com/music/india-chai-at-dawn-full-version-indian-lo-fi-fusion-music-638706/)
2. "bansuri flute" (pixabay.com/music/world-bansuri-flute-406082/)
3. "Hopeful Warm Music" (pixabay.com/music/modern-classical-hopeful-warm-music-601663/)
4. "Monsoon Metro Drift (30 sec edit)" (pixabay.com/music/lofi-monsoon-metro-drift-30-sec-edit-567472/)

Note: some Pixabay tracks are registered with Content ID, so YouTube may show a claim even though use is allowed.
Instagram is usually fine. Keep the Pixabay page link as proof of licence.

## Mix
Voice-over at 0 dB (the loudest thing), music ducked under the voice to about -18 dB, sound effects at -8 dB.

## Built (2026-12-11)
- `two_words_9x16.mp4`: 36 s, 1080x1920, 30 fps. Built from `film.template.html` by `render.py`.
- The voice is a **temporary guide** (Windows "Heera"). To replace it, record each line on a phone as `voice/v01.wav` … `v09.wav`
  (the text is in `lines.json`; quiet room, phone 20 cm from the mouth) and run `python render.py`. Scene timings follow the new voice.
- Levels: voice peak -1 dBFS; sound effects -8 dB under the voice; music -9 dB on its own, -19 dB under the voice,
  dropped out on "one bowl of ganji", back with the stove click.
- Licences and photo links: `assets/SOURCES.md`. The people in the stock photos are not our cooks or customers; never caption them as such.
- Check layout without rendering video: `python render.py stills` (writes stills.png).

## No-voice version (2026-12-11)
- `two_words_novoice_9x16.mp4` (41 s): built with `python render.py novoice`. Animated text tells the story at reading pace, the music leads, and sound effects sit 8 dB under the music peak.
- If a voice recording arrives later, drop it in `voice/full.mp3` and run `python render.py` for the voiced cut.
