# Memory Palace • Living Dialogue Recording Kit

**120 takes** | 5 languages | 8 reusable intents | 3 distinct phrasings per intent

A recording handoff for the recording team. Use the same fictional character voice for all three takes of an intent; make the delivery natural, with slightly different pacing and warmth. These are draft translations, not verified native-speaker scripts; confirm natural phrasing (especially Bashkort and Tatar) before recording. The English gloss is the target meaning, not a demand for literal translation. If Claude improves a line, update that line in the manifest so the subtitle matches the actual recording.

## How to record
- Record every numbered take individually, save the exact filename shown. Mono WAV, 24 kHz or 48 kHz PCM preferred; no music or effects, a little silence before and after. Record in a consistent voice and room.
- Keep recordings in per-language folders: `ba/`, `tt/`, `tl/`, `tr/`, `ru/`. Do not overwrite existing vocabulary recordings.
- Optional extra emotional takes use a different ID; do not change the outcome of an intent.
- Send back the WAVs and the corrected manifest. The game can encode to MP3/OGG locally for Quest. No voice cloning needed; use voices you own or have permission to use.

## Dialogue behavior
On selecting a topic, the NPC chooses one of the three takes. A shuffle bag exhausts all available takes before cycling and prevents immediate repetition. Choice and outcome stay constant: for example, “Can I board?” always opens the same boarding response and state regardless of wording. Repeat plays the current take; selecting the topic again chooses a new one. End or walk away cancels audio. Unrecorded lines remain captions with a clear missing-recording status; never play a mismatched word clip as a full sentence.

### Conversation example: tour bus
1. Player: Say hello → Guide welcomes you (one of three takes).
2. Choices: Can I board? / Tell me about this place / Practice a word / Goodbye.
3. Driver: invite aboard → board explicitly; no involuntary teleport.
4. At a stop: next-stop response → explore or stay aboard.
5. Teacher/guide: repeat-word prompt → play the existing exact local vocabulary recording.
6. Farewell → close conversation, restore ambience.

## Recording scripts
### Bashkort — Ufa / Bashkortostan

**guide / Welcome a visitor** — Player: Say hello
1. Һаумыһығыҙ! Рәхим итегеҙ.
   - Hello! Welcome.
   - `ba_guide_welcome_1.wav`
2. Хәйерле көн! Рәхим итегеҙ.
   - Good day! Welcome.
   - `ba_guide_welcome_2.wav`
3. Һаумыһығыҙ! Түрҙән уҙығыҙ.
   - Hello! Come on in.
   - `ba_guide_welcome_3.wav`

**driver / Invite rider to take a seat** — Player: Can I board?
1. Автобусҡа рәхим итегеҙ. Ултырығыҙ.
   - Welcome aboard. Please take a seat.
   - `ba_driver_board_1.wav`
2. Әйҙәгеҙ, автобусҡа ултырығыҙ.
   - Come aboard and take a seat.
   - `ba_driver_board_2.wav`
3. Зинһар, ултырығыҙ. Юлға сығабыҙ.
   - Please sit down. We'll be on our way.
   - `ba_driver_board_3.wav`

**driver / Announce approaching stop** — Player: Where is our next stop?
1. Беҙ киләһе туҡталышҡа яҡынлашабыҙ.
   - We’re approaching our next stop.
   - `ba_driver_next_stop_1.wav`
2. Тиҙҙән киләһе туҡталышҡа килеп етәбеҙ.
   - Our next stop is coming up soon.
   - `ba_driver_next_stop_2.wav`
3. Киләһе туҡталышҡа аҙ ғына ҡалды.
   - We’ll be at the next stop shortly.
   - `ba_driver_next_stop_3.wav`

**guide / Introduce a cultural place** — Player: Tell me about this place
1. Бында тарих һәм мәҙәниәт менән танышырға була.
   - Here you can learn about our history and culture.
   - `ba_guide_culture_1.wav`
2. Был урында беҙҙең мәҙәниәтте өйрәнергә була.
   - This is a place to discover our culture.
   - `ba_guide_culture_2.wav`
3. Әйҙәгеҙ, был урындың тарихы менән танышайыҡ.
   - Let’s learn about the history of this place.
   - `ba_guide_culture_3.wav`

**teacher / Ask learner to repeat a word** — Player: Can we practice?
1. Был һүҙҙе тыңлағыҙ һәм ҡабатлағыҙ.
   - Listen to this word and repeat it.
   - `ba_teacher_repeat_word_1.wav`
