# hearth

The part of the database that is not one note per thing. Edit the JSON carefully; `python tools/vault.py build` checks it.

```json
{
 "title": "Нестед учак — The Nested Hearth",
 "intro": "Walk from the fire outward. Each ring is a place you belong to; each wing hangs rooms on that ring. Walk the same route every time (Ricci's rule) and the wheel turns on its own.",
 "rings": [
  {
   "tt": "Учак",
   "en": "The Hearth",
   "note": "The family fire at the center. Every route begins and ends here — Рәхим итегез!"
  },
  {
   "tt": "Бижбүләк",
   "en": "Bizhbulyak",
   "note": "The home village ring: family, food, the çäy table. Гаилә учагы and Чәй табыны hang here."
  },
  {
   "tt": "Өфө / Уфа",
   "en": "Ufa",
   "note": "The city over the Belaya (Ағиҙел). Salavat's monument, the Ufa Gate, the train. Уфа → Өфө in Bashkir."
  },
  {
   "tt": "Башкортостан",
   "en": "Bashkortostan",
   "note": "The homeland ring — the kinship layer. The four shifts live here: с↔һ, ч↔с, к↔ҡ, з↔ҙ."
  },
  {
   "tt": "Казан",
   "en": "Kazan",
   "note": "The outermost walkable ring: the class palace, the Kremlin walk, the exam rooms."
  }
 ],
 "cities": {
  "title": "Шәһәрләр юлы — The Road of Cities",
  "intro": "Between the village hearth and the Kazan wing runs a road of real towns. Each is a locus: a peg image, one line of Tatar to say there, and a reason to remember it. Walk them in order: home ring first, Tatarstan wing after.",
  "list": [
   {
    "tt": "Бижбүләк",
    "en": "Bizhbulyak",
    "region": "Башкортостан",
    "icon": "🔥",
    "known": "The home village — a district center in southwest Bashkortostan, long home to Chuvash, Tatar, and Bashkir neighbors side by side; the innermost ring of this palace.",
    "peg": "The family учак (hearth) burning in the window — every route starts and ends at this fire.",
    "line": {
     "tt": "Мин Бижбүләктән.",
     "en": "I am from Bizhbulyak."
    },
    "grammar": "Ablative of origin: -тән after voiceless к. 'Кайдан сез?' — 'Мин Бижбүләктән.'",
    "bk": "In Bashkortostan the road signs read Бишбүләк — 'five gifts' (биш бүләк) is the folk etymology."
   },
   {
    "tt": "Стәрлетамак",
    "en": "Sterlitamak",
    "region": "Башкортостан",
    "icon": "⛰",
    "known": "Second city of Bashkortostan (founded 1766 as a salt landing on the Belaya). Beside it rise the шиханнар — Torataw, Yuraktaw, Kushtaw — ancient Permian coral reefs turned lone mountains. In 2020 people encircled Kushtaw and saved it from the soda quarries.",
    "peg": "A giant THROAT (тамак) swallowing a river: Стәрле + тамак = 'mouth of the Sterlya'. A body word hiding inside a city name.",
    "line": {
     "tt": "Стәрлетамак Агыйдел буенда утыра.",
     "en": "Sterlitamak sits on the Belaya."
    },
    "grammar": "буенда = along/on the bank of (postposition, like Идел буе in the Kazan Walk).",
    "bk": "Bashkir: Стәрлетамаҡ (к→ҡ); the Belaya is Ағиҙел — 'White Idel'."
   },
   {
    "tt": "Казан",
    "en": "Kazan",
    "region": "Татарстан",
    "icon": "🏛",
    "known": "Capital of Tatarstan, millennium city, seat of the whole class wing of this palace — the Kremlin, Kul Sharif, Bauman Street, Kaban Lake.",
    "peg": "A giant cauldron (казан = cooking pot!) boiling on the Volga bank — the legend says the city is named for one.",
    "line": {
     "tt": "Казан — Татарстанның башкаласы.",
     "en": "Kazan is the capital of Tatarstan."
    },
    "grammar": "Genitive + possessive: Татарстан-ның башкала-сы (izafet chain).",
    "bk": "Bashkir: Ҡазан — the ҡ again. The pot is also a казан in both languages: плов is cooked in one."
   },
   {
    "tt": "Иннополис",
    "en": "Innopolis",
    "region": "Татарстан",
    "icon": "🤖",
    "known": "Russia's youngest town — founded in 2012, inaugurated as a city in 2015 — an IT city across the Volga from Kazan, built around Innopolis University. Delivery robots and driverless taxis share its streets.",
    "peg": "A robot in a түбәтәй delivering чәк-чәк — the newest town on the oldest road.",
    "line": {
     "tt": "Иннополиста роботлар эшли.",
     "en": "In Innopolis, robots work."
    },
    "grammar": "Loanword harmony: Иннополиста (back -та after voiceless с), plural -лар on робот.",
    "bk": null
   },
   {
    "tt": "Чистай",
    "en": "Chistopol",
    "region": "Татарстан",
    "icon": "⌚",
    "known": "Old merchant grain port on the Kama (Tatar: Чулман). In WWII the Soviet writers' union was evacuated here — Pasternak lived and worked in Chistopol — and so was the watch factory that became Vostok, maker of the Командирские.",
    "peg": "A merchant on the riverbank checking an enormous wristwatch while barges of grain float past.",
    "line": {
     "tt": "Чистай Чулман буенда утыра.",
     "en": "Chistopol sits on the Kama."
    },
    "grammar": "Чулман = the Tatar name of the Kama; same буенда pattern as Sterlitamak — reuse the frame.",
    "bk": null
   },
   {
    "tt": "Бөгелмә",
    "en": "Bugulma",
    "region": "Татарстан",
    "icon": "🛢",
    "known": "Railway junction town of the southeast oil uplands; home to Tatneft's research institute. In 1918 Jaroslav Hašek — author of Švejk — served as deputy commandant here and later wrote comic tales about it; the town keeps a Hašek museum.",
    "peg": "The good soldier Švejk saluting an oil derrick from a train window.",
    "line": {
     "tt": "Бөгелмәдә нефть бар.",
     "en": "There is oil in Bugulma."
    },
    "grammar": "Front harmony: Бөгелмә-дә. 'X-да/-дә Y бар' = the there-is frame — reuse it everywhere.",
    "bk": null
   },
   {
    "tt": "Нурлат",
    "en": "Nurlat",
    "region": "Татарстан",
    "icon": "🌾",
    "known": "Southern Tatarstan's grain-and-oil town, grown from a 1911 station on the Volga–Bugulma railway; its sugar refinery is one of the republic's biggest. The name carries нур — 'light'.",
    "peg": "A beam of light (нур) shining out of a sugar cube on a railway platform.",
    "line": {
     "tt": "Нурлатта шикәр заводы бар.",
     "en": "In Nurlat there is a sugar factory."
    },
    "grammar": "Same 'бар' frame: Нурлат-та (back -та after voiceless т) + izafet шикәр заводы.",
    "bk": null
   }
  ]
 }
}
```
