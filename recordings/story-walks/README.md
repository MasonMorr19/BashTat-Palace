# Story walks

New audio for the VR worlds, with every line in English. **In the public VR world** since 31 December 2026, in the palace rooms (`tools/build_vr_story_walks.py`), without the flute. The scenes were approved by the owner as a learner. Every Bashkort and Tatar line still needs a native speaker.

| Path | What |
|---|---|
| `two-brothers/` | A walk with two guides, Colin and Mason, and a sky that talks. `timeline.json` has every cue |
| `scenes/` | Three short scenes. `scenes.json` has the lines and caption times |
| `manifest.json` | Text, voice, license and SHA-256 for every clip |

## For the VR build

- Start each stop when the player walks up to it. Colin stays at the right shoulder, Mason on the left.
- The Sun, the Moon and Venus speak from the sky: Bashkort first, then quieter English.
- Keep the pause after "Say it with me" so the player can repeat the word.

## Rights

Colin and Mason use voices designed from a written description. No recording or copy of a real person's voice is here, and no Common Voice clips. Bashkort and Tatar clips use MMS voices (CC BY-NC 4.0: study use, not commercial), some with OpenVoice v2 tones (MIT). English clips were made with ElevenLabs; treat them as non-commercial until the plan rights are verified.

## The Two Brothers and the Sky


### The river

**Colin:** Hey, you made it! I'm Colin. Look down there.  
**йылға**: river  
**Mason:** And I'm Mason. I'll tell you why it matters.  
**Mason:** The river was here before the village.  
**Colin:** He always starts with the river. Say it with me.  
*(your turn)*  
**йылға**: river  

### The gate

**Colin:** Don't knock yet. Watch the door.  
**ҡунаҡ**: guest  
**Colin:** That's you, by the way.  

### The table

**Mason:** Bread comes before questions here.  
**икмәк**: bread  
**Colin:** My favorite rule in the whole village.  

### The music

*(the flute plays)*  
**Colin:** Stop a second. Hear that?  
**ҡурай**: quray, a flute  
**Mason:** It is cut from a plant that grows in these hills.  
**Colin:** See? He knows things. I just know where to stand.  

### The lookout

**Colin:** Top of the hill. Quiet, isn't it?  
**тыныслыҡ**: peace  
**Mason:** We have argued about this view since we were children.  
**Colin:** And we were both right.  

### Sunset

**Colin:** Look up. She likes to talk at this time of day.  
**ҡояш**: sun  
**The Sun:** Мин Ҡояш. Һаумы, юлсы! *(I am the Sun. Hello, traveler!)*  
**The Sun:** You walked all day in my light. Did you thank me?  
**Mason:** Thank you for the light.  
**Colin:** He's always the polite one.  
**The Sun:** I am not leaving. You are only turning away.  

### The first light

**Venus:** Мин Сулпан, таң йондоҙо. *(I am Venus, the morning star.)*  
**Сулпан**: Venus  
**Colin:** Wait. The morning star? It's evening.  
**Venus:** I have two jobs.  
**Mason:** People once had two names for her. One for the evening, one for the morning.  
**Venus:** And you two share one face.  
**Colin:** Oh, she's good.  

### Moonrise