2. Зинһар, тыңлағыҙ ҙа ҡабатлағыҙ.
   - Please listen, then repeat.
   - `ba_teacher_repeat_word_2.wav`
3. Әйҙәгеҙ, һүҙҙе бергә ҡабатлайыҡ.
   - Let’s repeat the word together.
   - `ba_teacher_repeat_word_3.wav`

**host / Offer tea** — Player: May I have tea?
1. Сәй эсәһегеҙме?
   - Would you like some tea?
   - `ba_host_offer_tea_1.wav`
2. Һеҙгә сәй тәҡдим итәм.
   - May I offer you tea?
   - `ba_host_offer_tea_2.wav`
3. Сәй эсергә теләйһегеҙме?
   - Would you care to have tea?
   - `ba_host_offer_tea_3.wav`

**shopkeeper / Ask what the shopper needs** — Player: Can you help me find something?
1. Һеҙгә нимә кәрәк?
   - What do you need?
   - `ba_shopkeeper_shop_help_1.wav`
2. Нимә эҙләйһегеҙ?
   - What are you looking for?
   - `ba_shopkeeper_shop_help_2.wav`
3. Һеҙгә нисек ярҙам итә алам?
   - How can I help you?
   - `ba_shopkeeper_shop_help_3.wav`

**guide / Say goodbye and invite a return** — Player: Goodbye
1. Һау булығыҙ! Тағы килегеҙ.
   - Goodbye! Come visit again.
   - `ba_guide_farewell_1.wav`
2. Хушығыҙ, тағы осрашырбыҙ.
   - Goodbye, we’ll meet again.
   - `ba_guide_farewell_2.wav`
3. Күрешкәнгә тиклем!
   - Until next time!
   - `ba_guide_farewell_3.wav`

### Tatar — Kazan / Tatarstan

**guide / Welcome a visitor** — Player: Say hello
1. Исәнмесез! Рәхим итегез.
   - Hello! Welcome.
   - `tt_guide_welcome_1.wav`
2. Хәерле көн! Рәхим итегез.
   - Good day! Welcome.
   - `tt_guide_welcome_2.wav`
3. Исәнмесез! Түрдән узыгыз.
   - Hello! Come on in.
   - `tt_guide_welcome_3.wav`

**driver / Invite rider to take a seat** — Player: Can I board?
1. Автобуска рәхим итегез. Утырыгыз.
   - Welcome aboard. Please take a seat.
   - `tt_driver_board_1.wav`
2. Әйдәгез, автобуска утырыгыз.
   - Come aboard and take a seat.
   - `tt_driver_board_2.wav`
3. Зинһар, утырыгыз. Юлга чыгабыз.
   - Please sit down. We'll be on our way.
   - `tt_driver_board_3.wav`

**driver / Announce approaching stop** — Player: Where is our next stop?
1. Без киләсе тукталышка якынлашабыз.
   - We’re approaching our next stop.
   - `tt_driver_next_stop_1.wav`
2. Тиздән киләсе тукталышка килеп җитәбез.
   - Our next stop is coming up soon.
   - `tt_driver_next_stop_2.wav`
3. Киләсе тукталышка аз гына калды.
   - We’ll be at the next stop shortly.
   - `tt_driver_next_stop_3.wav`

**guide / Introduce a cultural place** — Player: Tell me about this place
1. Монда тарих һәм мәдәният белән танышырга була.
   - Here you can learn about our history and culture.
   - `tt_guide_culture_1.wav`
2. Бу урында мәдәниятебезне өйрәнергә була.
   - This is a place to discover our culture.
   - `tt_guide_culture_2.wav`
3. Әйдәгез, бу урынның тарихы белән танышыйк.
   - Let’s learn about the history of this place.
   - `tt_guide_culture_3.wav`

**teacher / Ask learner to repeat a word** — Player: Can we practice?
1. Бу сүзне тыңлагыз һәм кабатлагыз.
   - Listen to this word and repeat it.
   - `tt_teacher_repeat_word_1.wav`
2. Зинһар, тыңлагыз да кабатлагыз.
   - Please listen, then repeat.
   - `tt_teacher_repeat_word_2.wav`
3. Әйдәгез, сүзне бергә кабатлыйк.
   - Let’s repeat the word together.
   - `tt_teacher_repeat_word_3.wav`

