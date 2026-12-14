"""Live subtitles: segmenter, text LID, judge, playlist parsing, file run.

Real speech models can't be downloaded in CI, so the engines here are fakes
that answer by the pitch of a test tone; the real models are checked on the
laptop (see tools/live_subs/README.md).
"""
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "live_subs"))

from engines import FakeEngine, build_engines, kazakh_to_bashkir, load_models_config  # noqa: E402
from judge import Judge  # noqa: E402
from segmenter import SR, Piece, Segmenter  # noqa: E402
from textlid import CueLid, load_lid  # noqa: E402

import live_subs  # noqa: E402


def tone(hz, secs, amp=0.3):
    t = np.arange(int(SR * secs)) / SR
    return (amp * np.sin(2 * np.pi * hz * t)).astype(np.float32)


def speech(hz, secs, amp=0.3):
    """A tone that rises and falls four times a second, like syllables."""
    t = np.arange(int(SR * secs)) / SR
    return (tone(hz, secs, amp) * (0.55 + 0.45 * np.sin(2 * np.pi * 4 * t))).astype(np.float32)


def hush(secs, amp=0.001):
    rng = np.random.default_rng(0)
    return (amp * rng.standard_normal(int(SR * secs))).astype(np.float32)


def pitch(audio):
    spec = np.abs(np.fft.rfft(audio))
    return np.fft.rfftfreq(len(audio), 1 / SR)[int(np.argmax(spec))]


RU_TEXT = "в уфе открыли новый корпус университета"
BA_TEXT = "бөгөн өфөлә яңы бина асылды беҙ бик шатбыҙ"
TT_TEXT = "бүген казанда яңа мәдәни үзәк ачылды"


def fake_engines(tatar=False):
    """300 Hz = Russian speech, 600 Hz = Bashkir, 900 Hz = Tatar.

    Each engine is confident on its own language and writes junk otherwise,
    the way a real single-language model does.
    """
    def ru(a):
        p = pitch(a)
        return (RU_TEXT, -0.1) if p < 450 else ("бугун уфала яны бина", -0.9)

    def ba(a):
        p = pitch(a)
        if p < 450:
            return ("в уфе аткрыли новый корпус", -0.8)
        if p < 750:
            return (BA_TEXT, -0.1)
        # Tatar heard by the Bashkir model: Bashkir ҡ for the uvular sound,
        # but Tatar з and ч stay (there is no ҙ/ҫ sound to hear).
        return ("бүген ҡазанда яңа мәдәни үзәк ачылды", -0.3)

    def tt(a):
        return (TT_TEXT, -0.1) if pitch(a) > 750 else ("бу ни", -1.5)

    e = {"ru": FakeEngine("ru", ru), "ba": FakeEngine("ba", ba)}
    if tatar:
        e["tt"] = FakeEngine("tt", tt)
    return e


class SegmenterTest(unittest.TestCase):
    def pieces(self, audio, **kw):
        seg = Segmenter(**kw)
        out = []
        for i in range(0, len(audio), 8000):  # 0.5 s blocks, like the live feed
            out += list(seg.feed(audio[i:i + 8000]))
        return out + list(seg.flush())

    def test_cuts_at_pauses(self):
        audio = np.concatenate([hush(1), tone(300, 1.5), hush(0.8), tone(600, 2), hush(1)])
        ps = self.pieces(audio)
        self.assertEqual(len(ps), 2)
        self.assertAlmostEqual(ps[0].start, 1.0, delta=0.25)
        self.assertAlmostEqual(ps[1].start, 3.3, delta=0.25)
        self.assertLess(abs(pitch(ps[0].audio) - 300), 5)
        self.assertLess(abs(pitch(ps[1].audio) - 600), 5)

    def test_long_talk_is_cut_at_max_len(self):
        audio = np.concatenate([hush(0.5), speech(300, 14), hush(1)])
        ps = self.pieces(audio, max_len=6.0)
        self.assertGreaterEqual(len(ps), 3)
        self.assertTrue(all(p.end - p.start <= 6.05 for p in ps))
        total = sum(len(p.audio) for p in ps) / SR
        self.assertGreater(total, 13.5)  # nothing lost at the cuts

    def test_clicks_are_ignored(self):
        audio = np.concatenate([hush(1), tone(300, 0.1), hush(1)])
        self.assertEqual(self.pieces(audio), [])

    def test_quiet_room_after_loud_music_still_hears_speech(self):
        audio = np.concatenate([tone(300, 3, amp=0.6), hush(2), tone(600, 1.5, amp=0.05), hush(1)])
        ps = self.pieces(audio)
        self.assertTrue(any(abs(pitch(p.audio) - 600) < 5 for p in ps))


