# meta

The part of the database that is not one note per thing. Edit the JSON carefully; `python tools/vault.py build` checks it.

```json
{
 "title": "Nested Hearth — Tatar Memory Palace Database",
 "owner": "Salauat",
 "version": "0.12.0",
 "updated": "2026-07-01",
 "purpose": "Single source of truth that binds VOCAB + MEDIA + PALACE so every drill (listening, speaking) is generated from one spine. Edit this file in VSCode/Claude Code; the app and tools read from it.",
 "schema": {
  "verbs": "inf, stem, vstem, pres, cls(C|V), back(bool), en, cond(1sg example), [loan], [note]",
  "nouns": "s, en, back(bool), cat, [loan], [note]",
  "expressions": "tt, translit, en, [literal], kind(idiom|state|greeting|line), [somatic(heart|head|none)], [valence], [note]",
  "media": "id, type(lecture|book|poem|image|text|slide), title, [by], [date], [url], lang, note, [tatar]",
  "stations": "id, locus, locus_en, zone, vocab[surface forms], expressions[tt], media[ids], listen{tt,en}, speak{tt,en}, note, [seal{root,en,peg,statue,action,sentence_tt,sentence_en}] — seals are the mnemonic statue/action images ported from Tatar_Lab/palace_seals.json",
  "verbLab": "self-contained Verb Lab toolkit merged from the 'Tatar Verb Lab' Claude design — verbs(id,stem,en,pron,soft,ev,vl,p3,kw,sc,[pre],[disp]) drive the conjugator/pegs/flashcards; subjects/times/places/objects/advs/determiners/builderMods/builderAdjs/bodyParts/colors/adjAll/modifiers/emotionAdjs feed the Sentence Builder; drills/journeySteps/chains/verbPairs/qaBank/nouns/cardinals/ordinals/connectives/rulesRef/endingsRef/aboutMe/pastTimeRef/timeTelling/clockRules/freqRef/timeRef/emoRef/PERSONS feed Respond, Nuances, Numbers, and Dictionary. Independent of vocab.verbs (that spine covers the Palace/Cog/Speech Lab tabs) since the two schemas serve different pedagogy (principal-parts reference vs. mnemonic-peg drilling). Extended for exam prep: doubtRef (modal/doubt particles), directionsRef+cardinalDirections+directionPhrases (location & directions), phrasesRef (the 48 curriculum expressions from vocab.expressions, cross-linked not re-invented), curriculumNouns (the 68 curriculum nouns from vocab.nouns, cross-linked).",
  "hearth": "rings[{tt,en,note}] — the nested frame Учак → Бижбүләк → Уфа → Башкортостан → Казан; wings are computed in the app (class rooms by zone, use-case rooms = zone 'Use cases', knowledge wing = knowledge.decks); cities{title,intro,list[{tt,en,region,icon,known,peg,line{tt,en},grammar,[bk]}]} — the Road of Cities cards",
  "knowledge": "decks[{id,title,icon,facts[{q,a,[tt],[bk],[note]}]}] — general-knowledge decks with quiz generated in-app",
  "collocations": "verb-government pairs: {v: verb inf, n: noun surface, case: nom|acc|dat|loc|abl|belan, en} — drives the Cog's suggestion chips and the conversation drill"
 },
 "harmony_note": "back=true takes -са/-га/-ка/-да/-ны (back vowels а о у ы); back=false takes -сә/-гә/-кә/-дә/-не (front ә ө ү е и). Loanwords carry an EXPLICIT flag because the last written vowel can lie (табип -> back)."
}
```
