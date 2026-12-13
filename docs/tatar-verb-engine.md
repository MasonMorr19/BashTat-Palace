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
