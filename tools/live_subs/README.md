# BashTat live subtitles

Captions in a box above VLC while you watch Bashkir and Tatar channels, with
the English in grey under each line. Each stretch of speech is labelled **BA**,
**TT** or **RU**, so code-switching shows up as it happens. Tagalog (**TL**) and
Turkish (**TR**) have their own one-language mode. Everything runs offline on
the laptop CPU once the models are downloaded; nothing is sent anywhere unless
you choose `--translate google`.

```
BA   беҙгә бында мәғариф министрлығы ярҙам итә
       We are supported here by the Ministry of Education
RU   в москве их стали переселять за окраину
       In Moscow, they were moved to the outskirts of the city.
TT≈  бүген ҡазанда яңа мәдәни үзәк ачылды
       today a new cultural center opened in Kazan
```

`≈` = Tatar, written by the Bashkir engine (close words, Bashkir spelling).
`?` = a close call between two languages: read it lightly.

## How it decides (one example, then the rule)

The anchor says a Bashkir sentence, pauses, then says a Russian one.

1. **Cut**: the segmenter cuts at pauses (or at 6 s in non-stop talk), so each
   piece is short enough to hold mostly one language.
2. **Hear twice**: the Russian engine and the Bashkir engine both transcribe
   the piece. Each is confident on its own language and stumbles on the other.
3. **Read**: a text language-ID reads each transcript (letter and word cues,
   plus the `failed09/bashkir-lid-multiclass` model once it is downloaded).
4. **Score**: `confidence + text-ID + channel lean (--prior) + a small bonus
   for staying in the same language` (stops flicker). Highest wins.
5. **Drop junk**: if even the winner was guessing, the piece was probably
   music or a jingle, and no caption is shown.

A switch in the middle of one breath (no pause) gets one label for the piece:
the language most of it was in.

## Models

| Lang | Model | Licence | Its own published score |
|---|---|---|---|
| RU | `gigaam-v3-ctc` (onnx-asr) | MIT | strong Russian ASR |
| BA | `AigizK/GigaAM-Bashkir-CV25-ONNX` INT8 | MIT | WER 7.8% on Common Voice 25 test |
| TT | `AigizK/wav2vec2-large-mms-1b-tatar-v2` (only with `--tatar`) | CC-BY-NC-4.0 | WER 10.3% (eval set not named) |
| TL / TR | `Systran/faster-whisper-small` (`--lang tl` / `--lang tr`), one language, no judge | MIT | Whisper small; weaker than the GigaAM models, fine for clear speech |
| TL / TR, better | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` (`--whisper-model large-v3-turbo`, ~1.6 GB) | MIT | more accurate than small, but ~6x slower than real time on the laptop: for recordings |
| English | `facebook/nllb-200-distilled-600M` (`--translate nllb`, default) | CC-BY-NC-4.0 | knows Bashkir, Tatar, Russian, Tagalog, Turkish |
| English, better | `facebook/nllb-200-distilled-1.3B` (`--translate nllb-1.3b`, ~5.5 GB) | CC-BY-NC-4.0 | better Bashkir English, about twice as slow |
| (BA fallback) | `gigaam-multilingual-ctc` + the Kazakh→Bashkir corrector from [Turkic-Languages-Audio-to-Text-Transcription](https://github.com/MasonMorr19/Turkic-Languages-Audio-to-Text-Transcription) | MIT | used only if the Bashkir model is missing |

Those scores are for clean read speech. TV (music under the voice, two people
talking, fast news) will be worse; how much worse is what the first laptop
test measures.

## On the laptop

```
py -m pip install -r tools/live_subs/requirements.txt
py tools/live_subs/live_subs.py --download          # once, about 0.5 GB
py tools/live_subs/live_subs.py --download-translator   # once, about 2.5 GB (English line)
py tools/live_subs/live_subs.py --download-translator --translate nllb-1.3b   # the better one, 5.5 GB