**host / Offer tea** — Player: May I have tea?
1. Чәй эчәсезме?
   - Would you like some tea?
   - `tt_host_offer_tea_1.wav`
2. Сезгә чәй тәкъдим итәм.
   - May I offer you tea?
   - `tt_host_offer_tea_2.wav`
3. Чәй эчәргә теләсәгез, рәхим итегез.
   - Would you care to have tea?
   - `tt_host_offer_tea_3.wav`

**shopkeeper / Ask what the shopper needs** — Player: Can you help me find something?
1. Сезгә нәрсә кирәк?
   - What do you need?
   - `tt_shopkeeper_shop_help_1.wav`
2. Нәрсә эзлисез?
   - What are you looking for?
   - `tt_shopkeeper_shop_help_2.wav`
3. Сезгә ничек ярдәм итә алам?
   - How can I help you?
   - `tt_shopkeeper_shop_help_3.wav`

**guide / Say goodbye and invite a return** — Player: Goodbye
1. Сау булыгыз! Тагын килегез.
   - Goodbye! Come visit again.
   - `tt_guide_farewell_1.wav`
2. Хушыгыз, тагын очрашырбыз.
   - Goodbye, we’ll meet again.
   - `tt_guide_farewell_2.wav`
3. Күрешкәнгә кадәр!
   - Until next time!
   - `tt_guide_farewell_3.wav`

### Tagalog — Pasig / Bulacan / Luzon

**guide / Welcome a visitor** — Player: Say hello
1. Magandang araw po! Tuloy po kayo.
   - Hello! Welcome.
   - `tl_guide_welcome_1.wav`
2. Maligayang pagdating po!
   - Good day! Welcome.
   - `tl_guide_welcome_2.wav`
3. Kumusta po? Tuloy kayo.
   - Hello! Come on in.
   - `tl_guide_welcome_3.wav`

**driver / Invite rider to take a seat** — Player: Can I board?
1. Maligayang pagdating sa bus. Maupo po kayo.
   - Welcome aboard. Please take a seat.
   - `tl_driver_board_1.wav`
2. Sakay na po at maupo kayo.
   - Come aboard and take a seat.
   - `tl_driver_board_2.wav`
3. Maupo na po kayo. Aalis na tayo.
   - Please sit down. We'll be on our way.
   - `tl_driver_board_3.wav`

**driver / Announce approaching stop** — Player: Where is our next stop?
1. Malapit na po tayo sa susunod na hintuan.
   - We’re approaching our next stop.
   - `tl_driver_next_stop_1.wav`
2. Ang susunod na hintuan ay malapit na.
   - Our next stop is coming up soon.
   - `tl_driver_next_stop_2.wav`
3. Sandali na lang po, nasa susunod na hintuan na tayo.
   - We’ll be at the next stop shortly.
   - `tl_driver_next_stop_3.wav`

**guide / Introduce a cultural place** — Player: Tell me about this place
1. Dito po natin matututuhan ang ating kasaysayan at kultura.
   - Here you can learn about our history and culture.
   - `tl_guide_culture_1.wav`
2. Dito po natin makikilala ang ating kultura.
   - This is a place to discover our culture.
   - `tl_guide_culture_2.wav`
3. Alamin po natin ang kasaysayan ng lugar na ito.
   - Let’s learn about the history of this place.
   - `tl_guide_culture_3.wav`

**teacher / Ask learner to repeat a word** — Player: Can we practice?
1. Pakinggan po ang salitang ito at ulitin ninyo.
   - Listen to this word and repeat it.
   - `tl_teacher_repeat_word_1.wav`
2. Makinig po muna, saka ulitin.
   - Please listen, then repeat.
   - `tl_teacher_repeat_word_2.wav`
3. Sabay po nating ulitin ang salita.
   - Let’s repeat the word together.
   - `tl_teacher_repeat_word_3.wav`

**host / Offer tea** — Player: May I have tea?
1. Gusto po ba ninyo ng tsaa?
   - Would you like some tea?
   - `tl_host_offer_tea_1.wav`
2. Maaari ko po ba kayong alukin ng tsaa?
   - May I offer you tea?
   - `tl_host_offer_tea_2.wav`
3. Magtsaa po muna tayo, kung gusto ninyo.
   - Would you care to have tea?
   - `tl_host_offer_tea_3.wav`

