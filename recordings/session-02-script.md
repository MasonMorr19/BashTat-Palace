# Session 2 script: Bashkort tour bus and a memory stop

15 takes, the same scene as Session 1. Every line still needs a native Bashkort check before the game treats it as reviewed. The memory-stop lines are new drafts written 2026-12-27.

## 1. Guide welcomes you (player: "Say hello")
Direction: Warm and welcoming, conversational.
1. Һаумыһығыҙ! Рәхим итегеҙ. (Hello! Welcome.) `ba_guide_welcome_1.wav`
2. Хәйерле көн! Рәхим итегеҙ. (Good day! Welcome.) `ba_guide_welcome_2.wav`
3. Һаумыһығыҙ! Түрҙән уҙығыҙ. (Hello! Come on in.) `ba_guide_welcome_3.wav`
Reviewer question: does "Түрҙән уҙығыҙ" (an invitation to the place of honour in a home) fit at a bus stop?

## 2. Driver invites you aboard (player: "Can I board?")
Direction: Calm, professional driver.
1. Автобусҡа рәхим итегеҙ. Ултырығыҙ. (Welcome aboard. Please take a seat.) `ba_driver_board_1.wav`
2. Әйҙәгеҙ, автобусҡа ултырығыҙ. (Come aboard and take a seat.) `ba_driver_board_2.wav`
3. Зинһар, ултырығыҙ. Юлға сығабыҙ. (Please sit down. We'll be on our way.) `ba_driver_board_3.wav`

## 3. Driver announces the stop (player: "Where is our next stop?")
Direction: Clear announcement, relaxed.
1. Беҙ киләһе туҡталышҡа яҡынлашабыҙ. (We’re approaching our next stop.) `ba_driver_next_stop_1.wav`
2. Тиҙҙән киләһе туҡталышҡа килеп етәбеҙ. (Our next stop is coming up soon.) `ba_driver_next_stop_2.wav`
3. Киләһе туҡталышҡа аҙ ғына ҡалды. (We’ll be at the next stop shortly.) `ba_driver_next_stop_3.wav`

## 4. NEW: guide shows the memory stop (player: "What is at this stop?")
Direction: Quiet and unhurried, as if pointing at something; a small pause before the last sentence.
1. Был — беренсе туҡталыш. Һүҙҙе ошо урында күҙ алдына килтерегеҙ. (This is the first stop. Picture the word right here.) `ba_guide_memory_stop_1.wav`
2. Туҡтағыҙ әле. Был урында бер һүҙ йәшеренгән. (Stop for a moment. A word is hidden in this place.) `ba_guide_memory_stop_2.wav`
3. Ҡарағыҙ, һүрәт хәрәкәтләнә. Һүҙҙе уның менән бәйләгеҙ. (Look, the picture is moving. Tie the word to it.) `ba_guide_memory_stop_3.wav`
Reviewer question: is "һүрәт хәрәкәтләнә" natural for "the picture is moving", and is "бәйләгеҙ" right for linking a word to an image?

## 5. Guide says goodbye (player: "Goodbye")
Direction: Warm farewell.
1. Һау булығыҙ! Тағы килегеҙ. (Goodbye! Come visit again.) `ba_guide_farewell_1.wav`
2. Хушығыҙ, тағы осрашырбыҙ. (Goodbye, we’ll meet again.) `ba_guide_farewell_2.wav`
3. Күрешкәнгә тиклем! (Until next time!) `ba_guide_farewell_3.wav`
Reviewer question: is "Хушығыҙ" natural today, or would "Хуш булығыҙ" sound better?

## Record with the offline voice
`python tools/record_dialogue.py recordings/session-02-manifest.json` writes to recordings/dialogue/offline/ba/.