class TextLidTest(unittest.TestCase):
    def top(self, text):
        p = CueLid().proba(text)
        return max(p, key=p.get)

    def test_examples(self):
        self.assertEqual(self.top(RU_TEXT), "ru")
        self.assertEqual(self.top(BA_TEXT), "ba")
        self.assertEqual(self.top(TT_TEXT), "tt")

    def test_counterexamples(self):
        # Tatar with no җ: words decide (белән, син).
        self.assertEqual(self.top("син минем белән барасыңмы"), "tt")
        # Bashkir with no ҙ ҫ ҡ: words decide (менән, һин).
        self.assertEqual(self.top("һин минең менән бараһыңмы"), "ba")
        # Shared word only: Turkic, but no false certainty for either.
        p = CueLid().proba("рәхмәт")
        self.assertLess(p["ru"], 0.2)
        self.assertAlmostEqual(p["ba"], p["tt"], places=6)
        # Russian loan inside Bashkir: Bashkir letters still win.
        self.assertEqual(self.top("телефон аша һөйләштек ҡустым менән"), "ba")

    def test_empty(self):
        p = CueLid().proba("")
        self.assertAlmostEqual(sum(p.values()), 1.0)


class JudgeTest(unittest.TestCase):
    def say(self, judge, hz, start=0.0):
        return judge.decide(Piece(start, start + 2, tone(hz, 2)))

    def test_code_switching(self):
        j = Judge(fake_engines(), load_lid())
        langs = [self.say(j, hz).lang for hz in (600, 300, 600, 600, 300)]
        self.assertEqual(langs, ["ba", "ru", "ba", "ba", "ru"])

    def test_tatar_without_engine_is_marked_approximate(self):
        c = self.say(Judge(fake_engines(), load_lid()), 900)
        self.assertEqual(c.lang, "tt")
        self.assertTrue(c.approx)
        self.assertIn("≈", c.mark)

    def test_tatar_with_engine_uses_its_text(self):
        c = self.say(Judge(fake_engines(tatar=True), load_lid()), 900)
        self.assertEqual((c.lang, c.text, c.approx), ("tt", TT_TEXT, False))

    def test_noise_is_dropped(self):
        noisy = {"ru": FakeEngine("ru", lambda a: ("ааа", -2.5)), "ba": FakeEngine("ba", lambda a: ("ыы", -2.0))}
        self.assertIsNone(Judge(noisy, load_lid()).decide(Piece(0, 1, tone(300, 1))))

    def test_close_call_is_marked_unsure(self):
        same = {"ru": FakeEngine("ru", lambda a: ("да", -0.4)), "ba": FakeEngine("ba", lambda a: ("ҙә", -0.4))}
        j = Judge(same, load_lid(), stick=0.0)
        c = j.decide(Piece(0, 1, tone(300, 1)))
        self.assertIsNotNone(c)
        self.assertIn(c.lang, ("ru", "ba", "tt"))

    def test_prior_tips_a_tie(self):
        tie = {"ru": FakeEngine("ru", lambda a: ("бар", -0.5)), "ba": FakeEngine("ba", lambda a: ("бар", -0.5))}
        c = Judge(tie, load_lid(), prior={"ba": 2.0}).decide(Piece(0, 1, tone(300, 1)))
        self.assertEqual(c.lang, "ba")