**shopkeeper / Ask what the shopper needs** — Player: Can you help me find something?
1. Ano po ang kailangan ninyo?
   - What do you need?
   - `tl_shopkeeper_shop_help_1.wav`
2. Ano po ang hinahanap ninyo?
   - What are you looking for?
   - `tl_shopkeeper_shop_help_2.wav`
3. Paano ko po kayo matutulungan?
   - How can I help you?
   - `tl_shopkeeper_shop_help_3.wav`

**guide / Say goodbye and invite a return** — Player: Goodbye
1. Paalam po! Balik po kayo.
   - Goodbye! Come visit again.
   - `tl_guide_farewell_1.wav`
2. Paalam po, magkikita tayong muli.
   - Goodbye, we’ll meet again.
   - `tl_guide_farewell_2.wav`
3. Hanggang sa muli po!
   - Until next time!
   - `tl_guide_farewell_3.wav`

### Turkish — İstanbul / Türkiye

**guide / Welcome a visitor** — Player: Say hello
1. Merhaba! Hoş geldiniz.
   - Hello! Welcome.
   - `tr_guide_welcome_1.wav`
2. İyi günler! Hoş geldiniz.
   - Good day! Welcome.
   - `tr_guide_welcome_2.wav`
3. Merhaba! Buyurun, içeri geçin.
   - Hello! Come on in.
   - `tr_guide_welcome_3.wav`

**driver / Invite rider to take a seat** — Player: Can I board?
1. Otobüsümüze hoş geldiniz. Lütfen oturun.
   - Welcome aboard. Please take a seat.
   - `tr_driver_board_1.wav`
2. Buyurun, otobüse binip yerinize oturun.
   - Come aboard and take a seat.
   - `tr_driver_board_2.wav`
3. Lütfen yerinize oturun. Birazdan yola çıkıyoruz.
   - Please sit down. We'll be on our way.
   - `tr_driver_board_3.wav`

**driver / Announce approaching stop** — Player: Where is our next stop?
1. Bir sonraki durağa yaklaşıyoruz.
   - We’re approaching our next stop.
   - `tr_driver_next_stop_1.wav`
2. Az sonra bir sonraki durağa varacağız.
   - Our next stop is coming up soon.
   - `tr_driver_next_stop_2.wav`
3. Bir sonraki durağa çok az kaldı.
   - We’ll be at the next stop shortly.
   - `tr_driver_next_stop_3.wav`

**guide / Introduce a cultural place** — Player: Tell me about this place
1. Burada tarihimizi ve kültürümüzü öğrenebilirsiniz.
   - Here you can learn about our history and culture.
   - `tr_guide_culture_1.wav`
2. Burası kültürümüzü keşfetmek için güzel bir yer.
   - This is a place to discover our culture.
   - `tr_guide_culture_2.wav`
3. Haydi, bu yerin tarihini birlikte öğrenelim.
   - Let’s learn about the history of this place.
   - `tr_guide_culture_3.wav`

**teacher / Ask learner to repeat a word** — Player: Can we practice?
1. Bu kelimeyi dinleyin ve tekrar edin.
   - Listen to this word and repeat it.
   - `tr_teacher_repeat_word_1.wav`
2. Lütfen önce dinleyin, sonra tekrar edin.
   - Please listen, then repeat.
   - `tr_teacher_repeat_word_2.wav`
3. Haydi, kelimeyi birlikte tekrar edelim.
   - Let’s repeat the word together.
   - `tr_teacher_repeat_word_3.wav`

**host / Offer tea** — Player: May I have tea?
1. Çay ister misiniz?
   - Would you like some tea?
   - `tr_host_offer_tea_1.wav`
2. Size çay ikram edebilir miyim?
   - May I offer you tea?
   - `tr_host_offer_tea_2.wav`
3. Bir çay içmek ister misiniz?
   - Would you care to have tea?
   - `tr_host_offer_tea_3.wav`

**shopkeeper / Ask what the shopper needs** — Player: Can you help me find something?
1. Ne aramıştınız?
   - What do you need?
   - `tr_shopkeeper_shop_help_1.wav`
2. Neye ihtiyacınız var?
   - What are you looking for?
   - `tr_shopkeeper_shop_help_2.wav`
3. Size nasıl yardımcı olabilirim?
   - How can I help you?
   - `tr_shopkeeper_shop_help_3.wav`

