# The Tatar verb engine: one source of truth

BashTat had several Tatar conjugators: the Verb Lab's `vlConj()` (and its Python port
`grammar_rules.py`), `memory_wheel.py`, and the older `grammar_engine.py`. They
disagreed. `tools/tatar_verbs.py` (Python) and `explorer/verbs.js` (browser) are now the
only engine; both are tested against `tests/fixtures/tatar_verbs.json` and each other.

A verb is `stem` (before consonant endings), `vstem` (before vowel endings), `pres`
(present 3rd person), `back` (vowel harmony) and, when known, `aux` (the "will" form).

## Where the old Verb Lab engine (`grammar_rules.py`) differed, over its 85 verbs

| Tense | Forms that changed | Example (old → new) | Why |
|---|---|---|---|
| Indefinite future, negative | 186 | бармасмын → **бармам**, бармасбыз → **бармабыз** | 1st person drops -с- (Мин бармам, Без бармабыз; Син бармассың) |
| Indefinite future | 102 | китер → **китәр**, тапыр → **табар** | the worksheet's -рга infinitive carries the "will" stem: китәргә, табарга |
| Definite future | 54 | чыкачак → **чыгачак**, тапачак → **табачак** | к/п turn into г/б before a vowel; one stem can't do both |
| Imperative, plural | a few | тапыгыз → **табыгыз**, чыкыгыз → **чыгыгыз** | same voicing |
| Compound verbs | all tenses | (the fixed first word was missing in the Python port) | сатып алам, ял итәм |

Data slip found on the way: `vocab.verbs` оныту had a Latin "a" inside онытa;
`tools/build_verbs.py` fixes it and fails loudly on any other Latin letter.

## Still to check (marked "?" in the chart)

A one-syllable consonant stem with no "will" form in any source gets -ыр/-ер and a "?".
Some one-syllable verbs take -ар/-әр instead (язар, табар, китәр, тотар). Add the
verb's -рга infinitive to `app/data/tatar/worksheet_verbs.json` once a teacher or
textbook confirms it, and the "?" goes away.

The й-stem future (сөю → сөер or сөяр?) is one of these: it is marked "?".

## Second source: your own charts

`app/data/tatar/guide.json` holds your Super Guide and Present-Tense Studio tables (35 + 16
present-tense verbs, 7 imperatives). The engine matches all 89 sets form for form
(`test_agrees_with_the_users_own_charts`). Imperatives for ашат, бас, бүл are not checked
yet: no source gives their present form.

## Third source: Burbiel's *Tatar Grammar* (IBT, 2018), and your volvelles

The user supplied Gustav Burbiel, *A Grammar of the Contemporary Tatar Literary
Language* (Institute for Bible Translation, 2018). It is used to CHECK rules, never copied.

- **"Will" (future tense I), §968-969** is now a rule, not a guess: vowel stems -р
  (ки- → кияр); one-syllable stems in з й к м н ң п с ч ш в take -ар/-әр (язар, куяр, сөяр);
  longer consonant stems take -ыр/-ер (утырыр, елмаер); one-syllable stems in л р т follow
  the book's word list (`AR_LRT`, `YR_LRT` in tools/tatar_verbs.py). Only stems outside that
  list keep the "?" (e.g. ару). Negative 1st person бармам / бармабыз: confirmed.
- **Definite future (future tense II), §971**: stems in у/ю take -ачак (юачак); a hidden
  vowel stem takes -ячәк (йөр(е)- → йөреячәк).
- Every "will" stem given by your worksheet and volvelle (-рга infinitives) equals the rule,
  except one: the worksheet's **ятырга**. Burbiel lists ят- → **ятар**, so the engine uses
  ятар (`AUX_FIXES` in tools/build_verbs.py).

Your other engines, run on their own verbs (2026-12-13):

| Engine | Forms compared | Agree | Differ |
|---|---|---|---|
| Master Conjugation Worksheet (present, past, future, yes/no) | 576 sets | 574 | йөри**чәк** (Burbiel: йөреячәк, the "и" is the spoken form); юачак (worksheet right: the engine was fixed) |
| Verb Volvelle (present, past, future, imperative, -рга) | 224 sets | 224 | none |

## Cases

`tools/tatar_cases.py` = `explorer/cases.js` (6 cases; harmony, then the last sound, then
the ending; nasal ablative -нан). Loanwords follow Burbiel §62-64 and §119: recent Russian
loans ending in a consonant take back endings (университетта), -ия/-ие/-ея and -ль take
front (Германиягә, Кремльгә), Arabic loans may need an explicit flag (табипка). Checked
against your Super Guide tables (66 forms) in tests/test_tatar_cases.py.
