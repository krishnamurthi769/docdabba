# "The Plate": shoot it for real (one phone, one person, about 1 hour)

The drawn preview was only for timing. The real reel is **your** table, **your** steel plate, **your** hands and
real food. That's what makes people stop: it looks like a home, because it is one.

## Before you start
- Daylight, next to a window. Table or floor with a plain cotton cloth or newspaper under the plate.
- Phone **taped above the plate, facing down**, vertical. Don't move it for clips 01–11, so every clip lines up.
- Lens wiped. Fan off.
- Props: steel plate, rasam rice, ghee, banana, curd, oats packet, a phone with a search page open, juice, biscuits,
  steel dabba with fresh idli and dal (cook last, for steam), the "Adv: Light diet." paper (write it yourself on plain paper).
- Hands: bangles (Ajji), a watch (uncle), nail polish or a coloured sleeve (aunty), a hoodie (cousin), a plain sleeve (you).

## Shoot these 12 clips
Shoot each clip **4–5 seconds long**: start recording, wait one second, do the action, hold one second, stop.
The editor cuts out the best 1.5 seconds. Say the lines **while you shoot**, so the voice is real.

| Clip | Do this | Say / sound |
|---|---|---|
| 01 | Empty plate. Drop the "light diet" paper next to it. | Paper slap |
| 02 | Bangles: rasam rice + ghee onto the plate. | "Rasam anna, tuppa haaki. Shakti barutte." |
| 03 | Watch: put a banana down. | "Fruits tinnli, fruits is medicine!" |
| 04 | Red nails: snatch the banana away. | "Ayyo! Banana cold, jwara jaasti aagutte!" |
| 05 | Curd bowl goes down, gets pulled back. | "Mosaru kodi." / "Beda!" |
| 06 | Hoodie: oats packet, then the phone. | "Google alli oats anta ide." |
| 07 | Juice, biscuits. Plate is a mess. | Talk over yourself / play voice notes together |
| 08 | Tired hand slowly pushes the plate away. | **Silence** |
| 09 | Nothing moves. Hold still 4 seconds. | Clock tick (optional) |
| 10 | Slide the plate out; slide the closed dabba in. | Steel clink |
| 11 | Open the dabba lid. Steam. | Lid "tak" |
| 12 | Open dabba, still, 6–7 seconds. | Your voice: "Naavu DocDabba. Yadgir alli start maadtidivi. Modalu 20 families ge maatra." |

## Then
1. Copy the 12 videos from your phone into `launch-kit/reels/the-plate-real/clips/`
   and rename them `01.mp4`, `02.mp4` … `12.mp4` (any phone format works: .mp4, .mov, .3gp).
2. Tell the team "make the plate reel", or run:
   ```
   C:\Python311\python.exe launch-kit\reels\the-plate-real\make_reel.py
   ```
3. Out comes `the_plate_reel.mp4`: cut to 22 seconds, the text and subtitles in DocDabba's colours, the dark
   moment, the green end card. Your real sound stays.
4. If an action happens later in a clip, set where to start in `starts.json`, e.g. `{"04": 2.3}` (seconds).
   Missing clips show a "shoot clip 05" card, so you can shoot in parts and check as you go.

Phone storage full? Shoot, copy to the laptop, delete, continue.