*(the flute plays)*  
**The Moon:** Мин Ай. Ҡурҡма, төн яҡты. *(I am the Moon. Don't be afraid, the night is bright.)*  
**ай**: moon  
**Mason:** She shines with the Sun's light.  
**The Moon:** Borrowed light still shows the way.  
**Colin:** Mason borrows my jacket. It never comes back.  
**The Moon:** Tell me, which of you is older?  
**Mason:** I am, of course.  
**Colin:** No, I am, of course.  
**The Moon:** Some things even I have not seen.  

### Good night

**The Moon:** And you, traveler? What is your name?  
**Colin:** Go on. Tell them your name.  
*(your turn)*  
**Venus:** Sleep well. I will wake the sky.  
**The Sun:** Иртәгә осрашырбыҙ, юлсы. *(We will meet tomorrow, traveler.)*  
**Mason:** Same path tomorrow?  
**Colin:** Same path.  
*(the flute plays)*  

## The Ferryman

A crossing on the Volga, before the bridges. Evening, mist on the water. What do you owe the person who carries you across?

**Young woman:** Абзый, безне аръякка чыгарыгыз әле. *(Uncle, please take us to the other side.)*  
**Ferryman:** Утырыгыз. Су бүген тыныч. *(Sit down. The water is calm today.)*  
**Young woman:** Акчам аз. *(I have little money.)*  
**Ferryman:** Мин акча турында сорамадым. *(I did not ask about money.)*  
**Grandmother:** Ул һәрвакыт шулай ди. *(He always says that.)*  
**Young woman:** Сез аны таныйсызмы, әби? *(Do you know him, Grandmother?)*  
**Grandmother:** Кырык ел элек ул мине дә чыгарды. *(Forty years ago he took me across too.)*  
**Ferryman:** Син ул чакта җырлый идең. *(You were singing then.)*  
**Grandmother:** Мин курка идем. Шуңа җырладым. *(I was afraid. That is why I sang.)*  
**Young woman:** Мин дә куркам. *(I am afraid too.)*  
**Ferryman:** Алайса, җырла. Су тыңлый. *(Then sing. The water listens.)*  
**Young woman:** Без килеп җиттек. Сезгә ни бирим? *(We have arrived. What shall I give you?)*  
**Ferryman:** Җырың җитә. *(Your song is enough.)*  
**Grandmother:** Кырык елдан соң ул сине дә хәтерләр. *(After forty years he will remember you too.)*  

## The Beekeeper's Winter

A house by the forest in the southern Urals. Snow to the windows. How do you share when there is only enough for one house?

**Neighbor:** Күрше, ҡыш оҙон. Беҙҙең бал бөттө. *(Neighbor, the winter is long. Our honey is gone.)*  
**Beekeeper:** Беҙҙә лә аҙ ҡалды. *(We have only a little left too.)*  
**His wife:** Аҙ булһа ла, бар. *(A little is still something.)*  
**Beekeeper:** Яҙға тиклем етмәҫ. *(It will not last until spring.)*  
**His wife:** Бал ҡорттары нисек йәшәй? *(How do bees live?)*  
**Beekeeper:** Бергә. Улар бер-береһен йылыта. *(Together. They keep each other warm.)*  
**His wife:** Беҙ бал ҡорттарынан кәмме ни? *(Are we any less than bees?)*  
**Neighbor:** Мин буш ҡул менән килмәнем. Бына он. *(I did not come with empty hands. Here is flour.)*  
**His wife:** Он бар, бал бар. Тимәк, байрам бар. *(There is flour, there is honey. So there is a feast.)*  
**Beekeeper:** Ҡыш уртаһында байраммы? *(A feast in the middle of winter?)*  
**Neighbor:** Байрам ҡыштан ҡурҡмай. *(A feast is not afraid of winter.)*  
**Beekeeper:** Яҙ килде. Беҙ барыбыҙ ҙа бында. *(Spring has come. We are all here.)*  
**His wife:** Бал бөттө, күрше ҡалды. *(The honey is gone, the neighbor remains.)*  

## The Two Listeners

A railway carriage between Kazan and Ufa, at night. If we understand each other, whose language are we speaking?

**Student:** Бабай, сез башкортча сөйләшәсезме? *(Grandfather, are you speaking Bashkort?)*  
**Grandfather:** Эйе, ҡыҙым. Ә һин татарса. *(Yes, my girl. And you are speaking Tatar.)*  
**Student:** Ләкин мин сезне аңлыйм. *(But I understand you.)*  
**Grandfather:** Мин дә һине аңлайым. *(I understand you too.)*  
**Student:** Без су дибез. *(We have our word for water.)*  
**Grandfather:** Беҙ һыу тибеҙ. Эсһәң, икеһе лә бер. *(We say it our own way. When you drink it, both are the same.)*  
**Conductor:** Чәй кирәкме? *(Would you like tea?)*  
**Student:** Ике чәй, зинһар. *(Two teas, please.)*  
**Grandfather:** Сәй! Был һүҙ ҙә яҡын. *(Tea! That word is close too.)*  
**Student:** Димәк, бу бер үк телме? *(So is this the same language?)*  
**Grandfather:** Юҡ. Ике йорт, бер урам. *(No. Two houses, one street.)*  
**Student:** Ә ишекләр? *(And the doors?)*  
**Grandfather:** Ишектәр асыҡ, ҡыҙым. *(The doors are open, my girl.)*