**guide / Say goodbye and invite a return** — Player: Goodbye
1. Hoşça kalın! Yine bekleriz.
   - Goodbye! Come visit again.
   - `tr_guide_farewell_1.wav`
2. Güle güle, yine görüşürüz.
   - Goodbye, we’ll meet again.
   - `tr_guide_farewell_2.wav`
3. Bir dahaki görüşmeye kadar!
   - Until next time!
   - `tr_guide_farewell_3.wav`

### Russian — Ufa / Kazan multilingual fallback

**guide / Welcome a visitor** — Player: Say hello
1. Здравствуйте! Добро пожаловать.
   - Hello! Welcome.
   - `ru_guide_welcome_1.wav`
2. Добрый день! Добро пожаловать.
   - Good day! Welcome.
   - `ru_guide_welcome_2.wav`
3. Здравствуйте! Проходите, пожалуйста.
   - Hello! Come on in.
   - `ru_guide_welcome_3.wav`

**driver / Invite rider to take a seat** — Player: Can I board?
1. Добро пожаловать в автобус. Присаживайтесь.
   - Welcome aboard. Please take a seat.
   - `ru_driver_board_1.wav`
2. Проходите в автобус и занимайте место.
   - Come aboard and take a seat.
   - `ru_driver_board_2.wav`
3. Пожалуйста, садитесь. Скоро отправляемся.
   - Please sit down. We'll be on our way.
   - `ru_driver_board_3.wav`

**driver / Announce approaching stop** — Player: Where is our next stop?
1. Мы приближаемся к следующей остановке.
   - We’re approaching our next stop.
   - `ru_driver_next_stop_1.wav`
2. Скоро будет следующая остановка.
   - Our next stop is coming up soon.
   - `ru_driver_next_stop_2.wav`
3. До следующей остановки осталось совсем немного.
   - We’ll be at the next stop shortly.
   - `ru_driver_next_stop_3.wav`

**guide / Introduce a cultural place** — Player: Tell me about this place
1. Здесь можно познакомиться с нашей историей и культурой.
   - Here you can learn about our history and culture.
   - `ru_guide_culture_1.wav`
2. Здесь можно узнать больше о нашей культуре.
   - This is a place to discover our culture.
   - `ru_guide_culture_2.wav`
3. Давайте познакомимся с историей этого места.
   - Let’s learn about the history of this place.
   - `ru_guide_culture_3.wav`

**teacher / Ask learner to repeat a word** — Player: Can we practice?
1. Послушайте это слово и повторите.
   - Listen to this word and repeat it.
   - `ru_teacher_repeat_word_1.wav`
2. Пожалуйста, сначала послушайте, затем повторите.
   - Please listen, then repeat.
   - `ru_teacher_repeat_word_2.wav`
3. Давайте повторим слово вместе.
   - Let’s repeat the word together.
   - `ru_teacher_repeat_word_3.wav`

**host / Offer tea** — Player: May I have tea?
1. Хотите чаю?
   - Would you like some tea?
   - `ru_host_offer_tea_1.wav`
2. Могу предложить вам чай?
   - May I offer you tea?
   - `ru_host_offer_tea_2.wav`
3. Не хотите ли выпить чаю?
   - Would you care to have tea?
   - `ru_host_offer_tea_3.wav`

**shopkeeper / Ask what the shopper needs** — Player: Can you help me find something?
1. Что вам нужно?
   - What do you need?
   - `ru_shopkeeper_shop_help_1.wav`
2. Что вы ищете?
   - What are you looking for?
   - `ru_shopkeeper_shop_help_2.wav`
3. Чем могу вам помочь?
   - How can I help you?
   - `ru_shopkeeper_shop_help_3.wav`

**guide / Say goodbye and invite a return** — Player: Goodbye
1. До свидания! Приходите ещё.
   - Goodbye! Come visit again.
   - `ru_guide_farewell_1.wav`
2. До свидания, ещё увидимся.
   - Goodbye, we’ll meet again.
   - `ru_guide_farewell_2.wav`
3. До новой встречи!
   - Until next time!
   - `ru_guide_farewell_3.wav`

## Expansion after the first recordings
Add location-specific storytelling for Salawat Yulayev / Two Fountains, Söyembikä / Bauman Street, Pasig river / Bulacan hearth, and Galata Bridge / bazaars / Sultanahmet. Each new topic should have 3 short alternatives and one stable action. Cite the existing palace notes for cultural facts before recording, and distinguish virtual heritage scenes from real geography.
