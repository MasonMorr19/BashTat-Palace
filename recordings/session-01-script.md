# Session 1 script: Tatar tour bus and a memory stop

15 takes, Kazan region, about 10 minutes of recording. Record each take on its own, save it with the exact filename, mono WAV 48 kHz. Leave a short silence before and after. Keep the same voice for all three takes of a line, and vary only the pace and warmth a little.

Every line here still needs a native Tatar check before the game treats it as reviewed. Lines marked NEW were written today and have had no check at all.

## The scene
The player meets the guide at the bus stop, boards, rides to a memory stop, hears what is hidden there, and says goodbye. Each player choice always leads to the same outcome; only the wording of the reply changes.

## 1. Guide welcomes you (player: "Say hello")
Direction: warm, conversational, a small smile in the voice.
1. Исәнмесез! Рәхим итегез. (Hello! Welcome.) `tt_guide_welcome_1.wav`
2. Хәерле көн! Рәхим итегез. (Good day! Welcome.) `tt_guide_welcome_2.wav`
3. Исәнмесез! Түрдән узыгыз. (Hello! Come on in.) `tt_guide_welcome_3.wav`
Reviewer question: "Түрдән узыгыз" invites a guest to the place of honour in a home. Does it fit at a bus stop, or should take 3 change?

## 2. Driver invites you aboard (player: "Can I board?")
Direction: calm, professional, a little slower than the guide.
1. Автобуска рәхим итегез. Утырыгыз. (Welcome aboard. Please take a seat.) `tt_driver_board_1.wav`
2. Әйдәгез, автобуска утырыгыз. (Come aboard and take a seat.) `tt_driver_board_2.wav`
3. Зинһар, утырыгыз. Юлга чыгабыз. (Please sit down. We'll be on our way.) `tt_driver_board_3.wav`

## 3. Driver announces the stop (player: "Where is our next stop?")
Direction: clear announcement, relaxed, as over a bus speaker.
1. Без киләсе тукталышка якынлашабыз. (We're approaching our next stop.) `tt_driver_next_stop_1.wav`
2. Тиздән киләсе тукталышка килеп җитәбез. (Our next stop is coming up soon.) `tt_driver_next_stop_2.wav`
3. Киләсе тукталышка аз гына калды. (We'll be at the next stop shortly.) `tt_driver_next_stop_3.wav`

## 4. NEW: guide shows the memory stop (player: "What is at this stop?")
Direction: quiet and unhurried, as if pointing at something; a small pause before the last sentence. This is the palace's own beat: a calm, distinct place and an image that acts.
1. Бу — беренче тукталыш. Сүзне шушы урында күз алдына китерегез. (This is the first stop. Picture the word right here.) `tt_guide_memory_stop_1.wav`
2. Тукталыгыз әле. Бу урында бер сүз яшеренгән. (Stop for a moment. A word is hidden in this place.) `tt_guide_memory_stop_2.wav`
3. Карагыз, рәсем хәрәкәт итә. Сүзне аның белән бәйләгез. (Look, the picture is moving. Tie the word to it.) `tt_guide_memory_stop_3.wav`
Reviewer question: is "рәсем хәрәкәт итә" natural for "the picture moves", and is "бәйләгез" the right verb for linking a word to an image?

## 5. Guide says goodbye (player: "Goodbye")
Direction: warm farewell, end on a settled, peaceful note.
1. Сау булыгыз! Тагын килегез. (Goodbye! Come visit again.) `tt_guide_farewell_1.wav`
2. Хушыгыз, тагын очрашырбыз. (Goodbye, we'll meet again.) `tt_guide_farewell_2.wav`
3. Күрешкәнгә кадәр! (Until next time!) `tt_guide_farewell_3.wav`
Reviewer question: is "Хушыгыз" natural in Kazan speech today, or would "Хуш булыгыз" sound better?

## After recording
Mark each take in session-01-manifest.json: status "recorded", voice, recorded_on. Run tools/listen_check.py on the folder and note the score; anything under -3 gets listened to again.