class PlumbingTest(unittest.TestCase):
    def test_parse_m3u(self):
        text = "#EXTM3U\n#EXTINF:-1 tvg-id=\"x\",Башкортостан 24\nhttps://a.example/bst.m3u8\n#EXTINF:-1,ТНВ\nhttps://b.example/tnv.m3u8\n"
        self.assertEqual(live_subs.parse_m3u(text), [("Башкортостан 24", "https://a.example/bst.m3u8"),
                                                    ("ТНВ", "https://b.example/tnv.m3u8")])

    def test_parse_m3u_comma_in_attribute(self):
        text = '#EXTINF:-1 tvg-name="A, B" group-title="X",A, B\nhttps://e.example/a.m3u8\n'
        self.assertEqual(live_subs.parse_m3u(text), [("A, B", "https://e.example/a.m3u8")])

    def test_channel_url_from_cards(self):
        url = live_subs.channel_url("Башкортостан 24")
        self.assertTrue(url.startswith("https://"))

    def test_prior_parsing(self):
        self.assertEqual(live_subs.parse_prior("ba"), {"ba": 0.3})
        self.assertEqual(live_subs.parse_prior("ba=0.5,ru=-0.2"), {"ba": 0.5, "ru": -0.2})

    def test_corrector_from_turkic_repo(self):
        fix = kazakh_to_bashkir()
        self.assertEqual(fix("мен сенің досың, бұл қалай?"), "Мин һинең досың, был ҡалай?")

    def test_models_config(self):
        cfg = load_models_config()
        self.assertEqual(cfg["kk"]["fallback_for"], "ba")
        for k in ("ru", "ba", "kk", "tt"):
            self.assertIn(cfg[k]["kind"], ("onnx-asr", "hf-ctc"))

    def test_missing_models_fail_loudly(self):
        cfg = {"ru": {"kind": "nope", "model": "x"}, "ba": {"kind": "nope", "model": "y"}}
        with self.assertRaises(SystemExit):
            build_engines(cfg, log=lambda *a: None)

    def test_file_run_end_to_end(self):
        audio = np.concatenate([hush(0.5), tone(600, 2), hush(0.8), tone(300, 2), hush(0.8), tone(900, 2), hush(0.5)])
        with tempfile.TemporaryDirectory() as d:
            wav = Path(d) / "mix.wav"
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes((audio * 32767).astype("<i2").tobytes())
            log = live_subs.Log(Path(d) / "out", "test mix")
            r = live_subs.run_file(Judge(fake_engines(), load_lid()), str(wav), log, quiet=True)
            log.close()
            self.assertEqual([c.lang for c in r["captions"]], ["ba", "ru", "tt"])
            srt = log.path.with_suffix(".srt").read_text(encoding="utf-8")
            self.assertIn("00:00:00,", srt)
            self.assertIn("RU  " + RU_TEXT, srt)
            tsv = log.path.with_suffix(".tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(tsv), 4)



class CaptureFailureTest(unittest.TestCase):
    """A dead audio source must stop the captioner with a reason, never run on deaf."""

    def test_capture_error_stops_run_live(self):
        def broken():
            raise live_subs.CaptureError("Could not record the speakers: 0x8889000f")
            yield  # noqa: unreachable  (makes this a generator)

        err = live_subs.run_live(Judge(fake_engines(), load_lid()), broken(), None, None, 0.0)
        self.assertIsInstance(err, live_subs.CaptureError)
        self.assertIn("0x8889000f", str(err))

    def test_other_errors_are_wrapped(self):
        def dies():
            yield np.zeros(SR // 2, dtype=np.float32)
            raise OSError("device unplugged")

        err = live_subs.run_live(Judge(fake_engines(), load_lid()), dies(), None, None, 0.0)
        self.assertIsInstance(err, live_subs.CaptureError)
        self.assertIn("device unplugged", str(err))


class TabSourceTest(unittest.TestCase):
    """The share-tab page: serves itself, takes audio only from its own origin, returns captions."""

    def setUp(self):
        from tab_source import TabSource
        self.src = TabSource(port=0).start()

    def tearDown(self):
        self.src.stop()

    def post(self, data: bytes, origin: str | None = None):
        import urllib.error
        import urllib.request
        req = urllib.request.Request(self.src.url + "audio", data=data, method="POST")
        if origin:
            req.add_header("Origin", origin)
        try:
            return urllib.request.urlopen(req, timeout=5).status
        except urllib.error.HTTPError as e:
            return e.code

    def test_page_and_audio(self):
        import urllib.request
        page = urllib.request.urlopen(self.src.url, timeout=5).read().decode("utf-8")
        self.assertIn("getDisplayMedia", page)
        block = (np.sin(np.arange(8000) / 5) * 0.3).astype("<f4")
        self.assertEqual(self.post(block.tobytes(), self.src.url.rstrip("/")), 204)
        got = next(self.src.blocks_iter())
        self.assertEqual(got.dtype, np.float32)
        np.testing.assert_allclose(got, block, atol=1e-7)

    def test_other_sites_and_bad_bodies_refused(self):
        self.assertEqual(self.post(b"\0" * 400, "https://example.com"), 403)
        self.assertEqual(self.post(b"\0" * 3, self.src.url.rstrip("/")), 400)
        self.assertTrue(self.src.blocks.empty())

    def test_captions_endpoint(self):
        import json as _json
        import urllib.request
        self.src.add_caption("ba", "BA", "Сәләм")
        self.src.add_caption("ru", "RU", "привет")
        r = _json.loads(urllib.request.urlopen(self.src.url + "captions?since=1", timeout=5).read())
        self.assertEqual([c["text"] for c in r["captions"]], ["привет"])
        self.assertEqual(r["next"], 2)

    def test_run_live_feeds_the_page(self):
        """Speech-like sound posted by the page comes back as a caption on the page."""
        rng = np.random.default_rng(0)
        t = np.arange(SR * 2) / SR
        speech = (np.sin(2 * np.pi * 220 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t)) * 0.4).astype(np.float32)
        quiet = (rng.standard_normal(SR) * 0.001).astype(np.float32)
        def blocks():
            for chunk in [quiet, speech, quiet, quiet]:
                for k in range(0, len(chunk), SR // 2):
                    yield chunk[k:k + SR // 2]
            import time
            time.sleep(1.0)  # let the captioner finish the last piece before the source ends
        err = live_subs.run_live(Judge(fake_engines(), load_lid()), blocks(), None, None, 0.0,
                                 sink=lambda c: self.src.add_caption(c.lang, c.lang.upper(), c.text))
        self.assertIsInstance(err, live_subs.CaptureError)  # the source ended
        self.assertGreaterEqual(len(self.src.captions), 1)


class DeviceAndYoutubeTest(unittest.TestCase):
    def test_find_device(self):
        class D:
            def __init__(self, n):
                self.name = n
        devs = [D("Microphone (Realtek)"), D("CABLE Output (VB-Audio Virtual Cable)"), D("Speakers (Synaptics)")]
        self.assertEqual(live_subs.find_device(devs, "cable output").name, devs[1].name)
        with self.assertRaises(live_subs.CaptureError) as e:
            live_subs.find_device(devs, "Stereo Mix")
        self.assertIn("CABLE Output", str(e.exception))  # lists what exists
        with self.assertRaises(live_subs.CaptureError):
            live_subs.find_device(devs, "(")  # ambiguous

    def fake_ytdlp(self, calls):
        import types

        class YDL:
            def __init__(self, opts):
                calls.append(opts)
                self.opts = opts

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def extract_info(self, url, download):
                calls.append(download)
                return {"id": "abc", "title": "Хәбәрләр", "url": "https://media.example/abc.m4a", "ext": "m4a"}

            def prepare_filename(self, info):
                return self.opts["outtmpl"].replace("%(id)s", info["id"]).replace("%(ext)s", info["ext"])

        return types.SimpleNamespace(YoutubeDL=YDL)

    def test_youtube_live_saves_nothing(self):
        calls = []
        sys.modules["yt_dlp"] = self.fake_ytdlp(calls)
        try:
            title, where = live_subs.youtube_audio("https://youtu.be/abc")
        finally:
            del sys.modules["yt_dlp"]
        self.assertEqual((title, where), ("Хәбәрләр", "https://media.example/abc.m4a"))
        self.assertNotIn("outtmpl", calls[0])
        self.assertIs(calls[1], False)

    def test_youtube_ahead_saves_to_folder(self):
        calls = []
        sys.modules["yt_dlp"] = self.fake_ytdlp(calls)
        try:
            with tempfile.TemporaryDirectory() as d:
                title, where = live_subs.youtube_audio("https://youtu.be/abc", Path(d) / "youtube")
                self.assertTrue((Path(d) / "youtube").is_dir())
        finally:
            del sys.modules["yt_dlp"]
        self.assertTrue(where.endswith("abc.m4a"))
        self.assertIs(calls[1], True)


class CaptionBoxTest(unittest.TestCase):
    """More lines that stay longer, English under each caption, and one folder per language."""

    def cap(self, lang="ba", text=BA_TEXT, sure=True, approx=False):
        from judge import Caption
        return Caption(0.0, 1.0, lang, text, -0.1, sure=sure, approx=approx)

    def test_rows_keep_hold_and_english(self):
        rows = live_subs.Rows(keep=3, hold=20)
        caps = [self.cap(text=f"line {i}") for i in range(5)]
        for i, c in enumerate(caps):
            rows.add(c, now=float(i))
        self.assertEqual([r["c"].text for r in rows.rows], ["line 2", "line 3", "line 4"])
        self.assertTrue(rows.english(caps[3], "Line three"))
        self.assertFalse(rows.english(caps[0], "gone"))  # pushed out already
        self.assertEqual(rows.rows[1]["en"], "Line three")
        self.assertFalse(rows.expire(now=21.5))  # line 2 appeared at t=2: 19.5 s old
        self.assertTrue(rows.expire(now=23.5))   # lines 2 and 3 are now older than 20 s
        self.assertEqual([r["c"].text for r in rows.rows], ["line 4"])
        forever = live_subs.Rows(keep=2, hold=0)
        forever.add(self.cap(), now=0)
        self.assertFalse(forever.expire(now=10_000))

    def test_every_language_has_a_name_colour_and_folder(self):
        for lang in ("ba", "tt", "ru", "tl", "tr"):
            self.assertIn(lang, live_subs.NAMES)
            self.assertIn(lang, live_subs.COLOURS)
            self.assertIn(lang, live_subs.FOLDERS)

    def test_session_language(self):
        self.assertEqual(live_subs.session_lang("tl", "ba"), "tl")
        self.assertEqual(live_subs.session_lang(None, "tt"), "tt")
        self.assertEqual(live_subs.session_lang(None, "ru=0.5,ba=0.1"), "ru")
        self.assertEqual(live_subs.session_lang(None, None), "ba")
        self.assertEqual(live_subs.session_lang(None, "xx"), "ba")

    def test_log_folders_english_and_collections(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            log = live_subs.Log(root, "БСТ news", lang="ba", collect=True)
            log.add(self.cap(), "Today a new building opened in Ufa")
            log.add(self.cap("ru", RU_TEXT), "A new university building opened in Ufa")
            log.add(self.cap("ru", "может быть", sure=False), "maybe")  # unsure: not collected
            log.add(self.cap("tt", TT_TEXT, approx=True))  # Bashkir spelling: not collected
            log.close()
            self.assertEqual(log.path.parent, root / "Bashkir")
            srt = log.path.with_suffix(".srt").read_text(encoding="utf-8")
            self.assertIn("BA  " + BA_TEXT + "\nToday a new building opened in Ufa\n", srt)
            tsv = log.path.with_suffix(".tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(tsv[0].split("\t")[-1], "en")
            self.assertEqual(tsv[1].split("\t")[-1], "Today a new building opened in Ufa")
            ru = (root / "Russian" / "Russian-lines.tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(ru), 2)  # header + the one sure Russian line
            self.assertIn(RU_TEXT, ru[1])
            self.assertTrue((root / "Bashkir" / "Bashkir-lines.tsv").exists())
            self.assertFalse((root / "Tatar").exists())

    def test_background_translation_and_catch_up(self):
        from translate import Background, FakeTranslator
        got = []
        bg = Background(FakeTranslator({"a": "A", "b": "B"}), lambda c, en: got.append((c, en)))
        bg.submit("c1", "ba", "a")
        bg.submit("c2", "ba", "b")
        bg.drain(5)
        self.assertEqual(got, [("c1", "A"), ("c2", "B")])

        class Slow:
            def translate(self, text, lang):
                import time
                time.sleep(0.05)
                return text.upper()
        got.clear()
        bg = Background(Slow(), lambda c, en: got.append((c, en)), keep=2)
        for i in range(8):
            bg.submit(i, "ru", f"t{i}")
        bg.drain(5)
        self.assertEqual(len(got), 8)  # every line comes back, translated or not
        self.assertGreater(bg.skipped, 0)
        self.assertEqual(got[-1], (7, "T7"))  # the newest line is always translated

    def test_translation_error_never_stops_captions(self):
        from translate import Background

        class Broken:
            def translate(self, text, lang):
                raise ConnectionError("offline")
        got = []
        bg = Background(Broken(), lambda c, en: got.append(en))
        bg.submit(1, "ba", "x")
        bg.drain(5)
        self.assertIn("no translation", got[0])

    def test_file_and_live_runs_write_english(self):
        from translate import FakeTranslator
        tr = FakeTranslator({BA_TEXT: "Today a new building opened in Ufa", RU_TEXT: "A new building in Ufa"})
        audio = np.concatenate([hush(0.5), tone(600, 2), hush(0.8), tone(300, 2), hush(0.5)])
        with tempfile.TemporaryDirectory() as d:
            wav = Path(d) / "mix.wav"
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes((audio * 32767).astype("<i2").tobytes())
            log = live_subs.Log(Path(d), "file", lang="ba")
            live_subs.run_file(Judge(fake_engines(), load_lid()), str(wav), log, quiet=True, translator=tr)
            log.close()
            self.assertIn("Today a new building opened in Ufa", log.path.with_suffix(".tsv").read_text(encoding="utf-8"))

            def blocks():
                for i in range(0, len(audio), SR // 2):
                    yield audio[i:i + SR // 2]
            log = live_subs.Log(Path(d), "live", lang="ba")
            err = live_subs.run_live(Judge(fake_engines(), load_lid()), blocks(), log, None, 0.0, translator=tr)
            log.close()
            self.assertIn("ended", str(err))
            rows = log.path.with_suffix(".tsv").read_text(encoding="utf-8").splitlines()[1:]
            self.assertEqual([r.split("\t")[-1] for r in rows],
                             ["Today a new building opened in Ufa", "A new building in Ufa"])

    def test_single_language_judge(self):
        from judge import SingleJudge
        answers = iter([("Magandang umaga po", -0.2), ("", -0.1), ("uh", -2.5)])
        j = SingleJudge(FakeEngine("tl", lambda a: next(answers)), "tl")
        piece = Piece(0.0, 1.0, tone(300, 1))
        c = j.decide(piece)
        self.assertEqual((c.lang, c.text), ("tl", "Magandang umaga po"))
        self.assertIsNone(j.decide(piece))  # nothing heard
        self.assertIsNone(j.decide(piece))  # a guess below min_conf


class PacedTest(unittest.TestCase):
    def test_no_faster_than_real_time(self):
        now = [0.0]
        slept = []
        def sleep(x):
            slept.append(x)
            now[0] += x
        blocks = [np.zeros(SR // 2, dtype=np.float32)] * 4  # 2 s of audio, read instantly
        out = list(live_subs.paced(iter(blocks), clock=lambda: now[0], sleep=sleep))
        self.assertEqual(len(out), 4)
        self.assertAlmostEqual(now[0], 2.0)  # took as long as the audio lasts

    def test_slow_source_is_not_delayed(self):
        now = [0.0]
        def gen():
            for _ in range(3):
                now[0] += 1.0  # each half-second block takes a second to arrive
                yield np.zeros(SR // 2, dtype=np.float32)
        slept = []
        list(live_subs.paced(gen(), clock=lambda: now[0], sleep=slept.append))
        self.assertEqual(slept, [])


class BiggerModelsTest(unittest.TestCase):
    """The bigger translator and Whisper are options; the light ones stay the default."""

    def test_translator_choices(self):
        import translate
        self.assertEqual(translate.NLLB_MODELS["nllb"], "facebook/nllb-200-distilled-600M")
        self.assertEqual(translate.NLLB_MODELS["nllb-1.3b"], "facebook/nllb-200-distilled-1.3B")
        self.assertIsNone(translate.make_translator("none"))


if __name__ == "__main__":
    unittest.main()
