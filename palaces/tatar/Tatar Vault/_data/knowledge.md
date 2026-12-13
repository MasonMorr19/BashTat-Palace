# knowledge

The part of the database that is not one note per thing. Edit the JSON carefully; `python tools/vault.py build` checks it.

```json
{
 "note": "General-knowledge decks for the Hearth's knowledge wing. Each fact: q (question), a (answer), tt (Tatar anchor term), bk (Bashkir comparison per the standing rule), note.",
 "decks": [
  {
   "id": "kn_history",
   "title": "Тарих — History",
   "icon": "🏰",
   "facts": [
    {
     "q": "When and how did Islam officially arrive on the Volga?",
     "a": "In 922, when Ibn Fadlan's embassy from Baghdad reached the Volga Bulgars and Almış Khan adopted Islam.",
     "tt": "Идел Болгары",
     "note": "The deep root of Kefeli's 'Becoming Muslim in Imperial Russia' — Islam here predates the Mongol era by three centuries."
    },
    {
     "q": "When did the Kazan Khanate emerge, and from what?",
     "a": "Around 1438, founded by Oluğ Möxämmäd out of the breakup of the Golden Horde.",
     "tt": "Казан ханлыгы",
     "note": "The khanate inherited Bulgar's Muslim Volga civilization — the frame of Ross's 'Tatar Empire'."
    },
    {
     "q": "What happened in 1552?",
     "a": "Ivan the Terrible's armies took Kazan; the khanate fell and the Volga became a Russian river.",
     "tt": "Явыз Иван (Ivan the Terrible)",
     "note": "Söyembikä and Qol Şärif both enter legend in this siege."
    },
    {
     "q": "Who was Söyembikä?",
     "a": "The last ruling queen (regent) of the Kazan Khanate — the leaning tower in the Kremlin bears her name; legend says she leapt from it.",
     "tt": "Сөембикә манарасы",
     "bk": "Bashkir folklore claims her too — she was a Nogai princess born near today's Bashkortostan."
    },
    {
     "q": "Who was Qol Şärif?",
     "a": "The imam and poet who led Kazan's last defense in 1552. The mosque named for him — the largest in Kazan — was rebuilt in 2005 for the city's millennium.",
     "tt": "Кол Шәриф мәчете"
    },
    {
     "q": "What status does the Kazan Kremlin hold?",
     "a": "UNESCO World Heritage Site (2000) — the only surviving Tatar fortress with both a mosque and a cathedral inside.",
     "tt": "Казан Кремле"
    },
    {
     "q": "When was the Tatar autonomous republic formed?",
     "a": "1920 (TASSR); today's Republic of Tatarstan declared sovereignty within Russia in 1990.",
     "tt": "Татарстан"
    }
   ]
  },
  {
   "id": "kn_literature",
   "title": "Әдәбият — Literature",
   "icon": "📜",
   "facts": [
    {
     "q": "Who is the Tatar national poet?",
     "a": "Ğabdulla Tuqay (1886–1913) — died at 27, having rebuilt Tatar poetry in the people's language.",
     "tt": "Габдулла Тукай",
     "bk": "Bashkirs answer with Mäjit Ğafuri — the two literatures grew up as sisters."
    },
    {
     "q": "What is «Туган тел»?",
     "a": "Tuqay's poem 'Native Tongue' — sung as the unofficial anthem of the Tatar language.",
     "tt": "И туган тел, и матур тел…",
     "note": "Тел — халыкның хәтере: language is a people's memory (the Khismatova lecture's thesis in one line)."
    },
    {
     "q": "Who wrote the Moabit Notebooks?",
     "a": "Musa Cälil — poems written in a Berlin prison before his execution in 1944; posthumously Hero of the Soviet Union.",
     "tt": "Муса Җәлил — «Моабит дәфтәрләре»"
    },
    {
     "q": "What is the oldest monument of Volga Turkic literature?",
     "a": "Qol Ğäli's «Кыйссаи Йосыф» (The Tale of Yusuf), c. 1233 — copied by hand for seven centuries.",
     "tt": "Кол Гали"
    },
    {
     "q": "Which Russian writer studied at Kazan University?",
     "a": "Lev Tolstoy (he dropped out); Lenin was expelled from it. The university anchors Kazan's civic wing.",
     "tt": "Казан университеты"
    }
   ]
  },
  {
   "id": "kn_culture",
   "title": "Мәдәният — Culture",
   "icon": "🎉",
   "facts": [
    {
     "q": "What is Sabantuy?",
     "a": "The 'plow festival' (сабан + туй) each June — horse races, көрәш belt wrestling, egg-in-spoon races.",
     "tt": "Сабантуй",
     "bk": "Bashkirs celebrate һабантуй — the famous с→һ shift on the festival's own name."
    },
    {
     "q": "What is çäk-çäk?",
     "a": "Fried honey-dough pastry — the wedding and welcome sweet. Guests are met with чәк-чәк the way Russians offer bread and salt.",
     "tt": "чәк-чәк"
    },
    {
     "q": "Kalfak and tübätäy — what are they?",
     "a": "The women's embroidered cap (калфак) and the men's skullcap (түбәтәй) — the two silhouettes of Tatar dress.",
     "tt": "калфак / түбәтәй",
     "note": "The калфак is also your memory peg for калу at Söyembikä Tower."
    },
    {
     "q": "What scripts has Tatar been written in?",
     "a": "Arabic script for a millennium → Latin Yañalif (1927) → Cyrillic (1939). A 1999 Latin revival was blocked by federal law.",
     "tt": "иске имля → яңалиф → кириллица"
    },
    {
     "q": "What family does Tatar belong to?",
     "a": "Kipchak branch of the Turkic family — closest sibling: Bashkir.",
     "tt": "татар теле",
     "bk": "башҡорт теле — same sentence patterns, four regular consonant shifts."
    },
    {
     "q": "What did Kazan celebrate in 2005?",
     "a": "Its official millennium — 1000 years since the Bulgar-era founding; Kul Sharif mosque reopened for it.",
     "tt": "Казанга мең ел"
    }
   ]
  },
  {
   "id": "kn_bashkort",
   "title": "Башкортостан — The Bashkir Wing",
   "icon": "🐎",
   "facts": [
    {
     "q": "What is Ufa called in Bashkir, and where does it stand?",
     "a": "Өфө — capital of Bashkortostan, above the Belaya river, which Bashkirs call Ағиҙел ('White Idel').",
     "tt": "Уфа → Өфө",
     "bk": "Идел runs through both homelands: Volga = Идел, Belaya = Ағиҙел."
    },
    {
     "q": "Who is Salavat Yulaev?",
     "a": "Poet-warrior (1754–1800) who led Bashkir forces in the Pugachev rebellion; national hero of Bashkortostan.",
     "tt": "Салават Юлаев",
     "note": "His Ufa monument (1967) is the largest equestrian statue in Russia — ат (horse) is identical in Tatar and Bashkir, and it's the peg at the Salavat station."
    },
    {
     "q": "What is Bizhbulyak?",
     "a": "A village and district in southwest Bashkortostan — the innermost ring of this palace, the family hearth.",
     "tt": "Бижбүләк"
    },
    {
     "q": "What instrument stands for Bashkir music?",
     "a": "The курай — a long open reed flute; the quray flower is on the Bashkortostan flag.",
     "tt": "курай"
    },
    {
     "q": "What are the four regular Tatar↔Bashkir consonant shifts?",
     "a": "с↔һ (сау→һау), ч↔с (өчпочмак→өсмөйөш), к↔ҡ (юк→юҡ), з↔ҙ (бардым→барҙым).",
     "tt": "дүрт тавыш күчеше",
     "bk": "The standing rule: whenever Bashkir appears, find the Tatar cognate through these shifts."
    },
    {
     "q": "How do Tatar and Bashkir infinitives differ?",
     "a": "Bashkir adds -ыу/-еү where Tatar has -у/-ү: бару → барыу, килү → килеү.",
     "tt": "бару / барыу"
    }
   ]
  },
  {
   "id": "kn_cities",
   "title": "Шәһәрләр — Cities & Towns",
   "icon": "🚂",
   "facts": [
    {
     "q": "What does the name Sterlitamak literally mean?",
     "a": "'Mouth of the Sterlya' — Стәрле (the river) + тамак (throat/mouth), where the Sterlya meets the Ashkadar near the Belaya.",
     "tt": "Стәрле + тамак",
     "bk": "Стәрлетамаҡ — and тамак is also your throat: Тамагым авырта = my throat hurts."
    },
    {
     "q": "What are the shikhans near Sterlitamak?",
     "a": "Lone mountains — Торатау, Юрактау, Куштау — remains of a Permian coral reef ~280 million years old; in 2020 protesters saved Kushtau from soda quarrying.",
     "tt": "шиханнар — Торатау, Юрактау, Куштау",
     "note": "тау = mountain; a fourth, Шахтау, was already quarried away for soda."
    },
    {
     "q": "What is Russia's youngest town?",
     "a": "Innopolis, Tatarstan — founded in 2012, inaugurated as a city in 2015 — an IT town around Innopolis University, with delivery robots and driverless taxis.",
     "tt": "Иннополис"
    },
    {
     "q": "What is Chistopol called in Tatar, and on which river does it stand?",
     "a": "Чистай, on the Kama — Чулман in Tatar. It grew rich as a 19th-century grain port.",
     "tt": "Чистай · Чулман"
    },
    {
     "q": "Why do writers and watch collectors both know Chistopol?",
     "a": "In WWII the Soviet writers' union (Pasternak among them) was evacuated there, and so was the Moscow watch works that became Vostok — maker of the Командирские.",
     "tt": "Чистай сәгать заводы"
    },
    {
     "q": "Which famous writer once helped run Bugulma?",
     "a": "Jaroslav Hašek, author of 'The Good Soldier Švejk', served as deputy commandant of Bugulma in 1918 and wrote comic tales about it; the town has a Hašek museum.",
     "tt": "Бөгелмә"
    },
    {
     "q": "What made Bugulma matter in the 20th century?",
     "a": "The railway junction and then oil: the surrounding uplands are Tatarstan's oil country, and Tatneft's research institute (TatNIPIneft) is based there.",
     "tt": "Бөгелмәдә нефть бар"
    },
    {
     "q": "How did Nurlat begin, and what does its name carry?",
     "a": "It grew from a station on the Volga–Bugulma railway (1911) into a sugar-and-oil town; the name carries нур — 'light'.",
     "tt": "Нурлат · нур = light"
    }
   ]
  },
  {
   "id": "kn_exam",
   "title": "Имтихан — Exam Patterns",
   "icon": "🎓",
   "facts": [
    {
     "q": "Definite future — 'I will go' (бару)?",
     "a": "vstem + -ачак/-әчәк (vowel stems -ячак/-ячәк) + person: барачакмын, сөйләшәчәкмен.",
     "tt": "барачакмын"
    },
    {
     "q": "Conditional — 'if I come' (килү)?",
     "a": "stem + -са/-сә + past-type endings: килсәм, барсаң, эшләсәк.",
     "tt": "килсәм"
    },
    {
     "q": "Yes/no question?",
     "a": "Particle -мы/-ме on the word being asked: Киләсеңме? Биштәме? Татарчамы?",
     "tt": "-мы / -ме"
    },
    {
     "q": "Negating a noun or adjective predicate ('it's not Amir')?",
     "a": "түгел after it: Әмир түгел, кыйммәт түгел. Verbs negate inside instead: бармыйм, килмәде.",
     "tt": "түгел"
    },
    {
     "q": "'I have / I don't have'?",
     "a": "Possessive + бар/юк: Минем машинам бар. Акчам юк. No verb 'to have' exists.",
     "tt": "бар / юк"
    },
    {
     "q": "The six cases and their jobs?",
     "a": "Nominative subject · genitive -ның possession · dative -га motion-to · accusative -ны definite object · locative -да place · ablative -дан source.",
     "tt": "алты килеш"
    },
    {
     "q": "Possessives 'my / your / his-her' on китап?",
     "a": "китабым, китабың, китабы — and note voicing: п→б between vowels (китап → китабым).",
     "tt": "китабым"
    },
    {
     "q": "Comparative and superlative?",
     "a": "-рак/-рәк with ablative for 'than': Казан Уфадан зуррак; superlative with иң: иң матур шәһәр.",
     "tt": "-рак / -рәк · иң"
    },
    {
     "q": "'Need to' pattern?",
     "a": "Infinitive + кирәк: барырга кирәк = need to go; negative кирәкми / кирәк түгел.",
     "tt": "кирәк"
    },
    {
     "q": "'Want to' (desiderative)?",
     "a": "-асы/-әсе + possessive + килә: эшлисем килә = I want to work; барасым килми = I don't want to go.",
     "tt": "-асы килә"
    },
    {
     "q": "'Even if' (concessive)?",
     "a": "Conditional + да/дә: кар яуса да = even if it snows; онытсаң да = even if you forget.",
     "tt": "-са да"
    },
    {
     "q": "Plural suffix and its nasal variant?",
     "a": "-лар/-ләр, but after м/н/ң it becomes -нар/-нәр: урамнар, көннәр, таулар.",
     "tt": "-лар / -нар"
    },
    {
     "q": "Compound verbs — which part conjugates?",
     "a": "Only the final verb; the first word is frozen: йоклап китәчәкмен, ял иттем, сатып алдым.",
     "tt": "йоклап китү"
    },
    {
     "q": "'At N o'clock'?",
     "a": "сәгать + numeral + locative: сәгать биштә = at five; сәгать ничәдә? = at what time?",
     "tt": "сәгать биштә"
    },
    {
     "q": "Softening a claim to 'probably'?",
     "a": "-дыр/-дер on the predicate (киләдер = probably coming, өйдәдер = probably home) or adverbs бәлки, ихтимал, мөгаен.",
     "tt": "-дыр / -дер"
    },
    {
     "q": "The three place questions and their cases?",
     "a": "кайда (at → -да), кая (to → -га), кайдан (from → -дан) — question and answer always share the case.",
     "tt": "кайда · кая · кайдан"
    }
   ]
  }
 ]
}
```