py tools/live_subs/live_subs.py --loopback --prior ba         # caption VLC's sound
py tools/live_subs/live_subs.py --mic --prior ba              # the microphone hears the speakers
py tools/live_subs/live_subs.py --tab --prior ba              # a Chrome/Edge tab's sound (YouTube)
py tools/live_subs/live_subs.py --mic --device "CABLE Output" # all PC sound through VB-Cable
py tools/live_subs/live_subs.py --devices                     # list sound inputs
py tools/live_subs/live_subs.py --mic --device "CABLE Output" --lang tl   # Tagalog TV
py tools/live_subs/live_subs.py ... --alpha 0.75 --lines 3 --hold 30     # see-through strip
py tools/live_subs/live_subs.py --youtube LINK --prior ba     # a YouTube video, live, nothing saved
py tools/live_subs/live_subs.py --youtube LINK --ahead        # save its audio, caption all at once
py tools/live_subs/live_subs.py --channel "Башкортостан 24"   # open a channel card's stream
py tools/live_subs/live_subs.py --playlist my.m3u --pick 3    # an IPTV/VLC playlist entry
py tools/live_subs/live_subs.py --file clip.mp3               # test on a recording
```

* `--loopback` follows exactly what you hear, so captions trail speech only by
  the thinking time. `--channel/--url/--playlist` open their own copy of the
  stream, which can run ahead of VLC: add `--delay 4` (seconds) to line up.
* YouTube and other web videos: run `--tab`. It opens
  http://127.0.0.1:8770 in your browser; press **Share a tab**, pick the video's
  tab and keep **"Also share tab audio"** ticked. The tab's sound goes straight
  to the captioner (16 kHz, in memory only; nothing is downloaded or saved) and
  the captions appear on that page as well as in the window. Works in Chrome and
  Edge (Firefox can't share tab audio). It doesn't need Windows loopback, so it
  works where `--loopback` is refused. The page only accepts sound from itself,
  and the server listens on this computer only.
* **VB-Cable** (free virtual audio cable from vb-audio.com, installed once, needs
  admin): set "CABLE Input" as the Windows output (or only VLC's output), and
  run `--mic --device "CABLE Output"`. Every app's sound then reaches the
  captioner, VLC included. To keep hearing it, tick "Listen to this device" on
  CABLE Output in Windows Sound settings.
* `--youtube LINK` asks yt-dlp (`pip install yt-dlp`) for the video's audio link
  and captions it live at playing speed, keeping no file. `--ahead` saves the audio to
  `Desktop/BashTat Captions/YouTube audio/` and captions it at CPU speed with exact
  timing. YouTube's terms don't allow downloading; this is for personal study,
  by the user's choice.
* Stream links and videos are paced to real time, so a YouTube link (read faster
  than it plays) no longer makes the captioner fall behind and skip pieces.
* Talk captions well (laptop, 75 s each, streamed): БСТ Bashkir interviews and
  Азатлык Радиосы came out as clear Bashkir with a few glued words and garbled
  names; Russian lines were right. Tatar news (ТНВ) is only half right, because
  the Bashkir engine writes Tatar in Bashkir spelling; `--tatar` would help, slowly.
* Songs come out as noise (laptop test on 3 @TatBashRu videos, mostly sung):
  the speech models expect talk. Use news, interviews and talk shows; for songs,
  lyrics with a translation teach more.
* Some audio drivers refuse speaker loopback (the laptop's Synaptics speakers
  give Windows error 0x8889000f, with SteelSeries Sonar running). The window then
  says "Captions stopped" with the reason, and the tool exits. Try a headset as
  the default output, or use `--mic`, where the microphone hears the speakers
  (works anywhere, but room echo lowers accuracy).
* `--prior ba` (Bashkir channel) or `--prior tt` leans ties the right way.
* Caption box: `--lines 4` captions at once (newest at the bottom), each stays
  `--hold 20` seconds (0 = until pushed out), with its English underneath.
  Drag to move, `+`/`-` font size, `Esc` or right-click to quit.
* "In the player": VLC can't take live subtitles from another program. The
  nearest thing is `--alpha 0.75`: a see-through strip with no title bar that
  starts near the bottom of the screen; drag it over the bottom of the video.
  Afterwards, the saved `.srt` opens in VLC as real subtitles (Subtitle > Add
  Subtitle File) when you play a recording of the same programme.
* **English line**: translated in a background thread, so captions never wait
  (about 1-3 s a line on the laptop; the model takes ~1 min to load the first
  time). If it falls behind, older lines stay untranslated so the English keeps
  up with the picture. `--translate google` is faster but sends each caption to
  Google (`pip install deep-translator`); `--no-translate` turns it off. Machine
  translation of Bashkir is a hint, not a gloss: one test line came out as
  "Regiment of Barshigs" for "башҡорт уҡсылары полкы" (Bashkir riflemen's regiment).
* **Where captions go**: `Desktop/BashTat Captions/<Language>/<date>-<name>.srt`
  and `.tsv` (columns start, end, lang, sure, conf, text, en), filed under the
  language you chose (`--prior`/`--lang`). Each language's sure lines also pile
  up in `<Language>/<Language>-lines.tsv` (when, session, text, en): the Russian
  heard on Bashkir TV lands in `Russian/`. Folders: Bashkir, Tatar, Russian,
  Tagalog, Turkish. `--out` picks another folder.
* **Tagalog and Turkish**: the GigaAM engines don't know them, so `--lang tl`
  or `--lang tr` uses faster-whisper "small" with the language fixed: no
  language judging, just captions in that language plus English. "small" keeps
  up live. `--whisper-model large-v3-turbo` is more accurate but on the laptop
  takes ~37 s per 6 s of speech, so use it on a recording (`--file`,
  `--youtube --ahead`) left to run.
* **Turkish shows in a browser tab** (2026-12-21): double-click `turkish_captions.bat` (Desktop shortcut
  "BashTat Turkish captions", made by `make_shortcuts.ps1`). It runs `--tab --lang tr --alpha 0.75 --lines 2
  --font 24`: a see-through two-line strip that fits a 1920x1080 screen. Press **Share a tab** on the page,
  pick the show's tab, keep "Also share tab audio" on (Chrome or Edge; Brave may share no sound).
* **Speed** (2026-12-21): faster-whisper pads every piece to 30 s, which cost ~8-13 s a caption on the
  PC (46.7 s of Turkish took 198.9 s). `WhisperEngine.hear` now pads only to the piece's length + 1 s
  (at least 6 s) and calls the model directly: ~1.5-2.5 s a caption, Turkish about 2 s after the words and
  the English ~2 s later. Lines where Whisper repeats itself (music, noise) are dropped (`looping()`, a
  zlib ratio check). Tagalog uses the same engine, not yet re-tested. The tab page also sends sound from
  the audio callback, so a hidden tab (whose timers browsers slow down) keeps captioning.

Laptop comparison, 2026-12-13 (Diwa Tagalog clips; Bashkir palace lines):

| | small / NLLB 600M | turbo / NLLB 1.3B |
|---|---|---|
| "namatay si Quezon noong 1944…" | "Kezon noong 1,000, siya na daan at 4 naputapat…" | "Quezon noong 1144…" (only the year wrong) |
| Whisper time per 6 s clip | ~7.7 s | ~38 s |
| "…башҡорт уҡсылары полкының әләме" | "Regiment of Barshigs" | "Flag of the … Bashkir Archery Regiment" |
| "кешеләр тәндәр менән түгел ә изге эштәре менән…" | "men who live forever by good works…" | "people live forever by doing good works, not by living in the flesh" |
| NLLB time per line | 3.2 s | 5.8 s |
* If the CPU falls behind, the oldest pieces are skipped so captions stay live,
  and the count is printed at the end.

## First real test (laptop, 2026-12-13)

* Bashkir (our recorded clips): every word right except one ending in three
  sentences; 0.35-0.55 of real time, all labelled BA.
* Russian TV (Smotrim stream "live 03", a school quiz final), 130 s:
  29 captions, all RU, first one 17 s after launch (models load + the stream
  takes ~10 s to open), no pieces skipped. Mostly right, with slips on rare or
  run-together words ("инигра", "технолице").
* Not yet tested on real Bashkir or Tatar TV: the Bashkir channel links we
  have did not open from the laptop (Башкортостан 24 and Урал: host not
  found; ЮТВ: 403). Code-switching accuracy is still unmeasured.

## Tests

`tests/test_live_subs.py` checks the segmenter, text-ID counterexamples (Tatar
without җ, Bashkir without ҙ, shared words like рәхмәт), the judge on a
Bashkir→Russian→Bashkir switch, noise dropping, playlist parsing, the vendored
corrector and a whole file run. The speech engines there are fakes (CI can't
download models); real accuracy is checked on the laptop.
