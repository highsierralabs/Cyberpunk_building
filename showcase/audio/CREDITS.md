# Sound sources of the showcase video

Three field recordings make the showcase's sound bed. Each is free to use, change and pass on
without permission or attribution: two are dedicated to the public domain under CC0 1.0 and
one is marked public domain. They are not covered by the repository's MIT licence, which is
for its own work; each keeps the status given here. They are credited here anyway. Each licence was read on the
file's own page on 2026-12-14, and the two Wikimedia Commons originals matched the SHA-1 the
Commons API gave for them.

| File here | Recording | Author (as credited) | Licence | Source page |
|---|---|---|---|---|
| `rain-loopable-3.ogg` | "Rain (loopable)", file 3 of 4 | Ylmir | CC0 1.0 | <https://opengameart.org/content/rain-loopable> |
| `urban-street-rainy-afternoon_20-80s.flac` | "Urban Street on a Rainy Afternoon", seconds 20 to 80 | Extemporalist | CC0 1.0 | <https://commons.wikimedia.org/wiki/File:Urban_Street_on_a_Rainy_Afternoon.flac> |
| `restaurant-ambience.ogg` | "Restaurant Ambience" | stephan (via PDSounds) | Public domain | <https://commons.wikimedia.org/wiki/File:Restaurant_ambience.ogg> |

What each source page says the recording holds:

- **Rain (loopable):** "Four loopable rain SFX", "Recorded ... with a single mono mic at my
  window, then I processed it a bit, trying to make it sound stereo". File `3.ogg` of
  <https://opengameart.org/sites/default/files/Rain%20OGG.zip> (SHA-1 of the zip
  `f56de6b6c318a5f999f6e2f3b3c486bba2c3e1db`), copied unchanged and renamed: 45.0 s,
  44.1 kHz stereo Vorbis, 913,769 bytes, SHA-1 `6e0981272ed9f6dedfaea9f81f4a1c4eb7ff044c`.
  It replaced "Rain in the Gutter Loop" by Ogrebane (CC0), the first choice, which carries
  steady tones at 369, 521 and 926 Hz (likely the gutter ringing); that file is not kept.
- **Urban Street on a Rainy Afternoon:** "Moderate traffic on a 2 lane urban street in
  Kelowna on a rainy afternoon. Percussive sounds of raindrops on hard surfaces in
  foreground. Crows in the background." Recorded 2015-02-09; 30 minutes, 48 kHz stereo
  FLAC. The original (91,187,572 bytes, SHA-1 `201dc60eddfaa2c63c0a241342d7f7a0831e27b9`)
  is too large to keep here. Seconds 20 to 80 were cut from it without loss
  (`ffmpeg -ss 20 -t 60 -i <original> -c:a flac -compression_level 8 <file>`; SHA-1 of the
  cut `b8a14c7434ada50ace19cf77e731364448d8481e`).
- **Restaurant Ambience:** "Recorded in a typical german chinese restaurant of mid size ...
  The restaurant is crowded with all kinds of people." 76.3 s, 44.1 kHz stereo Vorbis.
  Copied unchanged (1,970,215 bytes, SHA-1 `34e0b1f53ebe79dc106cdc89accd89fbae0a9e8c`).
  Muffled in the mix, it stands in for the coffee shop heard from the street through glass.

Nobody listened to these files before they were chosen. They were picked by their pages'
descriptions and by measurement (loudness, steadiness, a crude check for steady tones). The
crows the traffic recording's page mentions, and whether any speech can be made out in the
restaurant recording, are for a listener to judge.
