# 🎶 Zır (songs)

Put songs you listen to while learning, such as textbook tracks, in `songs/private/<palace>/`
(`bashkir`, `tatar`, `turkish` or `russian`). That folder is in `.gitignore`: the songs never go
to GitHub, the Streamlit app or the web copy. They play in the 🎶 Zır room when you open BashTat.bat.

Beside each audio file (`.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`) you may keep a `.txt` with the same
name: the words you hear and your notes. The room shows it and marks the palace words it finds there.

The room is only in `BashTat.bat` on the PC, because that is where audio programs can reach the songs.
It is not in Streamlit or the web copy.

## What the room can do

- **Speed:** 50% to 100%. The pitch stays the same, so a slow song still sounds right.
- **Repeat a part:** press *from here*, let it play, then press *to here*. It repeats until you press *stop*.
- **Choose where it plays:** headphones, SteelSeries Sonar, VB-Cable and so on. The browser asks to use
  the microphone once, because it shows the names of outputs only after that. Nothing is recorded.
- **▶ Open my songs folder** (`zir.bat`): shows the files in File Explorer, and can start the live captions.

## With Ableton Live

**The easy way:** press *▶ Open my songs folder* and drag the song onto an audio track. Turn on *Warp* to slow
it down, and set a loop around the line you are learning.

**Straight from the browser, through VB-Cable:**

1. In the Zır room, choose **CABLE Input (VB-Audio Virtual Cable)** as the output.
2. In Ableton's audio settings, choose **CABLE Output** as the input device and your speakers as the output device.
3. On an audio track, set *Monitor* to **In**. You hear the song through Ableton, with its EQ and effects.

With the sound going through the cable you hear nothing until Ableton (or another program) plays it on.

## With the live captions

Press *▶ Open my songs folder* and answer **Y**: the captions then listen to whatever your speakers play, so no
cable is needed. If you send the song through the cable instead, use `run_captions.bat` and choose **2, VB-Cable**. Singing over music is hard for them, so treat the words as a guess.
