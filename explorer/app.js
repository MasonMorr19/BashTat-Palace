// BashTat Explorer: one page for both palaces. The same file runs when you open
// explorer/index.html on your computer and inside streamlit_app.py, so the two match.
(function () {
  "use strict";
  var D = window.BASHTAT;
  var HOSTED = !!window.BASHTAT_HOSTED; // set only inside the Streamlit app
  // Where the clips sit relative to this page: "../" for explorer/index.html,
  // "" for the downloaded bashtat.html (unzipped next to its palaces/ folder).
  var CLIPROOT = typeof window.BASHTAT_CLIPROOT === "string" ? window.BASHTAT_CLIPROOT : "../";
  var RKEY = "bashtat-review-v1";
  var DAYS = [0, 1, 2, 4, 8, 16]; // Leitner boxes 1-5: rest 1, 2, 4, 8, 16 days
  var KEY = "bashtat-lanterns-v1";
  var state = { palace: "bashkir", tab: "palace", wing: null, station: null, q: "", flip: false, rev: false };

  function store() {
    try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { return {}; }
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* private mode */ } }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  // What each palace speaks: its language code, the browser voice to fall back on, its twin.
  var LANGS = {
    russian: { code: "ru", voice: "ru-RU", voiceName: "Russian", mind: "Russian Mind", land: "Russia", twin: "", twinCode: "" },
    bashkir: { code: "ba", voice: "ru-RU", voiceName: "Russian", mind: "Bashkort Mind", land: "Bashkortostan", twin: "Tatar", twinCode: "tt" },
    tatar: { code: "tt", voice: "ru-RU", voiceName: "Russian", mind: "Tatar Mind", land: "Tatarstan", twin: "Bashkir", twinCode: "ba" },
    turkish: { code: "tr", voice: "tr-TR", voiceName: "Turkish", mind: "Turkish Mind", land: "Türkiye", twin: "", twinCode: "" }
  };
  function L(p) { return LANGS[(p || palace()).id] || LANGS.bashkir; }
  function palace() { return D.palaces.filter(function (p) { return p.id === state.palace; })[0]; }
  function findWing(p, id) { return p.wings.filter(function (w) { return w.id === id; })[0]; }
  function findStation(w, id) { return w.stations.filter(function (s) { return s.id === id; })[0]; }

  // Clips: next to the page on your computer, from the public repo when hosted.
  function clipUrls(p, clip) {
    var local = CLIPROOT + p.clipBase + clip + ".mp3", online = D.raw + p.clipBase + clip + ".mp3";
    // The same file lives beside palaces/ in the ZIP and under web/ in a checkout.
    if (HOSTED) return [online];
    return CLIPROOT === "" ? [local, "../" + local, online] : [local, online];
  }
  // Pictures painted by tools/paint (palaces/<palace>/pictures/<palace>-<id>.jpg); hidden until one exists.
  function picture(p, id, cls) {
    var first = (picPrefs().first || {})[p.id + "-" + id];
    var path = "palaces/" + p.id + "/pictures/" + p.id + "-" + id + (first ? ".v" + first : "") + ".jpg";
    var online = D.raw + path, tries = HOSTED ? [online] : [CLIPROOT + path, "../" + path, online];
    if (first) tries = tries.concat(tries.map(function (u) { return u.replace(/\.v\d+\.jpg$/, ".jpg"); }));  // that version is gone: show the usual one
    return '<span class="picbox"><img class="' + (cls || "pic") + '" alt="" loading="lazy" src="' + esc(tries[0]) + '" data-next="' +
      esc(tries.slice(1).join("|")) + '" onerror="var n=this.dataset.next.split(\'|\').filter(Boolean);' +
      'if(n.length){this.dataset.next=n.slice(1).join(\'|\');this.src=n[0];}else this.parentNode.remove();">' +
      '<button class="btn rot" data-rot title="Other version of this picture">🔁</button></span>';
  }
  // 🔁 shows the next kept version (<id>.v1.jpg, .v2.jpg, ...); after the last it goes back to the first.
  function rotate(btn) {
    var img = btn.parentNode.querySelector("img"), base = img.dataset.base;
    if (!base) { base = img.src.replace(/(\.v\d+)?\.jpg(\?.*)?$/, ""); img.dataset.base = base; img.dataset.v = "0"; }
    var v = (+img.dataset.v || 0) + 1, probe = new Image();
    probe.onload = function () { img.dataset.v = String(v); img.src = probe.src; };
    probe.onerror = function () { if (v > 1) { img.dataset.v = "1"; img.src = base + ".v1.jpg"; } };
    probe.src = base + ".v" + v + ".jpg";
  }
  // Even volume: the voices were recorded at different levels (Tatar ~9 dB under Bashkir), so a
  // clip is raised by its language's gain from tools/loudness.py, through a limiter so peaks never
  // clip. Web Audio can't read file:// pages' clips, so there they play as recorded.
  var mix = null;
  function louder(a, p) {
    var db = (D.loudness || {})[p.id] || 0;
    if (!db || !/^https?:/.test(location.protocol) || !(window.AudioContext || window.webkitAudioContext)) return;
    try {
      if (!mix) {
        var ctx = new (window.AudioContext || window.webkitAudioContext)(), lim = ctx.createDynamicsCompressor();
        lim.threshold.value = -3; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.002; lim.release.value = 0.1;
        lim.connect(ctx.destination);
        mix = { ctx: ctx, lim: lim };
      }
      if (mix.ctx.state === "suspended") mix.ctx.resume();
      var g = mix.ctx.createGain();
      g.gain.value = Math.pow(10, db / 20);
      a.crossOrigin = "anonymous";  // the online copy (raw.githubusercontent.com) allows it; without it the clip goes silent
      mix.ctx.createMediaElementSource(a).connect(g);
      g.connect(mix.lim);
    } catch (e) { /* plays as recorded */ }
  }
  var now = null;  // one voice at a time: a new clip stops the one before it
  function hush() { if (now) { var a = now; now = null; a.pause(); } if (window.speechSynthesis) speechSynthesis.cancel(); }
  function play(p, clip, done) {
    hush();
    var urls = clipUrls(p, clip), i = 0;
    (function next() {
      if (i >= urls.length) { if (done) done(); return; }
      var a = new Audio(urls[i++]), failed = false;
      now = a;
      louder(a, p);
      // A missing file can fire both an error event and a rejected play promise.
      function retry() { if (!failed && now === a) { failed = true; next(); } }
      if (done) a.onended = done;
      a.onerror = retry;
      a.play().catch(retry);
    })();
  }

  // The same word in the other Minds (book stations): [palace, word, clip, two sources?].
  function peerList(x) {
    if (!x.peers || !x.peers.length) return "";
    return '<div class="peers">' + x.peers.map(function (q) {
      return '<button class="nature-peer" ' + (q[2] ? 'data-pgclip="' + q[0] + "|" + q[2] + '"' : "disabled") + "><small>" + esc(LANGNAME[q[0]]) +
        '</small><span lang="' + LANGS[q[0]].code + '">' + esc(q[1]) + (q[3] ? "" : ' <span title="Only one source so far">°</span>') + "</span>" + (q[2] ? " ▶" : "") + "</button>";
    }).join("") + (x.peers.some(function (q) { return !q[3]; }) ? "<small>° one source so far</small>" : "") + "</div>";
  }
  function wordCard(p, x) {
    var btn = x.clip
      ? '<button class="btn play" data-clip="' + esc(x.clip) + '">▶ Listen</button>'
      : '<button class="btn play" disabled title="No recorded clip yet">▶ No clip yet</button>';
    return '<div class="word"><div class="w" lang="' + L(p).code + '">' + esc(x.w) + "</div>" +
      (x.beats && x.beats !== x.w ? '<div class="beats">' + esc(x.beats) + "</div>" : "") +
      '<div class="en">' + esc(x.en || "") + "</div>" +
      (x.ipa || x.pos ? '<div class="meta">' + esc([x.ipa, x.pos].filter(Boolean).join(" · ")) + "</div>" : "") +
      (x.note ? '<div class="note">' + esc(x.note) + "</div>" : "") + btn + peerList(x) + "</div>";
  }

  var WEB = !!window.BASHTAT_WEB; // the public web copy: no PC helpers, a welcome for visitors
  var WKEY = "bashtat-welcome-hidden";
  function welcome() {
    if (!WEB || localStorage.getItem(WKEY)) return "";
    var st = 0, wd = 0;
    D.palaces.forEach(function (x) { x.wings.forEach(function (w) { st += w.stations.length; w.stations.forEach(function (s) { wd += s.words.length; }); }); });
    return '<div class="card welcome"><h3>👋 Welcome to BashTat</h3>' +
      "<p>A memory palace for four languages: <b>Bashkort</b> 🦅, <b>Tatar</b> 🕌, <b>Turkish</b> 🌹 and <b>Russian</b> 🌲. Each word lives in a real place: Ufa, Kazan, Istanbul, the Volga. You learn it by walking there in your mind.</p>" +
      "<ol><li>Pick a language at the top of the sidebar (☰ on a phone).</li><li>Open a place, then a station, and walk its seven pictures. Each picture holds two words.</li><li>Tap 🔊 to hear a word. Tap a station to light its lantern 🏮.</li><li>Try 🦅 Perches for small real places and 🔄 Review to keep what you learned.</li></ol>" +
      '<p class="meta">' + D.palaces.length + " languages · " + st + " stations · " + wd + " station words, plus walks, sentences and recordings. Your progress stays in this browser. Every walk ends on a word for peace 🕊️.</p>" +
      '<button class="btn" id="wclose">Got it, start walking</button></div>';
  }
  function viewWings(p) {
    var lit = store();
    var h = p.route ? '<p class="crumbs">' + esc(p.route) + "</p>" : "";
    h += welcome();
    h += '<input class="search" id="q" placeholder="Search ' + esc(p.name) + ' words (' + esc(p.native) + ' or English)" value="' + esc(state.q) + '">';
    if (state.q) return h + viewSearch(p);
    h += '<div class="grid">';
    p.wings.forEach(function (w) {
      var words = w.stations.reduce(function (n, s) { return n + s.words.length; }, 0);
      var done = w.stations.filter(function (s) { return lit[s.id]; }).length;
      h += '<div class="wing" data-wing="' + esc(w.id) + '"><h3>' + esc(w.symbol) + " " + esc(w.name) + "</h3>" +
        "<p>" + w.stations.length + " station" + (w.stations.length > 1 ? "s" : "") + " · " + words + " words" +
        (done ? ' · <span class="lit">🏮 ' + done + "</span>" : "") + "</p></div>";
    });
    return h + "</div>";
  }

  function viewSearch(p) {
    var q = state.q.toLowerCase(), hits = allWords(p).filter(function (x) {
      return x.w.toLowerCase().indexOf(q) >= 0 || x.en.toLowerCase().indexOf(q) >= 0;
    });
    return "<p>" + hits.length + " found</p><div class='grid'>" + hits.slice(0, 60).map(function (x) { return wordCard(p, x); }).join("") + "</div>";
  }

  function viewWing(p, w) {
    var lit = store();
    var h = '<p class="crumbs"><a data-home>' + esc(p.name) + "</a> › " + esc(w.name) + "</p>";
    if (w.about) h += '<div class="panel">' + esc(w.about) + "</div>";
    h += '<div class="grid">';
    w.stations.forEach(function (s) {
      h += '<div class="wing" data-station="' + esc(s.id) + '"><h3>' + (lit[s.id] ? "🏮 " : "") + esc(s.title) + "</h3><p>" +
        s.words.length + " words</p></div>";
    });
    return h + "</div>" + (w.illustrated ? "" : viewPook(p, w));
  }

  function englishAnswer(en) {
    var mass = ["bark", "moss", "rain", "wind", "milk", "honey", "paper", "paint", "chalk"];
    return "This is " + (mass.includes(en) ? "" : /^[aeiou]/.test(en) ? "an " : "a ") + en + ".";
  }
  function walkLine(p, text, label) {
    var clip = D.clips[p.id][text];
    return '<button class="pill walk-line" ' + (clip ? 'data-clip="' + esc(clip) + '"' : 'disabled') +
      ' lang="' + L(p).code + '">▶ ' + esc(label || text) + '</button>';
  }
  function shortExchange(p, en) {
    var lines = D.practiceLines[p.id][en];
    return '<div class="walk-exchange">' + walkLine(p, lines[0]) +
      '<small>What is this?</small>' + walkLine(p, lines[1]) + '<small>' + esc(englishAnswer(en)) + '</small></div>';
  }
  function walkPractice(p, s) {
    var quiz = state.walkQuiz;
    var intro = '<section class="panel walk-practice" aria-label="Perch practice">';
    var close = '<button class="pill" data-walk="close">Back to cards</button>';
    if (!quiz || quiz.id !== s.id) {
      var example = s.words[0], lines = D.practiceLines[p.id][example.en];
      var start = lines[1].slice(0, -example.w.length - 1).trim();
      return intro + '<h4>Try a short conversation</h4><div class="walk-model">' +
        shortExchange(p, example.en) + '<p>Ask the question, then answer aloud. Start with <b>' +
        esc(start) + '</b> and put the name of the object after it. Try replacing <b>' + esc(example.w) +
        '</b> with <b>' + esc(s.words[1].w) + '</b>.</p></div>' +
        '<div class="row"><button class="btn" data-walk="listen">Listen &amp; choose</button>' +
        '<button class="btn" data-walk="speak">Say it first</button></div></section>';
    }
    if (quiz.index === quiz.order.length) {
      return intro + '<h3 tabindex="-1">Round complete · ' + (quiz.order.length - quiz.missed.length) + ' / ' +
        quiz.order.length + ' correct</h3><p>' + (quiz.missed.length ? 'Try again: ' +
          quiz.missed.map(function (i) { return esc(s.words[i].w); }).join(" · ") : "You recalled every word in this round.") +
        '</p><div class="row">' + (quiz.missed.length ? '<button class="btn" data-walk="retry">Retry missed words</button>' : "") +
        '<button class="btn" data-walk="' + quiz.mode + '">All ' + s.words.length + ' again</button>' + close + '</div></section>';
    }
    var target = quiz.order[quiz.index], card = s.words[target], dialogue = D.practiceLines[p.id][card.en];
    var listening = quiz.mode === "listen", answered = quiz.choice !== null;
    var cue = listening ? '<p>Listen to the answer. Which word did you hear?</p>' + walkLine(p, dialogue[1], "Play the answer") :
      '<p>Say the answer aloud before choosing. No microphone needed.</p>' + walkLine(p, dialogue[0]) +
      '<h3>' + esc(englishAnswer(card.en)) + '</h3>';
    return intro + '<h4 tabindex="-1">Practice · ' + (quiz.index + 1) + ' of ' + quiz.order.length + '</h4>' + cue +
      '<div class="walk-options">' + quiz.options.map(function (i) {
        var result = !answered ? "" : i === target ? "✓ " : i === quiz.choice ? "✗ " : "";
        return '<button class="btn" data-walk="pick" data-index="' + i + '"' + (answered ? ' disabled' : '') + '>' +
          result + esc(listening ? s.words[i].en : s.words[i].w) + '</button>';
      }).join("") + '</div>' + (answered ? '<div role="status"><b>' +
        (quiz.choice === target ? "Correct" : "Listen again · saved for retry") + '</b>' + shortExchange(p, card.en) +
        '</div><button class="btn" data-walk="next">' + (quiz.index + 1 === quiz.order.length ? "Results" : "Next word →") +
        '</button> ' : '') + close + '</section>';
  }

  function mixWalk(items) {
    var copy = items.slice();
    for (var i = copy.length - 1; i > 0; i--) {
      var k = rnd(i + 1), swap = copy[k]; copy[k] = copy[i]; copy[i] = swap;
    }
    return copy;
  }
  function walkAction(button) {
    var p = palace(), s = findStation(findWing(p, state.wing), state.station);
    var action = button.dataset.walk, quiz = state.walkQuiz;
    var all = s.words.map(function (_, i) { return i; });
    if (action === "close") {
      state.walkQuiz = null;
    } else if (action === "pick") {
      if (quiz.choice !== null) return;
      quiz.choice = Number(button.dataset.index);
      if (quiz.choice !== quiz.order[quiz.index]) quiz.missed.push(quiz.order[quiz.index]);
    } else {
      if (action === "next") {
        quiz.index++;
      } else {
        var retry = action === "retry";
        state.walkQuiz = quiz = {id:s.id, mode:retry ? quiz.mode : action, index:0,
          order:mixWalk(retry ? quiz.missed : all), missed:[]};
      }
      quiz.choice = null;
      if (quiz.index < quiz.order.length) {
        var target = quiz.order[quiz.index];
        var others = mixWalk(all.filter(function (i) { return i !== target; })).slice(0, 3);
        quiz.options = mixWalk([target].concat(others));
      }
    }
    render();
    var panel = document.querySelector(".walk-practice");
    panel.scrollIntoView({block:"nearest"});
    panel.querySelector(action === "pick" ? '[data-walk="next"]' : '[tabindex],button').focus({preventScroll:true});
  }

  // Each Perch has a single painting per zoom. The same scene anchors all four voices.
  function natureRooms(p, place) {
    var art = D.palaces.find(function (x) { return x.id === "russian"; });
    var labels = {eagle:"🦅 Eagle’s eye", gate:"🚪 Gate", path:"🛤️ Path", heart:"❤️ Heart", close:"✋ Close-up", listen:"👂 Listen", lookout:"🔭 Lookout"};
    return place.rooms.map(function (room, i) {
      var cards = room.words.map(function (en) {
        var row = D.nature[en], word = row[p.id];
        var peers = D.palaces.filter(function (other) { return other.id !== p.id; }).map(function (other) {
          var text = row[other.id], clip = D.clips[other.id][text];
          return '<button class="nature-peer" ' + (clip ? 'data-pgclip="' + other.id + '|' + clip + '"' : 'disabled') +
            '><small>' + esc(lname(other)) + '</small><span lang="' + L(other).code + '">' + esc(text) + '</span> ▶</button>';
        }).join("");
        return '<div class="word"><div class="w" lang="' + L(p).code + '">' + esc(word) + '</div>' +
          '<div class="en">' + esc(en) + '</div><button class="btn play" ' +
          (D.clips[p.id][word] ? 'data-clip="' + D.clips[p.id][word] + '">▶ Listen' : 'disabled>Not recorded') +
          '</button><details><summary>Ask &amp; answer</summary>' + shortExchange(p, en) +
          '</details><details><summary>Compare voices</summary>' + peers +
          '<small>' + esc(row.source === "bank" ? "Wiktionary ru + en · Apertium" : "Rus–Bash I") + '</small></details></div>';
      }).join("");
      return '<section class="nature-room"><div><h4>' + (i + 1) + ' · ' + labels[room.zoom] + '</h4>' +
        picture(art, room.id, "pic") + '</div>' + cards + '</section>';
    }).join("");
  }

  // 🏡 Pook: small real places inside this locus, each with three rooms (entrance, centre, view)
  function viewPook(p, w) {
    if (!w.pook || !w.pook.length) return "";
    if (w.illustrated) return "<h3>" + esc(w.symbol + " " + w.name) + " · four voices</h3>" + w.pook.map(function (place) {
      return '<details class="panel nature-place"><summary>' + esc(place.name) + ' · ' + place.rooms.length + ' pictures · ' + place.rooms.reduce(function (n, r) { return n + r.words.length; }, 0) + ' words</summary>' +
        natureRooms(p, place) + "</details>";
    }).join("");
    var h = "<h3>🦅 Perches in " + esc(w.name.split(" – ")[0]) + '</h3><p class="meta">Zoom in like an eagle: 🦅 Eagle\'s eye → 🚪 Gate → 🛤️ Path → ❤️ Heart → ✋ Close-up → 👂 Listen → 🔭 Lookout.</p>';
    w.pook.forEach(function (x) {
      h += '<div class="pook"><h4><button class="cell" data-say="' + esc(x.name) + '">' + esc(x.name) + "</button> " + esc(x.en) +
        ' <span class="meta">' + esc(x.kind) + "</span></h4>" +
        "<ul>" + x.facts.map(function (f) { return "<li>" + esc(f) + "</li>"; }).join("") + "</ul>" +
        '<table class="rooms"><tr><th>Room</th><th>Scene</th><th>Words</th><th>Say it here</th></tr>' + x.rooms.map(function (r) {
          var ZI = { eagle: "🦅", gate: "🚪", path: "🛤️", heart: "❤️", close: "✋", listen: "👂", lookout: "🔭" };
          var words = (r.words_en && r.words_en.length ? r.words_en : [{ w: r.word, en: r.en }]).map(function (x) {
            return '<button class="cell" data-say="' + esc(x.w) + '">' + esc(x.w) + '</button> <span class="en">' + esc(x.en) + "</span>"; }).join("<br>");
          var sents = (r.sentences && r.sentences.length ? r.sentences : [{ t: r.sentence, en: r.sentence_en, src: "pattern" }]).map(function (s) {
            return '<button class="cell" data-say="' + esc(s.t) + '">' + esc(s.t) + '</button> <span class="en">' + esc(s.en) + "</span>" +
              (s.url ? ' <a class="meta" href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.src) + "</a>" : s.src === "pattern" ? "" : ' <span class="meta">' + esc(s.src) + "</span>"); }).join("<br>");
          var scene = r.imago ? "👁️ " + esc(r.imago) + "<br>🗿 " + esc(r.statue || "") + "<br>🎬 " + esc(r.action || "") : "";
          return "<tr><td>" + picture(p, "pk-" + x.id + "-" + (r.pic || String(r.room_en || r.room).toLowerCase()), "pic small") + (ZI[r.zoom] || "") + " " + esc(r.room) + ' <span class="meta">' + esc(r.room_en) + (r.stair ? "<br>" + esc(r.stair) : "") + "</span></td>" +
            '<td class="scene">' + scene + "</td><td>" + words + "</td><td>" + sents + "</td></tr>";
        }).join("") + "</table>" +
        (x.unsure ? '<p class="meta">To check: ' + esc(x.unsure) + "</p>" : "") +
        '<p class="meta">Sources: ' + x.sources.map(function (u, i) { return '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + (i + 1) + "</a>"; }).join(" · ") +
        (x.lat == null ? " · not on the map yet (no checked coordinates)" : "") + "</p></div>";
    });
    return h;
  }

  // Seven pictures at a station, two of its words in each (app/data/<palace>/station_rooms.json).
  function stationRooms(p, s) {
    var ZI = { eagle: "🦅", gate: "🚪", path: "🛤️", heart: "❤️", close: "✋", listen: "👂", lookout: "🔭" };
    var ZN = { eagle: "Eagle's eye", gate: "Gate", path: "Path", heart: "Heart", close: "Close up", listen: "Listen", lookout: "Lookout" };
    var byW = {}; (s.words || []).concat(s.more || []).forEach(function (x) { if (!byW[x.w]) byW[x.w] = x; });
    return '<h3>Seven pictures</h3><div class="strooms">' + s.rooms.map(function (r) {
      return '<div class="stroom">' + picture(p, s.id + "-" + r.zoom) + '<div class="meta">' + (ZI[r.zoom] || "") + " " + esc(ZN[r.zoom] || r.zoom) + "</div>" +
        r.words.map(function (wd) {
          var x = byW[wd] || { w: wd };
          return '<div class="stw">' + (x.clip ? '<button class="btn play" data-clip="' + esc(x.clip) + '" aria-label="Listen: ' + esc(wd) + '">▶</button> ' : "") +
            '<b>' + esc(wd) + "</b>" + (x.en ? ' <span class="meta">' + esc(x.en) + "</span>" : "") + "</div>";
        }).join("") + "</div>";
    }).join("") + "</div>";
  }
  function viewStation(p, w, s) {
    var lit = store();
    var h = '<p class="crumbs"><a data-home>' + esc(p.name) + "</a> › <a data-wing-back>" + esc(w.name) + "</a> › " + esc(s.title) + "</p>";
    if (s.nature) {
      h += '<div class="row">' + w.stations.map(function (other) {
        return '<button class="pill" data-station="' + esc(other.id) + '"' +
          (other.id === s.id ? ' aria-current="step" disabled' : '') + '>' + esc(other.title) + '</button>';
      }).join("") + '</div><p class="meta">Switch Minds to stay in this scene, or compare the four recordings below.</p>';
      h += walkPractice(p, s);
      if (state.walkQuiz && state.walkQuiz.id === s.id) return h;
    } else h += picture(p, s.id);
    if (s.intro) h += '<div class="panel">' + esc(s.intro) + "</div>";
    if (s.story) {
      h += '<div class="panel"><h4>📖 The story</h4><div class="big">' + esc(s.story.tt) + "</div><div>" + esc(s.story.en) + "</div>" +
        (s.story.clip ? '<button class="btn play" data-clip="' + esc(s.story.clip) + '">▶ Listen</button>' : "") + "</div>";
    }
    if (s.seal && s.seal.root) {
      h += '<div class="panel"><h4>Seal</h4><div class="big">' + esc(s.seal.root) + " · " + esc(s.seal.en) + "</div>" +
        "<div>Peg: " + esc(s.seal.peg) + "</div><div>Statue: " + esc(s.seal.statue) + "</div><div>Action: " + esc(s.seal.action) + "</div>" +
        '<div class="big">' + esc(s.seal.sentence_tt) + "</div><div>" + esc(s.seal.sentence_en) + "</div></div>";
    }
    if (s.rooms && s.rooms.length) h += stationRooms(p, s);
    h += s.nature ? natureRooms(p, w.pook.find(function (place) { return place.id === s.nature; })) :
      '<div class="grid">' + s.words.map(function (x) { return wordCard(p, x); }).join("") + "</div>";
    var lines = (s.lines || []).filter(function (l) { return !s.words.some(function (x) { return x.w === l.tt && x.en === l.en; }); });
    if (lines.length) {
      h += '<div class="panel"><h4>Say it here</h4>' + lines.map(function (l) {
        return '<div class="big">' + esc(l.tt) + (l.clip ? ' <button class="btn play" data-clip="' + esc(l.clip) + '">▶ Listen</button>' : "") +
          '</div><div class="beats">' + esc(l.beats) + "</div><div>" + esc(l.en) + "</div>";
      }).join("") + "</div>";
    }
    ["listen", "speak"].forEach(function (k) {
      var x = s[k];
      if (x && x.tt) h += '<div class="panel"><h4>' + (k === "listen" ? "Listen" : "Speak") + '</h4><div class="big">' + esc(x.tt) + "</div><div>" + esc(x.en) + "</div></div>";
    });
    if (s.more && s.more.length) {
      h += '<div class="panel"><h4>More words at this station</h4><p class="meta">Meanings still to check · not in Review yet</p><div class="chips">' +
        s.more.map(function (m) {
          return m.clip ? '<button class="btn" data-clip="' + esc(m.clip) + '" aria-label="Listen: ' + esc(m.w) + '">▶ ' + esc(m.w) + "</button>"
            : "<span>" + esc(m.w) + "</span>";
        }).join("") + "</div></div>";
    }
    if (s.outro) h += '<div class="panel">' + esc(s.outro) + "</div>";
    h += '<button class="btn" id="light">' + (lit[s.id] ? "🏮 Lantern lit. Walk it again any time" : "Light a lantern here (I walked this station)") + "</button>";
    return h;
  }

  // ---- Review: gentle Leitner boxes. No streaks, no "due" pressure. ----
  function allWords(p) {
    // One review record per card key, even when the walk revisits a word.
    var out = [], seen = new Set();
    p.wings.forEach(function (w) { w.stations.forEach(function (s) { s.words.forEach(function (x) {
      var key = cardKey(p, x);
      if (x.en && !seen.has(key)) { seen.add(key); out.push(x); }
    }); }); });
    return out;
  }
  function rstore() { try { return JSON.parse(localStorage.getItem(RKEY) || "{}"); } catch (e) { return {}; } }
  function rsave(r) { try { localStorage.setItem(RKEY, JSON.stringify(r)); } catch (e) { /* private mode */ } }
  function today() { return Math.floor(Date.now() / 86400000); }
  function cardKey(p, x) { return p.id + ":" + x.w; }
  var recent = []; // the last two cards graded this visit: shown again only if nothing else is ready
  function nextCard(p, sc) {
    var r = rstore(), t = today(), ready = [];
    (sc && sc !== "all" ? scopeWords(p, sc) : allWords(p)).forEach(function (x) {
      var c = r[cardKey(p, x)];
      if (!c || c.next <= t) ready.push({ x: x, c: c });
    });
    var fresh = ready.filter(function (o) { return recent.indexOf(cardKey(p, o.x)) < 0; });
    var pool = fresh.length ? fresh : ready;
    var seen = pool.filter(function (o) { return o.c; }).sort(function (a, b) { return a.c.box - b.c.box; });
    var pick = seen.length ? seen[0] : pool[0]; // shaky cards first, then new ones in walk order
    return pick && pick.x;
  }
  // ---- 🔄 Review: rounds of ten in nine ways. Every answer about a word moves its Leitner box (grade by the
  // same rule as the cards), so all the ways share one memory. Verb rounds are practice only. ----
  var RVM = [["cards", "🃏 Cards", "Think of the answer, then turn the card."], ["mix", "🎲 Mix", "A little of everything."],
    ["listen", "👂 Listen", "Hear the word, pick what it means."], ["pick", "🎯 Pick", "Read the English, pick the word."],
    ["picture", "🖼️ Picture", "Which word lives in this picture?"], ["gap", "🧱 Gap", "A real sentence with one word missing."],
    ["type", "✍️ Type", "Write the word from memory."], ["pairs", "🧩 Pairs", "Match five words with their meanings."],
    ["verbs", "📇 Verb forms", "Pick the right form from the verb sheet."]];
  var RVL = { bashkir: "әөүғҡҙҫһң", tatar: "әөүҗңһ", turkish: "çğıöşü", russian: "ёйщъэ" };
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = rnd(i + 1), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  var homes = {};  // palace -> word -> where it lives
  function homeOf(p, w) {
    if (!homes[p.id]) { var H = homes[p.id] = {}; p.wings.forEach(function (g) { g.stations.forEach(function (s) {
      s.words.forEach(function (x) { if (!H[x.w]) H[x.w] = { wing: g, st: s }; }); }); }); }
    return homes[p.id][w];
  }
  function scopeWords(p, sc) {
    var r = rstore(), t = today();
    return allWords(p).filter(function (x) {
      var c = r[cardKey(p, x)], h;
      if (sc === "all") return true;
      if (sc === "due") return c && c.next <= t;
      if (sc === "shaky") return c && c.box < 3;
      if (sc === "new") return !c;
      h = homeOf(p, x.w); return h && h.wing.id === sc;
    });
  }
  // Shaky and rested words first, then new ones, then the ones still resting.
  function rvOrder(p, words) {
    var r = rstore(), t = today();
    return shuffle(words).map(function (x) { var c = r[cardKey(p, x)]; return { x: x, k: !c ? 10 : c.next <= t ? c.box : 20 + c.box }; })
      .sort(function (a, b) { return a.k - b.k; }).map(function (o) { return o.x; });
  }
  function toks(s) { return String(s).toLowerCase().split(/[^\p{L}\p{M}'’-]+/u).filter(Boolean); }
  var gapIx = {};  // palace -> word form -> short sentences that hold it
  function gapsFor(p) {
    if (!gapIx[p.id]) {
      var G = gapIx[p.id] = {}; allWords(p).forEach(function (x) { if (/^\S+$/.test(x.w)) G[x.w.toLowerCase()] = []; });
      (((D.open || {})[p.id] || {}).sentences || []).forEach(function (s) {
        var t = toks(s[0]); if (t.length < 3 || t.length > 9) return;
        t.forEach(function (k) { if (Object.prototype.hasOwnProperty.call(G, k) && G[k].length < 12) G[k].push(s); });
      });
    }
    return gapIx[p.id];
  }
  function picRooms(p) {  // [picture maker, words of the room]
    var out = [];
    p.wings.forEach(function (w) {
      w.stations.forEach(function (s) { (s.rooms || []).forEach(function (r) { out.push({ pal: p, pic: s.id + "-" + r.zoom, words: r.words, wing: w.id }); }); });
      if (w.illustrated) (w.pook || []).forEach(function (pl) { pl.rooms.forEach(function (r) {
        out.push({ pal: D.palaces.find(function (x) { return x.id === "russian"; }), pic: r.id, words: r.words.map(function (en) { return D.nature[en][p.id]; }), wing: w.id }); }); });
    });
    return out;
  }
  function others(p, x, pool, field) {
    var got = [], seen = {}; seen[String(x[field]).toLowerCase()] = 1; seen["w" + x.w] = 1;
    [pool, allWords(p)].forEach(function (src) {
      shuffle(src).forEach(function (y) {
        var k = String(y[field]).toLowerCase(); if (got.length >= 3 || seen[k] || seen["w" + y.w] || y.en === x.en) return;
        seen[k] = 1; got.push(y[field]); });
    });
    return got;
  }
  function verbTable(p) {
    if (p.id === "tatar") return null;
    return ((D.rooms || {})[p.id === "bashkir" ? "baVerbs" : "trVerbs"] || {}).verbs || [];
  }
  function verbQ(p) {
    var form, head, wrong = [], n = Math.random() < 0.3;
    if (p.id === "tatar") {
      var v = pickVerb(), t = E.TENSES[rnd(E.TENSES.length)], ps = personsFor(t[0]), q = ps[rnd(ps.length)];
      form = E.form(v, t[0], q, n).form; head = [v.inf, v.en, t[1], E.PERSONS[q][0]];
      personsFor(t[0]).forEach(function (o) { wrong.push(E.form(v, t[0], o, n).form); });
      E.TENSES.forEach(function (o) { if (personsFor(o[0]).indexOf(q) >= 0) wrong.push(E.form(v, o[0], q, n).form); });
    } else {
      var V = verbTable(p), vb = V[rnd(V.length)], tn = vb.tenses[rnd(vb.tenses.length)], row = tn.rows[rnd(tn.rows.length)], col = n ? 2 : 1;
      form = row[col]; head = [vb.infinitive, vb.english, tn.tr + " · " + tn.en, row[0]];
      tn.rows.forEach(function (o) { wrong.push(o[col]); });
      vb.tenses.forEach(function (o) { o.rows.forEach(function (z) { if (z[0] === row[0]) wrong.push(z[col]); }); });
    }
    wrong = shuffle(wrong.filter(function (f, i) { return f && !/^[…—–-]*$/.test(f) && f !== form && wrong.indexOf(f) === i; })).slice(0, 3);
    if (!form || /^[…—–-]*$/.test(form) || wrong.length < 3) return null;
    return { kind: "verbs", head: head, neg: n, ans: form, opts: shuffle([form].concat(wrong)) };
  }
  function rvQuestion(p, kind, x, pool) {
    var q = { kind: kind, x: x }, o;
    if (kind === "listen") { if (!x.clip) return null; o = others(p, x, pool, "en"); q.ans = x.en; }
    else if (kind === "pick") { o = others(p, x, pool, "w"); q.ans = x.w; }
    else if (kind === "picture") {
      var R = picRooms(p).filter(function (r) { return r.words.indexOf(x.w) >= 0; }); if (!R.length) return null;
      q.room = R[rnd(R.length)]; o = others(p, x, pool, "w").filter(function (w) { return q.room.words.indexOf(w) < 0; }); q.ans = x.w;
    } else if (kind === "gap") {
      var g = gapsFor(p)[x.w.toLowerCase()] || []; if (!g.length) return null;
      q.s = g[rnd(g.length)]; o = others(p, x, pool.filter(function (y) { return /^\S+$/.test(y.w); }), "w"); q.ans = x.w;
    } else if (kind === "type") { q.ans = x.w; return q; }
    if (!o || o.length < 2) return null;
    q.opts = shuffle([q.ans].concat(o)); return q;
  }
  function rvStart(p, mode, scope, only) {
    var pool = only || scopeWords(p, scope), qs = [], used = {}, tries;
    if (mode === "verbs") { for (tries = 0; tries < 80 && qs.length < 10; tries++) { var vq = verbQ(p); if (vq) qs.push(vq); } }
    else if (mode === "pairs") {
      var five = [], en = {}; rvOrder(p, pool).forEach(function (x) { if (five.length < 5 && !en[x.en]) { en[x.en] = 1; five.push(x); } });
      if (five.length > 1) qs = [{ kind: "pairs", xs: five, left: shuffle(five), right: shuffle(five), done: {}, slip: {} }];
    } else {
      var kinds = ["listen", "pick", "picture", "gap", "type"];
      rvOrder(p, pool).forEach(function (x) {
        if (qs.length >= 10 || used[x.w]) return;
        var q = null, ks = mode === "mix" ? kinds.slice(qs.length % 5).concat(kinds.slice(0, qs.length % 5)) : [mode];
        ks.some(function (k) { q = rvQuestion(p, k, x, pool); return q; });
        if (q) { used[x.w] = 1; qs.push(q); }
      });
    }
    state.rv = { pal: p.id, mode: mode, scope: scope, qs: qs, i: 0, right: 0, missed: [], picked: null };
  }
  function gradeWord(p, x, good) {
    var r = rstore(), k = cardKey(p, x), c = r[k] || { box: 0 };
    c.box = good ? Math.min(5, c.box + 1) : 1; c.next = today() + (good ? DAYS[c.box] : 0);
    r[k] = c; rsave(r); var jg = jstore(); jg.reviews++; jg.days[isoDay()] = 1; jsave(jg);
  }
  function plain(s) { return tidy(s).toLowerCase().replace(/[.,!?;:«»"“”()]/g, "").replace(/ё/g, "е").trim(); }
  function rvAnswer(p, val) {
    var R = state.rv, q = R && R.qs[R.i]; if (!q || R.picked != null) return;
    var ok = q.kind === "type" ? plain(val) === plain(q.ans) : val === q.ans;
    R.picked = val; R.ok = ok; if (ok) R.right++; else if (q.x) R.missed.push(q.x);
    if (q.x) gradeWord(p, q.x, ok); else { var jg = jstore(); jg.days[isoDay()] = 1; jsave(jg); }
    render(); rvSound(p, q);
  }
  function rvSound(p, q) { if (q.x && q.x.clip) play(p, q.x.clip); else if (q.kind === "verbs") { var k = ((D.clips || {})[p.id] || {})[tidy(q.ans)]; if (k) play(p, k); } }
  function rvNext(p) {
    var R = state.rv; R.i++; R.picked = null; render();
    var q = R.qs[R.i]; if (q && q.kind === "listen") rvSound(p, q);
    var b = document.getElementById("rvtype"); if (b) b.focus();
  }
  function rvPair(p, side, i) {
    var R = state.rv, q = R.qs[0], x = q[side][i]; if (q.done[x.w]) return;
    if (!q.sel || q.sel[0] === side) { q.sel = [side, i]; render(); if (side === "left" && x.clip) play(p, x.clip); return; }
    var y = q[q.sel[0]][q.sel[1]]; q.sel = null;
    if (x === y) { q.done[x.w] = 1; if (!q.slip[x.w]) R.right++; else R.missed.push(x); gradeWord(p, x, !q.slip[x.w]); if (x.clip) play(p, x.clip); }
    else { q.slip[(side === "left" ? x : y).w] = 1; toast("Not a pair. Listen again and try another."); }
    if (Object.keys(q.done).length === q.xs.length) R.i = 1;
    render();
  }
  function whereLine(p, x) {
    var h = homeOf(p, x.w); if (!h) return "";
    return '<button class="linkish" data-rv="go|' + esc(h.wing.id) + "|" + esc(h.st.id) + '">📍 ' + esc(h.st.title) + "</button>";
  }
  // The same word in the other Minds, for the back of a card: the illustrated walks' checked rows, else a book station's partners.
  var fourIx = null;
  function fourOf(p, x) {
    if (!fourIx) { fourIx = {}; D.palaces.forEach(function (q) { var M = fourIx[q.id] = {}; Object.keys(D.nature || {}).forEach(function (en) { M[D.nature[en][q.id].toLowerCase()] = en; }); }); }
    var en = fourIx[p.id][x.w.toLowerCase()], row = en && D.nature[en];
    if (!row) return peerList(x);
    return peerList({ peers: D.palaces.filter(function (q) { return q.id !== p.id; }).map(function (q) { return [q.id, row[q.id], ((D.clips || {})[q.id] || {})[tidy(row[q.id])], true]; }) });
  }
  function rvCard(p, x) {
    return '<div class="rvword"><b lang="' + L(p).code + '">' + esc(x.w) + "</b> · " + esc(x.en) + (x.beats && x.beats !== x.w ? ' <span class="beats">' + esc(x.beats) + "</span>" : "") +
      (x.clip ? ' <button class="btn play" data-clip="' + esc(x.clip) + '" aria-label="Listen: ' + esc(x.w) + '">▶</button>' : "") +
      (x.note ? '<div class="note">' + esc(x.note) + "</div>" : "") + fourOf(p, x) + whereLine(p, x) + "</div>";
  }
  function rvRound(p) {
    var R = state.rv, code = L(p).code, q = R.qs[R.i], done = R.i >= R.qs.length, m = RVM.filter(function (z) { return z[0] === R.mode; })[0];
    if (!R.qs.length) return '<div class="panel">Nothing to ask here in “' + esc(m[1]) + "” yet. Pick another place or another way.</div>";
    if (done) {
      var total = R.mode === "pairs" ? R.qs[0].xs.length : R.qs.length, seen = {}, miss = R.missed.filter(function (x) { if (seen[x.w]) return false; seen[x.w] = 1; return true; });
      var door = (((D.rooms || {}).peace || {}).doors || []).filter(function (d) { return d.palace === p.id; })[0];
      return '<div class="panel rvend"><h3>🏮 Round walked: ' + R.right + " of " + total + "</h3>" +
        (miss.length ? "<p>These come back first next time:</p>" + miss.map(function (x) { return rvCard(p, x); }).join("") : "<p>Every one of them. They can rest now.</p>") +
        (door ? '<p class="rvpeace">🕊️ <button class="cell" data-say="' + esc(door.w) + '" lang="' + code + '">' + esc(door.w) + "</button> · peace</p>" : "") +
        '<div class="row"><button class="btn good" data-rv="again">Another round</button>' + (miss.length > 1 && R.mode !== "verbs" ? ' <button class="btn" data-rv="missed">Only the missed ones</button>' : "") + "</div></div>";
    }
    var h = '<div class="rvbar" role="img" aria-label="Question ' + (R.i + 1) + " of " + R.qs.length + '"><i style="width:' + 100 * R.i / R.qs.length + '%"></i></div>';
    if (q.kind === "pairs") return '<div class="panel rvq"><p class="meta">Tap a word, then its meaning.</p><div class="rvpairs">' + ["left", "right"].map(function (side) {
      return "<div>" + q[side].map(function (x, i) {
        var on = q.sel && q.sel[0] === side && q.sel[1] === i;
        return '<button class="rvopt' + (q.done[x.w] ? " yes" : on ? " on" : "") + '"' + (q.done[x.w] ? " disabled" : "") + (side === "left" ? ' lang="' + code + '"' : "") + ' data-rv="pair|' + side + "|" + i + '">' + esc(side === "left" ? x.w : x.en) + "</button>"; }).join("") + "</div>"; }).join("") + "</div></div>";
    var shown = R.picked != null, big = "";
    if (q.kind === "listen") big = '<button class="btn play rvear" data-clip="' + esc(q.x.clip) + '">👂 Hear it again</button><p class="meta">What does it mean?</p>';
    if (q.kind === "pick") big = '<div class="big">' + esc(q.x.en) + "</div>";
    if (q.kind === "picture") big = '<div class="rvpic">' + picture(q.room.pal, q.room.pic) + '</div><p class="meta">Which word lives here?</p>';
    if (q.kind === "gap") big = '<div class="big rvgap" lang="' + code + '">' + (shown ? '<button class="cell" data-say="' + esc(q.s[0]) + '">' + esc(q.s[0]) + "</button>" :
      esc(q.s[0]).split(/([\p{L}\p{M}'’-]+)/u).map(function (t) { return t.toLowerCase() === q.x.w.toLowerCase() ? "<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u>" : t; }).join("")) + '</div><p class="en">' + esc(q.s[1]) + "</p>";
    if (q.kind === "type") big = '<div class="big">' + esc(q.x.en) + "</div>" + (q.x.clip ? '<button class="btn play" data-clip="' + esc(q.x.clip) + '">▶ A hint: hear it</button>' : "");
    if (q.kind === "verbs") big = '<div class="big"><b lang="' + code + '">' + esc(q.head[0]) + "</b> · " + esc(q.head[1]) + "</div><p><b lang=\"" + code + '">' + esc(q.head[3]) + "</b> · " + esc(q.head[2]) + (q.neg ? " · <b>not</b>" : "") + "</p>";
    h += '<div class="panel rvq">' + big;
    if (q.kind === "type") h += '<div class="row"><input id="rvtype" class="search" autocomplete="off" autocapitalize="off" spellcheck="false" lang="' + code + '" aria-label="Write the word"' + (shown ? ' disabled value="' + esc(R.picked) + '"' : "") + "></div>" +
      (shown ? "" : '<div class="rvkeys">' + RVL[p.id].split("").map(function (c) { return '<button class="btn" data-rv="key|' + c + '">' + c + "</button>"; }).join("") + '</div><div class="row"><button class="btn good" data-rv="check">Check</button> <button class="btn" data-rv="skip">I don’t know yet</button></div>');
    else h += '<div class="rvopts">' + q.opts.map(function (o, i) {
      return '<button class="rvopt' + (shown ? (o === q.ans ? " yes" : o === R.picked ? " no" : "") : "") + '"' + (shown ? " disabled" : "") + (q.kind === "listen" ? "" : ' lang="' + code + '"') + ' data-rv="ans|' + i + '"><small>' + (i + 1) + "</small> " + esc(o) + "</button>"; }).join("") + "</div>";
    if (shown) h += '<div class="rvres ' + (R.ok ? "yes" : "no") + '"><b>' + (R.ok ? "✓ Yes" : "It was: " + esc(q.ans)) + "</b>" + (q.x ? rvCard(p, q.x) : "") + '<button class="btn good" data-rv="next">' + (R.i + 1 < R.qs.length ? "Next →" : "Finish") + "</button></div>";
    return h + '<p class="meta">Keys: 1–4 answer · Enter next</p></div>';
  }
  function viewReview(p) {
    var mode = state.rvmode || "cards", sc = state.rvscope || "all", r = rstore(), words = allWords(p), t = today(), boxes = [0, 0, 0, 0, 0, 0], due = 0, shaky = [];
    if (mode === "verbs" && p.id === "russian") mode = "cards";
    if (!/^(all|due|shaky|new)$/.test(sc) && !p.wings.some(function (w) { return w.id === sc; })) sc = "all";
    words.forEach(function (w) { var c = r[cardKey(p, w)]; boxes[c ? c.box : 0]++; if (c && c.next <= t) due++; if (c && c.box < 3) shaky.push([c.box, w]); });
    var ways = RVM.filter(function (m) { return m[0] !== "verbs" || p.id !== "russian"; }), known = boxes[3] + boxes[4] + boxes[5];
    var h = '<div class="panel rvtop"><div class="rvboxes" role="img" aria-label="New ' + boxes[0] + ", boxes 1 to 5: " + boxes.slice(1).join(", ") + '">' + boxes.map(function (n, i) {
      return n ? '<i class="b' + i + '" style="flex:' + n + '"></i>' : ""; }).join("") + "</div><div><b>" + known.toLocaleString() + "</b> of " + words.length.toLocaleString() + " words known well · " + shaky.length + " still shaky · " + boxes[0].toLocaleString() + " new" +
      '</div><details><summary>The five boxes</summary><p class="meta">New ' + boxes[0] + " · Box 1: " + boxes[1] + " · 2: " + boxes[2] + " · 3: " + boxes[3] + " · 4: " + boxes[4] + " · 5: " + boxes[5] +
      ". A word you know moves up a box and rests 1, 2, 4, 8, then 16 days. A miss brings it back to box 1.</p></details></div>";
    h += '<div class="chips pfchips">' + ways.map(function (m) { return '<button class="chip' + (m[0] === mode ? " on" : "") + '" aria-pressed="' + (m[0] === mode) + '" data-rv="mode|' + m[0] + '">' + m[1] + "</button>"; }).join("") + "</div>";
    h += '<p class="meta">' + ways.filter(function (m) { return m[0] === mode; })[0][2] + "</p>";
    if (mode !== "verbs") h += '<label class="rvscope">Which words <select id="rvscope">' + [["all", "The whole palace"], ["due", "Ready to come back (" + due + ")"], ["shaky", "Still shaky (" + shaky.length + ")"], ["new", "New words (" + boxes[0] + ")"]]
      .concat(p.wings.map(function (w) { return [w.id, (w.symbol + " " + w.name).trim()]; })).map(function (o) { return '<option value="' + esc(o[0]) + '"' + (o[0] === sc ? " selected" : "") + ">" + esc(o[1]) + "</option>"; }).join("") + "</select></label>";
    if (mode === "cards") h += reviewCard(p, sc);
    else {
      if (!state.rv || state.rv.pal !== p.id || state.rv.mode !== mode || state.rv.scope !== sc) rvStart(p, mode, sc);
      h += rvRound(p);
    }
    shaky.sort(function (a, b) { return a[0] - b[0]; });
    if (shaky.length) h += '<details class="panel"><summary>🌱 Words still shaky (' + shaky.length + ")</summary>" + shaky.slice(0, 20).map(function (o) { return rvCard(p, o[1]); }).join("") + "</details>";
    h += '<details class="panel"' + (state.rvplaces ? " open" : "") + '><summary>🗺️ Place by place</summary><div class="rvplaces">' + p.wings.map(function (w) {
      var ws = scopeWords(p, w.id), k = ws.filter(function (x) { var c = r[cardKey(p, x)]; return c && c.box >= 3; }).length;
      return ws.length ? '<button class="rvplace" data-rv="scope|' + esc(w.id) + '"><span>' + esc((w.symbol + " " + w.name).trim()) + '</span><span class="rvbar"><i style="width:' + 100 * k / ws.length + '%"></i></span><small>' + k + " of " + ws.length + "</small></button>" : ""; }).join("") + "</div></details>";
    return h;
  }
  function reviewCard(p, sc) {
    if (!state.flip || !state.card) state.card = nextCard(p, sc);
    var x = state.card;
    var h = '<label class="rvscope"><input type="checkbox" id="revToggle"' + (state.rev ? " checked" : "") + "> Start from English</label>";
    if (!x) return h + '<div class="panel big">Every card here is resting. 🏮 Come back tomorrow, pick another place, or walk the palace.</div>';
    var front = state.rev ? '<div class="en big">' + esc(x.en) + "</div>" : '<div class="w">' + esc(x.w) + "</div>" +
      (x.beats && x.beats !== x.w ? '<div class="beats">' + esc(x.beats) + "</div>" : "");
    h += '<div class="word card">' + front;
    if (state.flip) {
      h += "<hr>" + (state.rev ? '<div class="w">' + esc(x.w) + "</div>" + (x.beats && x.beats !== x.w ? '<div class="beats">' + esc(x.beats) + "</div>" : "")
                                : '<div class="en big">' + esc(x.en) + "</div>") +
        (x.note ? '<div class="note">' + esc(x.note) + "</div>" : "") + fourOf(p, x) + whereLine(p, x) +
        '<div class="row"><button class="btn" data-grade="again">↺ Again</button><button class="btn good" data-grade="good">✓ Knew it</button></div>';
    } else {
      h += '<div class="row"><button class="btn" id="flip">Show answer</button></div>';
    }
    if (x.clip && (!state.rev || state.flip)) h += '<button class="btn play" data-clip="' + esc(x.clip) + '">▶ Listen</button>';
    return h + "</div>";
  }
  function rvDo(p, cmd) {
    var a = cmd.split("|"), R = state.rv, q = R && R.qs[R.i], box;
    if (a[0] === "mode") { state.rvmode = a[1]; state.rv = null; state.flip = false; render(); q = state.rv && state.rv.qs[0]; if (q && q.kind === "listen") rvSound(p, q); }
    else if (a[0] === "scope") { state.rvscope = a[1]; state.rv = null; state.flip = false; state.card = null; render(); window.scrollTo(0, 0); }
    else if (a[0] === "ans" && q) rvAnswer(p, q.opts[+a[1]]);
    else if (a[0] === "pair") rvPair(p, a[1], +a[2]);
    else if (a[0] === "next") rvNext(p);
    else if (a[0] === "again") { rvStart(p, R.mode, R.scope); R = state.rv; render(); if (R.qs[0] && R.qs[0].kind === "listen") rvSound(p, R.qs[0]); }
    else if (a[0] === "missed") { rvStart(p, R.mode, R.scope, R.missed); render(); }
    else if (a[0] === "check") { box = document.getElementById("rvtype"); if (box && box.value.trim()) rvAnswer(p, box.value); }
    else if (a[0] === "skip") rvAnswer(p, "");
    else if (a[0] === "key") { box = document.getElementById("rvtype"); var at = box.selectionStart; box.value = box.value.slice(0, at) + a[1] + box.value.slice(box.selectionEnd); box.focus(); box.setSelectionRange(at + 1, at + 1); }
    else if (a[0] === "go") { state.tab = "palace"; state.wing = a[1]; state.station = a[2]; state.q = ""; render(); window.scrollTo(0, 0); }
  }
  function grade(p, how) {
    var x = state.card; if (!x) return;
    var r = rstore(), k = cardKey(p, x), c = r[k] || { box: 0 };
    c.box = how === "good" ? Math.min(5, c.box + 1) : 1;
    c.next = today() + (how === "good" ? DAYS[c.box] : 0);
    r[k] = c; rsave(r); state.flip = false;
    var jg = jstore(); jg.reviews++; jg.days[isoDay()] = 1; jsave(jg);
    recent.push(k); if (recent.length > 2) recent.shift();
  }

  // ---- Verb Lab (Tatar Mind): chart, drills and the masterlist. Forms come from ONE engine,
  // explorer/verbs.js (the same rules as tools/tatar_verbs.py, checked by tests). ----
  var E = window.TatarVerbs, VKEY = "bashtat-verbs-v1";
  var MODES = [["sheet", "📇 Worksheet"], ["chart", "📊 Chart"], ["build", "🧱 Build a form"], ["fill", "✍️ Fill in"],
               ["spot", "🔍 Spot the mistake"], ["wheel", "🎡 Wheel"], ["side", "↔️ Side by side"], ["list", "📜 Verb list"]];
  var KIND = { pre: "Fixed word", stem: "Stem", neg: "Not", tense: "Tense", pers: "Person" };
  function conj() { return (D.verblab && D.verblab.conj) || []; }
  function vfind(id) { return conj().filter(function (v) { return String(v.id) === String(id); })[0] || conj()[0]; }
  function rnd(n) { return Math.floor(Math.random() * n); }
  function pickVerb() { var c = conj(); return c[rnd(c.length)]; }
  function tname(t) { return E.TENSES.filter(function (x) { return x[0] === t; })[0]; }
  function personsFor(t) { return t === "imp" ? [1, 4] : [0, 1, 2, 3, 4, 5]; }
  function vscore() { try { return JSON.parse(localStorage.getItem(VKEY) || "{}"); } catch (e) { return {}; } }
  function vmark(ok) { var s = vscore(); s.right = (s.right || 0) + (ok ? 1 : 0); s.tries = (s.tries || 0) + 1;
    try { localStorage.setItem(VKEY, JSON.stringify(s)); } catch (e) { /* private mode */ } }
  // say(): a real recording first (any text recorded for this palace, D.clips), else the
  // browser's Russian voice (no browser has Tatar or Bashkir), else a short note on screen.
  function tidy(t) { return String(t).split(/\s+/).filter(Boolean).join(" ").normalize("NFC"); }
  // The Net (net.html, in a frame) asks for a word to be heard: play its recording if this app has one.
  window.addEventListener("message", function (ev) {
    var m = ev.data && ev.data.bashtatSay; if (!m || typeof m.text !== "string") return;
    var pp = D.palaces.filter(function (x) { return LANGS[x.id] && LANGS[x.id].code === m.lang; })[0]; if (!pp) return;
    var k = ((D.clips || {})[pp.id] || {})[tidy(m.text)];
    if (k) play(pp, k); else toast("No recording of " + m.text + " yet.");
  });
  function say(text) {
    var p = palace(), map = (D.clips || {})[p.id] || {}, k = map[tidy(text)];
    if (k) { play(p, k); return; }
    var voices = window.speechSynthesis ? speechSynthesis.getVoices() : [];
    var lv = L(p);
    if (!window.speechSynthesis || (voices.length && !voices.some(function (v) { return v.lang.slice(0, 2).toLowerCase() === lv.voice.slice(0, 2); }))) {
      toast("No recording of this yet, and this browser has no " + lv.voiceName + " voice to read it. Add one in Windows: Settings › Time & language › Speech.");
      if (!window.speechSynthesis) return;
    }
    sayVoice(text);
  }
  function sayVoice(text, rate) {
    if (!window.speechSynthesis) { toast("This browser has no voice to read it."); return; }
    var u = new SpeechSynthesisUtterance(text); u.lang = L().voice; u.rate = rate || settings().rate;
    speechSynthesis.cancel(); speechSynthesis.speak(u);
  }
  function toast(msg) {
    var t = document.getElementById("toast");
    if (!t) { t = document.createElement("div"); t.id = "toast"; document.body.appendChild(t); }
    t.textContent = msg; t.className = "show"; clearTimeout(toast.h); toast.h = setTimeout(function () { t.className = ""; }, 6000);
  }
  function pieces(r) {
    return r.parts.map(function (x) { return '<span class="pt ' + x[0] + '" title="' + KIND[x[0]] + '">' + esc(x[1]) + "</span>"; }).join("");
  }
  function verbPicker(v) {
    return '<select id="vpick">' + conj().map(function (x) {
      return '<option value="' + x.id + '"' + (x.id === v.id ? " selected" : "") + ">" + esc(x.inf) + " · " + esc(x.en) + "</option>";
    }).join("") + "</select>";
  }
  function legend() {
    return '<p class="legend">' + ["pre", "stem", "neg", "tense", "pers"].map(function (k) {
      return '<span class="pt ' + k + '">' + KIND[k] + "</span>"; }).join(" ") + "</p>";
  }
  function verbHead(v) {
    return '<div class="big" lang="tt"><b>' + esc(v.inf) + "</b> · " + esc(v.en) + "</div>" +
      '<div class="meta">stem <b lang="tt">' + esc(v.stem) + "-</b>" + (v.vstem && v.vstem !== v.stem ? " · before a vowel <b lang='tt'>" + esc(v.vstem) + "-</b>" : "") +
      " · " + (v.back ? "back vowels (а, ы)" : "front vowels (ә, е)") + "</div>" +
      (v.sc ? '<div class="note">🔑 ' + esc(v.kw || "") + " · " + esc(v.sc) + "</div>" : "") +
      (v.gloss ? '<div class="note">🧩 ' + esc(v.gloss) + (v.ctype ? " · " + esc(v.ctype) : "") + "</div>" : "") +
      (v.bk ? '<div class="note">🌉 Bashkir: <b lang="ba">' + esc(v.bk) + "</b>" + (v.bn ? " · " + esc(v.bn) : "") + " <small>(your notes)</small></div>" : "");
  }

  function viewChart() {
    var v = vfind(state.verb), neg = !!state.neg;
    var h = '<div class="panel">' + verbPicker(v) + ' <label><input type="checkbox" id="vneg"' + (neg ? " checked" : "") +
      "> Negative (not)</label>" + verbHead(v) + legend() + "</div>";
    h += '<div class="chart"><table><tr><th></th>' + E.PERSONS.map(function (p) { return "<th>" + p[0] + "<br><small>" + p[1] + "</small></th>"; }).join("") + "</tr>";
    E.TENSES.forEach(function (t) {
      h += "<tr><th>" + t[1] + '<br><small lang="tt">' + t[2] + "</small></th>";
      for (var p = 0; p < 6; p++) {
        var r = E.form(v, t[0], p, neg);
        h += r.form ? '<td><button class="cell" data-say="' + esc(r.form) + '" lang="tt">' + pieces(r) +
          (r.check ? ' <sup title="One-syllable stem: some take -ар/-әр. Check with a teacher.">?</sup>' : "") + "</button></td>" : "<td>–</td>";
      }
      h += "</tr>";
    });
    return h + "</table></div><p class='meta'>Tap a form to hear it (Russian voice, close to Tatar). A ? marks a form to check.</p>";
  }

  // ---- Worksheet: one card per verb, tense tabs, + / − columns, category chips, search,
  // practice (forms hidden until tapped), print. Laid out like the user's Master Conjugation
  // Worksheet; the forms come from the one engine (verbs.js), not the worksheet's own rules. ----
  var SHORT = { pres: "Present", dpast: "Past", ipast: "Past (heard)", catfut: "Future", auxfut: "Will / may", cond: "If", imp: "Command" };
  function ws() { return state.ws || (state.ws = { q: "", cat: "All", prac: false, t: {} }); }
  function vcat(v) { return v.pre ? "Compound" : (v.cat || "Other"); }
  function sheetCard(v) {
    var w = ws(), t = w.t[v.id] || "pres", cmp = !!v.pre, b = v.back;
    var h = '<article class="vcard ' + (cmp ? "cmp" : b ? "b" : "f") + '"><div class="head"><div class="hw" lang="tt">' + esc(v.inf) +
      ' <button class="say" data-say="' + esc(v.inf) + '" title="Listen">🔊</button></div><div class="en">' + esc(v.en || "") + "</div>" +
      (v.gloss ? '<div class="gloss">' + esc(v.gloss) + "</div>" : "") +
      '<div class="tags"><span class="tag h ' + (b ? "b" : "f") + '">' + (b ? "калын · back" : "нечкә · front") + "</span>" +
      (cmp ? '<span class="tag cmp">compound</span>' : "") + (v.cat && !cmp ? '<span class="tag">' + esc(v.cat) + "</span>" : "") + "</div></div>";
    h += '<div class="tense-tabs">' + E.TENSES.map(function (x) {
      return '<button data-wst="' + esc(v.id) + ":" + x[0] + '" class="' + (x[0] === t ? "on" : "") + '" title="' + esc(x[1]) + '">' + SHORT[x[0]] + "</button>"; }).join("") + "</div>";
    E.TENSES.forEach(function (x) {
      h += '<div class="tense-panel' + (x[0] === t ? " on" : "") + '"><div class="tname">' + esc(x[1]) + ' · <span lang="tt">' + esc(x[2]) + "</span></div>" +
        '<table><thead><tr><th></th><th>+ affirmative</th><th>− negative</th></tr></thead><tbody>';
      personsFor(x[0]).forEach(function (p) {
        h += '<tr><td class="pers">' + E.PERSONS[p][0] + "</td>";
        [false, true].forEach(function (n) {
          var r = E.form(v, x[0], p, n), pre = v.pre || "", rest = r.form.slice(pre.length);
          h += '<td class="' + (n ? "neg" : "aff") + '"><span class="reveal" data-say="' + esc(r.form) + '" lang="tt">' +
            (pre ? '<span class="frozen">' + esc(pre) + '</span><span class="conj">' + esc(rest) + "</span>" : esc(r.form)) +
            (r.check ? "<sup>?</sup>" : "") + "</span></td>";
        });
        h += "</tr>";
      });
      h += "</tbody></table></div>";
    });
    return h + (cmp ? '<div class="note">Only the last verb changes; <b lang="tt">' + esc(v.pre.trim()) + "</b> stays frozen.</div>" : "") + "</article>";
  }
  function viewSheet() {
    var w = ws(), q = w.q.trim().toLowerCase(), all = conj(), cats = ["All"];
    all.forEach(function (v) { var c = vcat(v); if (cats.indexOf(c) < 0) cats.push(c); });
    var shown = all.filter(function (v) {
      return (w.cat === "All" || vcat(v) === w.cat) && (!q || (v.inf + " " + (v.en || "") + " " + (v.pres || "")).toLowerCase().indexOf(q) >= 0); });
    var h = '<div class="ws-controls"><div class="row"><input id="wsq" class="search" placeholder="Search a verb (Tatar or English)" value="' + esc(w.q) + '">' +
      '<button id="wsprac" class="wsbtn' + (w.prac ? " on" : "") + '">' + (w.prac ? "🙈 Practice on" : "👁 Practice") + "</button>" +
      '<button id="wsprint" class="wsbtn">🖨 Print</button></div><div class="chips">' + cats.map(function (c) {
        return '<button class="chip' + (c === w.cat ? " on" : "") + (c === "Compound" ? " cmp" : "") + '" data-wscat="' + esc(c) + '">' + esc(c) + "</button>"; }).join("") + "</div></div>";
    h += '<div class="ws-legend"><span><i class="dot b"></i><b>Калын</b> back vowels (а о у ы)</span><span><i class="dot f"></i><b>Нечкә</b> front vowels (ә ө ү е и)</span>' +
      '<span><i class="dot c"></i><b>Compound</b>: frozen part grey, the changing verb in colour</span><span><sup>?</sup> a form to check with a teacher</span></div>';
    if (w.prac) h += '<p class="meta">Practice: every form is hidden. Say it aloud, then tap to check.</p>';
    h += '<div class="vgrid' + (w.prac ? " practice" : "") + '">' + shown.map(sheetCard).join("") + "</div>";
    return h + '<p class="count">' + shown.length + " of " + all.length + " verbs</p>";
  }

  function newTask(kind) {
    var v = pickVerb(), t = E.TENSES[rnd(E.TENSES.length)][0], ps = personsFor(t), p = ps[rnd(ps.length)], n = Math.random() < 0.3;
    var task = { kind: kind, v: v.id, t: t, p: p, n: n, done: false, got: [] };
    var r = E.form(v, t, p, n);
    if (kind === "build") {
      var tiles = r.parts.map(function (x) { return x[1]; });
      var twin = E.form(Object.assign({}, v, { back: !v.back }), t, p, n).parts.map(function (x) { return x[1]; })
        .filter(function (x) { return tiles.indexOf(x) < 0; });
      if (twin.length) tiles.push(twin[rnd(twin.length)]);
      task.tiles = tiles.sort(function () { return Math.random() - 0.5; });
    }
    if (kind === "spot") {
      var wrong = [Object.assign({}, v, { vstem: v.stem }), Object.assign({}, v, { back: !v.back, pres: v.pres })]
        .map(function (w) { return E.form(w, t, p, n).form; })
        .filter(function (f) { return f && f !== r.form; });
      if (t === "auxfut" && n && (p === 0 || p === 3)) wrong.push(v.stem + (v.back ? "мас" : "мәс") + (p ? (v.back ? "быз" : "без") : (v.back ? "мын" : "мен")));
      if (!wrong.length) return newTask(kind);
      task.opts = [r.form, wrong[rnd(wrong.length)]].sort(function () { return Math.random() - 0.5; });
    }
    if (kind === "fill") { task.p = null; task.answers = {}; }
    return task;
  }
  function taskHead(task) {
    var v = vfind(task.v), t = tname(task.t);
    return '<div class="big" lang="tt"><b>' + esc(v.inf) + "</b> · " + esc(v.en) + "</div><div>" + t[1] + (task.n ? " · <b>negative</b>" : "") +
      (task.p == null ? "" : " · <b>" + E.PERSONS[task.p][0] + "</b> (" + E.PERSONS[task.p][1] + ")") + "</div>";
  }
  function viewDrill(kind) {
    if (!state.task || state.task.kind !== kind) state.task = newTask(kind);
    var task = state.task, v = vfind(task.v), r = task.p == null ? null : E.form(v, task.t, task.p, task.n);
    var h = '<div class="panel card">' + taskHead(task);
    if (kind === "build") {
      h += '<div class="slot" lang="tt">' + (task.got.join("") || "…") + "</div><div>" + task.tiles.map(function (x, i) {
        return '<button class="tile" data-tile="' + i + '"' + (task.used && task.used[i] ? " disabled" : "") + ' lang="tt">' + esc(x) + "</button>";
      }).join("") + "</div>";
      if (task.done) h += feedback(task.ok, r);
      else h += '<div class="row"><button id="tclear">Start again</button></div>';
    } else if (kind === "spot") {
      h += "<p>Which one is right?</p>" + task.opts.map(function (o) {
        var cls = task.done ? (o === r.form ? " good" : o === task.pick ? " bad" : "") : "";
        return '<button class="tile big' + cls + '" data-opt="' + esc(o) + '" lang="tt">' + esc(o) + "</button>";
      }).join(" ");
      if (task.done) h += feedback(task.ok, r, true);
    } else if (kind === "fill") {
      h += '<table class="fill">' + personsFor(task.t).map(function (p) {
        var want = E.form(v, task.t, p, task.n).form, a = task.answers[p] || "";
        var mark = task.done ? (a.trim() === want ? " ✅" : ' ❌ <b lang="tt">' + esc(want) + "</b>") : "";
        return "<tr><th>" + E.PERSONS[p][0] + '</th><td><input data-fill="' + p + '" value="' + esc(a) + '" lang="tt" autocomplete="off"></td><td>' + mark + "</td></tr>";
      }).join("") + "</table>";
      h += task.done ? "" : '<div class="row"><button id="fcheck" class="good">Check</button></div>';
    }
    var s = vscore();
    h += '<div class="row"><button id="tnext">Next ➜</button></div></div>';
    return h + '<p class="meta">' + (s.tries ? (s.right || 0) + " right out of " + s.tries + " tries, all time. No streaks, no rush." : "Take your time.") + "</p>";
  }
  function feedback(ok, r, spot) {
    return '<div class="row">' + (ok ? "✅ Right!" : "❌ Not quite.") + ' <span class="big" lang="tt">' + pieces(r) + "</span> " +
      '<button data-say="' + esc(r.form) + '">🔊</button></div>' + (spot && !ok ? "<p class='meta'>The wrong one breaks a rule: one stem for all endings, or the wrong vowel harmony.</p>" : "");
  }
  function viewWheel() {
    var w = state.wheel || (state.wheel = { v: pickVerb().id, t: "pres", p: 0, n: false, open: false });
    var v = vfind(w.v), r = E.form(v, w.t, w.p, w.n);
    return '<div class="panel card"><p>Spin, say the form out loud, then reveal.</p><div class="wheel">' +
      '<div><small>Verb</small><div class="big" lang="tt">' + esc(v.inf) + "</div><small>" + esc(v.en) + "</small></div>" +
      '<div><small>Tense</small><div class="big">' + tname(w.t)[1] + "</div></div>" +
      '<div><small>Person</small><div class="big">' + E.PERSONS[w.p][0] + "</div><small>" + E.PERSONS[w.p][1] + (w.n ? " · not" : "") + "</small></div></div>" +
      (w.open ? '<div class="slot" lang="tt">' + pieces(r) + ' <button data-say="' + esc(r.form) + '">🔊</button></div>' : "") +
      '<div class="row"><button id="wspin">🎡 Spin</button> <button id="wopen" class="good">Reveal</button></div></div>';
  }
  function viewList() {
    var v = D.verblab || {}, q = (state.q || "").toLowerCase();
    var h = '<input class="search" id="q" placeholder="Search verbs (Tatar or English)" value="' + esc(state.q) + '">';
    var verbs = conj().filter(function (x) { return !q || (x.inf + " " + x.en + " " + x.pres).toLowerCase().indexOf(q) >= 0; });
    h += "<p>" + verbs.length + " verbs</p><div class='grid'>" + verbs.map(function (x) {
      return '<div class="word"><div class="w" lang="tt">' + esc(x.inf) + '</div><div class="beats" lang="tt">' + esc(x.pres) +
        ' <small>(he/she, now)</small></div><div class="en">' + esc(x.en) + "</div>" +
        (x.sc ? '<div class="note">🔑 ' + esc(x.kw || "") + " · " + esc(x.sc) + "</div>" : "") +
        '<button class="play" data-verb="' + x.id + '">📊 Chart</button></div>';
    }).join("") + "</div>";
    if (!q) {
      (v.chains || []).forEach(function (c) {
        h += '<div class="panel"><h4>' + esc(c.title) + "</h4>" + c.steps.map(function (st) {
          return '<div class="big" lang="tt">' + esc(st.tat) + "</div><div>" + esc(st.en) + "</div>";
        }).join("") + "</div>";
      });
      (v.rulesRef || []).concat(v.endingsRef || []).forEach(function (r) {
        h += '<div class="panel"><h4>' + esc(r.title) + "</h4><div>" + esc(r.body) + '</div><div class="big" lang="tt">' + esc(r.ex) + "</div></div>";
      });
    }
    return h;
  }
  function viewVerbs() {
    var m = state.vmode || "sheet";
    var h = '<nav class="modes">' + MODES.map(function (x) {
      return '<button data-vmode="' + x[0] + '" aria-pressed="' + (x[0] === m) + '">' + x[1] + "</button>"; }).join("") + "</nav>";
    return h + (m === "sheet" ? viewSheet() : m === "chart" ? viewChart() : m === "wheel" ? viewWheel() : m === "side" ? viewSide() : m === "list" ? viewList() : viewDrill(m));
  }
  function verbClick(t) {
    var task = state.task;
    if (t.dataset.vmode) { state.vmode = t.dataset.vmode; state.task = null; state.q = ""; return true; }
    if (t.dataset.wst) { var k = t.dataset.wst.split(":"); ws().t[k[0]] = k[1]; return true; }
    if (t.dataset.wscat) { ws().cat = t.dataset.wscat; return true; }
    if (t.id === "wsprac") { ws().prac = !ws().prac; return true; }
    if (t.id === "wsprint") { window.print(); return false; }
    if (t.classList.contains("reveal") && t.closest(".practice") && !t.classList.contains("show")) { t.classList.add("show"); return false; }
    if (t.dataset.verb) { state.verb = t.dataset.verb; state.vmode = "chart"; return true; }
    if (t.dataset.say) { say(t.dataset.say); return false; }
    if (t.id === "tnext") { state.task = null; return true; }
    if (t.id === "tclear") { task.got = []; task.used = {}; return true; }
    if (t.dataset.tile && task && !task.done) {
      var i = +t.dataset.tile; task.used = task.used || {}; task.used[i] = 1; task.got.push(task.tiles[i]);
      var r = E.form(vfind(task.v), task.t, task.p, task.n);
      if (task.got.join("").length >= r.form.length || Object.keys(task.used).length === task.tiles.length) {
        task.done = true; task.ok = task.got.join("") === r.form; vmark(task.ok);
      }
      return true;
    }
    if (t.dataset.opt && task && !task.done) {
      task.pick = t.dataset.opt; task.done = true;
      task.ok = task.pick === E.form(vfind(task.v), task.t, task.p, task.n).form; vmark(task.ok); return true;
    }
    if (t.id === "fcheck" && task) {
      task.done = true; var v = vfind(task.v);
      personsFor(task.t).forEach(function (p) { vmark((task.answers[p] || "").trim() === E.form(v, task.t, p, task.n).form); });
      return true;
    }
    if (t.id === "wspin") { var c = pickVerb(), tt = E.TENSES[rnd(E.TENSES.length)][0], ps = personsFor(tt);
      state.wheel = { v: c.id, t: tt, p: ps[rnd(ps.length)], n: Math.random() < 0.3, open: false }; return true; }
    if (t.id === "wopen") { state.wheel.open = true; return true; }
    return null;
  }

  // ---- Grammar (Tatar Mind): cases, pronouns, days, numbers, comparison, linking words,
  // from the user's own Super Guide and Present-Tense Studio (app/data/tatar/guide.json). ----
  var GMODES = [["cases", "🧭 Cases"], ["casedrill", "✍️ Case drill"], ["pron", "👤 Pronouns"], ["days", "📅 Days"],
                ["nums", "🔢 Numbers"], ["comp", "📈 More / most"], ["conj", "🔗 Linking words"], ["sents", "🧱 Sentences"]];
  function G() { return (D.verblab && D.verblab.guide) || {}; }
  function tbl(head, rows) {
    return '<div class="chart"><table><tr>' + head.map(function (x) { return "<th>" + x + "</th>"; }).join("") + "</tr>" +
      rows.map(function (r) { return "<tr>" + r.map(function (x, i) {
        return "<td" + (i ? ' lang="tt"' : "") + ">" + (x && x.say ? '<button class="cell" data-say="' + esc(x.say) + '">' + esc(x.say) + "</button>" : esc(x)) + "</td>"; }).join("") + "</tr>"; }).join("") +
      "</table></div>";
  }
  function quiz(key, items, ask, answer, hint) {  // type-the-answer card; items fixed per visit
    var q = state.gq && state.gq.key === key ? state.gq : (state.gq = { key: key, i: rnd(items.length), a: "", done: false });
    var it = items[q.i], want = answer(it), ok = q.a.trim().toLowerCase() === want.toLowerCase();
    return '<div class="panel card">' + ask(it) + '<div class="row"><input id="gin" lang="tt" autocomplete="off" value="' + esc(q.a) + '"' + (q.done ? " disabled" : "") + "></div>" +
      (q.done ? '<div class="row">' + (ok ? "✅ Right! " : "❌ It's ") + '<b class="big" lang="tt">' + esc(want) + '</b> <button data-say="' + esc(want) + '">🔊</button></div>' + (hint ? '<p class="meta">' + esc(hint(it)) + "</p>" : "")
              : '<div class="row"><button id="gcheck" class="good">Check</button></div>') +
      '<div class="row"><button id="gnext">Next ➜</button></div></div>';
  }
  function untag(t) { return String(t).replace(/<\/?[ov]>/g, ""); }
  function objs(t) {  // <o>object</o> and <v>verb</v> marks from the sentence data, everything else escaped
    return esc(t).replace(/&lt;o&gt;/g, '<span class="s-obj">').replace(/&lt;v&gt;/g, '<span class="s-verb">').replace(/&lt;\/[ov]&gt;/g, "</span>");
  }
  function swapWho(c1, who, to) { return c1.replace(new RegExp("(^|\\s)" + who + "(?=\\s|$)"), "$1" + to); }
  function sentForm(s, p) {
    var v = conj().filter(function (x) { return x.inf === s.verb; })[0];
    return v ? E.form(v, s.tense, p, !!s.neg).form : s.c2;
  }
  function viewGrammar() {
    var g = G(), m = state.gmode || "cases", h = '<nav class="modes">' + GMODES.map(function (x) {
      return '<button data-gmode="' + x[0] + '" aria-pressed="' + (x[0] === m) + '">' + x[1] + "</button>"; }).join("") + "</nav>";
    if (m === "cases") {
      var cw = state.cw || { w: "китап", loan: false }, C = window.TatarCases;
      h += '<div class="panel"><h4>🎡 Case wheel: type any noun</h4><input id="cword" lang="tt" value="' + esc(cw.w) + '"> ' +
        '<label><input type="checkbox" id="cloan"' + (cw.loan ? " checked" : "") + "> Russian loanword (университет, принтер)</label>";
      if (cw.w.trim()) {
        var w = cw.w.trim(), b = C.isBack(w, cw.loan);
        h += '<p class="meta">' + (b ? "Back" : "Front") + " vowels · ends in a " + C.sound(w) + " sound</p>" +
          tbl(["Case", "Question", "Form"], (g.caseNames || []).map(function (c) {
            var e = C.ending(w, c.key, null, cw.loan);
            return [c.en + " · " + c.tt, c.q, { say: w + e }];
          }));
      }
      h += '<p class="meta">Russian and European loans ending in a consonant take back endings (университетта); words in -ия, -ие and -ль take front (Германиягә, Кремльгә). Arabic loans can break the rule (табипка). Source: Burbiel, <i>Tatar Grammar</i> §62–64.</p></div>';
      h += '<p>Where? <b lang="tt">Кайда?</b> -да/-дә/-та/-тә · From where? <b lang="tt">Кайдан?</b> -дан/-дән/-тан/-тән/-нан/-нән · To where? <b lang="tt">Кая?</b> -га/-гә/-ка/-кә. Back vowels take а, front take ә; after a voiceless sound д→т, г→к; after a nasal -дан→-нан.</p>';
      h += tbl(["English", "Word", "In / at", "From", "To"], (g.caseWords || []).map(function (r) { return [r.en, { say: r.w }, { say: r.loc }, { say: r.abl }, { say: r.dat }]; }));
      h += "<h3>To where? (Кая?)</h3>" + tbl(["", "Word", "To"], (g.dative || []).map(function (r, i) { return [i + 1, { say: r.w }, { say: r.dat }]; }));
      h += "<h3>Quick quiz</h3>" + quiz("case", (g.caseWords || []).reduce(function (a, r) {
        return a.concat([[r, "loc", "in / at (Кайда?)"], [r, "abl", "from (Кайдан?)"], [r, "dat", "to (Кая?)"]]); }, []),
        function (x) { return '<div class="big" lang="tt">' + esc(x[0].w) + "</div><div>" + esc(x[0].en) + " → <b>" + x[2] + "</b></div>"; },
        function (x) { return x[0][x[1]]; });
    } else if (m === "casedrill") {
      var items = (g.caseDrills || []).reduce(function (a, c) { return a.concat(c.items.map(function (it) { return [c, it]; })); }, []);
      h += quiz("casedrill", items, function (x) {
        return "<div><b>" + esc(x[0].name) + '</b> <span lang="tt">(' + esc(x[0].abbr) + ")</span> · " + esc(x[0].end) + '</div><div class="big" lang="tt">' +
          esc(x[1].pre) + "<u>&nbsp;?&nbsp;</u>" + esc(x[1].post) + '</div><div>Use <b lang="tt">' + esc(x[1].cue) + "</b> (" + esc(x[1].g) + ")</div>";
      }, function (x) { return x[1].ans; }, function (x) { return x[1].why; });
    } else if (m === "pron") {
      h += tbl(["Case"].concat(E.PERSONS.map(function (p) { return p[0]; })), (g.pronounCases || []).map(function (r) {
        return [r["case"]].concat(r.forms.map(function (f) { return { say: f }; })); }));
      h += "<h3>Quick quiz</h3>" + quiz("pron", (g.pronounCases || []).slice(1).reduce(function (a, r) {
        return a.concat(r.forms.map(function (f, i) { return [r["case"], i, f]; })); }, []),
        function (x) { return '<div class="big" lang="tt">' + esc(G().pronounCases[0].forms[x[1]]) + "</div><div>→ <b>" + esc(x[0]) + "</b></div>"; },
        function (x) { return x[2]; });
    } else if (m === "days") {
      h += '<p>Five day names are Persian <i>shanbe</i> plus a number; <b lang="tt">җомга</b> (Friday) is Arabic, "the day of gathering". Tap to hear.</p><div class="grid">' +
        (g.days || []).map(function (d) {
          return '<div class="word"><div class="w" lang="tt"><button class="cell" data-say="' + esc(d.tt) + '">' + esc(d.tt) + '</button></div><div class="meta">' + esc(d.lat) + "</div><div class='en'>" + esc(d.en) + "</div>" +
            d.rows.map(function (r) { return '<div lang="tt">' + esc(r) + "</div>"; }).join("") + '<div class="note">🌉 ' + esc(d.bk) + "</div></div>";
        }).join("") + "</div>";
      h += "<h3>Quick quiz</h3>" + quiz("days", g.days || [], function (d) { return "<div class='big'>" + esc(d.en) + "</div><div>in Tatar?</div>"; }, function (d) { return d.tt; });
    } else if (m === "nums") {
      h += tbl(["Number", "Counting", ""], (g.cardinals || []).map(function (r) { return [r.n, { say: r.tt }, ""]; }));
      h += "<h3>Order (first, second…)</h3>" + tbl(["Number", "Order", ""], (g.ordinals || []).map(function (r) { return [r.n, { say: r.tt }, ""]; }));
      h += "<h3>Quick quiz</h3>" + quiz("nums", (g.cardinals || []).map(function (r) { return [r, "c"]; }).concat((g.ordinals || []).map(function (r) { return [r, "o"]; })),
        function (x) { return "<div class='big'>" + x[0].n + (x[1] === "o" ? " · the " + x[0].n + (x[0].n === 1 ? "st" : x[0].n === 2 ? "nd" : x[0].n === 3 ? "rd" : "th") : "") + "</div><div>in Tatar?</div>"; },
        function (x) { return x[0].tt; });
    } else if (m === "comp") {
      h += '<p>More = <b lang="tt">-рак/-рәк</b>; most = <b lang="tt">иң</b> + word. Watch the spelling changes in the table (биек → биегрәк).</p>';
      h += tbl(["English", "Word", "More", "Most"], (g.degrees || []).map(function (r) { return [r.en, { say: r.tt }, { say: r.more }, { say: r.most }]; }));
      h += "<h3>Quick quiz</h3>" + quiz("comp", (g.degrees || []).reduce(function (a, r) { return a.concat([[r, "more"], [r, "most"]]); }, []),
        function (x) { return '<div class="big" lang="tt">' + esc(x[0].tt) + "</div><div>" + esc(x[0].en) + " → <b>" + x[1] + "</b></div>"; },
        function (x) { return x[0][x[1]]; });
    } else if (m === "sents") {
      var SS = g.sentences || [];
      h += '<div class="panel"><h4>Two chunks: build-up, then the verb</h4><p>Tatar puts everything first (when, who, where, <span class="s-obj">what</span>) and lands on the <span class="s-verb">verb</span> at the very end. The verb chunk carries person, tense and yes/no all at once. English puts the verb second and the object after it: same meaning, mirror order.</p></div>';
      h += SS.map(function (s) {
        var full = untag(s.c1) + " " + s.c2;
        return '<div class="sent"><div class="meta">' + esc(s.t) + '</div><div class="row"><span class="chunk1" lang="tt">' + objs(s.c1) +
          '</span> ➜ <span class="chunk2 s-verb" lang="tt">' + esc(s.c2) + '</span> <button data-say="' + esc(full) + '">🔊</button></div>' +
          "<div>" + objs(s.en) + '</div><div class="meta">' + esc(s.lit) + "</div>" + (s.unsure ? '<div class="note">⚠️ ' + esc(s.unsure) + "</div>" : "") + "</div>";
      }).join("");
      // Quiz: the plain verb chunk, or the same sentence with another person (the engine makes the answer).
      var sq = SS.map(function (s) { return [s, s.person]; });
      SS.forEach(function (s) { if (s.who) for (var p = 0; p < 6; p++) if (p !== s.person) sq.push([s, p]); });
      h += "<h3>Quick quiz: say the verb</h3>" + quiz("sents", sq, function (x) {
        var s = x[0], c1 = x[1] === s.person ? s.c1 : swapWho(s.c1, s.who, E.PERSONS[x[1]][0].toLowerCase());
        return '<div class="big" lang="tt">' + objs(c1) + " <u>&nbsp;?&nbsp;</u></div><div>" + (x[1] === s.person ? objs(s.en) :
          "Now with <b lang=\"tt\">" + esc(E.PERSONS[x[1]][0]) + "</b> (" + esc(E.PERSONS[x[1]][1]) + "): " + objs(s.en)) + "</div>";
      }, function (x) { return sentForm(x[0], x[1]); }, function (x) { return x[0].lit; });
    } else if (m === "conj") {
      h += tbl(["", "Tatar", "English"], (g.conjunctions || []).map(function (r, i) { return [i + 1, { say: r.tt }, r.en]; }));
    }
    return h + '<p class="meta">From your own Super Guide and Present-Tense Studio notes.</p>';
  }
  document.addEventListener("change", function (e) {
    if (e.target.id === "cword" || e.target.id === "cloan") {
      state.cw = { w: document.getElementById("cword").value, loan: document.getElementById("cloan").checked }; render();
    }
  });
  function grammarClick(t) {
    if (t.dataset.gmode) { state.gmode = t.dataset.gmode; state.gq = null; return true; }
    if (t.id === "gcheck" && state.gq) { state.gq.a = (document.getElementById("gin") || {}).value || ""; state.gq.done = true;
      return true; }
    if (t.id === "gnext") { state.gq = null; return true; }
    return null;
  }

  // ---- Russian Grammar: tables from Wiktionary (tools/russian_grammar.py), notes hand-kept. ----
  var RGMODES = [["cases", "🧭 Cases"], ["adjs", "🎨 Adjectives"], ["verbs", "🔤 Verbs"], ["aspect", "⇄ Aspect"],
    ["motion", "🚶 Verbs of motion"], ["parts", "🧩 Participles"], ["stress", "◌́ Moving stress"]];
  var RCASE = { nominative: "Nom.", genitive: "Gen.", dative: "Dat.", accusative: "Acc.", instrumental: "Instr.", prepositional: "Prep." };
  function plainRu(s) { return String(s || "").split(" / ")[0].normalize("NFD").replace(/\u0301/g, "").normalize("NFC"); }
  function rsay(s) { return s ? { say: s } : "–"; }
  function rpick(list, key) {
    var cur = state[key] || (list[0] || {}).w;
    return '<p><select id="' + key + '" lang="ru">' + list.map(function (e) {
      return '<option value="' + esc(e.w) + '"' + (e.w === cur ? " selected" : "") + ">" + esc(e.w) + " · " + esc(e.en) + "</option>"; }).join("") +
      "</select></p>";
  }
  function rfind(list, key) { var w = state[key] || (list[0] || {}).w; return list.filter(function (e) { return e.w === w; })[0] || list[0]; }
  function viewRuGrammar() {
    var g = D.rugrammar || {}, n = g.notes || {}, m = state.rgmode || "cases";
    var h = '<nav class="modes">' + RGMODES.map(function (x) {
      return '<button data-rgmode="' + x[0] + '" aria-pressed="' + (x[0] === m) + '">' + x[1] + "</button>"; }).join("") + "</nav>";
    if (!g.nouns) return h + '<div class="panel">No grammar tables yet: run tools/russian_grammar.py.</div>';
    var cases = g.cases || [];
    if (m === "cases") {
      h += tbl(["Case", "Question", "Used for", "Prepositions", "Example"], (n.cases || []).map(function (c) {
        return [c.ru + " · " + c.key, c.q, c.use, c.preps || "–", c.ex + " (" + c.en + ")"]; }));
      var w = rfind(g.nouns, "rgn");
      h += "<h3>Every case of a noun</h3>" + rpick(g.nouns, "rgn") +
        '<p class="meta">' + esc(w.s) + " · " + ({ m: "masculine", f: "feminine", n: "neuter" }[w.g] || "") + (w.anim ? " · animate (accusative = genitive)" : "") + "</p>" +
        tbl(["Case", "Singular", "Plural"], cases.map(function (c, i) { return [RCASE[c], rsay(w.sg[i]), rsay(w.pl[i])]; }));
      var items = [];
      g.nouns.forEach(function (x) { cases.forEach(function (c, i) {
        if (i && x.sg[i]) items.push({ w: x, c: c, f: x.sg[i], num: "singular" });
        if (i && x.pl[i]) items.push({ w: x, c: c, f: x.pl[i], num: "plural" }); }); });
      h += "<h3>Case drill</h3>" + quiz("rucase", items, function (it) {
        return '<p>Put <b class="big" lang="ru">' + esc(it.w.w) + "</b> (" + esc(it.w.en) + ") into the <b>" + it.c + " " + it.num + "</b>.</p>"; },
        function (it) { return plainRu(it.f); }, function (it) { return "With stress: " + it.f; });
    } else if (m === "adjs") {
      var a = rfind(g.adjs, "rga");
      h += rpick(g.adjs, "rga") + tbl(["Case", "Masculine", "Neuter", "Feminine", "Plural"], cases.map(function (c, i) {
        return [RCASE[c], rsay(a.m[i]), rsay(a.n[i]), rsay(a.f[i]), rsay(a.pl[i])]; })) +
        tbl(["Short forms (m, f, n, pl)", "Comparative"], [[a.short.filter(Boolean).join(", ") || "–", a.comp || "–"]]) +
        '<p class="meta">Accusative shown for things; for people and animals the masculine and plural accusative are the same as the genitive.</p>';
    } else if (m === "verbs") {
      var v = rfind(g.verbs, "rgv");
      h += rpick(g.verbs, "rgv") + '<p class="meta">' + esc(v.s) + " · " + esc(v.aspect) + (v.partner ? " ⇄ " + esc(v.partner) : "") + "</p>" +
        tbl(["", v.now_is === "future" ? "Future (perfective)" : "Present"], ["я", "ты", "он / она", "мы", "вы", "они"].map(function (p, i) { return [p, rsay(v.now[i])]; })) +
        tbl(["Past: он", "она", "оно", "они"], [v.past.map(rsay)]) + tbl(["Imperative: ты", "вы"], [v.imp.map(rsay)]);
      var vi = [];
      g.verbs.forEach(function (x) { x.now.forEach(function (f, i) { if (f) vi.push({ v: x, i: i, f: f }); }); });
      h += "<h3>Conjugation drill</h3>" + quiz("ruverb", vi, function (it) {
        return '<p><b lang="ru">' + ["я", "ты", "он / она", "мы", "вы", "они"][it.i] + "</b> + <b class=\"big\" lang=\"ru\">" + esc(it.v.w) + "</b> (" + esc(it.v.en) + ") in the " + it.v.now_is + "?</p>"; },
        function (it) { return plainRu(it.f); }, function (it) { return "With stress: " + it.f; });
    } else if (m === "aspect") {
      h += tbl(["Rule", "Imperfective", "Perfective", "English"], (n.aspect || []).map(function (r) { return [r.rule, { say: r.impf }, { say: r.pf }, r.en]; }));
      var pairs = g.verbs.filter(function (x) { return x.aspect === "impf" && x.partner; });
      h += "<h3>Aspect pairs</h3>" + tbl(["Imperfective", "Perfective", "Meaning"], pairs.map(function (x) { return [rsay(x.s), rsay(x.partner), x.en]; }));
      h += "<h3>Aspect drill</h3>" + quiz("ruaspect", pairs, function (it) {
        return '<p>The perfective partner of <b class="big" lang="ru">' + esc(it.w) + "</b> (" + esc(it.en) + ")?</p>"; },
        function (it) { return plainRu(it.partner); }, function (it) { return "Also: " + it.partner; });
    } else if (m === "motion") {
      var mo = n.motion || {}, byw = {};
      g.verbs.forEach(function (x) { byw[x.w] = x; });
      h += "<p>" + esc(mo.rule || "") + "</p>" + tbl(["One direction", "Round trip / habit", "Meaning", "я (now)", "я (often)"], (mo.pairs || []).map(function (p) {
        return [rsay((byw[p[0]] || {}).s || p[0]), rsay((byw[p[1]] || {}).s || p[1]), p[2], rsay(((byw[p[0]] || {}).now || [])[0]), rsay(((byw[p[1]] || {}).now || [])[0])]; })) +
        tbl(["Example", "English"], (mo.examples || []).map(function (x) { return [{ say: x.ru }, x.en]; })) +
        "<h3>Prefixes</h3><p>" + esc(mo.prefix_rule || "") + "</p>" + tbl(["Prefix", "Meaning", "Examples"], (mo.prefixes || []).map(function (x) { return [x[0], x[1], x[2]]; }));
    } else if (m === "parts") {
      var pv = rfind(g.verbs, "rgv");
      h += tbl(["Participle", "Ending", "Made from", "Example", "English"], (n.participles || []).map(function (x) { return [x.name, x.ru, x.from, { say: x.ex.split(", ")[0] }, x.en]; })) +
        "<h3>The participles of one verb</h3>" + rpick(g.verbs, "rgv") +
        tbl(["Present active", "Past active", "Present passive", "Past passive", "While …", "Having …"],
          [["pres_act", "past_act", "pres_pass", "past_pass", "adv_pres", "adv_past"].map(function (k) { return rsay(pv.part[k]); })]);
    } else if (m === "stress") {
      var mv = g.nouns.filter(function (x) {
        var a = (x.sg[0] || "").indexOf("\u0301"), b = (x.pl[0] || "").split(" / ")[0].indexOf("\u0301");
        return x.sg[0] && x.pl[0] && plainRu(x.sg[0]).length > 2 && a !== b; });
      h += "<p>" + esc(n.stress || "") + "</p><h3>Nouns whose stress moves (" + mv.length + ")</h3>" +
        tbl(["Singular", "Genitive", "Plural", "Genitive plural", "Meaning"], mv.map(function (x) { return [rsay(x.sg[0]), rsay(x.sg[1]), rsay(x.pl[0]), rsay(x.pl[1]), x.en]; }));
      var sv = g.verbs.filter(function (x) { return x.past[0] && x.past[1] && x.past[0].indexOf("\u0301") >= 0 && x.past[1].indexOf("\u0301") >= 0 &&
        x.past[0].length - x.past[0].indexOf("\u0301") !== x.past[1].length - x.past[1].indexOf("\u0301") - 1; });
      h += "<h3>Verbs whose past stress moves (" + sv.length + ")</h3>" + tbl(["он", "она", "оно", "они", "Meaning"], sv.map(function (x) { return x.past.map(rsay).concat([x.en]); }));
    }
    var s = g.source || {};
    return h + '<p class="meta credits">Tables: <a href="' + esc(s.url || "") + '" target="_blank" rel="noopener">' + esc(s.name || "") + "</a> (" + esc(s.licence || "") + "). Notes and examples written for this app.</p>";
  }
  document.addEventListener("change", function (e) {
    if (["rgn", "rga", "rgv"].indexOf(e.target.id) >= 0) { state[e.target.id] = e.target.value; render(); }
  });
  function ruGrammarClick(t) {
    if (t.dataset.rgmode) { state.rgmode = t.dataset.rgmode; state.gq = null; return true; }
    return null;
  }

  // ---- Map: offline outlines (explorer/map.js), this palace's towns and landmarks. ----
  function viewMap(p) {
    var own = (D.places || {})[p.id] || [];
    return '<p class="meta">' + L(p).land + " with its neighbours and rivers. Works offline: no web map tiles. Tap a dot or a name.</p>" +
      '<div id="map"></div><div class="places">' + own.map(function (pl, i) {
        return '<button data-mplace="' + p.id + ":" + i + '"><span lang="' + L(p).code + '">' + esc((pl.icon ? pl.icon + " " : "") + (pl.native || pl.name)) + "</span> · " + esc(pl.name) + "</button>";
      }).join("") + "</div>";
  }

  // Find a word inside its endings (томның = Том + "of"), the same rule as tools/forms.py:
  // every reading up to three endings deep; fewest endings wins, then the longest stem.
  var FORMS = {};
  function findForm(p, word) {
    var tab = (D.endings || {})[p.id], o = (D.open || {})[p.id];
    if (!tab || !o) return null;
    var known = FORMS[p.id];
    if (!known) { known = FORMS[p.id] = {}; o.entries.forEach(function (e) { var k = String(e[0]).toLowerCase(); if (!(k in known)) known[k] = e[1]; }); }
    var w = word.toLowerCase().trim();
    if (!w || w.indexOf(" ") >= 0 || w in known) return null;
    if (tab.irregular[w]) { var ir = tab.irregular[w]; return { stem: ir[0], en: known[ir[0]] || "", chain: [ir[1]] }; }
    var soften = tab.soften || {}, lemma = tab.lemma || [], drop = tab.lemma_drop || [], best = null;
    function entry(stem) {
      var stems = [stem]; if (soften[stem.slice(-1)]) stems.push(stem.slice(0, -1) + soften[stem.slice(-1)]);
      for (var i = 0; i < stems.length; i++) {
        var s = stems[i]; if (s in known) return s;
        var bases = [s]; if (drop.indexOf(s.slice(-1)) >= 0) bases.push(s.slice(0, -1));
        for (var b = 0; b < bases.length; b++) for (var t = 0; t < lemma.length; t++) if ((bases[b] + lemma[t]) in known) return bases[b] + lemma[t];
      }
      return null;
    }
    function go(rest, chain) {
      if (chain.length) {
        var h = entry(rest);
        if (h && (!best || chain.length < best.n || (chain.length === best.n && rest.length > best.len)))
          best = { n: chain.length, len: rest.length, stem: h, chain: chain.slice().reverse() };
      }
      if (chain.length === 3) return;
      tab.endings.forEach(function (e) {
        if (rest.length - e[0].length >= 2 && rest.slice(-e[0].length) === e[0]) go(rest.slice(0, -e[0].length), chain.concat([e[1]]));
      });
    }
    go(w, []);
    return best && { stem: best.stem, en: known[best.stem] || "", chain: best.chain };
  }

  // ---- TV: this palace's channel plus World TV. Links open in VLC or the browser. ----
  // 📖 Dictionary: the palace's own words first, then open entries (SMOL, Wiktionary) and
  // example sentences (Tatoeba), each with its source; credits at the foot.
  // Parallel sentences stay in a local-only pack, never in the public download.
  var usage = {}, compareFilter = "examples", compareQuery = "";
  function useCases() {
    var rows = D.comparisons.concat(Object.values(D.nature));
    var count = Object.keys(usage).length;
    var lower = function (s) { return String(s).toLowerCase().replace(/i\u0307/g, "i").replace(/ё/g, "е"); };
    var q = lower(compareQuery.trim());
    var matched = rows.filter(function (row) {
      if (q) return Object.values(row).some(function (v) { return lower(v).includes(q); }) ||
        (usage[row.english] && lower(usage[row.english].cue).includes(q));
      if (compareFilter === "new") return D.comparisons.includes(row);
      return compareFilter !== "examples" || !count || usage[row.english];
    });
    function filter(key, label) {
      return '<button class="pill" data-compare="' + key + '" aria-pressed="' + (!q && compareFilter === key) + '">' + label + '</button>';
    }
    var h = '<p>Compare the same meaning in four Minds. Press a headword to hear it. Highlighted forms show how the word appears in context.</p>' +
      '<input class="search" id="compare-query" aria-label="Search all four languages or English" placeholder="Search all four languages or English" value="' + esc(compareQuery) + '">' +
      '<div class="row">' + (count ? filter("examples", "In context · " + count) : "") +
      filter("new", "Dictionary finds · " + D.comparisons.length) + filter("all", "All · " + rows.length) + '</div>';
    if (!count) h += '<p class="meta">Full FLORES+ examples are available with the local usage pack. The vocabulary comparisons work offline without it.</p>';
    if (!matched.length) return h + '<p>No matching words. Try the dictionary spelling.</p>';
    matched.forEach(function (row) {
      var example = usage[row.english];
      h += '<section class="panel usage-case"><h3>' + esc(row.english) + '</h3>';
      if (example) h += '<p class="usage-cue">' + esc(example.cue) + '</p>';
      h += '<div class="usage-grid">' + D.palaces.map(function (p) {
        var term = row[p.id], clip = D.clips[p.id][term];
        var body = '<div class="usage-language"><small>' + esc(lname(p)) + '</small><button lang="' + L(p).code + '" ' +
          (clip ? 'data-pgclip="' + p.id + '|' + clip + '"' : 'disabled') + '>' + esc(term) + ' ▶</button>';
        if (example) {
          var sentence = example.texts[p.id], form = example.forms[p.id];
          body += '<p lang="' + L(p).code + '">' + sentence.split(form).map(esc).join("<mark>" + esc(form) + "</mark>") + '</p>';
        }
        return body + '</div>';
      }).join("") + '</div>';
      if (example) {
        h += '<p>' + esc(example.english) + '</p><small><a href="https://huggingface.co/datasets/openlanguagedata/flores_plus" target="_blank" rel="noopener">FLORES+</a> · ' +
          esc(example.id) + ' · <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a> · highlighting added' +
          (/^https:\/\//.test(example.url) ? ' · <a href="' + esc(example.url) + '" target="_blank" rel="noopener">Original context</a>' : '') + '</small>';
      }
      h += '</section>';
    });
    return h;
  }

  // ▶ Play this page (an occasion group): each sentence's clip in turn, the browser voice where none.
  // The same button stops it; so does leaving the page or tapping another sentence.
  var pageRun = null;
  function stopPage() {
    var b = document.getElementById("dplayall");
    pageRun = null;
    if (b) b.textContent = "▶ Play this page";
    [].forEach.call(document.querySelectorAll(".drow.now"), function (r) { r.classList.remove("now"); });
  }
  function playPage() {
    if (pageRun) { stopPage(); hush(); return; }
    var p = palace(), map = (D.clips || {})[p.id] || {}, run = pageRun = {};
    var cells = [].slice.call(document.querySelectorAll(".drow [data-say]")), lines = cells.map(function (b) { return b.dataset.say; });
    document.getElementById("dplayall").textContent = "⏹ Stop";
    (function next(i) {
      if (pageRun !== run) return;
      if (i >= lines.length || !document.contains(cells[i])) { stopPage(); return; }
      [].forEach.call(document.querySelectorAll(".drow.now"), function (r) { r.classList.remove("now"); });
      var row = cells[i].closest(".drow"); row.classList.add("now"); row.scrollIntoView({ block: "nearest" });
      var k = map[tidy(lines[i])];
      if (k) play(p, k, function () { setTimeout(function () { next(i + 1); }, 600); });
      else if (window.speechSynthesis) {
        var u = new SpeechSynthesisUtterance(lines[i]); u.lang = L(p).voice; u.rate = settings().rate;
        u.onend = function () { setTimeout(function () { next(i + 1); }, 600); };
        speechSynthesis.speak(u);
      } else next(i + 1);
    })(0);
  }
  function viewDict(p) {
    var o = (D.open || {})[p.id] || { entries: [], sentences: [], sources: {} };
    var q = (state.dq || "").trim().toLowerCase();
    function hit(a, b) { return String(a).toLowerCase().indexOf(q) >= 0 || String(b).toLowerCase().indexOf(q) >= 0; }
    var S = state.tab === "sents"; // 💬 Example Sentences room; otherwise 🔊 Audio Dictionary
    var seen = {}, own = (q || p.id === "russian") && !S ? allWords(p).filter(function (w) {
      if (seen[w.w] || !hit(w.w, w.en)) return false; seen[w.w] = 1; return true; }) : [];
    var ent = S ? [] : q ? o.entries.filter(function (e) { return hit(e[0], e[1]); }) : o.entries.slice(0, 30);
    if (q) {  // the word itself first, then words that start with it, then the rest
      var rank = function (e) { var w = String(e[0]).toLowerCase(); return w === q ? 0 : w.indexOf(q) === 0 ? 1 : w.indexOf(q) >= 0 ? 2 : 3; };
      ent = ent.map(function (e, i) { return [rank(e), i, e]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });
    }
    var occ = S && state.docc && (o.occasions || {})[state.docc] ? o.occasions[state.docc] : null;
    var pool = occ ? occ.map(function (i) { return o.sentences[i]; }) : o.sentences;
    var sen = !S ? [] : q ? pool.filter(function (x) { return hit(x[0], x[1]); }) : pool;
    var PER = 75, pages = Math.max(1, Math.ceil(sen.length / PER)), pg = Math.min(state.dpage || 0, pages - 1);
    function src(k) { var s = o.sources[k]; return s ? s.name : k; }
    var h = '<input class="search" id="dq" placeholder="Search ' + esc(p.name) + ' or English" value="' + esc(state.dq || "") + '">';
    h += '<p class="meta">' + (S ? o.sentences.length.toLocaleString() + " example sentences · " + PER + " a page · type to search, or flip with ← →" :
      (p.id === "russian" ? allWords(p).length + " recorded palace words · " : "") + o.entries.length.toLocaleString() + " open dictionary entries" + (q ? "" : " · type to search") +
      (o.sentences.length ? ' · <button class="pill" data-tab="sents">💬 ' + o.sentences.length.toLocaleString() + " example sentences</button>" : "")) + "</p>";
    if (S && o.occasions) h += '<div class="row occasions">' + '<button class="pill" data-docc=""' + ' aria-pressed="' + !state.docc + '">All</button> ' +
      (D.occasionNames || []).filter(function (x) { return o.occasions[x[0]]; }).map(function (x) {
        var k = x[0];
        return '<button class="pill" data-docc="' + k + '" aria-pressed="' + (state.docc === k) + '">' + esc(x[1]) + " · " + o.occasions[k].length.toLocaleString() + "</button>";
      }).join(" ") + "</div>" + '<p class="meta">' + (state.docc ? "Sorted by words in the English line, so a few may sit in an odd group. " : "") + '<button class="btn" id="dplayall">▶ Play this page</button></p>';
    if (!o.entries.length && !o.sentences.length) h += '<div class="panel">No open entries yet for this palace. They are added on the laptop with tools/import_open.py.</div>';
    var form = q && !S && !ent.some(function (e) { return String(e[0]).toLowerCase() === q; }) ? findForm(p, q) : null;
    if (form) h += '<div class="panel"><b>' + esc(state.dq.trim()) + '</b> = <button class="cell" data-say="' + esc(form.stem) + '">' + esc(form.stem) + "</button>" +
      ' <span class="en">' + esc(form.en) + "</span> + " + form.chain.map(function (c) { return '<span class="chip">' + esc(c) + "</span>"; }).join(" + ") +
      '<div class="meta">Found inside its endings (a guess from the common endings, app/data/shared/endings.json).</div></div>';
    if (own.length) h += "<h3>In your palace</h3>" + own.slice(0, p.id === "russian" ? own.length : 30).map(function (w) {
      return '<div class="drow"><button class="cell" data-say="' + esc(w.w) + '" lang="' + L(p).code + '">' + esc(w.w) + '</button> <span class="en">' + esc(w.en) + "</span></div>";
    }).join("");
    if (ent.length) h += "<h3>Dictionary</h3>" + ent.slice(0, 80).map(function (e) {
      return '<div class="drow"><button class="cell" data-say="' + esc(e[0]) + '">' + esc(e[0]) + '</button> <span class="en">' + esc(e[1]) + "</span>" +
        (e[2] ? ' <span class="meta">' + esc(e[2]) + "</span>" : "") +
        (e[3] === "mine" ? ' <span class="chip">✍️ yours · ' + esc(e[4]) + "</span>" : e[3] === "twin" ? ' <span class="chip twin" title="Meaning borrowed from the ' + L(p).twin + ' twin; not checked yet">via ' +
          L(p).twin + " twin " + esc(e[4]) + "</span>" : ' <span class="chip">' + esc(src(e[3])) + "</span>") + "</div>";
    }).join("") + (ent.length > 80 ? '<p class="meta">' + (ent.length - 80) + " more: type more letters.</p>" : "");
    state.dpages = pages;
    function pager() {
      function b(to, label, on, tip) { return '<button class="pill" data-dpage="' + to + '"' + (on ? "" : " disabled") + ' title="' + tip + '">' + label + "</button>"; }
      return pages < 2 ? "" : '<p class="meta pager">' + b(0, "⏮", pg, "First page") + " " + b(Math.max(0, pg - 1), "‹ Back", pg, "Back (← key)") +
        ' Page <input class="pgbox" type="number" min="1" max="' + pages + '" value="' + (pg + 1) + '" aria-label="Page number"> of ' + pages +
        " · sentences " + (pg * PER + 1) + "–" + Math.min(sen.length, (pg + 1) * PER) + " of " + sen.length.toLocaleString() + " " +
        b(Math.min(pages - 1, pg + 1), "Next ›", pg < pages - 1, "Next (→ key)") + " " + b(pages - 1, "⏭", pg < pages - 1, "Last page") + " " +
        b(Math.floor(Math.random() * pages), "🎲", true, "A random page") + "</p>";
    }
    if (sen.length) h += pager() + sen.slice(pg * PER, (pg + 1) * PER).map(function (x) {
      return '<div class="drow"><button class="cell" data-say="' + esc(x[0]) + '">' + esc(x[0]) + '</button><div class="en">' + esc(x[1]) +
        (x[2] ? ' <a href="' + esc(x[2]) + '" target="_blank" rel="noopener" class="meta">' + esc(src(x[3])) + "</a>" : ' <span class="meta">' + esc(src(x[3])) + "</span>") + "</div>" +
        (x[3] === "text" ? '<div class="meta">📚 ' + esc(x[4]) + "</div>" : x[4] ? '<div class="meta">' + L(p).twin + ' twin: <span lang="' + L(p).twinCode + '">' + esc(x[4]) + "</span></div>" : "") + "</div>";
    }).join("") + (sen.length ? pager() : "");
    if (q && !own.length && !ent.length && !sen.length) h += '<p class="meta">Nothing found for “' + esc(state.dq) + "”.</p>";
    var cred = Object.keys(o.sources).map(function (k) { var s = o.sources[k];
      return '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.name) + "</a> (" + esc(s.licence) + ")"; });
    if (cred.length) h += '<p class="meta credits">Open sources: ' + cred.join(" · ") + ". Meanings from open sources are not yet checked; trust your teacher and your palace first.</p>";
    return h;
  }

  function viewTv(p) {
    var t = D.tv || {}, own = t[p.id] || [], world = t.world || [];
    function card(c) {
      return '<div class="word"><div class="en big">' + esc(c.name) + "</div>" +
        '<div class="meta">' + esc([c.group, c.lang].filter(Boolean).join(" · ")) + "</div>" +
        (c.description ? "<div>" + esc(c.description) + "</div>" : "") +
        '<div class="note">' + esc(c.status) + "</div>" +
        (c.stream ? '<a class="btn" href="' + esc(c.stream) + '" target="_blank" rel="noopener">▶ Stream link</a> ' : "") +
        (c.site ? '<a class="btn" href="' + esc(c.site) + '" target="_blank" rel="noopener">🌐 Website</a>' : "") + "</div>";
    }
    var h = '<div class="panel">Most streams open in VLC (copy the link: Media › Open Network Stream). ' +
      "Live subtitles for Bashkir, Tatar and Russian run on the laptop: tools/live_subs.</div>";
    h += "<h3>" + esc(L(p).mind) + '</h3>' + (own.length ? '<div class="grid">' + own.map(card).join("") + "</div>" : '<p class="meta">No ' + esc(L(p).mind) + " channels in the list yet. World TV is below.</p>");
    var groups = [];
    world.forEach(function (c) { if (groups.indexOf(c.group) < 0) groups.push(c.group); });
    groups.forEach(function (g) {
      var cs = world.filter(function (c) { return c.group === g; });
      h += "<details><summary>" + esc(g) + " (" + cs.length + ")</summary><div class='grid'>" + cs.map(card).join("") + "</div></details>";
    });
    return h;
  }

  // ---- 🦅 Perches (small places, once called pook): every small real place in this palace, wing by wing ----
  // ---- 🦅 Perches: a finder over every seven-picture place of the palace, and a zoom-in walk through one.
  // Three kinds: real places with facts (pook), the illustrated walks, and stations with seven pictures. ----
  var PFKEY = "bashtat-perch-v1", PFZ = ["eagle", "gate", "path", "heart", "close", "listen", "lookout"];
  var PFZN = { eagle: "🦅 Eagle's eye", gate: "🚪 Gate", path: "🛤️ Path", heart: "❤️ Heart", close: "✋ Close-up", listen: "👂 Listen", lookout: "🔭 Lookout" };
  var PFT = [["all", "All"], ["place", "🏛️ Real places"], ["walk", "🌲 Illustrated walks"], ["station", "🏮 Stations"], ["own", "✍️ Yours"]];
  function pfStore() { try { return JSON.parse(localStorage.getItem(PFKEY) || "{}"); } catch (e) { return {}; } }
  function pfSave(o) { try { localStorage.setItem(PFKEY, JSON.stringify(o)); } catch (e) { /* private mode */ } }
  var perchIx = {};
  function perchBase(p) {
    if (perchIx[p.id]) return perchIx[p.id];
    var out = [], clips = (D.clips || {})[p.id] || {}, art = D.palaces.find(function (x) { return x.id === "russian"; });
    p.wings.forEach(function (w) {
      (w.pook || []).forEach(function (x) {
        if (w.illustrated) out.push({ key: "walk-" + w.id + "-" + x.id, type: "walk", name: x.name, en: w.name, kind: "walk", wing: w, x: x, rooms: x.rooms.map(function (r) {
          return { zoom: r.zoom, pal: art, pic: r.id, scene: r.prompt, words: r.words.map(function (en) { var t = D.nature[en][p.id]; return { w: t, en: en, clip: clips[t] }; }), lines: [] }; }) });
        else out.push({ key: "place-" + x.id, type: "place", name: x.name, en: x.en, kind: x.kind || "place", wing: w, x: x, rooms: x.rooms.map(function (r) {
          return { zoom: r.zoom, pal: p, pic: "pk-" + x.id + "-" + (r.pic || String(r.room_en || r.room).toLowerCase()), title: r.room, scene: [r.imago, r.statue, r.action].filter(Boolean).join(" · "),
            words: r.words_en && r.words_en.length ? r.words_en : [{ w: r.word, en: r.en, clip: r.clip }],
            lines: r.sentences && r.sentences.length ? r.sentences : r.sentence ? [{ t: r.sentence, en: r.sentence_en }] : [] }; }) });
      });
      w.stations.forEach(function (s) { if (!s.rooms || !s.rooms.length) return;
        var by = {}; (s.words || []).concat(s.more || []).forEach(function (x) { if (!by[x.w]) by[x.w] = x; });
        out.push({ key: "station-" + s.id, type: "station", name: s.title, en: w.name.split(" – ")[0], kind: "station", wing: w, st: s, rooms: s.rooms.map(function (r) {
          return { zoom: r.zoom, pal: p, pic: s.id + "-" + r.zoom, scene: "", words: r.words.map(function (t) { return by[t] || { w: t, en: "", clip: clips[t] }; }), lines: [] }; }) });
      });
    });
    out.forEach(function (o) { o.hay = (o.name + " " + o.en + " " + o.kind + " " + o.wing.name).toLowerCase(); });
    return perchIx[p.id] = out;
  }

  // ---- ✍️ Your own Perch: kept in this browser only (localStorage), in the same shape as the others. ----
  var OWNKEY = "bashtat-own-perch-v1", ownIx = {}, OWNW = { name: "✍️ Your own" };
  function ownStore() { try { var o = JSON.parse(localStorage.getItem(OWNKEY) || "{}"); return o && typeof o === "object" ? o : {}; } catch (e) { return {}; } }
  function ownSave(o) { ownIx = {}; try { localStorage.setItem(OWNKEY, JSON.stringify(o)); return true; } catch (e) { return false; } }
  function ownList(pid) { var a = ownStore()[pid]; return Array.isArray(a) ? a : []; }
  // Every word of this Mind that has an English meaning, with the first picture it is seen in.
  var ownWix = {};
  function ownWords(p) {
    if (ownWix[p.id]) return ownWix[p.id];
    var M = {}, clips = (D.clips || {})[p.id] || {};
    perchBase(p).forEach(function (o) { o.rooms.forEach(function (r) { r.words.forEach(function (x) { var k = String(x.w).toLowerCase(); if (x.en && !M[k]) M[k] = { w: x.w, en: x.en, clip: x.clip || clips[x.w], pal: r.pal, pic: r.pic }; }); }); });
    allWords(p).forEach(function (x) { var k = x.w.toLowerCase(); if (!M[k]) M[k] = { w: x.w, en: x.en, clip: x.clip }; });
    return ownWix[p.id] = M;
  }
  function ownPerches(p) {
    if (ownIx[p.id]) return ownIx[p.id];
    var W = ownWords(p);
    return ownIx[p.id] = ownList(p.id).map(function (o) {
      var rooms = (o.rooms || []).map(function (r, i) {
        var ws = (r.words || []).map(function (w) { return W[String(w).toLowerCase()] || { w: String(w), en: "" }; }), seen = ws.filter(function (x) { return x.pic; })[0];
        return { zoom: PFZ[i], pal: seen && seen.pal, pic: seen && seen.pic, img: /^data:image\/jpeg;base64,/.test(r.img || "") ? r.img : "", title: "", scene: r.scene || "", words: ws, lines: [] };
      }).filter(function (r) { return r.scene || r.words.length || r.img; });
      return { key: "own-" + o.id, type: "own", name: o.name, en: "Only on this device", kind: "own", wing: OWNW, rooms: rooms, own: o.id, hay: (o.name + " own").toLowerCase() };
    }).filter(function (o) { return o.rooms.length; });
  }
  function perches(p) { var own = ownPerches(p); return own.length ? own.concat(perchBase(p)) : perchBase(p); }
  function roomPic(r) {
    if (r.img) return '<span class="picbox"><img class="pic" alt="" src="' + esc(r.img) + '"></span>';
    return r.pic ? picture(r.pal, r.pic) : '<span class="ownblank">' + (PFZN[r.zoom] || "✍️").split(" ")[0] + "</span>";
  }
  function viewOwn(p) {
    var O = pf().own, code = L(p).code, W = ownWords(p);
    var h = '<div class="crumbs"><button class="linkish" data-pf="close">🦅 All Perches</button> › ✍️ Your own</div><div class="panel"><p class="meta">Pick a place you know by heart: your street, a classroom, a kitchen. Walk through it in your mind and leave a word in each spot. It stays in this browser; nothing is sent anywhere.</p>' +
      '<label class="ownroom">Name of the place <input data-own="name" maxlength="80" value="' + esc(O.name) + '" placeholder="My grandmother\'s kitchen"></label></div>' +
      '<datalist id="ownwords">' + Object.keys(W).map(function (k) { return '<option value="' + esc(W[k].w) + '">' + esc(W[k].en) + "</option>"; }).join("") + "</datalist>";
    h += PFZ.map(function (z, i) {
      var r = O.rooms[i];
      return '<div class="panel ownroom"><h4>' + PFZN[z] + '</h4><label>What do you see? <input data-own="scene|' + i + '" maxlength="200" value="' + esc(r.scene) + '" placeholder="' + esc(OWNHINT[i]) + '"></label><div class="ownws">' + [0, 1].map(function (n) {
        var x = W[String(r.words[n] || "").toLowerCase()];
        return '<label>Word ' + (n + 1) + ' <input list="ownwords" lang="' + code + '" data-own="word|' + i + "|" + n + '" maxlength="60" autocomplete="off" autocapitalize="off" spellcheck="false" value="' + esc(r.words[n] || "") + '" placeholder="Type it, or its English"><small data-ownen="' + i + "|" + n + '">' + (x ? esc(x.en) + (x.clip ? " · ▶ recorded" : "") : "") + "</small></label>"; }).join("") + "</div>" +
        '<div class="row"><label class="btn">📷 ' + (r.img ? "Another photo" : "Add a photo") + ' <input type="file" accept="image/*" data-ownimg="' + i + '" hidden></label>' + (r.img ? ' <img class="ownthumb" alt="Your photo" src="' + esc(r.img) + '"> <button class="btn" data-pf="ownnoimg|' + i + '">Take it out</button>' : "") + "</div></div>"; }).join("");
    return h + (O.msg ? '<p class="note" role="status">' + esc(O.msg) + "</p>" : "") + '<div class="row"><button class="btn good" data-pf="ownsave">🏮 Save my Perch</button> <button class="btn" data-pf="close">Leave without saving</button></div>';
  }
  var OWNHINT = ["The whole place from above", "The door, the first thing you touch", "The way in", "The middle, where people sit", "One small thing in your hand", "What do you hear?", "The view when you turn round"];
  function ownEdit(p, id) {
    var o = ownList(p.id).filter(function (x) { return x.id === id; })[0] || { id: "", name: "", rooms: [] };
    pf().own = { pal: p.id, id: o.id, name: o.name, rooms: PFZ.map(function (_, i) { var r = (o.rooms || [])[i] || {}; return { scene: r.scene || "", words: (r.words || []).slice(0, 2), img: r.img || "" }; }) };
  }
  // An English word typed in a word box becomes the word of this Mind.
  function ownWord(p, t) {
    t = tidy(t); var W = ownWords(p), k = t.toLowerCase(); if (!t || W[k]) return t && W[k].w || "";
    var ks = Object.keys(W), hit = ks.filter(function (x) { return W[x].en.toLowerCase() === k; })[0] || ks.filter(function (x) { return W[x].en.toLowerCase().split(/[,;\/(]\s*/).some(function (e) { return e.trim() === k; }); })[0];
    return hit ? W[hit].w : t;
  }
  function ownKeep(p) {
    var O = pf().own, S = ownStore(), a = ownList(p.id).slice();
    var rec = { id: O.id || String(Date.now()), name: tidy(O.name), rooms: O.rooms.map(function (r) { return { scene: r.scene.trim(), words: r.words.map(function (w) { return ownWord(p, w || ""); }).filter(Boolean), img: r.img }; }) };
    if (!rec.name) { O.msg = "Give the place a name first."; return; }
    if (!rec.rooms.some(function (r) { return r.scene || r.words.length || r.img; })) { O.msg = "Leave a word, a line or a photo in at least one spot."; return; }
    var at = a.map(function (x) { return x.id; }).indexOf(rec.id); if (at < 0) a.unshift(rec); else a[at] = rec;
    S[p.id] = a;
    if (!ownSave(S)) { O.msg = "This browser has no room left. Take out a photo and save again."; return; }
    pf().own = null; pf().open = "own-" + rec.id; pf().room = 0; pf().done = false;
  }
  document.addEventListener("input", function (e) {
    var k = e.target.dataset && e.target.dataset.own, O = pf().own; if (!k || !O) return;
    var a = k.split("|"), v = e.target.value;
    if (a[0] === "name") O.name = v; else if (a[0] === "scene") O.rooms[+a[1]].scene = v;
    else { O.rooms[+a[1]].words[+a[2]] = v; var x = ownWords(palace())[ownWord(palace(), v).toLowerCase()], el = document.querySelector('[data-ownen="' + a[1] + "|" + a[2] + '"]');
      el.textContent = x ? x.w + " · " + x.en + (x.clip ? " · ▶ recorded" : "") : v.trim() ? "Not in this palace yet: kept as you typed it" : ""; }
  });
  document.addEventListener("change", function (e) {
    var i = e.target.dataset && e.target.dataset.ownimg, f = e.target.files && e.target.files[0], O = pf().own; if (i == null || !f || !O) return;
    var url = URL.createObjectURL(f), im = new Image();
    im.onload = function () {  // small and stripped of its place and date
      var s = Math.min(1, 640 / Math.max(im.width, im.height)), c = document.createElement("canvas"); c.width = Math.round(im.width * s); c.height = Math.round(im.height * s);
      c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); O.rooms[+i].img = c.toDataURL("image/jpeg", 0.75); O.msg = ""; URL.revokeObjectURL(url); render(); };
    im.onerror = function () { O.msg = "That file could not be opened as a picture."; URL.revokeObjectURL(url); render(); };
    im.src = url;
  });

  // ---- 🍂 Season filter: a room belongs to a season by the words it teaches, or its Perch by its feast (shared/seasons.json). ----
  var seaIx = {};
  function seasons() { return (D.rooms || {}).seasons || []; }
  function season(id) { return seasons().filter(function (s) { return s.id === id; })[0]; }
  function seaNow() { var m = new Date().getMonth() + 1; return (seasons().filter(function (s) { return s.months.indexOf(m) >= 0; })[0] || {}).id; }
  function seaRooms(o, id) {
    var k = o.type === "own" ? "" : o.key + "|" + id + "|" + state.palace; if (k && seaIx[k]) return seaIx[k];
    var S = season(id), hit = [];
    o.rooms.forEach(function (r, i) { r.words.forEach(function (x) { if (S.words.indexOf(String(x.en || "").toLowerCase().split(/[,;(]/)[0].trim()) >= 0) hit.push({ i: i, x: x, k: 0 }); }); });
    if (k) seaIx[k] = hit;
    return hit;
  }
  function seaWhy(o, id) { return (season(id).perches.filter(function (x) { return x[0] === o.key; })[0] || [])[1] || ""; }

  // ---- 📍 Perch map and Near me: every Mind's Perches that stand somewhere real (shared/perch_pins.json). ----
  function pinOf(o) {
    var x = o.x || {}, q = ((D.rooms || {}).pins || {}).pins || {};
    return x.lat != null ? [x.lat, x.lon] : o.type === "station" || o.type === "own" ? null : q[x.id] || null;
  }
  function pinned() {  // a shared walk counts once, in the Mind you are in
    var out = [], seen = {}, order = D.palaces.slice().sort(function (a, b) { return (b.id === state.palace) - (a.id === state.palace); });
    order.forEach(function (q) { perchBase(q).forEach(function (o) { var at = pinOf(o); if (at && !seen[o.key]) { seen[o.key] = 1; out.push({ p: q, o: o, at: at }); } }); });
    return out;
  }
  var PINC = { bashkir: "#1f7a4d", tatar: "#b0372b", turkish: "#b8325a", russian: "#2f5d9b" };
  function pinLine(x) { return '<button class="pinline" data-pf="fly|' + x.p.id + "|" + esc(x.o.key) + '"><b lang="' + (x.o.type === "walk" ? "en" : LANGS[x.p.id].code) + '">' + esc(x.o.name) + "</b><small>" + esc(x.o.type === "walk" ? "Illustrated walk, four languages" : lname(x.p) + " · " + x.o.en) + (x.at[2] ? " · set in " + esc(x.at[2]) : "") + "</small></button>"; }
  function pinGroups() {
    var by = {}, out = [];
    pinned().forEach(function (x) { var k = x.at[0].toFixed(3) + "," + x.at[1].toFixed(3); if (!by[k]) out.push(by[k] = { at: x.at, xs: [] }); by[k].xs.push(x); });
    return out;
  }
  function viewPMap(p) {
    var n = pinned().length;
    return '<div class="crumbs"><button class="linkish" data-pf="close">🦅 All Perches</button> › 🗺️ Perch map</div><p class="meta">' + n + " Perches of all four Minds stand somewhere real. Tap a dot, then its name. The map works without internet.</p>" +
      '<div id="perchmap" class="perchmap"></div><p class="pinkey">' + D.palaces.filter(function (q) { return q.id !== "russian"; }).map(function (q) { return '<span><i style="background:' + PINC[q.id] + '"></i>' + esc(lname(q)) + "</span>"; }).join("") + '<span><i style="background:' + PINC.russian + '"></i>Illustrated walks</span></p><button class="btn" data-pf="near">🧭 Near a town</button>';
  }
  function drawPMap() {
    var el = document.getElementById("perchmap"); if (!el || !window.BashTatMap || !window.BashTatMap.drawAtlas) return;
    window.BashTatMap.drawAtlas(el, { pins: pinGroups().map(function (g) {
      var x = g.xs[0]; return { lat: g.at[0], lon: g.at[1], big: g.xs.length > 1, label: g.xs.length > 1 ? (g.at[2] || x.o.name) + " · " + g.xs.length : x.o.name, color: x.o.type === "walk" ? PINC.russian : PINC[x.p.id], html: g.xs.map(pinLine).join("") }; }) });
  }
  function kmFar(a, b) {
    var r = Math.PI / 180, s = Math.pow(Math.sin((a[0] - b[0]) * r / 2), 2) + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.pow(Math.sin((a[1] - b[1]) * r / 2), 2);
    return 12742 * Math.asin(Math.sqrt(s));
  }
  function wayTo(a, b) {
    var r = Math.PI / 180, y = Math.sin((b[1] - a[1]) * r) * Math.cos(b[0] * r), x = Math.cos(a[0] * r) * Math.sin(b[0] * r) - Math.sin(a[0] * r) * Math.cos(b[0] * r) * Math.cos((b[1] - a[1]) * r);
    return ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][Math.round(((Math.atan2(y, x) / r + 360) % 360) / 45) % 8];
  }
  function viewNear() {
    var T = (((D.rooms || {}).pins || {}).towns || []), F = pf(), i = Math.min(T.length - 1, F.town || 0), at = [T[i][1], T[i][2]];
    var L1 = pinned().map(function (x) { return { x: x, km: kmFar(at, x.at) }; }).sort(function (a, b) { return a.km - b.km; });
    return '<div class="crumbs"><button class="linkish" data-pf="close">🦅 All Perches</button> › 🧭 Near a town</div><div class="triopick"><label for="pftown">I am in</label> <select id="pftown">' + T.map(function (t, n) { return '<option value="' + n + '"' + (n === i ? " selected" : "") + ">" + esc(t[0]) + "</option>"; }).join("") + "</select></div>" +
      '<p class="meta">Straight-line distances. Your own position is never asked for.</p><div class="nearlist">' + L1.slice(0, F.nearN || 12).map(function (y) {
        return '<div><span class="nearkm">' + (y.km < 3 ? "here" : Math.round(y.km).toLocaleString() + " km " + wayTo(at, y.x.at)) + "</span>" + pinLine(y.x) + "</div>"; }).join("") + "</div>" +
      (L1.length > (F.nearN || 12) ? '<button class="btn" data-pf="nearmore">Show more</button> ' : "") + '<button class="btn" data-pf="map">🗺️ Show the map</button>';
  }
  document.addEventListener("change", function (e) { if (e.target.id === "pftown") { pf().town = +e.target.value; pf().nearN = 12; render(); } });

  // ---- 🥾 Walk-through mode: Perches joined into one road (app/data/shared/perch_routes.json). ----
  function wkRoutes(p) { return ((D.rooms || {}).routes || []).filter(function (r) { return r.minds.indexOf(p.id) >= 0; }); }
  function wkSteps(p, r, full) {
    var out = []; r.stops.forEach(function (s, n) {
      var q = s[2] ? D.palaces.filter(function (z) { return z.id === s[2]; })[0] : p, o = pfFind(q, s[0]); if (!o) return;
      o.rooms.forEach(function (z, i) { if (full || ["gate", "heart", "lookout"].indexOf(z.zoom) >= 0) out.push({ p: q, bend: s[3], o: o, i: i, stop: n, say: s[1], first: !out.length || out[out.length - 1].stop !== n }); }); });
    return out;
  }
  function wkMenu(p) {
    return '<div class="crumbs"><button class="linkish" data-pf="close">🦅 All Perches</button> › 🥾 Walk-through</div><p class="meta">Several Perches joined into one road, seen through your own eyes. Step on when you have heard the words, or let it walk for you.</p>' +
      '<div class="pfgrid">' + wkRoutes(p).map(function (r) {
        var S = wkSteps(p, r, false), z = S[0].o.rooms[S[0].i];
        return '<div class="pfcard wkcard">' + roomPic(z).replace(/<button[^]*?<\/button>/, "") + "<b>" + r.icon + " " + esc(r.name) + "</b><small>" + r.stops.length + " places, " + esc(r.how) + '</small><span class="row"><button class="btn good" data-pf="wkgo|' + r.id + '|0">' + S.length + ' steps</button> <button class="btn" data-pf="wkgo|' + r.id + '|1">Every picture · ' + wkSteps(p, r, true).length + "</button></span></div>"; }).join("") + "</div>";
  }
  function viewWk(p) {
    var K = pf().wk;
    if (!K.id) return wkMenu(p);
    var r = wkRoutes(p).filter(function (x) { return x.id === K.id; })[0]; if (!r) { K.id = null; return wkMenu(p); }
    var S = wkSteps(p, r, K.full);
    if (K.at >= S.length) {
      var door = (((D.rooms || {}).peace || {}).doors || []).filter(function (d) { return d.palace === p.id; })[0], seen = {};
      return '<div class="crumbs"><button class="linkish" data-pf="walks">🥾 All roads</button></div><div class="panel rvend"><h3>🏮 You walked: ' + r.icon + " " + esc(r.name) + "</h3>" +
        (door ? '<p class="rvpeace">🕊️ <button class="cell" data-say="' + esc(door.w) + '" lang="' + L(p).code + '">' + esc(door.w) + "</button> · peace</p>" : "") + "<p>What did you pass? Say it, then tap to check.</p><p>" + S.map(function (s) { var x = s.o.rooms[s.i].words[0]; return x && { w: x.w, en: x.en, p: s.p }; }).filter(function (x) { if (!x || !x.en || seen[x.w]) return false; seen[x.w] = 1; return true; }).map(function (x) {
          return '<button class="btn" data-wkw="' + esc(x.w) + '" data-wkp="' + x.p.id + '" lang="' + L(x.p).code + '">' + esc(x.en) + "</button>"; }).join(" ") + '</p><button class="btn good" data-pf="walks">Another road</button></div>';
    }
    var s = S[K.at], z = s.o.rooms[s.i], code = L(s.p).code, turn = K.at && S[K.at - 1].p !== s.p;
    return '<div class="crumbs"><button class="linkish" data-pf="walks">🥾 All roads</button> › ' + r.icon + " " + esc(r.name) + '</div><div class="panel pfone wk">' +
      '<div class="wkroad" role="img" aria-label="Place ' + (s.stop + 1) + " of " + r.stops.length + '">' + r.stops.map(function (_, n) { return '<i class="' + (n < s.stop ? "on" : n === s.stop ? "here" : "") + '">' + (n === s.stop ? r.icon : "") + "</i>"; }).join("") + "</div>" +
      (s.bend ? '<p class="wklang"><b class="' + (turn ? "turn" : "") + '">' + (turn ? "🔔 Now " : "") + esc(lname(s.p)) + "</b></p>" : "") + (s.first ? '<p class="wksay">' + esc(s.say) + "</p>" : "") + '<div class="pfstage">' + roomPic(z) + "</div><h4>" + esc(s.o.name) + ' <span class="meta">' + esc(PFZN[z.zoom] || "") + "</span></h4>" +
      '<div class="pfwords">' + z.words.map(function (x) { return '<div class="pfword"><b lang="' + code + '">' + esc(x.w) + "</b><span>" + esc(x.en || "") + "</span>" + (x.clip ? '<button class="btn play" data-vd="play|' + s.p.id + "|" + esc(x.clip) + '" aria-label="Listen: ' + esc(x.w) + '">▶</button>' : '<button class="btn play" data-say="' + esc(x.w) + '" aria-label="Listen: ' + esc(x.w) + '">▶</button>') + "</div>"; }).join("") + "</div>" + (s.bend && s.first ? wkBend(s) : "") +
      '<div class="row pfnav"><button class="btn" data-pf="wkat|' + (K.at - 1) + '"' + (K.at ? "" : " disabled") + '>← Back</button> <button class="btn good" data-pf="wkat|' + (K.at + 1) + '">' + (K.at + 1 < S.length ? "Step on →" : "🕊️ Arrive") + '</button> <button class="btn" data-pf="wkauto">' + (K.auto ? "⏹ Stop" : "▶ Walk it for me") + '</button></div><p class="meta">Step ' + (K.at + 1) + " of " + S.length + "</p></div>";
  }
  // At each bend: the same three words in all four languages, the one spoken here first.
  function wkBend(s) {
    var order = [s.p].concat(D.palaces.filter(function (q) { return q !== s.p; }));
    return '<div class="triowrap"><table class="trio bend"><thead><tr><th></th>' + order.map(function (q) { return "<th><small>" + esc(lname(q)) + "</small></th>"; }).join("") + "</tr></thead><tbody>" + s.bend.filter(function (en) { return D.nature[en]; }).map(function (en) {
      return "<tr><th>" + esc(en) + "</th>" + order.map(function (q) { return "<td>" + saySpan(q.id, D.nature[en][q.id]) + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div>";
  }
  function wkSee(p) { var K = pf().wk, r = wkRoutes(p).filter(function (x) { return x.id === K.id; })[0], s = r && wkSteps(p, r, K.full)[K.at]; if (s) pfVisit(s.p, s.o.key, s.i); return s; }
  function wkAuto(p) {
    var run = tourRun = {}, K = pf().wk; K.auto = true;
    (function step() {
      if (tourRun !== run || state.tab !== "pook" || pf().wk !== K || state.palace !== p.id) return;
      var s = wkSee(p); if (!s) { pfStop(); render(); return; }
      render();
      sayAll(s.p, s.o.rooms[s.i].words, function () { return tourRun === run; }, function () { K.at++; step(); }, s.first ? 2500 : 600);
    })();
  }
  // Say the words one after another, then go on; a missing or stuck sound never holds up the walk.
  function sayAll(p, words, alive, then, wait) {
    var ws = words.slice();
    setTimeout(function word() {
      if (!alive()) return;
      if (!ws.length) { setTimeout(function () { if (alive()) then(); }, 1200); return; }
      var x = ws.shift(), once = false, go = function () { if (!once) { once = true; setTimeout(word, 700); } };
      if (x.clip) { play(p, x.clip, go); setTimeout(go, 6000); } else setTimeout(go, 900);
    }, wait);
  }
  function pfFind(p, key) { return perches(p).filter(function (o) { return o.key === key; })[0]; }
  function pf() { return state.pf || (state.pf = { q: "", type: "all", see: "all", n: 24 }); }
  // Rooms whose words match: whole word first, then the start of a word.
  function pfRooms(o, q) {
    var hit = [];
    o.rooms.forEach(function (r, i) { r.words.forEach(function (x) {
      var a = String(x.w).toLowerCase(), b = String(x.en || "").toLowerCase(), all = toks(a).concat(toks(b));
      var k = a === q || b === q || all.indexOf(q) >= 0 ? 0 : all.some(function (t) { return t.indexOf(q) === 0; }) || a.indexOf(q) === 0 || b.indexOf(q) === 0 ? 1 : -1;
      if (k >= 0) hit.push({ i: i, x: x, k: k }); }); });
    return hit.sort(function (a, b) { return a.k - b.k; });
  }
  function pfList(p) {
    var F = pf(), q = F.q.trim().toLowerCase(), V = pfStore()[p.id] || {};
    return perches(p).map(function (o) {
      var seen = (V[o.key] || []).length, sea = F.season ? seaRooms(o, F.season) : [], hits = q ? pfRooms(o, q) : sea, named = q && o.hay.indexOf(q) >= 0;
      return { o: o, hits: hits, seen: seen, sea: !F.season || sea.length || seaWhy(o, F.season), k: !q ? 0 : hits.length ? hits[0].k : named ? 2 : 9 };
    }).filter(function (m) {
      return m.k < 9 && m.sea && (F.type === "all" || m.o.type === F.type) && (F.see === "all" || (F.see === "new" ? !m.seen : m.seen >= m.o.rooms.length));
    }).sort(function (a, b) { return a.k - b.k; });
  }
  function pfCard(p, m) {
    var o = m.o, h = m.hits[0], r = o.rooms[h ? h.i : 0];
    return '<button class="pfcard" data-pf="open|' + esc(o.key) + "|" + (h ? h.i : 0) + '">' + roomPic(r).replace(/<button[^]*?<\/button>/, "") + "<b>" + esc(o.name) + "</b><small>" + esc(o.en) + "</small>" +
      (h ? '<span class="pfhit">' + PFZN[r.zoom].split(" ")[0] + " <b lang=\"" + L(p).code + '">' + esc(h.x.w) + "</b> · " + esc(h.x.en) + "</span>" : "") +
      (pf().season && seaWhy(o, pf().season) ? '<span class="pfhit">' + season(pf().season).icon + " " + esc(seaWhy(o, pf().season)) + "</span>" : "") +
      '<span class="pfdots" role="img" aria-label="' + m.seen + " of " + o.rooms.length + ' rooms visited">' + o.rooms.map(function (_, i) { return '<i class="' + (((pfStore()[p.id] || {})[o.key] || []).indexOf(i) >= 0 ? "on" : "") + '"></i>'; }).join("") + "</span></button>";
  }
  function pfResults(p) {
    var F = pf(), M = pfList(p), q = F.q.trim().toLowerCase(), h = "";
    h += '<p class="meta">' + M.length + (M.length === 1 ? " Perch" : " Perches") + (q ? " for “" + esc(F.q.trim()) + "”. A card with a word opens right at its picture." : "") + "</p>";
    if (q) {  // the same idea in the other Minds
      var peers = D.palaces.filter(function (o) { return o.id !== p.id; }).map(function (o) {
        var n = perches(o).filter(function (x) { return pfRooms(x, q).length || x.hay.indexOf(q) >= 0; }).length;
        return n ? '<button class="chip" data-pf="mind|' + o.id + '">' + esc(lname(o)) + " · " + n + "</button>" : ""; }).join("");
      if (peers) h += '<div class="chips pfchips"><b class="meta">Also in</b> ' + peers + "</div>";
    }
    if (!M.length) return h + '<div class="panel">No Perch here yet. Try an English word like “river” or “bread”, or clear the filters.</div>';
    return h + '<div class="pfgrid">' + M.slice(0, F.n).map(function (m) { return pfCard(p, m); }).join("") + "</div>" + (M.length > F.n ? '<button class="btn" data-pf="more">Show more</button>' : "");
  }
  function pfVisit(p, key, i) {
    var S = pfStore(), P1 = S[p.id] = S[p.id] || {}, a = P1[key] = P1[key] || [];
    if (a.indexOf(i) < 0) { a.push(i); pfSave(S); var j = jstore(); j.days[isoDay()] = 1; jsave(j); }
  }
  function pfNear(p, o) {  // Perches that share a word: fly on through the vocabulary
    var mine = {}, out = []; o.rooms.forEach(function (r) { r.words.forEach(function (x) { mine[x.w] = 1; }); });
    perches(p).forEach(function (z) { if (z.key === o.key) return;
      z.rooms.some(function (r, i) { return r.words.some(function (x) { if (!mine[x.w]) return false; out.push({ o: z, i: i, x: x }); return true; }); }); });
    return out;
  }
  function viewPerch(p, o) {
    var F = pf(), i = Math.max(0, Math.min(o.rooms.length - 1, F.room || 0)), r = o.rooms[i], code = L(p).code, V = (pfStore()[p.id] || {})[o.key] || [];
    var h = '<div class="crumbs"><button class="linkish" data-pf="close">🦅 All Perches</button> › ' + (F.from ? '<button class="linkish" data-pf="back">' + (F.from === "map" ? "🗺️ Perch map" : "🧭 Near a town") + "</button> › " : "") + esc(o.wing.name.split(" – ")[0]) + "</div>";
    h += '<div class="panel pfone"><h3>' + esc(o.name) + ' <small class="meta">' + esc(o.en) + '</small></h3><div class="pfzoom">' + o.rooms.map(function (z, n) {
      return '<button class="' + (n === i ? "on" : V.indexOf(n) >= 0 ? "seen" : "") + '" aria-pressed="' + (n === i) + '" title="' + esc(PFZN[z.zoom] || z.zoom) + '" data-pf="room|' + n + '">' + (PFZN[z.zoom] || "•").split(" ")[0] + "</button>"; }).join("") + "</div>";
    h += '<div class="pfstage z' + PFZ.indexOf(r.zoom) + '">' + roomPic(r) + "</div>" +
      "<h4>" + esc(PFZN[r.zoom] || r.zoom) + (r.title ? ' <span class="meta" lang="' + code + '">' + esc(r.title) + "</span>" : "") + "</h4>" + (r.scene ? '<p class="scene">' + esc(r.scene) + "</p>" : "");
    h += '<div class="pfwords">' + r.words.map(function (x, n) {
      var hid = F.cover && !(F.shown || {})[n];
      return '<div class="pfword">' + (hid ? '<button class="btn" data-pf="show|' + n + '">🙈 ' + esc(x.en || "?") + "</button>" : '<b lang="' + code + '">' + esc(x.w) + "</b><span>" + esc(x.en || "") + "</span>" +
        (x.clip ? '<button class="btn play" data-clip="' + esc(x.clip) + '" aria-label="Listen: ' + esc(x.w) + '">▶</button>' : '<button class="btn play" data-say="' + esc(x.w) + '" aria-label="Listen: ' + esc(x.w) + '">▶</button>')) + "</div>"; }).join("") + "</div>";
    if (r.lines.length && !F.cover) h += "<div>" + r.lines.map(function (s) { return '<p><button class="cell" data-say="' + esc(s.t) + '" lang="' + code + '">' + esc(s.t) + '</button> <span class="en">' + esc(s.en) + "</span></p>"; }).join("") + "</div>";
    h += '<div class="row pfnav"><button class="btn" data-pf="room|' + (i - 1) + '"' + (i ? "" : " disabled") + '>← Back out</button> <button class="btn good" data-pf="' + (i + 1 < o.rooms.length ? "room|" + (i + 1) : "done") + '">' + (i + 1 < o.rooms.length ? "Zoom in →" : "🕊️ Finish") + "</button> " +
      '<button class="btn" data-pf="tour">' + (F.tour ? "⏹ Stop" : "▶ Walk it for me") + '</button> <button class="btn" data-pf="cover">' + (F.cover ? "👁 Show the words" : "🙈 Cover the words") + "</button></div></div>";
    if (F.done) {
      var door = (((D.rooms || {}).peace || {}).doors || []).filter(function (d) { return d.palace === p.id; })[0];
      h += '<div class="panel rvend"><h3>🏮 You walked all of ' + esc(o.name) + "</h3>" + (door ? '<p class="rvpeace">🕊️ <button class="cell" data-say="' + esc(door.w) + '" lang="' + code + '">' + esc(door.w) + "</button> · peace</p>" : "") + '<button class="btn good" data-pf="surprise">Another Perch</button></div>';
    }
    var near = shuffleOnce(o, pfNear(p, o));
    if (near.length) h += "<h3>Fly on by a shared word</h3><div class=\"chips pfchips\">" + near.slice(0, 6).map(function (n) { return '<button class="chip" data-pf="open|' + esc(n.o.key) + "|" + n.i + '"><b lang="' + code + '">' + esc(n.x.w) + "</b> → " + esc(n.o.name) + "</button>"; }).join("") + "</div>";
    if (o.type === "own") h += '<div class="row"><button class="btn" data-pf="ownedit|' + esc(o.own) + '">✍️ Change it</button> <button class="btn" data-pf="owndel|' + esc(o.own) + '">' + (F.del === o.own ? "Yes, remove it for good" : "Remove") + "</button></div>";
    if (o.type === "walk") h += '<h3>The same Perch in another Mind</h3><div class="chips pfchips">' + D.palaces.filter(function (z) { return z.id !== p.id; }).map(function (z) { return '<button class="chip" data-pf="mind|' + z.id + '">' + esc(lname(z)) + "</button>"; }).join("") + "</div>";
    if (o.type === "station") h += '<button class="btn" data-rv="go|' + esc(o.wing.id) + "|" + esc(o.st.id) + '">🏮 Open this station</button>';
    if (o.type === "place") h += '<details class="panel"><summary>Facts, sources and the whole table</summary>' + viewPook(p, { name: o.wing.name, pook: [o.x] }) + "</details>";
    if (o.type === "walk") h += '<details class="panel"><summary>All seven pictures, with questions and four voices</summary>' + natureRooms(p, o.x) + "</details>";
    return h;
  }
  var nearKept = {};
  function shuffleOnce(o, a) { return nearKept[o.key] || (nearKept[o.key] = shuffle(a)); }
  // Which Perch is this? One picture, four names.
  function pfQuiz(p) {
    var all = perchBase(p), o = all[rnd(all.length)], names = {}; names[o.name] = 1;
    var wrong = shuffle(all).filter(function (z) { if (names[z.name]) return false; names[z.name] = 1; return true; }).slice(0, 3);
    var old = pf().quiz || { right: 0, n: 0 };
    pf().quiz = { o: o, r: rnd(o.rooms.length), opts: shuffle([o].concat(wrong)), pick: null, right: old.right, n: old.n };
  }
  function viewPfQuiz(p) {
    var Q = pf().quiz, r = Q.o.rooms[Q.r];
    return '<div class="crumbs"><button class="linkish" data-pf="close">🦅 All Perches</button> › Where am I?</div><div class="panel rvq"><div class="rvpic">' + picture(r.pal, r.pic) + '</div><p class="meta">Where in the palace are you?' + (Q.n ? " · " + Q.right + " of " + Q.n : "") + '</p><div class="rvopts">' + Q.opts.map(function (o, i) {
      return '<button class="rvopt' + (Q.pick == null ? "" : o === Q.o ? " yes" : i === Q.pick ? " no" : "") + '"' + (Q.pick == null ? "" : " disabled") + ' data-pf="guess|' + i + '">' + esc(o.name) + "</button>"; }).join("") + "</div>" +
      (Q.pick == null ? "" : '<div class="rvres ' + (Q.opts[Q.pick] === Q.o ? "yes" : "no") + '"><b>' + (Q.opts[Q.pick] === Q.o ? "✓ Yes, you are there" : "It was: " + esc(Q.o.name)) + "</b><p>" + r.words.map(function (x) { return '<button class="cell" data-say="' + esc(x.w) + '" lang="' + L(p).code + '">' + esc(x.w) + "</button> " + esc(x.en || ""); }).join(" · ") +
        '</p><button class="btn" data-pf="open|' + esc(Q.o.key) + "|" + Q.r + '">Go there</button> <button class="btn good" data-pf="quiz">Next →</button></div>') + "</div>";
  }
  function viewPookAll(p) {
    var F = pf(), all = perches(p), open = F.open && pfFind(p, F.open);
    if (F.quiz && F.quiz.o && all.indexOf(F.quiz.o) >= 0) return viewPfQuiz(p);
    if (F.own && F.own.pal !== p.id) F.own = null;  // you changed Mind while writing: its words belong to the other one
    if (F.own) return viewOwn(p);
    if (F.wk) return viewWk(p);
    if (F.view === "map") return viewPMap(p);
    if (F.view === "near") return viewNear();
    if (open) return viewPerch(p, open);
    var V = pfStore()[p.id] || {}, rooms = 0, seen = 0; all.forEach(function (o) { rooms += o.rooms.length; seen += (V[o.key] || []).length; });
    var base = perchBase(p), day = base[today() % base.length];
    var n = {}; all.forEach(function (o) { n[o.type] = (n[o.type] || 0) + 1; });
    var h = '<p class="meta">' + all.length + " Perches, " + rooms.toLocaleString() + " pictures. Each zooms in from the eagle's eye to the lookout." + (seen ? " 🏮 You have been in " + seen.toLocaleString() + " of them." : "") + "</p>" +
      '<div class="row"><input id="pfq" class="search" type="search" aria-label="Find a Perch" placeholder="Find a place or a word: river, bread, ' + esc(base[0].rooms[0].words[0].w) + '…" value="' + esc(F.q) + '"></div>' +
      '<div class="chips pfchips">' + PFT.filter(function (t) { return t[0] === "all" || n[t[0]]; }).map(function (t) { return '<button class="chip' + (F.type === t[0] ? " on" : "") + '" aria-pressed="' + (F.type === t[0]) + '" data-pf="type|' + t[0] + '">' + t[1] + (n[t[0]] ? " · " + n[t[0]] : "") + "</button>"; }).join("") +
      [["new", "Not visited yet"], ["full", "🏮 Fully walked"]].map(function (t) { return '<button class="chip' + (F.see === t[0] ? " on" : "") + '" aria-pressed="' + (F.see === t[0]) + '" data-pf="see|' + t[0] + '">' + t[1] + "</button>"; }).join("") + "</div>" +
      '<div class="chips pfchips" role="group" aria-label="Season">' + seasons().map(function (s) { return '<button class="chip' + (F.season === s.id ? " on" : "") + '" aria-pressed="' + (F.season === s.id) + '" data-pf="season|' + s.id + '">' + s.icon + " " + s.name + (s.id === seaNow() ? " · now" : "") + "</button>"; }).join("") + "</div>" +
      '<div class="row"><button class="btn" data-pf="open|' + esc(day.key) + '|0">🌅 Perch of the day: ' + esc(day.name) + '</button> <button class="btn" data-pf="surprise">🎲 Surprise me</button> <button class="btn" data-pf="quiz">📍 Where am I?</button> <button class="btn" data-pf="walks">🥾 Walk-through</button> <button class="btn" data-pf="map">🗺️ Perch map</button> <button class="btn" data-pf="near">🧭 Near a town</button> <button class="btn" data-pf="ownedit|">✍️ Make your own Perch</button></div>';
    return h + '<div id="pfres">' + pfResults(p) + "</div>";
  }
  var tourRun = null;
  function pfStop() { tourRun = null; if (state.pf) { state.pf.tour = false; if (state.pf.wk) state.pf.wk.auto = false; } }
  function pfTour(p, o) {
    var run = tourRun = {}, F = pf(); F.tour = true; F.cover = false;
    (function room(i) {
      if (tourRun !== run || state.tab !== "pook" || F.open !== o.key) return;
      if (i >= o.rooms.length) { pfStop(); F.done = true; render(); return; }
      F.room = i; pfVisit(p, o.key, i); render();
      sayAll(p, o.rooms[i].words, function () { return tourRun === run; }, function () { room(i + 1); }, 0);
    })(F.room && F.room < o.rooms.length - 1 ? F.room : 0);
  }
  function pfDo(p, cmd) {
    var a = cmd.split("|"), F = pf(), o = F.open && pfFind(p, F.open), wasTour = F.tour, wasAuto = F.wk && F.wk.auto, top = false;
    if (a[0] !== "tour" || wasTour) { pfStop(); if (wasTour || wasAuto) hush(); }
    if (a[0] !== "owndel") F.del = null;
    if (a[0] === "tour") { if (!wasTour) { F.done = false; pfTour(p, o); return; } }
    else if (a[0] === "map" || a[0] === "near") { F.view = a[0]; F.nearN = 12; top = true; }
    else if (a[0] === "nearmore") F.nearN = (F.nearN || 12) + 20;
    else if (a[0] === "season") { F.season = F.season === a[1] ? "" : a[1]; F.n = 24; }
    else if (a[0] === "fly") { F.from = F.view; F.view = null; state.palace = a[1]; return pfDo(palace(), "open|" + a[2] + "|0"); }
    else if (a[0] === "walks") { F.view = null; F.wk = { id: null }; F.open = null; F.own = null; top = true; }
    else if (a[0] === "wkgo") { F.wk = { id: a[1], full: a[2] === "1", at: 0 }; wkSee(p); top = true; }
    else if (a[0] === "wkat") { F.wk.at = Math.max(0, +a[1]); wkSee(p); }
    else if (a[0] === "wkauto") { if (!wasAuto) { wkAuto(p); return; } }
    else if (a[0] === "ownedit") { F.view = null; ownEdit(p, a[1]); F.wk = null; top = true; }
    else if (a[0] === "ownnoimg") F.own.rooms[+a[1]].img = "";
    else if (a[0] === "ownsave") { ownKeep(p); top = !F.own; if (!F.own) pfVisit(p, F.open, 0); }
    else if (a[0] === "owndel") { if (F.del !== a[1]) F.del = a[1]; else { var OS = ownStore(); OS[p.id] = ownList(p.id).filter(function (x) { return x.id !== a[1]; }); ownSave(OS); F.del = null; F.open = null; } }
    else if (a[0] === "open") { F.quiz = null; F.wk = null; F.own = null; F.open = a[1]; F.room = +a[2]; F.done = false; F.shown = {}; pfVisit(p, a[1], F.room); top = true; }
    else if (a[0] === "surprise") { var all = perches(p), V = pfStore()[p.id] || {}, un = all.filter(function (z) { return !V[z.key]; }), z = (un.length ? un : all); z = z[rnd(z.length)]; return pfDo(p, "open|" + z.key + "|0"); }
    else if (a[0] === "room") { F.room = +a[1]; F.shown = {}; F.done = false; pfVisit(p, F.open, F.room); }
    else if (a[0] === "done") F.done = true;
    else if (a[0] === "back") { F.view = F.from; F.from = null; F.open = null; top = true; }
    else if (a[0] === "close") { F.view = null; F.from = null; F.open = null; F.quiz = null; F.wk = null; F.own = null; top = true; }
    else if (a[0] === "type") { F.type = a[1]; F.n = 24; }
    else if (a[0] === "see") { F.see = F.see === a[1] ? "all" : a[1]; F.n = 24; }
    else if (a[0] === "more") F.n += 24;
    else if (a[0] === "cover") { F.cover = !F.cover; F.shown = {}; }
    else if (a[0] === "show") { F.shown = F.shown || {}; F.shown[a[1]] = 1; var x = o.rooms[F.room || 0].words[+a[1]]; render(); if (x.clip) play(p, x.clip); return; }
    else if (a[0] === "mind") { state.palace = a[1]; if (F.open && !pfFind(palace(), F.open)) F.open = null; }
    else if (a[0] === "quiz") pfQuiz(p);
    else if (a[0] === "guess" && F.quiz.pick == null) { F.quiz.pick = +a[1]; F.quiz.n++; if (F.quiz.opts[+a[1]] === F.quiz.o) F.quiz.right++; }
    render(); if (top) window.scrollTo(0, 0);
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-rv],[data-pf],[data-vd],[data-tk]"); if (!b || b.disabled) return;
    if (b.dataset.tk) { talkDo(palace(), b.dataset.tk); return; }
    if (b.dataset.vd) { vdDo(palace(), b.dataset.vd); return; }
    if (b.dataset.rv) rvDo(palace(), b.dataset.rv); else pfDo(palace(), b.dataset.pf);
  });
  document.addEventListener("click", function (e) {  // the end of a road: English turns into the word
    var b = e.target.closest("[data-wkw]"); if (b) { b.textContent = b.dataset.wkw; b.classList.add("good"); var q = D.palaces.filter(function (x) { return x.id === b.dataset.wkp; })[0], k = ((D.clips || {})[q.id] || {})[tidy(b.dataset.wkw)]; if (k) play(q, k); else say(b.dataset.wkw); }
  });
  document.addEventListener("change", function (e) { if (e.target.id === "rvscope") rvDo(palace(), "scope|" + e.target.value); });
  document.addEventListener("input", function (e) { if (e.target.id === "pfq") { pf().q = e.target.value; pf().n = 24; document.getElementById("pfres").innerHTML = pfResults(palace()); } });
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var typing = /^(input|textarea|select)$/i.test(e.target.tagName || ""), R = state.rv;
    if (state.tab === "review" && (state.rvmode || "cards") !== "cards" && R && R.qs[R.i]) {
      if (e.key === "Enter" && !/^(button|summary|select|a)$/i.test(e.target.tagName || "")) { e.preventDefault(); rvDo(palace(), R.picked != null ? "next" : "check"); }
      else if (!typing && R.picked == null && R.qs[R.i].opts && /^[1-4]$/.test(e.key) && R.qs[R.i].opts[e.key - 1] != null) rvDo(palace(), "ans|" + (e.key - 1));
    }
    if (state.tab === "pook" && !typing && state.pf && state.pf.open && !state.pf.quiz) {
      var o = pfFind(palace(), state.pf.open), i = state.pf.room || 0;
      if (o && e.key === "ArrowRight" && i < o.rooms.length - 1) rvKey(e, "room|" + (i + 1)); else if (o && e.key === "ArrowLeft" && i > 0) rvKey(e, "room|" + (i - 1));
    }
  });
  function rvKey(e, cmd) { e.preventDefault(); pfDo(palace(), cmd); }

  // ---- ➕ Add word: the word inbox. On BashTat.bat (localhost) a word goes straight into inbox/<palace>.tsv;
  // opened as a plain file it waits in this browser (localStorage "bashtat-inbox-v1") until you download it.
  // import_words.bat brings either into the palace (tools/import_words.py). ----
  var IKEY = "bashtat-inbox-v1", ZOOMS = [["", "(any room)"], ["eagle", "🦅 Eagle's eye"], ["gate", "🚪 Gate"], ["path", "🛤️ Path"], ["heart", "❤️ Heart"], ["close", "✋ Close-up"], ["listen", "👂 Listen"], ["lookout", "🔭 Lookout"]];
  function inboxLoad() { try { return JSON.parse(localStorage.getItem(IKEY) || "[]"); } catch (e) { return []; } }
  function inboxSave(a) { try { localStorage.setItem(IKEY, JSON.stringify(a)); } catch (e) { /* private mode */ } }
  function onServer() { return /^https?:$/.test(location.protocol) && /^(localhost|127\.0\.0\.1)$/.test(location.hostname); }
  function viewAddWord(p) {
    var perches = []; p.wings.forEach(function (w) { if (!w.illustrated) (w.pook || []).forEach(function (x) { perches.push(x); }); });
    var waiting = inboxLoad(), mine = ((D.open || {})[p.id] || {}).mine || [];
    function f(id, label, ph) { return '<label class="awf">' + label + '<input id="' + id + '" placeholder="' + esc(ph) + '"></label>'; }
    var h = '<p class="meta">Collect words anywhere, even offline: from a sign, a song, a book, a talk with a friend. ' +
      (onServer() ? "You're on BashTat.bat, so each word goes straight into <code>inbox/" + p.id + ".tsv</code>." :
        "This page is opened as a file, so words wait in this browser until you download them.") +
      " Then double-click <b>import_words.bat</b>: it skips words the palace already has, finds the twins in the other Minds, and lines the new words up for recording.</p>" +
      '<div class="panel awform">' + f("awword", "Word (" + esc(lname(p)) + ")", "") + f("awen", "English", "") +
      '<label class="awf">Perch<select id="awplace"><option value="">(none)</option>' + perches.map(function (x) {
        return '<option value="' + esc(x.id) + '">' + esc(x.name) + " · " + esc(x.en || "") + "</option>"; }).join("") + "</select></label>" +
      '<label class="awf">Room<select id="awroom">' + ZOOMS.map(function (z) { return '<option value="' + z[0] + '">' + z[1] + "</option>"; }).join("") + "</select></label>" +
      f("awsent", "A sentence with it (optional)", "") + f("awsenten", "The sentence in English", "") + f("awsrc", "Where it came from", "a sign in Ufa, page 12 of …, a friend") +
      '<p><button class="btn" id="awsave">➕ Add to inbox</button></p></div>' + (state.awmsg ? '<p class="ok">' + esc(state.awmsg) + "</p>" : "");
    if (waiting.length) h += "<h3>⏳ Waiting in this browser (" + waiting.length + ")</h3>" + waiting.map(function (r) {
      return '<div class="drow"><b>' + esc(r.word) + '</b> <span class="en">' + esc(r.english) + '</span> <span class="meta">' + esc(r.palace) + (r.place ? " · " + esc(r.place) : "") + "</span></div>"; }).join("") +
      '<p><button class="btn" id="awdl">⬇️ Download for import_words.bat</button> <button class="btn" id="awclear">Clear this list</button></p>' +
      '<p class="meta">The download is named bashtat-inbox-&lt;palace&gt;-&lt;date&gt;.tsv. Leave it in Downloads (or put it in the inbox folder); import_words.bat finds it there.</p>';
    if (mine.length) h += "<h3>✍️ Your words in this palace (" + mine.length + ")</h3>" + mine.map(function (e) {
      return '<div class="drow"><button class="cell" data-say="' + esc(e.w) + '">' + esc(e.w) + '</button> <span class="en">' + esc(e.en) + "</span>" +
        ' <span class="meta">' + esc([e.place, e.room, e.src, e.added].filter(Boolean).join(" · ")) + "</span>" +
        (e.twins ? '<div class="meta">twins: ' + e.twins.map(function (t) { return esc(t.palace + " " + t.w + " (" + t.via + ")"); }).join(", ") + "</div>" : "") +
        (e.sentence ? '<div class="en">' + esc(e.sentence) + (e.sentence_en ? " · " + esc(e.sentence_en) : "") + "</div>" : "") + "</div>"; }).join("");
    return h + "<hr><h3>▶ Next steps, from here</h3>" + runButtons(["import_words", "record", "push"]);
  }
  function addWord() {
    function v(id) { var el = document.getElementById(id); return el ? el.value.trim() : ""; }
    var p = palace(), row = { palace: p.id, word: v("awword"), english: v("awen"), place: v("awplace"), room: v("awroom"),
      sentence: v("awsent"), sentence_english: v("awsenten"), source: v("awsrc") };
    if (!row.word || !row.english) { state.awmsg = "Write the word and its English meaning first."; render(); return; }
    function keep(why) { var a = inboxLoad(); a.push(row); inboxSave(a); state.awmsg = "Kept in this browser: " + row.word + why; render(); }
    if (!onServer()) { keep("."); return; }
    fetch("/inbox", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ rows: [row] }) })
      .then(function (r) { if (!r.ok) throw new Error(r.status); state.awmsg = "Saved to inbox/" + p.id + ".tsv: " + row.word; render(); })
      .catch(function () { keep(" (BashTat.bat didn't answer)."); });
  }
  function downloadInbox() {
    var cols = ["word", "english", "place", "room", "sentence", "sentence_english", "source"], by = {}, day = new Date().toISOString().slice(0, 10);
    inboxLoad().forEach(function (r) { (by[r.palace] = by[r.palace] || []).push(r); });
    Object.keys(by).forEach(function (pal) {
      var tsv = cols.join("\t") + "\n" + by[pal].map(function (r) {
        return cols.map(function (c) { return String(r[c] || "").replace(/[\t\r\n]+/g, " "); }).join("\t"); }).join("\n") + "\n";
      var a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([tsv], { type: "text/tab-separated-values" }));
      a.download = "bashtat-inbox-" + pal + "-" + day + ".tsv"; document.body.appendChild(a); a.click(); a.remove();
    });
    state.awmsg = "Downloaded. Once import_words.bat has run, tap Clear this list."; render();
  }

  // ---- 🎶 Zır: songs kept in songs/private/<palace>/ on this PC (textbook tracks and the like).
  // Listed by tools/serve.py (GET /zir-list) and played from /zir/<palace>/<file>; never in the page, GitHub or the web copy.
  var ZIR = null, ZKEY = "bashtat-zir", zOuts = null, zLoop = {};
  function zSet() { try { return JSON.parse(localStorage.getItem(ZKEY)) || {}; } catch (e) { return {}; } }
  function zSave(k, v) { var o = zSet(); o[k] = v; try { localStorage.setItem(ZKEY, JSON.stringify(o)); } catch (e) { /* private mode */ } }
  function zApply(a) { // speed (the pitch stays) and where the sound goes
    var o = zSet(); a.preservesPitch = true; a.playbackRate = +o.rate || 1;
    var d = (zOuts || []).filter(function (x) { return x.label === o.out; })[0];
    if (a.setSinkId) a.setSinkId(o.out && d ? d.deviceId : "").catch(function () { /* that output was unplugged */ });
  }
  function zFindOuts() { // the browser names the outputs only after you allow the microphone once; nothing is recorded
    return navigator.mediaDevices.getUserMedia({ audio: true }).then(function (m) {
      m.getTracks().forEach(function (t) { t.stop(); });
      return navigator.mediaDevices.enumerateDevices();
    }).then(function (all) { zOuts = all.filter(function (x) { return x.kind === "audiooutput" && x.label; }); });
  }
  function zBar() {
    var o = zSet(), canOut = "setSinkId" in HTMLMediaElement.prototype;
    return '<div class="panel" id="zbar"><label>Speed <select id="zrate">' + [0.5, 0.6, 0.7, 0.8, 0.9, 1].map(function (v) {
      return '<option value="' + v + '"' + (v === (+o.rate || 1) ? " selected" : "") + ">" + Math.round(v * 100) + "%</option>"; }).join("") + "</select></label> " +
      (!canOut ? "" : zOuts ? '<label>Play through <select id="zout"><option value="">This PC\'s usual speakers</option>' + zOuts.filter(function (x) { return !/^(default|communications)$/.test(x.deviceId); }).map(function (x) {
        return '<option' + (x.label === o.out ? " selected" : "") + ">" + esc(x.label) + "</option>"; }).join("") + "</select></label> "
        : '<button class="pill" data-zouts="1">🎚️ Choose where it plays' + (o.out ? " (last time: " + esc(o.out) + ")" : "") + "</button> ") +
      '<p class="meta" id="zmsg">To play a song straight into Ableton, choose CABLE Input here and CABLE Output in Ableton. How to: songs/README.md</p></div>';
  }
  document.addEventListener("play", function (e) { if (e.target.matches && e.target.matches("audio[data-zir]")) zApply(e.target); }, true);
  document.addEventListener("timeupdate", function (e) {
    var a = e.target, l = a.dataset && zLoop[a.dataset.zir];
    if (l && l.b && !a.paused && (a.currentTime >= l.b || a.currentTime < l.a - 0.5)) a.currentTime = l.a;
  }, true);
  document.addEventListener("change", function (e) {
    if (e.target.id === "zrate") zSave("rate", +e.target.value);
    else if (e.target.id === "zout") zSave("out", e.target.value);
    else return;
    document.querySelectorAll("audio[data-zir]").forEach(zApply);
  });
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest("[data-zouts],[data-zloop]"), msg = document.getElementById("zmsg");
    if (!t) return;
    if (t.dataset.zouts) zFindOuts().then(render, function () { msg.textContent = "The browser needs one yes to the microphone question before it can name the outputs. Nothing is recorded."; });
    else {
      var box = t.closest(".panel"), a = box.querySelector("audio"), id = a.dataset.zir, l = zLoop[id] || { a: 0 };
      if (t.dataset.zloop === "a") l = { a: a.currentTime };
      else if (t.dataset.zloop === "b") l.b = a.currentTime > l.a + 0.3 ? a.currentTime : 0;
      else l = null;
      if (l) zLoop[id] = l; else delete zLoop[id];
      box.querySelector(".zl").textContent = !l ? "" : l.b ? "🔁 repeating " + l.a.toFixed(1) + " to " + l.b.toFixed(1) + " s" : "starts at " + l.a.toFixed(1) + " s; now press “to here” a little later";
    }
  });
  function viewZir(p) {
    var h = "<p class=\"lead\">Songs you learn by ear, such as textbook tracks. They stay on this PC: put them in <b>songs/private/" + p.id +
      "/</b>, with a .txt of the same name for the words you hear and your notes.</p>";
    if (!onServer()) return h + '<div class="panel">Your songs play here when you open <b>BashTat.bat</b> on your PC. This copy has none, on purpose: songs from books stay private.</div>';
    h += '<p class="meta">They are plain audio files, so you can also drag them into Ableton or any audio program. ▶ below opens the folder and can start the captions tool on whatever your speakers play.</p>' + runButtons(["zir"]);
    if (ZIR === null) {
      ZIR = {};
      fetch("/zir-list").then(function (r) { return r.ok ? r.json() : {}; }).then(function (j) { ZIR = j || {}; render(); }).catch(function () { ZIR = {}; render(); });
      return h + '<p class="meta">Looking for your songs…</p>';
    }
    var songs = ZIR[p.id] || [];
    if (!songs.length) return h + '<div class="panel">No songs yet in songs/private/' + p.id + "/. Copy an .mp3 or .wav there, then press F5.</div>";
    var known = {};
    allWords(p).forEach(function (x) { known[String(x.w).toLowerCase()] = x.en; });
    return h + zBar() + songs.map(function (s) {
      var words = {}, hits = [];
      String(s.notes || "").toLowerCase().split(/[^\p{L}\p{M}'’-]+/u).forEach(function (w) {
        if (w && known[w] !== undefined && !words[w]) { words[w] = 1; hits.push(w); }
      });
      return '<div class="panel"><h3>' + esc(s.title) + '</h3><audio controls preload="metadata" style="width:100%" data-zir="' + esc(p.id + "/" + s.file) + '" src="/zir/' + p.id + "/" + encodeURIComponent(s.file) + '"></audio>' +
        '<p>🔁 Repeat a part: <button class="pill" data-zloop="a">from here</button> <button class="pill" data-zloop="b">to here</button> <button class="pill" data-zloop="off">stop</button> <span class="zl meta"></span></p>' +
        (hits.length ? '<p class="meta">Palace words in it: ' + hits.map(function (w) { return '<button class="cell" data-say="' + esc(w) + '">' + esc(w) + '</button> <span class="en">' + esc(known[w]) + "</span>"; }).join(" · ") + "</p>" : "") +
        (s.notes ? '<pre style="white-space:pre-wrap;font:inherit">' + esc(s.notes) + "</pre>" : '<p class="meta">No words yet: keep them in ' + esc(s.file.replace(/\.[^.]+$/, "")) + ".txt beside the song.</p>") + "</div>";
    }).join("");
  }

  // ---- 📚 Text hunt: a book or text (.txt / .md, or pasted) becomes sentences to read, hear and record.
  // Open texts (free to share) go to corpus/open and GitHub; private ones (a book you own) stay in
  // corpus/private on this PC. Saving needs BashTat.bat; the word list works anywhere. tools/corpus.py ----
  var PRIV = null;
  function loadPrivate() {
    if (PRIV || !onServer()) return;
    PRIV = {};
    fetch("/texts-private").then(function (r) { return r.ok ? r.json() : {}; }).then(function (j) {
      PRIV = j || {};
      Object.keys(PRIV).forEach(function (pal) {
        var o = (D.open || {})[pal], t = PRIV[pal] || {}, title = {};
        (t.texts || []).forEach(function (x) { title[x.id] = x.title; });
        if (o && t.sentences) t.sentences.forEach(function (s) { o.sentences.unshift([s[0], "", "", "text", "🔒 " + (title[s[1]] || s[1])]); });
      });
      render();
    }).catch(function () { PRIV = {}; });
  }
  function huntSplit(text) {
    return text.replace(/\[\[([^\]|]*\|)?([^\]]*)\]\]/g, "$2").replace(/^\s{0,3}#{1,6}\s*/gm, "").replace(/[*_`~]+/g, "")
      .split(/(?<=[.!?…])["»”)]*\s+|\n\s*\n/).map(function (s) { return s.replace(/\s+/g, " ").trim(); })
      .filter(function (s) { var n = s.split(" ").length; return n >= 3 && n <= 40; });
  }
  function viewHunt(p) {
    loadPrivate();
    var h = state.hunt || {}, o = (D.open || {})[p.id] || { entries: [], texts: [] };
    var mine = (o.texts || []).map(function (x) { return "<li>🌍 " + esc(x.title) + ' <span class="meta">' + x.n + " sentences · " + esc(x.source) + "</span></li>"; })
      .concat((((PRIV || {})[p.id] || {}).texts || []).map(function (x) { return "<li>🔒 " + esc(x.title) + ' <span class="meta">' + x.n + " sentences · stays on this PC</span></li>"; }));
    var out = '<p class="meta">Found a book, a poem, a page of a newspaper? Bring it in: the app cuts it into sentences, shows the words your dictionary doesn\'t know yet, ' +
      "and keeps it so <b>hunt.bat</b> can record every sentence. " + (onServer() ? "" : "<b>Open BashTat.bat to save texts</b>; here you can still look for new words.") + "</p>" +
      '<div class="panel awform"><label class="awf">A .txt or .md file<input type="file" id="hfile" accept=".txt,.md,.markdown,text/plain"></label>' +
      '<label class="awf">Title<input id="htitle" value="' + esc(h.title || "") + '"></label>' +
      '<label class="awf">Where it came from<input id="hsrc" placeholder="Wikisource, a book I own, page 12 …" value="' + esc(h.src || "") + '"></label>' +
      '<label class="awf">Can it be shared?<select id="hlic"><option value="private">🔒 Private: stays on this PC (a book you own)</option>' +
      '<option value="open"' + (h.lic === "open" ? " selected" : "") + '>🌍 Open: free to share (public domain, CC, my own writing)</option></select></label>' +
      '<label class="awf" style="grid-column:1/-1">…or paste the text<textarea id="htext" rows="6" style="font-size:17px">' + esc(h.text || "") + "</textarea></label>" +
      '<p><button class="btn" id="hsave"' + (onServer() ? "" : " disabled") + ">📚 Keep this text</button></p></div>" + (state.hmsg ? '<p class="ok">' + esc(state.hmsg) + "</p>" : "");
    if (h.text) {
      var sents = huntSplit(h.text), seen = {}, unknown = {}, found = 0, known = 0;
      sents.forEach(function (s) {
        (s.toLowerCase().match(/[^\s.,!?;:«»"“”()\[\]0-9—–-]+/g) || []).forEach(function (w) {
          if (w.length < 3 || seen[w]) { if (unknown[w]) unknown[w].n++; return; }
          seen[w] = 1;
          if (FORMS[p.id] === undefined) findForm(p, "x");
          if (w in (FORMS[p.id] || {})) { known++; return; }
          if (findForm(p, w)) { found++; return; }
          unknown[w] = { n: 1, ex: s };
        });
      });
      var top = Object.keys(unknown).sort(function (a, b) { return unknown[b].n - unknown[a].n; });
      out += "<h3>What's in it</h3><p>" + sents.length + " sentences · " + Object.keys(seen).length + " different words: " + known + " in the dictionary, " + found +
        " found inside their endings, <b>" + top.length + " new</b>.</p>";
      if (top.length) out += "<h3>New words, most frequent first</h3>" + top.slice(0, 60).map(function (w) {
        return '<div class="drow"><b lang="' + L(p).code + '">' + esc(w) + '</b> <span class="meta">×' + unknown[w].n + " · " + esc(unknown[w].ex.slice(0, 90)) + "</span> " +
          '<button class="pill" data-hadd="' + esc(w) + '" data-hex="' + esc(unknown[w].ex) + '">➕ inbox</button></div>'; }).join("") +
        '<p class="meta">➕ inbox puts the word with its sentence in the word inbox; write its English there (inbox/' + p.id + ".tsv) before import_words.bat. All of them, after saving: hunt/" + p.id + "-unknown.tsv.</p>";
      out += "<h3>First sentences</h3>" + sents.slice(0, 12).map(function (s) { return '<div class="drow"><button class="cell" data-say="' + esc(s) + '">' + esc(s) + "</button></div>"; }).join("");
    }
    if (mine.length) out += "<h3>Your texts</h3><ul>" + mine.join("") + "</ul>";
    out += "<h3>Next steps, from here</h3>" + runButtons(["hunt", "import_words", "push", "stop_recording"]);
    return out;
  }
  // ▶ buttons: BashTat.bat starts a helper (.bat) in its own window; the page never runs anything else.
  function runButtons(jobs) {
    var L2 = { hunt: "▶ Process my texts (cut, record, push)", import_words: "▶ Import my words", record: "▶ Record missing audio",
      paint_all: "▶ Paint missing pictures", push: "▶ Push to GitHub", stop_recording: "⏸ Pause recording", stop_painting: "⏸ Pause painting", zir: "▶ Open my songs folder (and captions)" };
    if (!onServer()) return '<p class="meta">Open BashTat.bat to get the ▶ buttons (they start the helpers on this PC).</p>';
    return '<p class="row">' + jobs.map(function (j) { return '<button class="btn" data-run="' + j + '">' + L2[j] + "</button>"; }).join(" ") + "</p>" +
      (state.runmsg ? '<p class="ok">' + esc(state.runmsg) + "</p>" : "") +
      '<p class="meta">Each one opens its own window so you can watch it; close that window to stop. Then refresh this page (F5) to see the result. ' +
      "If a window seems stuck and its title says Select, press Esc.</p>";
  }
  function runJob(job) {
    if ((job === "hunt" || job === "push") && !confirm("This puts your open texts, new words and new clips on GitHub (public) when you're online. Private texts stay on this PC. Go ahead?")) return;
    fetch("/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ job: job }) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || r.status); return j; }); })
      .then(function (j) { state.runmsg = "Started " + j.started + " in the window \u201c" + j.window + "\u201d."; render(); })
      .catch(function (e) { state.runmsg = "Didn't start: " + e.message; render(); });
  }
  function huntRead() {
    function v(id) { var el = document.getElementById(id); return el ? el.value : ""; }
    state.hunt = { title: v("htitle").trim(), src: v("hsrc").trim(), lic: v("hlic"), text: v("htext") };
  }
  function saveHunt() {
    huntRead(); var h = state.hunt, p = palace();
    if (!h.text.trim()) { state.hmsg = "Choose a file or paste a text first."; render(); return; }
    if (h.lic === "open" && !h.src) { state.hmsg = "An open text needs its source and licence, e.g. Wikisource, public domain."; render(); return; }
    fetch("/corpus", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ palace: p.id, title: h.title || "Untitled", source: h.src, licence: h.lic, text: h.text }) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || r.status); return j; }); })
      .then(function (j) { state.hmsg = "Kept as " + j.saved + " (" + j.sentences + " sentences). Press ▶ Process my texts below to record them" + (h.lic === "open" ? " and, online, put the text on GitHub." : " (they stay on this PC)."); PRIV = null; state.hunt = {}; render(); })
      .catch(function (e) { state.hmsg = "Not saved: " + e.message; render(); });
  }
  document.addEventListener("change", function (e) {
    var el = e.target;
    if (el.id === "hfile" && el.files && el.files[0]) {
      var f = el.files[0], rd = new FileReader();
      rd.onload = function () {
        huntRead(); state.hunt.text = String(rd.result || "");
        if (!state.hunt.title) state.hunt.title = f.name.replace(/\.(txt|md|markdown)$/i, "");
        state.hmsg = ""; render();
      };
      rd.readAsText(f, "utf-8");
    } else if (el.id === "htext" || el.id === "htitle" || el.id === "hsrc" || el.id === "hlic") { huntRead(); if (el.id === "htext") render(); }
  });
  function huntToInbox(word, ex) {
    var row = { palace: palace().id, word: word, english: "?", sentence: ex, source: "Text hunt: " + ((state.hunt || {}).title || "") };
    if (onServer()) fetch("/inbox", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ rows: [row] }) });
    else { var a = inboxLoad(); a.push(row); inboxSave(a); }
  }

  // ---- 🕸️ Net Explorer: the offline graph of every Mind (web/net.html, made by tools/build_net.py) ----
  function viewNet(p) {
    var src = HOSTED ? D.raw + "web/net.html" : (CLIPROOT === "../" ? "../web/net.html" : (window.BASHTAT_BASE || "") + "net.html");
    return '<p class="meta">One graph for all four Minds: words, their twins and cousins, the older Arabic, Persian, Turkic and Slavic words behind them, the S-L-M peace root and the OCM themes. ' +
      'Works offline. <a href="' + esc(src) + '" target="_blank" rel="noopener">Open it on its own page</a>.</p>' +
      '<iframe class="netframe" src="' + esc(src + '#mind:' + p.id) + '" title="BashTat Net"></iframe>';
  }

  // ---- 📻 Radio & podcasts: found and checked on the PC by tools/find_media.py ----
  function viewRadio(p) {
    var m = D.media || { radio: [], podcasts: [] }, lang = p.id;
    var radio = m.radio.filter(function (r) { return r.lang === lang; }), pods = m.podcasts.filter(function (x) { return x.lang === lang; });
    if (!radio.length && !pods.length) return '<div class="panel">Nothing found yet. On the PC, double-click find_media.bat: it searches open radio and podcast directories and keeps only what plays.</div>';
    var h = '<p class="meta">Checked on ' + esc(m.checked || "?") + " from your PC · " + radio.length + " stations · " + pods.length + " podcasts · ✍️ = written in this language's own letters</p>";
    h += "<h3>📻 Radio (" + radio.length + ")</h3>" + radio.slice(0, 80).map(function (r) {
      return "<details><summary>" + (r.flag ? "✍️ " : "") + esc(r.name) + "</summary>" +
        '<audio controls preload="none" src="' + esc(r.url) + '"></audio><p class="meta">' +
        esc([r.country, r.codec, r.bitrate ? r.bitrate + " kbps" : "", String(r.tags || "").slice(0, 80)].filter(Boolean).join(" · ")) +
        (r.homepage ? ' · <a href="' + esc(r.homepage) + '" target="_blank" rel="noopener">Station page</a>' : "") + "</p></details>";
    }).join("");
    h += "<h3>🎙️ Podcasts (" + pods.length + ")</h3>" + pods.slice(0, 80).map(function (x) {
      return "<details><summary>" + (x.flag ? "✍️ " : "") + esc(x.title) + (x.author ? " · " + esc(x.author) : "") + "</summary>" +
        (x.about ? '<p class="meta">' + esc(x.about) + "</p>" : "") +
        x.episodes.map(function (e) { return "<p><b>" + esc(e.title) + "</b> · " + esc(e.date) + '<br><audio controls preload="none" src="' + esc(e.url) + '"></audio></p>'; }).join("") +
        (x.page ? '<p><a href="' + esc(x.page) + '" target="_blank" rel="noopener">All episodes</a></p>' : "") + "</details>";
    }).join("");
    return h;
  }

  // ---- 📇 Verb Sheet (Turkish Mind): one card per verb, a tab per tense, + and − per person ----
  function viewTrVerbs() {
    var V = (D.rooms || {}).trVerbs || { verbs: [] }, total = 0;
    V.verbs.forEach(function (v) { v.tenses.forEach(function (t) { total += t.rows.length * 2; }); });
    return verbRoom(palace(), function () { return viewTableSheet(palace(), V, "One card per verb, a tab per tense, + (yes) and − (no) for each person. Fill or fix the tables in Obsidian " +
      "(Türkiye Vault → verbs/), then run build_turkish.bat. … = not filled in yet. 🏮 " + V.filled + " of " + total + " forms filled in."); });
  }

  // ---- Verb sheets laid out like the Tatar worksheet, for tables that are already filled in:
  // 🧩 Bashkort (forms from Apertium's Bashkir grammar, tools/bashkir_verbs.py) and 📇 Turkish
  // (Türkiye Vault sheets, tools/turkish_verbs.py). Same card: tense tabs, + / − columns,
  // category chips, search, practice (forms hidden until tapped) and print. ----
  var HARM = { bashkir: [["калын", "ҡалын · back"], ["нечкә", "нәҙек · front"]], turkish: [["kalın", "kalın · back"], ["ince", "ince · front"]] };
  function isBack(word) {
    var m = String(word).toLowerCase().match(/[аәоөуүыеиэяюёaeıioöuü]/g) || [];
    for (var i = m.length - 1; i >= 0; i--) { if ("аоуыяюёaıou".indexOf(m[i]) >= 0) return true; if ("әөүеиэeiöü".indexOf(m[i]) >= 0) return false; }
    return true;
  }
  function tsState(pid) { state.ts = state.ts || {}; return state.ts[pid] || (state.ts[pid] = { q: "", cat: "All", prac: false, t: {} }); }
  function tsCat(pid, v) { return v.pre ? "Compound" : pid === "turkish" ? String(v.station || "Other").replace(/\s*\d+$/, "") : (v.cat || "Other"); }
  function tableCard(p, v, i) {
    var w = tsState(p.id), code = L(p).code, cmp = !!v.pre;
    var stem = v.infinitive.split(" ").pop().replace(/(mek|mak|ыу|еү|у|ү)$/, ""), b = v.back != null ? v.back : isBack(stem);
    var cur = w.t[i] || v.tenses[0].key, hn = HARM[p.id] || HARM.turkish;
    var h = '<article class="vcard ' + (cmp ? "cmp" : b ? "b" : "f") + '"><div class="head"><div class="hw" lang="' + code + '">' + esc(v.infinitive) +
      ' <button class="say" data-say="' + esc(v.infinitive) + '" title="Listen">🔊</button></div><div class="en">' + esc(v.english || "") + "</div>" +
      (v.tatar ? '<div class="gloss">Tatar twin: <span lang="tt">' + esc(v.tatar) + "</span></div>" : "") +
      '<div class="tags"><span class="tag h ' + (b ? "b" : "f") + '">' + (b ? hn[0][1] : hn[1][1]) + "</span>" +
      (cmp ? '<span class="tag cmp">compound</span>' : '<span class="tag">' + esc(tsCat(p.id, v)) + "</span>") + "</div></div>";
    h += '<div class="tense-tabs">' + v.tenses.map(function (x) {
      return '<button data-tst="' + i + ":" + esc(x.key) + '" class="' + (x.key === cur ? "on" : "") + '" title="' + esc(x.native || x.tr || "") + '">' + esc(x.en) + "</button>"; }).join("") + "</div>";
    v.tenses.forEach(function (x) {
      h += '<div class="tense-panel' + (x.key === cur ? " on" : "") + '"><div class="tname">' + esc(x.en) + ' · <span lang="' + code + '">' + esc(x.native || x.tr || "") + "</span>" +
        (x.suffix && x.suffix !== "—" ? ' · <span class="meta">' + esc(x.suffix) + "</span>" : "") + "</div>" +
        '<table><thead><tr><th></th><th>+ affirmative</th><th>− negative</th></tr></thead><tbody>' + x.rows.map(function (r) {
          return '<tr><td class="pers" lang="' + code + '">' + esc(r[0]) + "</td>" + [1, 2].map(function (k) {
            var f = r[k] || "…", pre = v.pre ? v.pre + " " : "", body = pre && f.indexOf(pre) === 0 ?
              '<span class="frozen">' + esc(pre) + '</span><span class="conj">' + esc(f.slice(pre.length)) + "</span>" : esc(f);
            return '<td class="' + (k === 2 ? "neg" : "aff") + '"><span class="reveal"' + (f === "…" ? "" : ' data-say="' + esc(f) + '"') + ' lang="' + code + '">' + body + "</span></td>";
          }).join("") + "</tr>";
        }).join("") + "</tbody></table></div>";
    });
    return h + (cmp ? '<div class="note">Only the last verb changes; <b lang="' + code + '">' + esc(v.pre) + "</b> stays frozen.</div>" : "") + "</article>";
  }
  function viewTableSheet(p, V, intro) {
    var w = tsState(p.id), q = w.q.trim().toLowerCase(), all = V.verbs || [], cats = ["All"];
    all.forEach(function (v) { var c = tsCat(p.id, v); if (cats.indexOf(c) < 0) cats.push(c); });
    var shown = [];
    all.forEach(function (v, i) {
      if ((w.cat === "All" || tsCat(p.id, v) === w.cat) && (!q || (v.infinitive + " " + (v.english || "") + " " + (v.tatar || "")).toLowerCase().indexOf(q) >= 0)) shown.push(tableCard(p, v, i));
    });
    var hn = HARM[p.id] || HARM.turkish;
    var h = '<p class="meta">' + intro + "</p>" +
      '<div class="ws-controls"><div class="row"><input id="tsq" class="search" placeholder="Search a verb (' + esc(lname(p)) + ' or English)" value="' + esc(w.q) + '">' +
      '<button id="tsprac" class="wsbtn' + (w.prac ? " on" : "") + '">' + (w.prac ? "🙈 Practice on" : "👁 Practice") + "</button>" +
      '<button id="wsprint" class="wsbtn">🖨 Print</button></div><div class="chips">' + cats.map(function (c) {
        return '<button class="chip' + (c === w.cat ? " on" : "") + (c === "Compound" ? " cmp" : "") + '" data-tscat="' + esc(c) + '">' + esc(c) + "</button>"; }).join("") + "</div></div>";
    h += '<div class="ws-legend"><span><i class="dot b"></i><b>' + esc(hn[0][1]) + "</b> vowels (а о у ы / a ı o u)</span><span><i class=\"dot f\"></i><b>" + esc(hn[1][1]) + "</b> vowels (ә ө ү е и / e i ö ü)</span>" +
      (all.some(function (v) { return v.pre; }) ? '<span><i class="dot c"></i><b>Compound</b>: frozen part grey, the changing verb in colour</span>' : "") + "<span>Tap a form to hear it</span></div>";
    if (w.prac) h += '<p class="meta">Practice: every form is hidden. Say it aloud, then tap to check.</p>';
    return h + '<div class="vgrid' + (w.prac ? " practice" : "") + '">' + shown.join("") + '</div><p class="count">' + shown.length + " of " + all.length + " verbs</p>";
  }
  function viewBaVerbs(p) {
    var V = (D.rooms || {}).baVerbs || { verbs: [] };
    return verbRoom(p, function () { return viewTableSheet(p, V, "The Tatar Verb Lab's verbs, in Bashkort: seven tenses, + and −, six persons, " + (V.filled || 0).toLocaleString() +
      " forms. Made with Apertium's Bashkir grammar and put right where it slips; trust your ear and your teacher first, and fix a cell in app/data/bashkir/verb_fixes.json."); });
  }

  // ---- ↔️ Side by side (one verb in Bashkort, Tatar and Turkish) and the drills for the table sheets
  // (🧱 Build, ✍️ Fill, 🔍 Pick: Bashkort and Turkish; the Tatar Verb Lab has its own). ----
  var VDM = [["sheet", "📇 Worksheet"], ["side", "↔️ Side by side"], ["build", "🧱 Build a form"], ["fill", "✍️ Fill in"], ["spot", "🔍 Pick the form"]];
  var TRIO = ["bashkir", "tatar", "turkish"], VDEN = ["I", "you", "he/she", "we", "you all", "they"], lastFill = 0;
  function sheetOf(pid) { return ((D.rooms || {})[pid === "bashkir" ? "baVerbs" : "trVerbs"] || {}).verbs || []; }
  function trioTable(pid, inf, t) {  // [tense name, [[+, −] for each of the six persons, or null]]
    if (pid === "tatar") {
      var v = conj().filter(function (x) { return x.inf === inf; })[0], k = E.TENSES[t][0], ps = personsFor(k);
      return [E.TENSES[t][2], [0, 1, 2, 3, 4, 5].map(function (q) { return ps.indexOf(q) < 0 ? null : [E.form(v, k, q, false).form, E.form(v, k, q, true).form]; })];
    }
    var x = sheetOf(pid).filter(function (y) { return y.infinitive === inf; })[0].tenses[t];
    return [x.native || x.tr, x.rows.map(function (r) { return [r[1], r[2]]; })];
  }
  function saySpan(pid, w) {
    var k = ((D.clips || {})[pid] || {})[tidy(w)], code = LANGS[pid].code;
    return k ? '<button class="cell" lang="' + code + '" data-vd="play|' + pid + "|" + k + '">' + esc(w) + "</button>" : '<span lang="' + code + '">' + esc(w) + "</span>";
  }
  function viewSide() {
    var S = state.side || (state.side = { i: 0, t: 0, n: 0 }), all = (D.rooms || {}).trios || [], x = all[S.i];
    var tabs = trioTable, cols = TRIO.map(function (pid) { return tabs(pid, x[pid], S.t); });
    var h = '<p class="meta">One verb in three languages, the same tense open in each. ' + all.length + " verbs, partnered by hand.</p>" +
      '<div class="triopick"><button class="btn" data-vd="step|-1" aria-label="Verb before">←</button><select id="vdpick" aria-label="Choose a verb">' + all.map(function (y, i) {
        return '<option value="' + i + '"' + (i === S.i ? " selected" : "") + ">" + esc(y.en + " · " + y.bashkir + " · " + y.tatar + " · " + y.turkish) + "</option>"; }).join("") +
      '</select><button class="btn" data-vd="step|1" aria-label="Next verb">→</button></div>' +
      '<div class="tense-tabs">' + sheetOf("bashkir")[0].tenses.map(function (y, i) { return '<button data-vd="tense|' + i + '" class="' + (i === S.t ? "on" : "") + '">' + esc(y.en) + "</button>"; }).join("") + "</div>" +
      '<div class="row"><button class="btn' + (S.n ? "" : " good") + '" aria-pressed="' + !S.n + '" data-vd="neg|0">+ yes</button> <button class="btn' + (S.n ? " good" : "") + '" aria-pressed="' + !!S.n + '" data-vd="neg|1">− not</button></div>';
    h += '<div class="triowrap"><table class="trio"><thead><tr><th></th>' + TRIO.map(function (pid, i) {
      return "<th><small>" + esc(LANGNAME[pid]) + "</small>" + saySpan(pid, x[pid]) + "<small>" + esc(cols[i][0]) + "</small></th>"; }).join("") + "</tr></thead><tbody>" +
      VDEN.map(function (en, q) { return "<tr><th>" + en + "</th>" + cols.map(function (c, i) { return "<td>" + (c[1][q] ? saySpan(TRIO[i], c[1][q][S.n]) : "<small>—</small>") + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div>";
    if (x.note) h += '<p class="note">💡 ' + esc(x.note) + "</p>";
    if (S.t === 2) h += '<p class="note">💡 All three can mean you did not see it yourself. In Bashkort and Tatar it is also “have done”.</p>';
    if (S.t === 4) h += '<p class="note">💡 Close, not equal: in Bashkort and Tatar this is “will, perhaps”; the Turkish form is mostly for habits and offers.</p>';
    return h + '<p class="meta">Green words have a recording: tap to hear them. The Bashkort forms are computer-made: trust your ear and your teacher first.</p>';
  }
  function vdTask(p, kind) {
    for (var k = 0; k < 60; k++) {
      var V = sheetOf(p.id), v = V[rnd(V.length)], x = v.tenses[rnd(v.tenses.length)], n = Math.random() < 0.3 ? 2 : 1;
      var rows = x.rows.filter(function (r) { return r[n] && !/^[…—–-]*$/.test(r[n]); }), r = rows[rnd(rows.length)];
      if (rows.length < 4) continue;
      var T = { pal: p.id, kind: kind, v: v, x: x, n: n, rows: rows, r: r, got: [], used: {}, ans: {}, done: false };
      if (kind === "spot") {
        var no = []; rows.forEach(function (o) { no.push(o[n]); });
        v.tenses.forEach(function (o) { o.rows.forEach(function (z) { if (z[0] === r[0]) no.push(z[n]); }); });
        no = shuffle(no.filter(function (f, i) { return f && f !== r[n] && no.indexOf(f) === i; })).slice(0, 3); if (no.length < 3) continue;
        T.opts = shuffle([r[n]].concat(no));
      }
      if (kind === "build") {
        // the part all persons share, then this person's own ending
        var s = rows[0][n]; rows.forEach(function (o) { while (o[n].indexOf(s) !== 0) s = s.slice(0, -1); });
        var end = r[n].slice(s.length); if (s.length < 2 || !end) continue;
        var more = rows.map(function (o) { return o[n].slice(s.length); }).filter(function (e, i, a) { return e && e !== end && a.indexOf(e) === i; });
        if (more.length < 2) continue;
        T.tiles = shuffle([s, end].concat(shuffle(more).slice(0, 3)));
      }
      return T;
    }
    return null;
  }
  function vdView(p, kind) {
    var T = state.vd; if (!T || T.pal !== p.id || T.kind !== kind) T = state.vd = vdTask(p, kind);
    if (!T) return '<div class="panel">No form to ask here yet.</div>';
    var code = L(p).code, want = T.r[T.n], who = VDEN[T.x.rows.indexOf(T.r)], s = vscore();
    var h = '<div class="panel card"><div class="big" lang="' + code + '"><b>' + esc(T.v.infinitive) + "</b></div><div>" + esc(T.v.english || "") + "</div><p>" + esc(T.x.en) +
      ' · <span lang="' + code + '">' + esc(T.x.native || T.x.tr || "") + "</span>" + (T.n === 2 ? " · <b>not</b>" : "") + (kind === "fill" ? "" : ' · <b lang="' + code + '">' + esc(T.r[0]) + "</b> (" + who + ")") + "</p>";
    var end = function () { return '<div class="rvres ' + (T.ok ? "yes" : "no") + '"><b>' + (T.ok ? "✓ Yes" : "Not quite. It is:") + '</b> <span class="big">' + saySpan(p.id, want) + "</span></div>"; };
    if (kind === "build") {
      h += '<div class="slot" lang="' + code + '">' + (esc(T.got.join("")) || "…") + "</div><p>" + T.tiles.map(function (x, i) {
        return '<button class="tile" data-vd="tile|' + i + '"' + (T.used[i] || T.done ? " disabled" : "") + ' lang="' + code + '">' + esc(x) + "</button>"; }).join(" ") + "</p>" +
        (T.done ? end() : '<p class="meta">First the part that stays, then the ending for ' + esc(T.r[0]) + '.</p><button data-vd="clear">Start again</button> ');
    } else if (kind === "spot") {
      h += "<p>" + T.opts.map(function (o, i) { return '<button class="tile big' + (T.done ? (o === want ? " good" : o === T.pick ? " bad" : "") : "") + '" data-vd="opt|' + i + '"' + (T.done ? " disabled" : "") + ' lang="' + code + '">' + esc(o) + "</button>"; }).join(" ") + "</p>" + (T.done ? end() : "");
    } else {
      h += '<table class="fill">' + T.rows.map(function (r, i) {
        var a = T.ans[i] || "", ok = plain(a) === plain(r[T.n]);
        return '<tr><th lang="' + code + '">' + esc(r[0]) + '</th><td><input data-vdfill="' + i + '" value="' + esc(a) + '" lang="' + code + '" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' + esc(r[0]) + '"' + (T.done ? " disabled" : "") + "></td><td>" +
          (T.done ? (ok ? "✅" : "❌ " + saySpan(p.id, r[T.n])) : "") + "</td></tr>"; }).join("") + "</table>" +
        (T.done ? "" : '<div class="rvkeys">' + RVL[p.id].split("").map(function (c) { return '<button class="btn" data-vd="key|' + c + '">' + c + "</button>"; }).join("") + '</div><button class="good" data-vd="check">Check</button> ');
    }
    return h + '<button data-vd="next">Next ➜</button></div><p class="meta">' + (s.tries ? (s.right || 0) + " right out of " + s.tries + " tries, all time. No streaks, no rush." : "Take your time.") +
      (p.id === "bashkir" ? " The Bashkort forms are computer-made; if your teacher says otherwise, your teacher is right." : "") + "</p>";
  }
  function verbRoom(p, sheet) {
    var m = tsState(p.id).mode || "sheet";
    return '<nav class="modes">' + VDM.map(function (x) { return '<button data-vd="mode|' + x[0] + '" aria-pressed="' + (x[0] === m) + '">' + x[1] + "</button>"; }).join("") + "</nav>" +
      (m === "sheet" ? sheet() : m === "side" ? viewSide() : vdView(p, m));
  }
  function vdDo(p, cmd) {
    var a = cmd.split("|"), T = state.vd, S = state.side, N = ((D.rooms || {}).trios || []).length, box;
    if (a[0] === "play") { play(D.palaces.filter(function (x) { return x.id === a[1]; })[0], a[2]); return; }
    if (a[0] === "mode") { tsState(p.id).mode = a[1]; state.vd = null; }
    else if (a[0] === "step") S.i = (S.i + +a[1] + N) % N;
    else if (a[0] === "tense") S.t = +a[1];
    else if (a[0] === "neg") S.n = +a[1];
    else if (a[0] === "next") { state.vd = null; lastFill = 0; }
    else if (a[0] === "clear") { T.got = []; T.used = {}; }
    else if (a[0] === "tile" && !T.done) {
      T.used[a[1]] = 1; T.got.push(T.tiles[+a[1]]);
      if (T.got.length === 2) { T.done = true; T.ok = T.got.join("") === T.r[T.n]; vmark(T.ok); }
    } else if (a[0] === "opt" && !T.done) { T.pick = T.opts[+a[1]]; T.done = true; T.ok = T.pick === T.r[T.n]; vmark(T.ok); }
    else if (a[0] === "check" && !T.done) { T.done = true; T.rows.forEach(function (r, i) { vmark(plain(T.ans[i] || "") === plain(r[T.n])); }); }
    else if (a[0] === "key") {
      box = document.querySelector('[data-vdfill="' + lastFill + '"]'); var at = box.selectionStart;
      box.value = box.value.slice(0, at) + a[1] + box.value.slice(box.selectionEnd); T.ans[lastFill] = box.value; box.focus(); box.setSelectionRange(at + 1, at + 1); return;
    }
    render();
    if (T && T.done && T.kind !== "fill" && /^(tile|opt)$/.test(a[0])) { var c = ((D.clips || {})[p.id] || {})[tidy(T.r[T.n])]; if (c) play(p, c); }
  }
  document.addEventListener("focusin", function (e) { if (e.target.dataset && e.target.dataset.vdfill != null) lastFill = +e.target.dataset.vdfill; });
  document.addEventListener("input", function (e) { if (e.target.dataset && e.target.dataset.vdfill != null && state.vd) state.vd.ans[e.target.dataset.vdfill] = e.target.value; });
  document.addEventListener("change", function (e) { if (e.target.id === "vdpick") { state.side.i = +e.target.value; render(); } });

  // ---- 👥 Conversations: eight short talks, the same in every Mind (app/data/shared/talks.json).
  // Listen to both, or take a part: your line waits in English until you have said it. ----
  function talks() { return (D.rooms || {}).talks || []; }
  function tk() { return state.tk || (state.tk = { id: null, part: "", at: 0, open: {}, en: true, four: false }); }
  function talkClip(pid, s) { return ((D.clips || {})[pid] || {})[tidy(s)]; }
  function viewTalks(p) {
    var K = tk(), code = L(p).code, t = talks().filter(function (x) { return x.id === K.id; })[0];
    if (!t) return '<p class="meta">Eight short talks for everyday moments. Listen to both people, then take one part yourself.</p><div class="talkgrid">' + talks().map(function (x) {
      return '<button class="panel talkcard" data-tk="open|' + x.id + '"><span class="big">' + x.icon + "</span><b>" + esc(x.name) + '</b><small lang="' + code + '">' + esc(x.lines[0][p.id]) + "</small></button>"; }).join("") + "</div>";
    var mine = K.part, own = 0, done = mine && K.at >= t.lines.length;
    var h = '<div class="crumbs"><button class="linkish" data-tk="close">👥 All conversations</button> › ' + t.icon + " " + esc(t.name) + "</div>" +
      '<nav class="modes">' + [["", "👂 Listen to both"], ["A", "🗣️ I am A"], ["B", "🗣️ I am B"]].map(function (m) { return '<button data-tk="part|' + m[0] + '" aria-pressed="' + (mine === m[0]) + '">' + m[1] + "</button>"; }).join("") + "</nav>" +
      '<div class="row">' + (mine ? "" : '<button class="btn good" data-tk="all">' + (K.auto ? "⏹ Stop" : "▶ Play the whole talk") + "</button> ") + '<button class="btn" aria-pressed="' + K.en + '" data-tk="en">' + (K.en ? "Hide the English" : "Show the English") + '</button> <button class="btn" aria-pressed="' + K.four + '" data-tk="four">' + (K.four ? "Only " + esc(lname(p)) : "All four languages") + "</button></div>";
    h += '<div class="talk">' + t.lines.map(function (l, i) {
      if (mine && i > K.at) return "";
      var k = talkClip(p.id, l[p.id]), wait = mine === l.who && i === K.at && !K.open[i], src = (l.src || {})[p.id]; if (!src) own++;
      if (wait) return '<div class="say ' + l.who + ' wait"><small>' + l.who + ' · your turn</small><b>' + esc(l.en) + '</b><button class="btn good" data-tk="show|' + i + '">I said it: show me</button></div>';
      return '<div class="say ' + l.who + (K.auto && K.now === i ? " now" : "") + '"><small>' + l.who + "</small><b>" + (k ? '<button class="cell" lang="' + code + '" data-tk="play|' + p.id + "|" + k + '">' + esc(l[p.id]) + "</button>" : '<span lang="' + code + '">' + esc(l[p.id]) + "</span>") + (src ? "" : ' <span title="Our own line, not yet read by a speaker">°</span>') + "</b>" +
        (K.en ? "<span>" + esc(l.en) + "</span>" : "") + (K.four ? D.palaces.filter(function (q) { return q.id !== p.id; }).map(function (q) { var c = talkClip(q.id, l[q.id]); return '<div class="also"><small>' + esc(lname(q)) + '</small><button class="linkish" lang="' + LANGS[q.id].code + '" data-tk="play|' + q.id + "|" + (c || "") + '"' + (c ? "" : " disabled") + ">" + esc(l[q.id]) + "</button></div>"; }).join("") : "") + "</div>"; }).join("") + "</div>";
    if (mine && !done && (t.lines[K.at].who !== mine || K.open[K.at])) h += '<button class="btn good" data-tk="next">' + (K.at + 1 < t.lines.length ? "Go on →" : "🕊️ Finish") + "</button>";
    if (done) h += '<div class="panel rvend"><h3>🏮 You held the whole talk</h3><button class="btn" data-tk="part|' + (mine === "A" ? "B" : "A") + '">Now be ' + (mine === "A" ? "B" : "A") + '</button> <button class="btn good" data-tk="close">Another talk</button></div>';
    return h + (own ? '<p class="meta">° our own line, not yet read by a speaker of ' + esc(lname(p)) + '. The others are from <a href="https://tatoeba.org" target="_blank" rel="noopener">Tatoeba</a> (CC BY 2.0).</p>' : "");
  }
  function talkAll(p, t) {
    var K = tk(), run = tourRun = {}; K.auto = true;
    (function line(i) {
      if (tourRun !== run || state.tab !== "talk" || K.id !== t.id || state.palace !== p.id) { if (tourRun === run) K.auto = false; return; }
      if (i >= t.lines.length) { K.auto = false; tourRun = null; render(); return; }
      K.now = i; render();
      sayAll(p, [{ w: t.lines[i][p.id], clip: talkClip(p.id, t.lines[i][p.id]) }], function () { return tourRun === run; }, function () { line(i + 1); }, 0);
    })(0);
  }
  function talkSay(p, t) { var l = t.lines[tk().at], k = l && talkClip(p.id, l[p.id]); if (k) play(p, k); }
  function talkDo(p, cmd) {
    var a = cmd.split("|"), K = tk(), t = talks().filter(function (x) { return x.id === K.id; })[0], was = K.auto;
    if (a[0] === "play") { if (was) { tourRun = null; K.auto = false; } play(D.palaces.filter(function (q) { return q.id === a[1]; })[0], a[2]); return; }
    if (was && a[0] !== "en" && a[0] !== "four") { tourRun = null; K.auto = false; hush(); }
    if (a[0] === "open") { K.id = a[1]; K.part = ""; K.at = 0; K.open = {}; }
    else if (a[0] === "close") K.id = null;
    else if (a[0] === "part") { K.part = a[1]; K.at = 0; K.open = {}; }
    else if (a[0] === "en") K.en = !K.en;
    else if (a[0] === "four") K.four = !K.four;
    else if (a[0] === "all") { if (!was) { talkAll(p, t); return; } }
    else if (a[0] === "show") K.open[a[1]] = 1;
    else if (a[0] === "next") { K.at++; if (K.at >= t.lines.length) { var j = jstore(); j.practices++; j.days[isoDay()] = 1; jsave(j); } }
    render();
    if (a[0] === "open" || a[0] === "close") window.scrollTo(0, 0);
    if (K.part && (a[0] === "show" || ((a[0] === "next" || a[0] === "part") && t.lines[K.at] && t.lines[K.at].who !== K.part))) talkSay(p, t);
  }

  // ---- 🎶 Şiir ve Şarkı (Turkish Mind): songs and poet-singers of the walk. No lyrics (they belong to their writers). ----
  function viewSongs(p) {
    var S = (D.rooms || {}).songs || [];
    var where = {}; p.wings.forEach(function (w) { where[w.name.split(" – ")[0]] = w.name; });
    return '<p class="meta">Songs and poet-singers tied to the places of the walk: title, who sings, who wrote it and our own one-line summary. Follow the links to hear them. No full lyrics here.</p>' +
      S.map(function (x) {
        return '<div class="panel"><div class="big"><button class="cell" data-say="' + esc(x.title) + '">🎵 ' + esc(x.title) + "</button></div>" +
          "<p><b>Sung by</b> " + esc(x.singer) + "<br><b>Written by</b> " + esc(x.writer) + (x.album ? "<br><b>Album</b> " + esc(x.album) + " (" + esc(x.year) + ")" : "") +
          (x.locus ? '<br><span class="meta">' + esc(where[x.locus] || x.locus) + "</span>" : "") + "</p><p><i>" + esc(x.summary) + "</i></p>" +
          (x.words && x.words.length ? "<p><b>Words from the palace:</b> " + x.words.map(function (w) { return '<button class="cell" data-say="' + esc(w) + '">' + esc(w) + "</button>"; }).join(" · ") + "</p>" : "") +
          '<p class="meta">Sources: ' + (x.sources || []).map(function (u, i) { return /^https?:/.test(u) ? '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + (i + 1) + "</a>" : esc(u); }).join(" · ") + "</p>" +
          (x.unsure ? '<p class="warn">⚠️ Still to check: ' + esc(x.unsure) + "</p>" : "") + "</div>";
      }).join("");
  }

  // ---- 🔤 Alphabet (Bashkort Mind): the 42 letters, the 9 that Russian lacks ----
  function viewAlphabet() {
    var A = (D.rooms || {}).alphabet || {}, SPECIAL = "ӘӨҮҒҠҢҘҪҺ";
    var IPA = { "Ә": "/æ/ · a in cat", "Ө": "/ø/ · German ö", "Ү": "/y/ · German ü", "Ғ": "/ʁ/ · a soft gh", "Ҡ": "/q/ · a k deep in the throat",
      "Ң": "/ŋ/ · ng in sing", "Ҙ": "/ð/ · th in this", "Ҫ": "/θ/ · th in think", "Һ": "/h/ · h in house" };
    return '<p class="meta">' + esc(A.description || "") + "</p><h3>📍 The complete alphabet (" + (A.full_alphabet || []).length + " letters)</h3>" +
      '<div class="abc">' + (A.full_alphabet || []).map(function (l) { return '<span class="' + (SPECIAL.indexOf(l) >= 0 ? "sp" : "") + '">' + esc(l) + "</span>"; }).join("") + "</div>" +
      '<p class="meta"><span class="abc-key">green</span> = the special Bashkir letters that Russian does not have</p>' +
      "<h3>🌟 The 9 special letters</h3>" + (A.special_letters || []).map(function (x) {
        var ex = String(x.example || "").split(" ")[0];
        return '<div class="panel abcrow"><span class="abcbig">' + esc(x.letter) + "</span><div><b>" + esc(x.name) + "</b> · " + esc(IPA[x.letter] || "") +
          "<br>🔊 " + esc(x.sound) + '<br>📍 Example: <button class="cell" data-say="' + esc(ex) + '" lang="ba">' + esc(x.example) + "</button></div></div>";
      }).join("");
  }

  // ---- ✨ Golden Light (Алтын Яҡты): the legacy proverb and the 10 stations of the Ural-Batyr walk ----
  var GLC = { emerald: "#00AF66", sky: "#0066B3", blue: "#0044AA", amber: "#d4af37", red: "#cc3333", purple: "#8B5CF6", orange: "#F97316", cyan: "#06B6D4", slate: "#64748B" };
  function viewGolden() {
    var G = (D.rooms || {}).golden || {}, T = G.title || {}, P = G.legacy_proverb || {}, S = G.memory_palace_stations || [];
    var i = Math.max(0, Math.min(S.length - 1, state.gl || 0)), x = S[i] || {}, col = GLC[x.color] || "#00AF66";
    return '<p class="meta"><i>' + esc(T.subtitle_bashkir || "") + "</i><br><i>" + esc(T.subtitle_english || "") + "</i></p>" +
      '<div class="proverb"><h3>🌟 The Legacy Proverb 🌟</h3><p class="pb"><button class="cell" data-say="' + esc(P.bashkir) + '" lang="ba">“' + esc(P.bashkir) + "”</button></p>" +
      '<p class="pe">“' + esc(P.english) + '”</p><p class="meta">🇷🇺 ' + esc(P.russian) + "<br>[" + esc(P.phonetic) + "]</p></div>" +
      "<p><i>This proverb anchors the Ural-Batyr mythology. When the hero Ural poured the waters of life for all rather than drinking them himself, he showed this truth: we live on through what we give. The sesen storytellers have passed it down for generations.</i></p>" +
      "<h3>🏰 The Memory Palace of the Ural-Batyr Epic</h3>" +
      '<div class="glnav">' + S.map(function (y, j) { return '<button class="pill" data-gl="' + j + '" aria-pressed="' + (j === i) + '" title="' + esc(y.title) + '">' + esc(y.icon || "📍") + "</button>"; }).join("") + "</div>" +
      (S.length ? '<div class="panel" style="border-left:6px solid ' + col + '"><div class="glhead"><span class="big">' + esc(x.icon) + '</span><span class="chip" style="background:' + col + ';color:#fff">Station ' + esc(x.id) + "</span></div>" +
        '<h2 style="color:' + col + '">' + esc(x.title) + '</h2><p class="big"><button class="cell" data-say="' + esc(x.bashkir) + '" lang="ba">' + esc(x.bashkir) + "</button></p><p>" + esc(x.summary) + "</p>" +
        '<div class="two"><div class="panel"><h4>🔑 Memory peg</h4><p><code>' + esc(x.memory_peg) + '</code></p></div><div class="panel"><h4>🎨 Picture it</h4><p>' + esc(x.memory_image) + "</p></div></div>" +
        '<h4>📚 Station vocabulary</h4><div class="grid">' + (x.vocab || []).map(function (v) {
          return '<div class="word"><div class="w"><button class="cell" data-say="' + esc(v.bashkir) + '" lang="ba">' + esc(v.bashkir) + '</button></div><div class="meta">[' + esc(v.phonetic) + ']</div><div class="en">' + esc(v.english) + "</div></div>"; }).join("") + "</div>" +
        '<div class="row"><button class="pill" data-gl="' + (i - 1) + '"' + (i ? "" : " disabled") + '>← Previous station</button> <button class="pill" data-gl="' + (i + 1) + '"' + (i < S.length - 1 ? "" : " disabled") + ">Next station →</button></div></div>" : "");
  }

  // ---- ⚖️ Independence (Бәйһеҙлек): the twelve reasons, as the Streamlit room shows them ----
  function viewIndependence() {
    var I = (D.rooms || {}).independence || {}, T = I.title || {};
    return "<h3>" + esc(T.subtitle || "") + '</h3><p class="meta"><i>By ' + esc(I.author || "") + " — " + esc(I.organization || "") + "</i></p>" +
      '<div class="scroll"><div class="big">📜⚖️📜</div><h3>A Declaration of Rights</h3><p><i>“International law supports self-determination for peoples under colonial rule.”</i></p></div>' +
      '<h3>The Twelve Reasons</h3><div class="two">' + (I.reasons || []).map(function (r) {
        return '<div class="panel reason"><div class="glhead"><span class="big">' + esc(r.icon) + '</span><span class="chip">Reason ' + esc(r.id) + "</span></div><h4>" + esc(r.title) + "</h4><p>" + esc(r.description) + '</p><p class="meta">🏷️ <button class="cell" data-say="' + esc(r.bashkir_term) + '" lang="ba">' + esc(r.bashkir_term) + "</button></p></div>";
      }).join("") + '</div><div class="scroll"><p class="big">📜 ⚖️ 📜</p><p><b><button class="cell" data-say="Халыҡ көсө — таш тишә" lang="ba">“Халыҡ көсө — таш тишә”</button></b><br><i>The people\'s strength pierces stone.</i></p></div>';
  }

  // ---- 📚 Four Birds of Ibn Arabi (app/data/bashkir/four_birds.json, shared with Streamlit) ----
  function viewBirds() {
    var B = (D.rooms || {}).birds || {}, K = B.kierkegaard || {}, W = B.wittgenstein || {};
    state.quiz = state.quiz || {};
    return '<p class="meta"><i>Understanding the cosmological framework of your learning journey.</i></p>' + (B.birds || []).map(function (b) {
      return '<div class="panel bird ' + esc(b.color) + '"><h3>' + esc(b.symbol) + " " + esc(b.name) + " — " + esc(b.english) + "</h3><p><i>Arabic: " + esc(b.arabic) + "</i></p>" +
        "<p><b>Domain:</b> " + esc(b.domain) + "<br><b>Location:</b> " + esc(b.locus) + "</p><p>" + esc(b.description) + "</p><p><b>Key vocabulary:</b> " +
        b.vocabulary.map(function (w) { return '<button class="cell" data-say="' + esc(w) + '" lang="ba">' + esc(w) + "</button>"; }).join(" ") + "</p></div>";
    }).join("") + "<h3>🎯 Test your understanding</h3>" + (B.quiz || []).map(function (q, i) {
      var a = state.quiz[i];
      return '<div class="panel"><p><b>' + esc(q.question) + '</b></p><div class="row">' + q.options.map(function (o) {
        var cls = a == null ? "" : o === q.correct ? " good" : o === a ? " bad" : "";
        return '<button class="pill' + cls + '" data-quiz="' + i + "|" + esc(o) + '">' + esc(o) + "</button>"; }).join(" ") + "</div>" +
        (a == null ? "" : "<p>" + (a === q.correct ? "✅ Correct!" : "❌ The correct answer is: " + esc(q.correct)) + "</p>") + "</div>";
    }).join("") + "<h3>🔄 Parallel frameworks: Ibn Arabi and Kierkegaard</h3>" +
      '<div class="scroll"><i>“' + esc(K.quote) + "”</i><br>— " + esc(K.source) + "</div>" +
      '<div class="two"><div><h4>Ibn Arabi\'s Four Birds</h4><ol>' + (B.birds || []).map(function (b) { return "<li>" + esc(b.symbol) + " <b>" + esc(b.name) + "</b> — " + esc(b.english) + "</li>"; }).join("") + "</ol></div>" +
      "<div><h4>Kierkegaard's Three Stages</h4><ol>" + (K.stages || []).map(function (s) { return "<li>" + esc(s[0]) + " <b>" + esc(s[1]) + "</b> — " + esc(s[2]) + "</li>"; }).join("") + "</ol><p><i>“" + esc(K.choosing) + "”</i></p></div></div>" +
      '<h3>The integration for language learning</h3><table class="tbl"><tr><th>Bird</th><th>Kierkegaard stage</th><th>Learning mode</th><th>Your task</th></tr>' +
      (B.integration || []).map(function (r) { return "<tr>" + r.map(function (c) { return "<td>" + esc(c) + "</td>"; }).join("") + "</tr>"; }).join("") + "</table>" +
      '<div class="scroll" style="border-color:#cc3333"><h4>🔇 The limit of language (Wittgenstein)</h4><p><i>“' + esc(W.quote) + "”</i> — " + esc(W.source) + "</p><p>" + esc(W.note) + '</p><p class="big">🔥🕊️</p></div>';
  }

  // ---- ⚔️ Ural-Batyr Epic: ten chapters, each with its story, memory palace, words and unveiling ----
  function viewEpic() {
    var E = (D.rooms || {}).epic || {}, C = E.chapters || [], P = E.legacy_proverb || {};
    var i = Math.max(0, Math.min(C.length - 1, state.ch || 0)), c = C[i] || {}, tab = state.chtab || "story", m = c.memory_palace || {};
    var TABS = [["story", "📜 Story"], ["palace", "🧠 Memory Palace"], ["vocab", "📚 Vocabulary"], ["unveil", "🌟 Unveiling"]];
    var body = tab === "story" ? "<h3>The Tale</h3>" + String(c.text || "").split(/\n\n+/).filter(function (x) { return x.trim(); }).map(function (x) { return "<p><i>" + esc(x.trim()) + "</i></p>"; }).join("") :
      tab === "palace" ? '<h3>🧠 Method of Loci</h3><div class="panel"><h4>🔑 Memory peg</h4><p class="big"><code>' + esc(m.peg) + '</code></p></div><div class="panel"><h4>🎨 Picture it</h4><p>' + esc(m.image) + '</p></div><p class="callout"><b>Technique:</b> ' + esc(m.technique) + "</p>" :
      tab === "vocab" ? '<h3>📚 Chapter vocabulary</h3><div class="grid">' + (c.vocabulary || []).map(function (v) {
          return '<div class="word"><div class="w"><button class="cell" data-say="' + esc(v.bashkir) + '" lang="ba">' + esc(v.bashkir) + '</button></div><div class="meta">[' + esc(v.phonetic) + ']</div><div class="en">' + esc(v.english) + "</div></div>"; }).join("") + "</div>" :
      '<h3>🌟 The Unveiling</h3><div class="scroll" style="text-align:left"><p>' + esc(c.unveiling) + "</p></div>" +
        (String(c.id) === "1" ? "<p><b>The duality of twins:</b> like Ural and Shulgen, twins carry the potential for both paths. One may seek the light, another may guard the depths. Both are needed: the hero who gives and the guardian who keeps memory in the dark.</p>" : "");
    return '<p class="meta"><i>The founding myth of the Bashkir people: 4,576 lines of heroic legend.</i></p>' +
      '<div class="scroll"><p class="big">✨ <b><button class="cell" data-say="' + esc(P.bashkir) + '" lang="ba">' + esc(P.bashkir) + "</button></b></p><p>" + esc(P.english) + '</p><p class="meta">[' + esc(P.phonetic) + "]</p></div>" +
      "<h3>📖 The ten chapters</h3>" + '<div class="glnav">' + C.map(function (y, j) { return '<button class="pill" data-ch="' + j + '" aria-pressed="' + (j === i) + '" title="' + esc(y.title) + '">' + esc(y.icon || "📖") + "</button>"; }).join("") + "</div>" +
      '<div class="panel bird ' + esc(String(c.bird || "").toLowerCase()) + '"><h2>' + esc(c.icon) + " Chapter " + esc(c.id) + ": " + esc(c.title) + '</h2><p class="big"><i><button class="cell" data-say="' + esc(c.bashkir) + '" lang="ba">' + esc(c.bashkir) + "</button></i></p>" +
      "<p><b>Bird guide:</b> " + esc(c.bird) + " · <b>Theme:</b> " + esc(c.summary) + "</p></div>" +
      '<div class="ttabs">' + TABS.map(function (t) { return '<button class="pill" data-chtab="' + t[0] + '" aria-pressed="' + (t[0] === tab) + '">' + t[1] + "</button>"; }).join("") + "</div>" + body +
      '<div class="row" style="display:flex;justify-content:space-between;align-items:center"><button class="pill" data-ch="' + (i - 1) + '"' + (i ? "" : " disabled") + '>← Previous chapter</button><b>Chapter ' + (i + 1) + " of " + C.length +
      '</b><button class="pill" data-ch="' + (i + 1) + '"' + (i < C.length - 1 ? "" : " disabled") + ">Next chapter →</button></div>";
  }

  // ---- 📖 Cultural Context (Bashkort Mind): eHRAF OCM classifications behind each word ----
  function viewCulture() {
    var K = (D.rooms || {}).culture || { labels: {}, groups: {}, words: [] }, L_ = K.labels, tab = state.cctab || "word";
    var TABS = [["word", "📄 Browse by word"], ["ocm", "📊 Browse by OCM"], ["theme", "🎨 Thematic groups"]];
    var h = '<p class="meta"><i>The anthropological depth behind each word, with eHRAF 2021 OCM classifications.</i></p>' +
      '<div class="ttabs">' + TABS.map(function (t) { return '<button class="pill" data-cctab="' + t[0] + '" aria-pressed="' + (t[0] === tab) + '">' + t[1] + "</button>"; }).join("") + "</div>";
    var en = {}; K.words.forEach(function (w) { en[w.w] = w.en; });
    if (tab === "word") {
      var cur = K.words.filter(function (w) { return w.w === state.ccw; })[0] || K.words[0] || {};
      h += '<label>Choose a word: <select id="ccw">' + K.words.map(function (w) { return '<option value="' + esc(w.w) + '"' + (w.w === cur.w ? " selected" : "") + ">" + esc(w.w) + " (" + esc(w.en) + ")</option>"; }).join("") + "</select></label>" +
        '<label class="small" style="margin-left:14px"><input type="checkbox" id="ccsens"' + (state.ccsens ? " checked" : "") + "> 🔓 Show sensitive sources</label>" +
        '<h2><button class="cell" data-say="' + esc(cur.w) + '" lang="ba">' + esc(cur.w) + "</button> — " + esc(cur.en) + "</h2>" +
        ((cur.codes || []).length ? "<h3>🏷️ OCM categories (eHRAF 2021)</h3><ul>" + cur.codes.map(function (c) { return "<li><b>" + esc(c) + "</b>: " + esc(L_[c] || "Category " + c) + "</li>"; }).join("") + "</ul>" : "") +
        (cur.sig ? '<h3>📜 Cultural significance</h3><div class="scroll" style="text-align:left">' + esc(cur.sig) + "</div>" : "") +
        ((cur.src || []).length ? "<h3>📚 Sources</h3><ul>" + cur.src.map(function (x) { return "<li>" + (typeof x === "object" ? esc(x.author) + " (" + esc(x.year) + "). <i>" + esc(x.title) + "</i>" : esc(x)) + "</li>"; }).join("") + "</ul>" : "") +
        (cur.sens && cur.sens.has_sensitive_context && state.ccsens ? '<h3>⚠️ Sensitivity context</h3><p class="warn">' + esc(cur.sens.note || "This topic has sensitive political context.") + "</p>" : "");
    } else if (tab === "ocm") {
      var codes = []; K.words.forEach(function (w) { w.own.forEach(function (c) { if (codes.indexOf(c) < 0) codes.push(c); }); }); codes.sort();
      var sel = codes.indexOf(state.ccode) >= 0 ? state.ccode : codes[0];
      h += '<label>OCM category: <select id="ccode">' + codes.map(function (c) { return '<option value="' + esc(c) + '"' + (c === sel ? " selected" : "") + ">" + esc(c) + ": " + esc(L_[c] || "Unknown") + "</option>"; }).join("") + "</select></label>" +
        "<h3>" + esc(L_[sel] || "Category " + sel) + "</h3><ul>" + K.words.filter(function (w) { return w.own.indexOf(sel) >= 0; }).map(function (w) {
          return '<li><button class="cell" data-say="' + esc(w.w) + '" lang="ba">' + esc(w.w) + "</button> (" + esc(w.en) + ")</li>"; }).join("") + "</ul>";
    } else {
      h += Object.keys(K.groups).map(function (k) {
        var g = K.groups[k];
        return "<details><summary>🎨 " + esc(g.display_name || k.replace(/_/g, " ")) + "</summary>" +
          ((g.ocm_codes || []).length ? "<p><b>OCM codes:</b> " + g.ocm_codes.map(function (c) { return esc(c) + ": " + esc(L_[c] || "Unknown"); }).join(", ") + "</p>" : "") +
          "<p><b>Words:</b> " + (g.words || []).map(function (w) { return '<button class="cell" data-say="' + esc(w) + '" lang="ba">' + esc(w) + "</button>" + (en[w] ? " (" + esc(en[w]) + ")" : ""); }).join(" | ") + "</p></details>";
      }).join("") || "<p>No thematic groups defined yet.</p>";
    }
    return h;
  }

  // ---- 🌟 Truth Unveiled: proverbs, timeline, cultural facts and the duality of Ural and Shulgen ----
  function viewTruth() {
    var jt = jstore(); if (!jt.truth) { jt.truth = isoDay(); jsave(jt); }
    var T = (D.rooms || {}).truth || {}, G = (D.rooms || {}).golden || {}, P = G.legacy_proverb || {}, tab = state.tutab || "prov";
    var TABS = [["prov", "📜 Proverbs"], ["time", "⏳ Timeline"], ["facts", "📍 Cultural Facts"], ["dual", "🔥 The Duality"]];
    function filt(list, key, id, dflt) {
      var cats = []; list.forEach(function (x) { var c = x[key] || dflt; if (cats.indexOf(c) < 0) cats.push(c); });
      var cur = state[id] || "All";
      return { html: '<label>Filter by theme: <select id="' + id + '"><option>All</option>' + cats.map(function (c) { return "<option" + (c === cur ? " selected" : "") + ">" + esc(c) + "</option>"; }).join("") + "</select></label>",
        list: list.filter(function (x) { return cur === "All" || (x[key] || dflt) === cur; }) };
    }
    var body;
    if (tab === "prov") {
      var f = filt(T.proverbs || [], "category", "tuprov", "General");
      body = "<h3>📜 Bashkir proverbs — Мәҡәлдәр</h3>" + f.html + f.list.map(function (x) {
        return '<div class="panel" style="border-left:5px solid #d4af37"><span class="chip" style="background:#d4af37">' + esc(x.category || "General") + '</span><p class="big"><button class="cell" data-say="' + esc(x.bashkir) + '" lang="ba">' + esc(x.bashkir) + "</button></p><p>🇷🇺 " + esc(x.russian) + "</p><p>🇬🇧 " + esc(x.english) + "</p></div>"; }).join("");
    } else if (tab === "time") {
      body = "<h3>⏳ Historical timeline — Тарих юлы</h3>" + (T.timeline || []).map(function (x) { return '<div class="tl"><b>' + esc(x.year) + "</b><span>" + esc(x.event) + "</span></div>"; }).join("");
    } else if (tab === "facts") {
      var CC = { history: "#0066B3", culture: "#00AF66", geography: "#d4af37", language: "#cc3333" }, g = filt(T.facts || [], "category", "tufact", "general");
      body = "<h3>📍 Cultural facts — Мәҙәниәт</h3>" + g.html + g.list.map(function (x) {
        return '<div class="panel"><div class="glhead"><span class="chip" style="background:' + (CC[x.category] || "#666") + '">' + esc(String(x.category || "general").toUpperCase()) + '</span><span class="meta">' + esc(x.year || "") + '</span></div><h4 style="color:#00af66">' + esc(x.title) + "</h4><p>" + esc(x.content) + "</p></div>"; }).join("");
    } else {
      body = '<h3>🔥 The duality: Ural and Shulgen</h3><div class="two"><div class="panel bird eagle"><h3>⛰️ URAL</h3><p><b>The path of light</b></p><p><b>Choice:</b> sacrifice for all<br><b>Symbol:</b> the mountains<br><b>Legacy:</b> eternal protection</p>' +
        "<p><i>“I am not dying; I am becoming something greater. These mountains will be my body, and I will protect our people forever.”</i></p><p><b>Lesson:</b> true immortality comes through selfless action. The hero who gives everything gains everything.</p></div>" +
        '<div class="panel bird crow"><h3>🌊 SHULGEN</h3><p><b>The path of depth</b></p><p><b>Choice:</b> power over love<br><b>Symbol:</b> the cave<br><b>Legacy:</b> guardian of memory</p>' +
        "<p><i>“Brother... I see now what I became. Forgive me...”</i> — Shulgen's last words</p><p><b>Redemption:</b> Shulgan-Tash cave holds paintings about 16,000 years old. The one who fell guards the ancient memory in the dark.</p></div></div>" +
        "<h3>The unity of opposites</h3><p>In Bashkir philosophy, Ural and Shulgen are not simply good and evil: they are complementary forces. The mountains rise into light; the caves descend into memory. Both are needed.</p>" +
        "<p><b>For twins:</b> you carry both paths within you. One may be called to shine in the world; another to preserve and protect from the depths. Neither path is lesser. Together you form something whole, like the mountains and the caves of Bashkortostan.</p>" +
        '<p><i>“<button class="cell" data-say="Батыр үлмәй, аты ҡала" lang="ba">Батыр үлмәй, аты ҡала</button>”</i> — the hero doesn\'t die, his name remains.</p>' +
        '<div class="scroll"><p>⛰️ The Ural Mountains are Ural-Batyr\'s body.<br>🌊 Shulgan-Tash cave holds Shulgen\'s memory.<br>🌟 Together, they are Bashkortostan.</p></div>';
    }
    return '<p class="meta"><i>The Golden Light: proverbs, timeline and the deeper knowledge.</i></p>' +
      '<div class="scroll" style="border-color:#d4af37"><h3 style="color:#b8860b">✨ Алтын Яҡты — Golden Light ✨</h3><p class="big"><b><button class="cell" data-say="' + esc(P.bashkir) + '" lang="ba">“' + esc(P.bashkir) + "”</button></b></p><p><i>“" + esc(P.english) + '”</i></p><p class="meta">[' + esc(P.phonetic) + "]</p></div>" +
      '<div class="ttabs">' + TABS.map(function (t) { return '<button class="pill" data-tutab="' + t[0] + '" aria-pressed="' + (t[0] === tab) + '">' + t[1] + "</button>"; }).join("") + "</div>" + body;
  }

  // ---- 📥 Study files: take BashTat with you ----
  function viewStudy() {
    var one = HOSTED ? D.raw + "web/bashtat.html" : (CLIPROOT === "../" ? "../web/bashtat.html" : "bashtat.html");
    return '<div class="panel"><h4>One file</h4><p><a class="pill" href="' + esc(one) + '" download>⬇️ bashtat.html</a> runs in any browser with no install: ' +
      "every palace, the walk, word cards, Review, the dictionaries and sentences. Clips play from next to it or online.</p></div>" +
      '<div class="panel"><h4>Everything offline, Anki and print</h4><p>These are made on the PC from the repo folder:</p><ul>' +
      "<li><b>Zip with every clip and the walk paintings</b> (Bashkir, Tatar, Turkish, Russian): <code>python -c \"import sys; sys.path.insert(0,'tools'); import build_explorer as b; open('BashTat.zip','wb').write(b.study_zip())\"</code></li>" +
      "<li><b>Anki deck</b> (four sub-decks): <code>python tools/build_anki.py</code></li>" +
      "<li><b>Study PDF</b> with a ▶ link and QR code per word: <code>python tools/build_pdf.py</code></li></ul>" +
      '<p class="meta">The old Streamlit app still has one-click buttons for these until this room gets them.</p></div>';
  }

  // The rooms, in the Streamlit app's order and with its names; [id, label, only these palaces]
  // ---- 🧘 Sacred Practice, 📈 Your Journey (every Mind) and 📚 The Eleven Pillars (Bashkort Mind).
  // Lists come from app/data/shared/practice.json, the same file the Streamlit rooms read.
  // Your progress here stays in this browser (localStorage "bashtat-journey-v1"). ----
  var JKEY = "bashtat-journey-v1", LANGNAME = { bashkir: "Bashkir", tatar: "Tatar", turkish: "Turkish", russian: "Russian" };
  function jstore() { try { var j = JSON.parse(localStorage.getItem(JKEY) || "{}"); } catch (e) { j = {}; }
    j.reviews = j.reviews || 0; j.days = j.days || {}; j.refl = j.refl || []; j.logi = j.logi || []; j.practices = j.practices || 0; j.ms = j.ms || {}; return j; }
  function jsave(j) { try { localStorage.setItem(JKEY, JSON.stringify(j)); } catch (e) { /* private mode */ } }
  function isoDay() { return new Date().toISOString().slice(0, 10); }
  function lname(p) { return LANGNAME[(p || palace()).id] || "Bashkir"; }
  function PR() { return (D.rooms || {}).practice || {}; }
  function mastered(p) { var r = rstore(); return allWords(p).filter(function (w) { var c = r[cardKey(p, w)]; return c && c.box >= 3; }).length; }
  function quote(lines) { return '<div class="scroll"><p><i>' + lines.join("</i></p><p><i>") + "</i></p></div>"; }
  function bar(f) { return '<div class="bar"><div style="width:' + Math.round(Math.max(0, Math.min(1, f)) * 100) + '%"></div></div>'; }
  var timer = null;
  function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }
  // A guided timer: steps = [[text, seconds], ...]; the bar and text live in #ptimer.
  function runTimer(steps, done) {
    stopTimer();
    var total = steps.reduce(function (a, s) { return a + s[1]; }, 0), t = 0;
    function show() {
      var el = document.getElementById("ptimer"); if (!el) { stopTimer(); return; }
      var acc = 0, txt = steps[steps.length - 1][0];
      for (var i = 0; i < steps.length; i++) { if (t < acc + steps[i][1]) { txt = steps[i][0]; break; } acc += steps[i][1]; }
      el.innerHTML = "<p><b>" + esc(txt) + "</b></p>" + bar(t / total) + '<p class="meta">' + (total - t) + " s left</p>";
    }
    show();
    timer = setInterval(function () {
      t++;
      if (t >= total) { stopTimer(); var el = document.getElementById("ptimer"); if (el) { el.innerHTML = '<p class="ok">' + esc(done) + "</p>" + bar(1); } var j = jstore(); j.practices++; jsave(j); return; }
      show();
    }, 1000);
  }
  function viewSacred(p) {
    var tab = state.sptab || "breath", lang = lname(p), j = jstore(), P = PR();
    var TABS = [["breath", "🌬️ Breathing Practice"], ["logi", "🛡️ Logismoi Awareness"], ["silence", "🤫 The Silence"], ["self", "📿 Self-Acting Progress"]];
    var body;
    if (tab === "breath") {
      var ws = allWords(p).slice(0, 20), cur = ws.filter(function (w) { return w.w === state.spw; })[0] || ws[0] || { w: "", en: "" };
      body = "<h3>🌬️ Breathing Practice</h3><p><i>Adapted from the Hesychastic tradition of the Way of a Pilgrim</i></p>" +
        "<blockquote>“Sit down alone and in silence. Lower your head, shut your eyes, breathe out gently, and imagine yourself looking into your own heart.” — Saint Simeon the New Theologian</blockquote>" +
        "<ol><li><b>Inhale (4 counts):</b> see the " + esc(lang) + " word in your mind</li><li><b>Hold (2 counts):</b> feel its meaning settle in your heart</li>" +
        "<li><b>Exhale (4 counts):</b> speak the word aloud</li><li><b>Rest (2 counts):</b> let it settle like snow on Yamantau</li></ol>" +
        '<label>Choose a word to practise: <select id="spw">' + ws.map(function (w) { return "<option" + (w.w === cur.w ? " selected" : "") + ">" + esc(w.w) + "</option>"; }).join("") + "</select></label>" +
        '<div class="panel" style="text-align:center"><p class="big" style="font-size:2.5rem"><button class="cell" data-say="' + esc(cur.w) + '">' + esc(cur.w) + "</button></p><p>" + esc(cur.en) + "</p></div>" +
        '<button class="btn" id="spbreath">🌬️ Begin 24-second breathing practice</button><div id="ptimer"></div>';
    } else if (tab === "logi") {
      var counts = {}; j.logi.forEach(function (x) { counts[x.x] = (counts[x.x] || 0) + 1; });
      var top = Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; }).slice(0, 5);
      body = "<h3>🛡️ Logismoi Awareness</h3><p><i>From the Athonite tradition of Father Maximos</i></p>" +
        "<blockquote>“Logismoi are like airplanes. If there's no airport, they can't land. If we don't allow a logismos to land inside the depths of our hearts and minds, even if it bothers us, we should never be afraid of it.” — Father Maximos</blockquote>" +
        "<p><b>What are logismoi?</b> Thoughts of special quality and power: not ordinary thoughts but penetrating forces that can pull us away from practice. In language learning, they are the distractions that pull us away from focused study.</p>" +
        "<p><b>The five stages of a logismos:</b></p><ol><li><b>Assault:</b> the thought first attacks (“Check your phone”)</li><li><b>Interaction:</b> you begin to engage with it</li><li><b>Consent:</b> you accept the distraction</li><li><b>Captivity:</b> the distraction takes residence</li><li><b>Passion:</b> it becomes habitual</li></ol>" +
        "<p><b>Way through:</b> Notice → Refuse → Return to practice</p><hr><h4>📝 Track your logismoi</h4>" +
        '<label>What distracted you today? <select id="splogi">' + (P.distractions || []).map(function (d) { return "<option>" + esc(d) + "</option>"; }).join("") + "</select></label> " +
        '<label>Notes (optional): <input id="splnote" type="text"></label> <button class="btn" id="splsave">Record logismos</button>' +
        (state.spmsg ? '<p class="ok">' + esc(state.spmsg) + "</p>" : "") +
        (top.length ? "<h4>Your logismoi patterns</h4><ul>" + top.map(function (k) { return "<li><b>" + esc(k) + "</b>: " + counts[k] + " times</li>"; }).join("") + "</ul>" : "");
    } else if (tab === "silence") {
      body = "<h3>🤫 The Silence</h3><p><i>From Wittgenstein and the apophatic tradition</i></p>" +
        "<blockquote>“Whereof one cannot speak, thereof one must be silent.” — Wittgenstein, Tractatus 7</blockquote>" +
        "<blockquote>“There are indeed, things that are inexpressible. They show themselves. That is the mystical.” — Wittgenstein, Tractatus 6.522</blockquote>" +
        "<p><b>The practice of unknowing.</b> Some things cannot be learned through words alone. The deepest knowledge of a language comes not from definitions but from <i>dwelling</i> in it.</p>" +
        "<p>Tyler names six “strategies of unknowing”:</p><ol><li>Direction of locution (speaking to oneself)</li><li>Contradiction (holding paradoxes)</li><li>Avoiding conclusions (remaining open)</li><li>Disorientation (breaking expectations)</li><li>Humour (lightness amid depth)</li><li>Ordinary speech (simplicity)</li></ol>" +
        "<p>Sit for 2 minutes in silence. Let " + esc(lang) + " words arise naturally. Do not force them. Simply be present.</p>" +
        '<button class="btn" id="spsilence">🤫 Begin 2-minute silence</button><div id="ptimer"></div>';
    } else {
      var m = mastered(p), st = m < 50 ? ["🌱 Beginning", "Each word requires conscious effort. This is normal.", m / 50] : m < 200 ? ["🌿 Ease", "Words are becoming familiar. Practice is easier.", (m - 50) / 150] :
        m < 500 ? ["🌳 Delight", "You find joy in simple sentences. Keep going!", (m - 200) / 300] : ["🌟 Self-Acting", lang + " is becoming part of you.", 1];
      body = "<h3>📿 Self-Acting Progress</h3><p><i>From the Way of a Pilgrim</i></p><p>The Pilgrim describes a progression in prayer practice:</p>" +
        '<table class="vt"><tr><th>Stage</th><th>Prayers a day</th><th>Experience</th></tr><tr><td>Beginning</td><td>3,000</td><td>“Effort required”</td></tr><tr><td>Ease</td><td>6,000</td><td>“Became easy and pleasant”</td></tr><tr><td>Delight</td><td>12,000</td><td>“Joy and delight”</td></tr><tr><td>Self-Acting</td><td>Continuous</td><td>“The prayer filled my consciousness”</td></tr></table>' +
        "<p><b>Applied to language learning:</b></p>" +
        '<table class="vt"><tr><th>Stage</th><th>Words mastered</th><th>Reviews</th><th>Experience</th></tr><tr><td>Beginning</td><td>0–50</td><td>0–100</td><td>Conscious effort</td></tr><tr><td>Ease</td><td>50–200</td><td>100–500</td><td>Growing comfort</td></tr><tr><td>Delight</td><td>200–500</td><td>500–2,000</td><td>Joy in simple sentences</td></tr><tr><td>Self-Acting</td><td>500+</td><td>2,000+</td><td>' + esc(lang) + " arises naturally</td></tr></table>" +
        '<div class="panel"><h3>' + st[0] + "</h3><p>" + esc(st[1]) + "</p><p><b>Words mastered</b> (box 3 or higher in 🔄 Review): " + m + "</p><p><b>Total reviews:</b> " + j.reviews + "</p><p><b>Sacred practices:</b> " + j.practices + "</p>" + bar(st[2]) + "</div>" +
        "<blockquote>“I spent the entire summer continuously repeating the Jesus Prayer… all thoughts seemed to vanish on their own… without any effort.” — The Pilgrim</blockquote>" +
        "<p><i>Your goal: when " + esc(lang) + " words arise naturally, without effort, you will have reached self-acting fluency.</i></p>";
    }
    return '<p class="meta"><i>Contemplative exercises for language learning transformation</i></p>' +
      quote(["“May the remembrance of Jesus unite with your breathing.” — Saint John of the Ladder", "“The prayer alone filled my consciousness.” — The Way of a Pilgrim"]) +
      '<div class="ttabs">' + TABS.map(function (t) { return '<button class="pill" data-sptab="' + t[0] + '" aria-pressed="' + (t[0] === tab) + '">' + t[1] + "</button>"; }).join("") + "</div>" + body;
  }
  // 🧭 Rules of the walk (Ricci's rule and the older rules it grew from): shown only here, in Your Journey.
  function walkRules() {
    var R = PR().walkRules;
    if (!R || !R.rules) return "";
    return '<h3>🧭 Rules of the walk</h3><p><i>' + esc(R.intro) + '</i></p><div class="three">' + R.rules.map(function (r) {
      return '<div class="panel"><h4>' + esc(r.name) + "</h4><p>" + esc(r.rule) + '</p><p class="meta">In BashTat: ' + esc(r.here) + '</p><p class="meta"><small>' + esc(r.source) + "</small></p></div>";
    }).join("") + "</div><hr>";
  }
  function viewJourney(p) {
    var j = jstore(), lang = lname(p), m = mastered(p), lit = store(), P = PR();
    var stations = 0; p.wings.forEach(function (w) { w.stations.forEach(function (s) { if (lit[s.id]) stations++; }); });
    var days = Object.keys(j.days).length;
    var aes = Math.min(100, m * 2 + stations * 5), eth = Math.min(100, Math.floor(j.reviews / 5) + days * 3),
      rel = Math.min(100, (j.truth ? 50 : 0) + j.refl.length * 10 + Math.floor(m / 5));
    var stage = rel >= 50 ? ["🟣 Religious (Identity Seeker)", "Faith is: that the self in being itself and in wanting to be itself is grounded transparently in God."] :
      eth >= 50 ? ["🟡 Ethical (Committed Learner)", "The act of choosing is a literal and strict expression of the ethical."] :
      ["🔵 Aesthetic (Curious Explorer)", "The aesthetic factor in a person is that by which he is immediately what he is."];
    var now = isoDay(), MS = [["first_word", "🌱 First word mastered", m >= 1], ["first_lantern", "🏮 First lantern lit", stations >= 1], ["truth", "🌟 Truth Unveiled visited", !!j.truth],
      ["fifty", "🌿 50 words mastered", m >= 50], ["hundred", "🌳 100 words mastered", m >= 100], ["two_hundred", "🏔️ 200 words mastered", m >= 200], ["five_hundred", "⭐ 500 words mastered", m >= 500]];
    var changed = false; MS.forEach(function (x) { if (x[2] && !j.ms[p.id + ":" + x[0]]) { j.ms[p.id + ":" + x[0]] = now; changed = true; } });
    if (changed) jsave(j);
    var prompts = (P.prompts || [""]).map(function (s) { return s.replace(/\{lang\}/g, lang); }), today = prompts[new Date().getDate() % prompts.length];
    function col(cls, head, sub, score, items) {
      return '<div class="panel bird ' + cls + '"><h4>' + head + "</h4><p><i>" + sub + "</i></p>" + bar(score / 100) + "<p><b>" + score + "%</b> complete</p><ul>" +
        items.map(function (x) { return "<li>" + esc(x[0]) + " " + (x[1] ? "✓" : "○") + "</li>"; }).join("") + "</ul></div>";
    }
    return '<p class="meta"><i>Track your progression through the stages of learning</i></p>' +
      quote(["“The question is, under what categories one wants to contemplate the entire world and would oneself live.” — Kierkegaard, Either/Or"]) +
      "<h3>Current stage: " + stage[0] + "</h3><p><i>“" + esc(stage[1]) + "”</i> — Kierkegaard</p><hr><h3>The three stages</h3>" +
      '<div class="three">' +
      col("eagle", "🔵 AESTHETIC", "Curiosity &amp; exploration", aes, [["Light a lantern in the Palace", stations >= 1], ["Try a Sacred Practice", j.practices >= 1], ["Master 10 words", m >= 10]]) +
      col("ringdove", "🟡 ETHICAL", "Commitment &amp; duty", eth, [["Daily practice (50 reviews)", j.reviews >= 50], ["100+ reviews", j.reviews >= 100], ["Build 5 sentences", bstore().length >= 5]]) +
      col("anqa", "🟣 RELIGIOUS", "Identity &amp; transformation", rel, [["Truth Unveiled", !!j.truth], ["Reflect on your journey (3)", j.refl.length >= 3], ["500+ words", m >= 500]]) + "</div>" +
      '<p class="meta">Counted in this browser: ' + m + " words mastered (box 3+ in 🔄 Review), " + stations + " lanterns lit, " + j.reviews + " reviews on " + days + " days.</p><hr>" +
      walkRules() +
      "<h3>📝 Reflection journal</h3><p><i>“Choose, and you shall see what validity there is in it.”</i> — Kierkegaard</p><p><b>Today's prompt:</b> <i>" + esc(today) + "</i></p>" +
      '<textarea id="jrefl" rows="6" style="width:100%"></textarea><p><button class="btn" id="jsave" data-prompt="' + esc(today) + '">Save reflection</button></p>' +
      (state.jmsg ? '<p class="ok">' + esc(state.jmsg) + "</p>" : "") +
      (j.refl.length ? "<details><summary>📖 Previous reflections (" + j.refl.length + ")</summary>" + j.refl.slice(-10).reverse().map(function (e) {
        return "<p><b>" + esc(e.d) + "</b> — <i>" + esc(e.p) + "</i></p><blockquote>" + esc(e.t) + "</blockquote>"; }).join("") + "</details>" : "") +
      "<hr><h3>🎯 Milestones</h3>" + MS.map(function (x) { var d = j.ms[p.id + ":" + x[0]]; return "<p>" + (d ? "✅ <b>" + esc(x[1]) + "</b> — " + esc(d) : "⬜ " + esc(x[1]) + " — <i>not yet</i>") + "</p>"; }).join("");
  }
  function viewPillars() {
    var P = PR();
    var LAYERS = [["7", "IMAGINATIVE EMBODIMENT (Le Guin)", "The memory palace itself: maps, journeys"], ["6", "CULTURAL PATHOLOGY DIAGNOSIS (Coombes/Dalrymple)", "What NOT to do; why Bashkir preservation matters"],
      ["5", "LIFEWORLD ANCHORING (Eriksen, Kirsch)", "Bashkir communities, indigenous self-determination"], ["4", "MYSTICAL & INEFFABLE (Tyler, Wittgenstein, Ibn Arabi)", "What can only be SHOWN, not said"],
      ["3", "EXISTENTIAL COMMITMENT (Kierkegaard)", "Knowledge is LIVED, not just understood"], ["2", "PHILOSOPHICAL FOUNDATIONS (Plato)", "Archetypal questions; dialogical inquiry"],
      ["1", "LOGICAL CRITERIA (Hurley, Wittgenstein)", "What counts as valid knowledge; limits of language"]];
    return '<p class="meta"><i>The epistemological foundation of the Bashkir Memory Palace</i></p>' +
      quote(["“This is not a random library but a blueprint for ethical, rigorous, responsive knowledge preservation.” — The Epistemology Blueprint"]) +
      "<p>This app draws on <b>14 foundational texts</b> organised into a seven-layer system. This page explains the foundations, so you understand not just <i>what</i> you're learning but <i>how</i> the system is designed to help you learn.</p><hr>" +
      "<h3>The seven-layer architecture</h3>" + LAYERS.map(function (l) { return '<div class="panel" style="padding:8px 14px;margin:6px 0"><b>Layer ' + l[0] + " · " + esc(l[1]) + '</b><br><span class="meta">→ ' + esc(l[2]) + "</span></div>"; }).join("") +
      "<hr><h3>The eleven works</h3>" + (P.works || []).map(function (w) {
        return "<details><summary>" + esc(w.icon) + " " + esc(w.title) + " — " + esc(w.author) + "</summary><p><b>Layer:</b> " + esc(w.layer) + "</p><p><b>Function:</b> " + esc(w.function) + "</p><p><b>Key concept:</b> <i>" + esc(w.key_concept) + "</i></p></details>"; }).join("") +
      "<hr><h3>The three mystical texts (additional)</h3>" + (P.mystical || []).map(function (t) {
        return "<details><summary>" + esc(t.icon) + " " + esc(t.title) + " — " + esc(t.tradition) + "</summary><p><b>Contribution:</b> " + esc(t.contribution) + "</p></details>"; }).join("") +
      "<hr><h3>How they work together</h3><p>The 14 texts form a <b>mutually constraining system</b>:</p><ol>" +
      "<li><b>Logic (Hurley, Wittgenstein)</b> provides precision and marks where language fails</li><li><b>Philosophy (Plato, Kierkegaard)</b> poses eternal questions and demands lived commitment</li>" +
      "<li><b>Mysticism (Tyler, Ibn Arabi, Pilgrim, Maximos)</b> engages the transcendent through practice</li><li><b>Anthropology (Eriksen, Kirsch)</b> grounds everything in actual communities</li>" +
      "<li><b>Ethics (Coombes/Dalrymple)</b> diagnoses failure and motivates better design</li><li><b>Imagination (Le Guin)</b> embodies it all in navigable worlds</li></ol>" +
      "<p><b>The result is a learning system that is:</b></p><ul><li>✅ Philosophically rigorous</li><li>✅ Culturally respectful</li><li>✅ Pedagogically transformative</li><li>✅ Alert to power and pathology</li><li>✅ Open to the transcendent</li><li>✅ Navigable and alive</li></ul>" +
      quote(["“The journey made within yourself leads to yourself.” — Ibn Arabi"]);
  }

  // ---- 📗 Сәлам course and 🎓 Lectures & Books (Tatar Mind) ----
  // One question at a time, four options; the same rules as Streamlit's selam_quiz.
  function mcq(key, items, promptOf, answerOf, intro, listen) {
    if (items.length < 2) return "<p>Not enough items here for a quiz.</p>";
    var q = (state.mcq = state.mcq || {})[key] = (state.mcq[key] || { seed: 0, right: 0, asked: 0, said: null });
    var seed = q.seed * 7919 + key.length * 31, pick = items[seed % items.length], ans = answerOf(pick);
    var answers = []; items.forEach(function (i) { var a = answerOf(i); if (answers.indexOf(a) < 0) answers.push(a); });
    var wrong = answers.filter(function (a) { return a !== ans; }), opts = [];
    for (var i = 0; i < wrong.length && opts.length < 3; i++) opts.push(wrong[(seed + i * 5) % wrong.length]);
    opts = opts.filter(function (o, k) { return opts.indexOf(o) === k; });
    opts.splice(seed % (opts.length + 1), 0, ans);
    return "<p>" + intro + '</p><h3 lang="tt">' + (listen ? '<button class="pill" data-say="' + esc(promptOf(pick)) + '">🔊 Listen</button>' : esc(promptOf(pick))) + '</h3><div class="row">' + opts.map(function (o) {
      return '<button class="pill" data-mcq="' + esc(key) + '" data-ans="' + esc(o) + '" data-right="' + esc(ans) + '" data-tt="' + esc(pick.tt || "") + '">' + esc(o) + "</button>"; }).join(" ") + "</div>" +
      (q.said ? '<p class="' + (q.said[0] ? "ok" : "warn") + '">' + (q.said[0] ? "✅ Yes: " : "Not quite. It was: ") + esc(q.said[1]) + "</p>" : "") +
      '<p class="meta">' + q.right + " of " + q.asked + " right this visit</p>";
  }
  // 🕊️ Peace Gate: one word for peace in each Mind (app/data/shared/peace_gate.json).
  // ☮️ Peace atlas: every walk's closing peace word on one map (app/data/shared/peace_atlas.json).
  // A walk's closing word is the last word it teaches from the peace family; a walk with none closes
  // at the Peace Gate, with its language's word for peace.
  var ATICON = { bashkir: "🦅", tatar: "🕌", turkish: "🌹", russian: "🌲" }, ATCOLOR = { bashkir: "#1f7a4d", tatar: "#b0372b", turkish: "#b8325a", russian: "#2f5d9b" };
  function atlasWalks() {
    var A = (D.rooms || {}).atlas || {}, fam = new RegExp(A.family || "\\bpeace\\b", "i"), out = [];
    D.palaces.forEach(function (pl) {
      pl.wings.forEach(function (w) {
        var units = w.illustrated ? w.stations.map(function (s) { return [s, [s]]; }) : [[null, w.stations]];
        units.forEach(function (u) {
          var words = [], last = null;
          u[1].forEach(function (s) { (s.words || []).forEach(function (x) { words.push(x); }); });
          words.forEach(function (x) { if (fam.test(x.en || "")) last = x; });
          var gate = (A.peace || {})[pl.id] || {};
          out.push({ palace: pl.id, wing: w.id, station: u[0] ? u[0].id : "", place: u[0] ? u[0].nature : "",
            title: u[0] ? u[0].title : w.name, own: !!last, w: last ? last.w : gate.w, en: last ? last.en : gate.en, clip: last ? last.clip : gate.clip });
        });
      });
    });
    return out;
  }
  function atlasPlaces(walks) {
    var A = (D.rooms || {}).atlas || {}, used = {};
    var places = (A.places || []).map(function (pl) {
      var mine = [];
      pl.walks.forEach(function (r) {
        walks.forEach(function (x) {
          var hit = r[0] === "*" ? (x.wing === r[1] && x.place === r[2]) : (x.palace === r[0] && x.wing === r[1] && !x.station);
          if (hit) { mine.push(x); used[x.palace + "|" + x.wing + "|" + x.station] = 1; }
        });
      });
      return { pl: pl, walks: mine };
    });
    var loose = walks.filter(function (x) { return !used[x.palace + "|" + x.wing + "|" + x.station]; });
    return { places: places, loose: loose };
  }
  function atlasLine(x) {
    return '<div class="atline"><span title="' + esc(LANGNAME[x.palace] || x.palace) + '">' + (ATICON[x.palace] || "") + "</span> " + esc(x.title) + " · " +
      (x.clip ? '<button class="nature-peer" data-pgclip="' + esc(x.palace + "|" + x.clip) + '">' : "<b>") +
      '<span lang="' + LANGS[x.palace].code + '">' + esc(x.w) + "</span>" + (x.clip ? " ▶</button>" : "</b>") +
      ' <small>' + esc(x.en) + (x.own ? "" : " · closes at the Peace Gate") + "</small></div>";
  }
  function viewAtlas(p) {
    var A = (D.rooms || {}).atlas || {};
    if (!A.places) return "<p>No Peace atlas data yet.</p>";
    var walks = atlasWalks(), all = !!state.atall, shown = all ? walks : walks.filter(function (x) { return x.palace === p.id; });
    var own = shown.filter(function (x) { return x.own; }).length, split = atlasPlaces(shown);
    var pins = split.places.filter(function (x) { return x.walks.length; });
    state.atpins = pins;
    var list = pins.map(function (x, i) {
      return '<div class="card"><h3><button class="linkish" data-atpin="' + i + '">📍 ' + esc(x.pl.name) + '</button> <small lang="' + L(p).code + '">' + esc(x.pl.native) + "</small></h3>" +
        x.walks.map(atlasLine).join("") + '<p class="meta">Place: ' + esc(x.pl.src) + "</p></div>";
    }).join("");
    return '<p class="meta">' + esc(A.about) + "</p>" +
      '<p><button class="btn" data-atall="' + (all ? "" : "1") + '">' + (all ? "Show only the " + esc(L(p).mind) : "Show all four Minds") + "</button> " +
      '<button class="btn play" id="atplay">▶ Hear every closing word</button></p>' +
      "<p><b>" + own + " of " + shown.length + "</b> walks end on their own peace word; the others close at the Peace Gate.</p>" +
      '<div id="atlasmap"></div><div class="atlasgrid">' + list + "</div>" +
      (split.loose.length ? '<h3>Walks with no single place</h3><div class="card">' + split.loose.map(atlasLine).join("") + "</div>" : "");
  }
  function atlasPlayAll() {
    var walks = atlasWalks().filter(function (x) { return x.clip && (state.atall || x.palace === palace().id); }), i = 0;
    (function next() {
      if (i >= walks.length || state.tab !== "atlas") return;
      var x = walks[i++], pp = D.palaces.filter(function (q) { return q.id === x.palace; })[0];
      play(pp, x.clip, function () { setTimeout(next, 350); });
    })();
  }

  function viewPeace() {
    var G = (D.rooms || {}).peace || {}, doors = G.doors || [];
    if (!doors.length) return "<p>No Peace Gate data yet.</p>";
    function btn(d, key, label) { return key ? ' <button class="btn play" data-pgclip="' + esc(d.palace + "|" + key) + '">▶ ' + label + "</button>" : ""; }
    var cards = doors.map(function (d) {
      return '<div class="card"><h3>' + esc(d.lang) + '</h3><p class="big"><b>' + esc(d.w) + "</b>" + btn(d, d.clip, "Listen") + "</p>" +
        "<p><b>" + esc(d.root) + "</b> (" + esc(d.rootmean) + ")" + btn(d, d.rootclip !== d.clip ? d.rootclip : "", "root") + " + <b>" + esc(d.affix) + "</b></p>" +
        "<p><i>" + esc(d.ex) + "</i>" + btn(d, d.exclip, "sentence") + "<br>" + esc(d.en) + '</p><p class="meta">Sources: ' + esc(d.src) + "</p>" +
        (d.palace ? "" : '<p class="meta">This door opens onto the sister palace, Diwa ng Tahanan (Tagalog).</p>') + "</div>";
    }).join("");
    // Quiz: build each word from its root and ending, then find the one that is not built from "calm".
    var built = doors.filter(function (d) { return d.affix !== "(none)"; }), qi = state.pgq || 0, ask, right;
    var opts = doors.map(function (d) { return d.w; });
    if (qi < built.length) { right = built[qi].w; ask = "<b>" + esc(built[qi].root) + "</b> (calm) + <b>" + esc(built[qi].affix) + "</b> = ?"; }
    else { right = doors.filter(function (d) { return d.affix === "(none)"; })[0].w; ask = "Which peace word is NOT built from a word for calm?"; }
    var quiz = qi > built.length ? '<p class="ok">🕊️ All four doors are open: ' + opts.map(esc).join(" · ") + '</p><button class="btn" data-pg="again">Again</button>' :
      "<p>" + ask + '</p><div class="row">' + opts.map(function (o) { return '<button class="pill" data-pg="' + esc(o) + '" data-right="' + esc(right) + '">' + esc(o) + "</button>"; }).join(" ") + "</div>" +
      (state.pgSaid ? '<p class="' + (state.pgSaid[0] ? "ok" : "warn") + '">' + (state.pgSaid[0] ? "✅ Yes." : "Not quite. It was " + esc(state.pgSaid[1]) + ".") + "</p>" : "");
    return "<p>Four doors, one word for peace in each Mind. Three are built the same way: a word for <b>calm</b> plus an ending that turns a quality into a thing. One is not.</p>" +
      '<div class="three" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">' + cards + "</div><h3>The sound bridge</h3><p>" + esc(G.bridge) + "</p><h3>The counterexample</h3><p>" + esc(G.counter) + "</p>" +
      "<h3>Open the doors</h3>" + quiz + '<p class="meta">Every walk ends here, on a word for peace: ' + opts.map(esc).join(" · ") + ".</p>";
  }
  // a long word gets smaller letters, so it stays inside its card
  function fit(text) {
    var n = Math.max.apply(null, text.split(/[\s-]+/).map(function (x) { return x.length; }));
    return n > 12 ? " longest" : n > 8 ? " longer" : n > 5 ? " long" : "";
  }
  function viewSelam() {
    var S = (D.rooms || {}).selam || {}, mods = S.modules || [];
    if (!mods.length) return "<p>No Сәлам modules yet.</p>";
    var mi = Math.min(state.selm || 0, mods.length - 1), mod = mods[mi], les = mod.lessons, li = Math.min(state.sell || 0, les.length - 1), l = les[li], tab = state.seltab || "words";
    var TABS = [["words", "🃏 Words"], ["sit", "💬 What do you say?"], ["quiz", "❓ Meaning quiz"], ["sent", "🗣️ Sentence quiz"], ["hear", "🎧 Listen"], ["gap", "✏️ Fill the gap"]];
    if (les.some(function (x) { return x.words.some(function (w) { return "kem" in w; }); })) TABS.push(["kem", "👤 Кем or Нәрсә?"]);
    else if (tab === "kem") tab = "words";
    var body;
    if (tab === "words") {
      body = (l.rule ? '<p class="callout">' + esc(l.rule) + "</p>" : "") + '<div class="three">' + l.words.map(function (w) {
        return '<div class="word"><div class="w' + fit(w.tt) + '"><button class="cell" data-say="' + esc(w.tt) + '" lang="tt">' + esc(w.tt) + "</button></div>" +
          (w.beats && w.beats !== w.tt ? '<div class="beats">' + esc(w.beats) + "</div>" : "") + '<div class="en">' + esc(w.en) + (w.unsure ? " · <i>check with a native speaker</i>" : "") + "</div></div>"; }).join("") + "</div>" +
        (l.frames && l.frames.length ? "<h4>Say it in a sentence</h4>" + l.frames.map(function (f) {
          return '<p><button class="cell" data-say="' + esc(f.tt) + '" lang="tt"><b>' + esc(f.tt) + "</b></button><br>" + esc(f.en) + "</p>"; }).join("") : "");
    } else if (tab === "sit") {
      var sits = []; les.forEach(function (x) { (x.situations || []).forEach(function (y) { sits.push(y); }); });
      body = mcq("sit" + mi, sits, function (x) { return x.en; }, function (x) { return x.tt; }, "Read the moment, then pick what you would say.");
    } else if (tab === "quiz") {
      body = mcq("q" + mi + "_" + li, l.words, function (w) { return w.tt; }, function (w) { return w.en; }, "What does it mean? Tap the English.");
    } else if (tab === "sent" || tab === "hear" || tab === "gap") {
      var fr = []; les.forEach(function (x) { (x.frames || []).forEach(function (f) { fr.push(f); }); });
      body = tab === "gap" ? mcq("gap" + mi, fr, function (f) { return f.gap + " (" + f.en + ")"; }, function (f) { return f.word; }, "One word is missing. Which one fits?") :
        mcq(tab + mi, fr, function (f) { return f.tt; }, function (f) { return f.en; }, tab === "hear" ? "Listen without reading, then pick what you heard." : "Read the whole sentence, then pick what it says.", tab === "hear");
    } else {
      var kk = []; les.forEach(function (x) { x.words.forEach(function (w) { if ("kem" in w) kk.push({ tt: w.tt, en: w.en, ans: w.kem ? "Кем? (who)" : "Нәрсә? (what)" }); }); });
      body = mcq("kem" + mi, kk, function (w) { return w.tt + " (" + w.en + ")"; }, function (w) { return w.ans; }, "Do you ask <b>кем?</b> or <b>нәрсә?</b> about it?");
    }
    return '<p class="meta"><i>Our own words and drills that follow the order of the <b>Сәлам</b> school course. The book\'s pages and its own audio are at <a href="https://selam.tatar/" target="_blank" rel="noopener">selam.tatar</a>.</i></p>' +
      '<label>Module <select id="selm">' + mods.map(function (m, i) { return '<option value="' + i + '"' + (i === mi ? " selected" : "") + ">" + esc(m.title) + "</option>"; }).join("") + "</select></label> " +
      '<label>Lesson <select id="sell">' + les.map(function (x, i) { return '<option value="' + i + '"' + (i === li ? " selected" : "") + ">" + esc(x.n + " " + x.tt + " · " + x.en) + "</option>"; }).join("") + "</select></label>" +
      '<div class="ttabs">' + TABS.map(function (t) { return '<button class="pill" data-seltab="' + t[0] + '" aria-pressed="' + (t[0] === tab) + '">' + t[1] + "</button>"; }).join("") + "</div>" + body;
  }
  function viewLectures() {
    var ICON = { lecture: "🎤", book: "📚", poem: "📜", image: "🖼️", text: "📰", slide: "🪧" };
    return '<p class="meta"><i>From the Tatar Vault\'s media notes. Each one links to the words it carries.</i></p>' + ((D.rooms || {}).lectures || []).map(function (m) {
      return "<details><summary>" + (ICON[m.type] || "📎") + " " + esc(m.title) + "</summary>" + (m.by ? "<p><i>" + esc(m.by) + "</i></p>" : "") +
        "<p>" + esc(m.note || "") + "</p>" + (m.tatar && m.tatar.length ? "<p><b>Words:</b> " + m.tatar.map(function (w) { return '<button class="cell" data-say="' + esc(w) + '" lang="tt">' + esc(w) + "</button>"; }).join(" · ") + "</p>" : "") +
        (m.url ? '<p><a href="' + esc(m.url) + '" target="_blank" rel="noopener">Open</a></p>' : "") + "</details>"; }).join("");
  }

  // ---- ✍️ Sentence Builder (Bashkort Mind) and ⚙️ Settings (every Mind). The phrasebook and the
  // settings stay in this browser (localStorage "bashtat-phrasebook-v1", "bashtat-settings-v1"). ----
  var BKEY = "bashtat-phrasebook-v1", SKEY = "bashtat-settings-v1";
  function bstore() { try { return JSON.parse(localStorage.getItem(BKEY) || "[]"); } catch (e) { return []; } }
  function bsave(b) { try { localStorage.setItem(BKEY, JSON.stringify(b)); } catch (e) { /* private mode */ } }
  // Settings > Pictures: which kept version shows first, and which pictures to repaint (with a note).
  var PKEY = "bashtat-pictures-v1", LOCALHOST = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  function picPrefs() { try { var x = JSON.parse(localStorage.getItem(PKEY) || "{}"); } catch (e) { x = {}; } x.first = x.first || {}; x.repaint = x.repaint || []; return x; }
  function savePicPrefs(x, send) {
    localStorage.setItem(PKEY, JSON.stringify(x));
    if (!send || !LOCALHOST) { state.pmsg = LOCALHOST ? "Saved." : "Saved in this browser. Open BashTat.bat to save it into the palace folder too."; return render(); }
    fetch("/pictures", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(send) })
      .then(function (r) { return r.json(); }).then(function (j) { state.pmsg = j.error ? "Not saved: " + j.error : "Saved in the palace folder" + (j.repaint ? " (" + j.repaint + " to repaint)" : "") + "."; render(); })
      .catch(function () { state.pmsg = "Saved in this browser only (the BashTat window is closed)."; render(); });
  }
  function picUrl(x, v) { var f = "palaces/" + x.palace + "/pictures/" + x.id + (v ? ".v" + v : "") + ".jpg"; return HOSTED ? D.raw + f : CLIPROOT + f; }
  function viewPictures() {
    var P = D.pics || [], pref = picPrefs(), q = (state.pq || "").toLowerCase(), rp = {};
    pref.repaint.forEach(function (r) { rp[r.id] = r; });
    var hits = P.filter(function (x) { return !q ? rp[x.id] || x.versions.length >= 1 : (x.title + " " + x.locus + " " + x.id).toLowerCase().indexOf(q) >= 0; }).slice(0, 40);
    var rows = hits.map(function (x) {
      var vs = x.versions.length ? x.versions : (x.has ? [0] : []), chosen = pref.first[x.id] || x.shown;
      var thumbs = vs.map(function (v) {
        return '<button class="pickpic' + (v && v === chosen ? " on" : "") + '" data-pfirst="' + esc(x.id) + '" data-v="' + v + '" title="' + (v ? "Show version " + v + " first" : "The picture shown now") + '"><img loading="lazy" alt="" src="' + esc(picUrl(x, v)) + '" onerror="this.parentNode.remove()"><span>' + (v ? "v" + v : "now") + "</span></button>";
      }).join("");
      return '<div class="card picrow"><p><b>' + esc(x.title) + '</b> <span class="meta">' + esc(x.palace + " · " + x.locus) + "</span></p><div class=\"row\">" + (thumbs || '<span class="meta">Not painted yet.</span>') + "</div>" +
        '<label><input type="checkbox" data-prep="' + esc(x.id) + '"' + (rp[x.id] ? " checked" : "") + "> 🎨 Repaint</label> " +
        '<input class="pnote" data-pnote="' + esc(x.id) + '" placeholder="What should change? e.g. six minarets, blue tiles inside" value="' + esc((rp[x.id] || {}).note || "") + '"></div>';
    }).join("");
    return "<h3>🖼️ Pictures</h3><p>Tap a version to show it first everywhere. Tick 🎨 Repaint (add a note if you like) and paint_all.bat paints those first, keeping every old version.</p>" +
      '<input id="pq" placeholder="Find a picture (e.g. Blue Mosque, Sultanahmet, Ufa)" value="' + esc(state.pq || "") + '"> <span class="meta">' + (q ? hits.length + " shown" : "Showing repainted pictures and your repaint list. Type to find any of the " + P.length + "") + "</span>" +
      (state.pmsg ? '<p class="ok">' + esc(state.pmsg) + "</p>" : "") + '<div class="pics">' + rows + "</div>" +
      (pref.repaint.length ? '<p><b>Repaint list:</b> ' + pref.repaint.map(function (r) { return esc(r.id); }).join(", ") + ' <button class="btn" id="psend">💾 Save repaint list</button></p>' : "");
  }
  function settings() { try { var s = JSON.parse(localStorage.getItem(SKEY) || "{}"); } catch (e) { s = {}; } s.rate = s.rate || 0.85; return s; }
  function bankWord(w) { var B = ((D.rooms || {}).builder || {}).bank || [], hit = null; B.forEach(function (c) { c[1].forEach(function (x) { if (x.w === w) hit = x; }); }); return hit; }
  // Play the recorded clip of each word, one after another (every Bashkir word has one).
  function playWords(ws) {
    var p = palace(), i = 0;
    (function next() {
      if (i >= ws.length) return;
      var x = bankWord(ws[i++]);
      if (!x || !x.clip) { next(); return; }
      play(p, x.clip, next);
    })();
  }
  // One MP3 made by joining the words' clips (MP3 frames join cleanly). Works on localhost (BashTat.bat).
  function downloadWords(ws, name) {
    var p = palace(), parts = ws.map(function (w) { var x = bankWord(w); return x && x.clip ? clipUrls(p, x.clip) : null; });
    if (parts.some(function (u) { return !u; })) { toast("Some words have no recording, so there is no audio file to make."); return; }
    function get(urls) {
      return fetch(urls[0]).then(function (r) { if (!r.ok) throw Error("Clip unavailable"); return r.blob(); })
        .catch(function (err) { if (urls.length === 1) throw err; return get(urls.slice(1)); });
    }
    Promise.all(parts.map(get)).then(function (blobs) {
      var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob(blobs, { type: "audio/mpeg" })); a.download = name; document.body.appendChild(a); a.click(); a.remove();
    }).catch(function () { toast("The clips could not be read here. Open BashTat with BashTat.bat (localhost) and try again."); });
  }
  function viewBuilder() {
    var B = (D.rooms || {}).builder || {}, bank = B.bank || [], cat = Math.min(state.bcat || 0, Math.max(0, bank.length - 1)), sent = state.bsent || [], book = bstore();
    var h = '<p class="meta"><i>Make your own Bashkir sentences, hear them in the recorded voice, and save them as audio for poems or stories.</i></p>' +
      '<h3>📍 Sentence patterns</h3><div class="three">' + (B.patterns || []).map(function (x) {
        var ex = (x.examples || [{}])[0] || {};
        return '<div class="panel"><b>' + esc(x.name) + "</b><p><code>" + esc(x.template) + "</code></p><p><i>" + esc(x.english_pattern) + "</i></p>" +
          (ex.bashkir ? '<p class="meta">Ex: <button class="cell" data-say="' + esc(ex.bashkir) + '" lang="ba">' + esc(ex.bashkir) + "</button></p>" : "") + "</div>"; }).join("") + "</div><hr>" +
      "<h3>🐦 Word bank</h3><p><i>Tap words to add them to your sentence. They are sorted by meaning (OCM codes first).</i></p>" +
      '<div class="ttabs">' + bank.map(function (c, i) { return '<button class="pill" data-bcat="' + i + '" aria-pressed="' + (i === cat) + '">' + esc(c[0]) + " (" + c[1].length + ")</button>"; }).join("") + "</div>" +
      '<div class="wbank">' + (bank[cat] ? bank[cat][1] : []).map(function (x) { return '<button class="pill" data-badd="' + esc(x.w) + '"><b>' + esc(x.w) + "</b><br><i>" + esc(x.en) + "</i></button>"; }).join("") + "</div><hr>" +
      "<h3>📜 Your sentence</h3>";
    if (sent.length) {
      h += '<div class="panel"><p class="big">' + sent.map(function (w, i) { return '<button class="pill" data-bdel="' + i + '" title="Tap to take it out">' + esc(w) + " ✕</button>"; }).join(" ") + "</p>" +
        '<p class="meta">Gloss: ' + esc(sent.map(function (w) { var x = bankWord(w); return x ? x.en : "?"; }).join(" | ")) + "</p></div>" +
        '<div class="row"><button class="btn" id="bwords">🔊 Hear it (recorded words)</button> <button class="btn" id="bslow">🐢 Hear it slowly (browser voice)</button> <button class="btn" id="bsave">💾 Save to phrasebook</button> <button class="btn" id="bmp3">⬇️ Download audio (MP3)</button> <button class="btn" id="bclear">🗑️ Clear</button></div>' +
        (state.bmsg ? '<p class="ok">' + esc(state.bmsg) + "</p>" : "") +
        '<h3>📖 Grammar helper</h3><div class="callout"><p><b>Bashkir word order: Subject - Object - Verb (SOV)</b></p><p>Unlike English (I <i>see</i> the mountain), Bashkir puts the verb at the END:<br>Мин тауҙы <b>күрәм</b> (I mountain <b>see</b>)</p>' +
        "<p><b>Case suffixes:</b> nominative (subject): no suffix · dative (to/for): -ға/-гә · accusative (object): -ны/-не · ablative (from): -дан/-дән</p></div>";
    } else {
      h += "<p><i>Tap words in the word bank to build your sentence.</i></p>";
    }
    if (book.length) {
      h += "<hr><h3>📒 Your phrasebook (" + book.length + ")</h3>" + book.slice().reverse().map(function (x, ri) {
        var i = book.length - 1 - ri;
        return '<div class="panel"><b>' + esc(x.ba) + '</b><br><span class="meta">' + esc(x.gloss) + " · " + esc(x.d) + '</span><div class="row"><button class="btn" data-bplay="' + i + '">▶️ Play</button> <button class="btn" data-bdl="' + i + '">⬇️ Download</button> <button class="btn" data-brm="' + i + '">🗑️ Remove</button></div></div>'; }).join("");
    }
    return h;
  }
  function viewSettings(p) {
    var s = settings(), j = jstore(), m = mastered(p), lang = lname(p);
    var stage = m >= 500 && j.truth ? ["🟣 Religious (Identity Seeker)", "You're making " + lang + " part of who you are."] :
      m >= 100 || j.reviews >= 200 ? ["🟡 Ethical (Committed Learner)", "You've chosen to commit. Daily practice is your path."] : ["🔵 Aesthetic (Curious Explorer)", "Exploration and curiosity drive you. Beautiful!"];
    return (WEB ? '<p><button class="btn" id="wshow">👋 Show the welcome again</button></p>' : viewPictures() + "<hr><h3>▶ Helpers on this PC</h3>" + runButtons(["hunt", "import_words", "record", "paint_all", "push", "stop_recording", "stop_painting"])) + "<hr><h3>🔊 Audio</h3><p>Recorded clips always play first. When a text has no recording, the browser voice reads it at this speed:</p>" +
      '<label>Browser voice speed <input type="range" id="srate" min="0.5" max="1.5" step="0.05" value="' + s.rate + '"> <b>' + s.rate.toFixed(2) + "</b></label>" +
      '<p><button class="btn" data-say="' + esc({ bashkir: "Сәләм", tatar: "Сәлам", turkish: "Merhaba", russian: "лес" }[p.id]) + '">🔊 Try it</button></p>' +
      "<h3>🔄 Your progress</h3><p>Everything you do here (lanterns, review boxes, Verb Lab scores, journey, phrasebook) is kept in this browser on this computer. Save a copy to move it to another computer or keep it safe.</p>" +
      '<div class="row"><button class="btn" id="sexport">⬇️ Save my progress (JSON)</button> <label class="btn">⬆️ Load progress <input type="file" id="simport" accept=".json,application/json" hidden></label> <button class="btn" id="sreset">' +
      (state.sresetArm ? "⚠️ Tap again to erase all progress" : "♻️ Reset all progress") + "</button></div>" + (state.smsg ? '<p class="ok">' + esc(state.smsg) + "</p>" : "") +
      '<hr><h3>🎯 Your existential stage</h3><div class="panel"><h3>' + stage[0] + "</h3><p>" + esc(stage[1]) + "</p><hr><p><b>Words mastered:</b> " + m + "</p><p><b>Reviews completed:</b> " + j.reviews + "</p><p><b>Reflections written:</b> " + j.refl.length + "</p><p><b>Truth Unveiled:</b> " + (j.truth ? "✅ Yes" : "❌ Not yet") + "</p></div>" +
      "<hr><h3>📖 About</h3><p><b>BashTat</b>: four Minds (Bashkort, Tatar, Turkish, Russian) in one memory palace app, drawing on:</p>" +
      "<ul><li><b>🔢 Epistemology:</b> Wittgenstein's limits of language, Hurley's logic, Plato's dialogues</li><li><b>🙏 Theology:</b> Ibn Arabi's Four Birds, the Way of a Pilgrim, the Mountain of Silence</li>" +
      "<li><b>⚖️ Existence:</b> Kierkegaard's three stages, Peter Tyler's mystical pedagogy</li><li><b>🤝 Anthropology:</b> Eriksen, Kirsch, OCM/eHRAF cultural codes</li>" +
      "<li><b>🛠️ Tools:</b> the method of loci, Leitner boxes (1, 2, 4, 8, 16 days), the one offline Net, breathing and silence practice</li></ul>" +
      "<blockquote>“Knowledge about others must be generated WITH them, not OF them.” — Stuart Kirsch, Engaged Anthropology</blockquote>" +
      "<p>This app is made with respect for the cultural sovereignty of the people whose languages it teaches.</p>" +
      quote(["“The journey made within yourself leads to yourself.” — Ibn Arabi, Secrets of Voyaging"]);
  }

  // 🚪 Places to play: small pages in app/places, each one a walk, a map or a talking book.
  function viewPlaces() {
    var at = "../app/places/", rows = [
      ["street/index.html", "🏠 Your Street Is the Palace", "Draw a street you know. It gets seven places for seven words, and stays on your device."],
      ["ride/index.html", "🚂 The Railway You Can Ride", "Ten cities on a real map, and one word waiting in each."],
      ["levels/index.html", "🌳 Two words, two places", "A tree that holds a book, and a jar full of daylight."],
      ["tea/index.html", "🍵 The Tea Map", "230 languages. Most of them say cha or te."],
      ["index.html#books", "📖 Six talking books", "Watch, read along, or only listen."],
      ["../vr-expanding-world/road-to-peace/index.html", "🌌 The Road to Peace", "Eight gates, a jeepney and a night train, in 3D."],
      ["../perch-stories/ufa_salawat/index.html", "🐎 The Rider at the Edge", "Seven rooms around a horse that never came down."]];
    return '<p>Walk somewhere. Meet a word. Hide it, and find it again. No internet is needed.</p><div class="grid">' + rows.map(function (r) {
      return '<a class="wing place" href="' + esc(at + r[0]) + '"><h3>' + esc(r[1]) + "</h3><p>" + esc(r[2]) + "</p></a>";
    }).join("") + '</div><p class="small">The words still need a check by native speakers. <a href="' + at + 'index.html">See all places</a></p>';
  }

  var ROOMS = [["palace", "🗺️ Palace"], ["places", "🚪 Places to play"], ["contexts", "🗣️ Words in context"], ["dict", "🔊 Audio Dictionary"], ["sents", "💬 Example Sentences"], ["talk", "👥 Conversations"], ["review", "🔄 Review"],
    ["verbs", "🧩 Verb Lab", ["tatar"]], ["grammar", "📚 Grammar", ["tatar"]], ["selam", "📗 Сәлам course", ["tatar"]], ["lectures", "🎓 Lectures & Books", ["tatar"]], ["golden", "✨ Golden Light", ["bashkir"]], ["indep", "⚖️ Independence", ["bashkir"]], ["birds", "📚 Four Birds", ["bashkir"]], ["epic", "⚔️ Ural-Batyr Epic", ["bashkir"]],
    ["map", "🗺️ Geography", ["bashkir", "tatar"]], ["abc", "🔤 Alphabet", ["bashkir"]], ["builder", "✍️ Sentence Builder", ["bashkir"]], ["culture", "📖 Cultural Context", ["bashkir"]], ["truth", "🌟 Truth Unveiled", ["bashkir"]],
    ["trverbs", "📇 Verb Sheet", ["turkish"]], ["baverbs", "🧩 Verb Sheet", ["bashkir"]], ["songs", "🎶 Şiir ve Şarkı", ["turkish"]], ["pook", "🦅 Perches"],
    ["net", "🕸️ Net Explorer"], ["tv", "📺 TV & World TV"], ["radio", "📻 Radio & podcasts"], ["sacred", "🧘 Sacred Practice"], ["journey", "📈 Your Journey"], ["pillars", "📚 The Eleven Pillars", ["bashkir"]], ["study", "📥 Study files"], ["peace", "🕊️ Peace Gate"], ["atlas", "☮️ Peace atlas"], ["rugrammar", "📐 Russian Grammar", ["russian"]], ["addword", "➕ Add word"], ["hunt", "📚 Text hunt"], ["zir", "🎶 Zır · songs"], ["settings", "⚙️ Settings"]];
  function render() {
    var p = palace();
    document.body.className = p.id + (document.getElementById("beatsToggle").checked ? "" : " nobeats");
    var ICON = { bashkir: "🦅", tatar: "🕌", turkish: "🌹", russian: "🌲" };
    document.getElementById("switch").innerHTML = D.palaces.map(function (x) {
      return '<button data-palace="' + x.id + '" aria-pressed="' + (x.id === p.id) + '">' + (ICON[x.id] || "") + " " + esc(L(x).mind) + "</button>";
    }).join("");
    var HIDE = window.BASHTAT_HIDE || []; // the web copy hides rooms that only work on the PC or only explain the app
    var tabs = ROOMS.filter(function (t) {
      if (HIDE.indexOf(t[0]) >= 0) return false;
      if (t[0] === "places" && (HOSTED || CLIPROOT !== "../")) return false; // these pages live beside the app on your computer
      if (p.id === "russian") return ["palace","places","contexts","dict","sents","talk","rugrammar","review","pook","net","journey","study","peace","atlas","zir","settings"].includes(t[0]);
      return !t[2] || t[2].indexOf(p.id) >= 0;
    });
    if (!tabs.some(function (t) { return t[0] === state.tab; })) state.tab = "palace";
    document.getElementById("tabs").innerHTML = tabs.map(function (t) {
      return '<button data-tab="' + t[0] + '" aria-pressed="' + (t[0] === state.tab) + '">' + t[1] + "</button>";
    }).join("");
    var room = tabs.filter(function (t) { return t[0] === state.tab; })[0];
    var w = state.wing && findWing(p, state.wing), s = w && state.station && findStation(w, state.station);
    document.getElementById("main").innerHTML = '<h1 class="title">' + room[1] + (state.tab === "palace" ? " · " + esc(L(p).mind) : "") + "</h1>" + (
      state.tab === "review" ? viewReview(p) : state.tab === "verbs" ? viewVerbs() : state.tab === "grammar" ? viewGrammar() : state.tab === "tv" ? viewTv(p) : (state.tab === "dict" || state.tab === "sents") ? viewDict(p) : state.tab === "map" ? viewMap(p) : state.tab === "pook" ? viewPookAll(p) : state.tab === "net" ? viewNet(p) : state.tab === "radio" ? viewRadio(p) : state.tab === "trverbs" ? viewTrVerbs() : state.tab === "baverbs" ? viewBaVerbs(p) : state.tab === "songs" ? viewSongs(p) : state.tab === "talk" ? viewTalks(p) :
      state.tab === "places" ? viewPlaces() : state.tab === "atlas" ? viewAtlas(p) : state.tab === "abc" ? viewAlphabet() : state.tab === "golden" ? viewGolden() : state.tab === "indep" ? viewIndependence() : state.tab === "birds" ? viewBirds() : state.tab === "epic" ? viewEpic() : state.tab === "culture" ? viewCulture() : state.tab === "truth" ? viewTruth() : state.tab === "sacred" ? viewSacred(p) : state.tab === "journey" ? viewJourney(p) : state.tab === "pillars" ? viewPillars() : state.tab === "selam" ? viewSelam() : state.tab === "peace" ? viewPeace() : state.tab === "rugrammar" ? viewRuGrammar() : state.tab === "addword" ? viewAddWord(p) : state.tab === "hunt" ? viewHunt(p) : state.tab === "zir" ? viewZir(p) : state.tab === "lectures" ? viewLectures() : state.tab === "builder" ? viewBuilder() : state.tab === "settings" ? viewSettings(p) : state.tab === "study" ? viewStudy() :
      state.tab === "contexts" ? useCases() : s ? viewStation(p, w, s) : w ? viewWing(p, w) : viewWings(p));
    if (state.tab === "pook") drawPMap();
    if (state.tab === "map" && window.BashTatMap) window.BashTatMap.draw(document.getElementById("map"), { palace: p.id, places: D.places });
    if (state.tab === "atlas" && window.BashTatMap && window.BashTatMap.drawAtlas) window.BashTatMap.drawAtlas(document.getElementById("atlasmap"), {
      pins: (state.atpins || []).map(function (x) {
        var pals = {}; x.walks.forEach(function (w) { pals[w.palace] = 1; }); var ks = Object.keys(pals);
        return { lat: x.pl.lat, lon: x.pl.lon, label: x.pl.native || x.pl.name, big: x.walks.length > 2, color: ks.length === 1 ? ATCOLOR[ks[0]] : "#b7892f",
          html: "<b>" + esc(x.pl.name) + "</b>" + x.walks.map(atlasLine).join("") };
      }) });
    var lit = store(), all = [];
    p.wings.forEach(function (x) { x.stations.forEach(function (st) { all.push(st.id); }); });
    var n = all.filter(function (id) { return lit[id]; }).length;
    document.getElementById("barfill").style.width = (all.length ? 100 * n / all.length : 0) + "%";
    document.getElementById("lanterns").innerHTML = "<b>" + n + "</b> / " + all.length + " stations lit 🏮" + (n ? "" : "<br><span class='small'>No lanterns lit yet. No rush.</span>");
    var r = rstore(), t0 = today(), met = 0, ready = 0;
    allWords(p).forEach(function (x) { var c = r[cardKey(p, x)]; if (c) { met++; if (c.next <= t0) ready++; } });
    document.getElementById("today").innerHTML = '<div><span class="small">Words to review</span><b>' + ready + '</b></div><div><span class="small">Words met</span><b>' + met + "</b></div>";
    var q = document.getElementById("q");
    if (q && state.q) { q.focus(); q.setSelectionRange(q.value.length, q.value.length); }
  }

  document.addEventListener("click", function (e) {
    if (e.target.id === "wclose") { localStorage.setItem(WKEY, "1"); render(); return; }
    if (e.target.id === "wshow") { localStorage.removeItem(WKEY); state.tab = "palace"; state.wing = state.station = null; render(); return; }
    var compare = e.target.closest("[data-compare]");
    if (compare) { compareFilter = compare.dataset.compare; compareQuery = ""; render(); return; }
    var drill = e.target.closest("[data-walk]");
    if (drill) { walkAction(drill); return; }
    if (e.target.closest("[data-home],[data-wing-back],[data-station],[data-tab]")) state.walkQuiz = null;
    var r = e.target.closest("[data-rot]");
    if (r) { rotate(r); return; }
    var t = e.target.closest("[data-palace],[data-tab],[data-grade],#flip,[data-wing],[data-station],[data-home],[data-wing-back],[data-clip],#light,[data-vmode],[data-verb],[data-say],[data-tile],[data-opt],#tnext,#tclear,#fcheck,#wspin,#wopen,[data-gmode],[data-rgmode],#gcheck,#gnext,[data-wst],[data-wscat],#wsprac,#wsprint,[data-dpage],[data-docc],#dplayall,[data-tst],[data-tscat],#tsprac,[data-tvt],[data-gl],[data-quiz],[data-ch],[data-chtab],[data-cctab],[data-tutab],[data-sptab],#spbreath,#spsilence,#splsave,#jsave,[data-seltab],[data-mcq],[data-bcat],[data-badd],[data-bdel],#bwords,#bslow,#bsave,#bmp3,#bclear,[data-bplay],[data-bdl],[data-brm],#sexport,#sreset,[data-pg],[data-pgclip],[data-atall],#atplay,[data-atpin],[data-pfirst],#psend,#awsave,#awdl,#awclear,#hsave,[data-hadd],[data-run]");
    if (!t) return;
    if (pageRun && t.id !== "dplayall") { stopPage(); hush(); }  // anything else you tap ends the page playing
    if (t.dataset.pfirst) {
      var pf = picPrefs(), v = +t.dataset.v;
      if (v) { pf.first[t.dataset.pfirst] = v; var one = {}; one[t.dataset.pfirst] = v; savePicPrefs(pf, { first: one }); } return;
    }
    if (t.dataset.run) { runJob(t.dataset.run); return; }
    if (t.id === "hsave") { saveHunt(); return; }
    if (t.dataset.hadd) { huntToInbox(t.dataset.hadd, t.dataset.hex || ""); t.disabled = true; t.textContent = "✓ in inbox"; return; }
    if (t.id === "awsave") { addWord(); return; }
    if (t.id === "awdl") { downloadInbox(); return; }
    if (t.id === "awclear") { inboxSave([]); state.awmsg = "Cleared the words kept in this browser."; render(); return; }
    if (t.id === "psend") { var pr = picPrefs(); savePicPrefs(pr, { repaint: pr.repaint }); return; }
    if (t.dataset.atall != null) { state.atall = !!t.dataset.atall; render(); return; }
    if (t.id === "atplay") { atlasPlayAll(); return; }
    if (t.dataset.atpin != null) return; // the map flies there (map.js)
    if (t.dataset.pgclip) { var pc = t.dataset.pgclip.split("|"), pp = D.palaces.filter(function (x) { return x.id === pc[0]; })[0]; if (pp) play(pp, pc[1]); return; }
    if (t.dataset.pg) {
      if (t.dataset.pg === "again") { state.pgq = 0; state.pgSaid = null; }
      else { var ok = t.dataset.pg === t.dataset.right; state.pgSaid = [ok, t.dataset.right]; if (ok) state.pgq = (state.pgq || 0) + 1; }
      render(); return;
    }
    var vc = verbClick(t);
    if (vc == null) vc = grammarClick(t);
    if (vc == null) vc = ruGrammarClick(t);
    if (vc === false) return;
    if (vc) { render(); return; }
    if (t.dataset.ch != null) { state.ch = +t.dataset.ch; render(); return; }
    if (t.dataset.chtab) { state.chtab = t.dataset.chtab; render(); return; }
    if (t.dataset.tutab) { state.tutab = t.dataset.tutab; render(); return; }
    if (t.dataset.bcat != null) { state.bcat = +t.dataset.bcat; render(); return; }
    if (t.dataset.badd) { (state.bsent = state.bsent || []).push(t.dataset.badd); state.bmsg = ""; render(); return; }
    if (t.dataset.bdel != null) { state.bsent.splice(+t.dataset.bdel, 1); render(); return; }
    if (t.id === "bwords") { playWords(state.bsent || []); return; }
    if (t.id === "bslow") { sayVoice(state.bsent.join(" "), 0.6); return; }
    if (t.id === "bclear") { state.bsent = []; state.bmsg = ""; render(); return; }
    if (t.id === "bsave") { var bb = bstore(); bb.push({ ba: state.bsent.join(" "), words: state.bsent.slice(), gloss: state.bsent.map(function (w) { var x = bankWord(w); return x ? x.en : "?"; }).join(" | "), d: isoDay() }); bsave(bb); state.bmsg = "Saved to your phrasebook."; render(); return; }
    if (t.id === "bmp3") { downloadWords(state.bsent, "bashkir_sentence.mp3"); return; }
    if (t.dataset.bplay != null) { playWords(bstore()[+t.dataset.bplay].words || []); return; }
    if (t.dataset.bdl != null) { downloadWords(bstore()[+t.dataset.bdl].words || [], "sentence_" + (+t.dataset.bdl + 1) + ".mp3"); return; }
    if (t.dataset.brm != null) { var br = bstore(); br.splice(+t.dataset.brm, 1); bsave(br); render(); return; }
    if (t.id === "sexport") { var dump = {}; for (var si = 0; si < localStorage.length; si++) { var sk = localStorage.key(si); if (sk.indexOf("bashtat-") === 0) dump[sk] = localStorage.getItem(sk); }
      var sa = document.createElement("a"); sa.href = URL.createObjectURL(new Blob([JSON.stringify(dump, null, 1)], { type: "application/json" })); sa.download = "bashtat_progress_" + isoDay() + ".json"; document.body.appendChild(sa); sa.click(); sa.remove(); return; }
    if (t.id === "sreset") { if (!state.sresetArm) { state.sresetArm = true; state.smsg = ""; render(); return; }
      Object.keys(localStorage).filter(function (k) { return k.indexOf("bashtat-") === 0 && k !== SKEY; }).forEach(function (k) { localStorage.removeItem(k); }); state.sresetArm = false; state.smsg = "Progress reset. Your settings are kept."; render(); return; }
    if (t.dataset.seltab) { state.seltab = t.dataset.seltab; render(); return; }
    if (t.dataset.mcq) { var mq = state.mcq[t.dataset.mcq], okq = t.dataset.ans === t.dataset.right; mq.asked++; if (okq) mq.right++; mq.said = [okq, t.dataset.right]; mq.seed++; render(); if (t.dataset.tt) say(t.dataset.tt); return; }
    if (t.dataset.sptab) { stopTimer(); state.sptab = t.dataset.sptab; state.spmsg = ""; render(); return; }
    if (t.id === "spbreath") { var ph = [["Inhale… see the word", 4], ["Hold… feel its meaning", 2], ["Exhale… speak it aloud", 4], ["Rest… let it settle", 2]]; runTimer(ph.concat(ph), "✨ Practice complete. The word is settling into your heart."); return; }
    if (t.id === "spsilence") { runTimer([["Enter the silence…", 30], ["Let thoughts pass like clouds…", 30], ["If a " + lname() + " word arises, welcome it…", 30], ["Dwell in the space between words…", 30]], "✨ Practice complete. The silence continues within you."); return; }
    if (t.id === "splsave") { var jl = jstore(); jl.logi.push({ d: isoDay(), x: document.getElementById("splogi").value, n: document.getElementById("splnote").value }); jsave(jl); state.spmsg = "Recorded. Awareness is the first step to freedom."; render(); return; }
    if (t.id === "jsave") { var tx = document.getElementById("jrefl").value.trim(); if (tx) { var jr = jstore(); jr.refl.push({ d: isoDay(), p: t.dataset.prompt, t: tx }); jsave(jr); state.jmsg = "Reflection saved!"; } else { state.jmsg = "Please write something before saving."; } render(); return; }
    if (t.dataset.cctab) { state.cctab = t.dataset.cctab; render(); return; }
    if (t.dataset.gl != null) { state.gl = +t.dataset.gl; render(); return; }
    if (t.dataset.quiz) { var qa = t.dataset.quiz.split("|"); state.quiz = state.quiz || {}; state.quiz[qa[0]] = qa.slice(1).join("|"); render(); return; }
    if (t.dataset.tvt) { var kv = t.dataset.tvt.split("|"); state.tvt = state.tvt || {}; state.tvt[kv[0]] = kv[1]; render(); return; }
    if (t.dataset.tst) { var tk = t.dataset.tst.split(":"); tsState(state.palace).t[tk[0]] = tk[1]; render(); return; }
    if (t.dataset.tscat != null) { tsState(state.palace).cat = t.dataset.tscat; render(); return; }
    if (t.id === "tsprac") { var tw = tsState(state.palace); tw.prac = !tw.prac; render(); return; }
    if (t.dataset.docc != null) { state.docc = t.dataset.docc; state.dpage = 0; render(); return; }
    if (t.id === "dplayall") { playPage(); return; }
    if (t.dataset.dpage != null) { state.dpage = +t.dataset.dpage; render(); window.scrollTo(0, 0); return; }
    stopTimer(); state.jmsg = ""; state.sresetArm = false; state.smsg = "";
    if (t.dataset.palace) {
      var current = state.tab === "palace" && state.wing && findWing(palace(), state.wing);
      var shared = current && current.illustrated;
      var place = shared && state.station && findStation(current, state.station);
      state = { palace: t.dataset.palace, tab: state.tab, wing: shared ? current.id : null,
        station: place ? t.dataset.palace + "_" + current.id + "_" + place.nature : null, q: "", flip: false, rev: state.rev };
    }
    else if (t.dataset.tab) { state.tab = t.dataset.tab; state.q = ""; state.flip = false; }
    else if (t.id === "flip") { state.flip = true; render(); return; }
    else if (t.dataset.grade) { grade(palace(), t.dataset.grade); }
    else if (t.dataset.wing) { state.wing = t.dataset.wing; state.station = null; }
    else if (t.dataset.station) { state.station = t.dataset.station; }
    else if (t.hasAttribute("data-home")) { state.wing = null; state.station = null; }
    else if (t.hasAttribute("data-wing-back")) { state.station = null; }
    else if (t.dataset.clip) { play(palace(), t.dataset.clip); return; }
    else if (t.id === "light") { var l = store(); l[state.station] = 1; save(l); }
    render();
    window.scrollTo(0, 0);
  });
  document.addEventListener("input", function (e) {
    if (e.target.id === "compare-query") {
      compareQuery = e.target.value;
      var at = e.target.selectionStart;
      render();
      var search = document.getElementById("compare-query");
      search.focus(); search.setSelectionRange(at, at); return;
    }
    if (e.target.id === "q") { state.q = e.target.value; render(); }
    if (e.target.id === "dq") { state.dq = e.target.value; state.dpage = 0; render(); var d = document.getElementById("dq"); d.focus(); d.setSelectionRange(d.value.length, d.value.length); }
    if (e.target.id === "tvq") { state.tvq = e.target.value; render(); var tq = document.getElementById("tvq"); tq.focus(); tq.setSelectionRange(tq.value.length, tq.value.length); }
    if (e.target.id === "tsq") { tsState(state.palace).q = e.target.value; render(); var tq = document.getElementById("tsq"); tq.focus(); tq.setSelectionRange(tq.value.length, tq.value.length); }
    if (e.target.id === "wsq") { ws().q = e.target.value; render(); var i = document.getElementById("wsq"); i.focus(); i.setSelectionRange(i.value.length, i.value.length); }
    if (e.target.dataset && e.target.dataset.fill && state.task) { state.task.answers[e.target.dataset.fill] = e.target.value; }
    if (e.target.id === "revToggle") { state.rev = e.target.checked; state.flip = false; render(); }
    if (e.target.id === "pq") { state.pq = e.target.value; state.pmsg = ""; render(); var pq = document.getElementById("pq"); pq.focus(); pq.setSelectionRange(pq.value.length, pq.value.length); }
  });
  document.addEventListener("change", function (e) {
    if (e.target.dataset && (e.target.dataset.prep || e.target.dataset.pnote)) {
      var pp = picPrefs(), id = e.target.dataset.prep || e.target.dataset.pnote, row = pp.repaint.filter(function (r) { return r.id === id; })[0];
      if (e.target.dataset.prep) {
        if (e.target.checked && !row) pp.repaint.push({ id: id, note: (document.querySelector('[data-pnote="' + id + '"]') || {}).value || "" });
        if (!e.target.checked) pp.repaint = pp.repaint.filter(function (r) { return r.id !== id; });
      } else if (row) row.note = e.target.value;
      else if (e.target.value) pp.repaint.push({ id: id, note: e.target.value });
      savePicPrefs(pp, { repaint: pp.repaint }); return;
    }
    if (e.target.id === "tuprov" || e.target.id === "tufact") { state[e.target.id] = e.target.value; render(); }
    if (e.target.id === "ccw") { state.ccw = e.target.value; render(); }
    if (e.target.id === "spw") { state.spw = e.target.value; render(); }
    if (e.target.id === "srate") { var st0 = settings(); st0.rate = +e.target.value; try { localStorage.setItem(SKEY, JSON.stringify(st0)); } catch (er) { /* private mode */ } render(); }
    if (e.target.id === "simport" && e.target.files[0]) { e.target.files[0].text().then(function (txt) { try { var o = JSON.parse(txt); Object.keys(o).forEach(function (k) { if (k.indexOf("bashtat-") === 0) localStorage.setItem(k, o[k]); }); ownIx = {}; state.smsg = "Progress loaded."; } catch (er) { state.smsg = "That file is not a BashTat progress file."; } render(); }); }
    if (e.target.id === "selm") { state.selm = +e.target.value; state.sell = 0; render(); }
    if (e.target.id === "sell") { state.sell = +e.target.value; render(); }
    if (e.target.id === "ccode") { state.ccode = e.target.value; render(); }
    if (e.target.id === "ccsens") { state.ccsens = e.target.checked; render(); }
    if (e.target.id === "vpick") { state.verb = e.target.value; render(); }
    if (e.target.id === "vneg") { state.neg = e.target.checked; render(); }
  });
  // Example sentences: type a page number, or flip with the ← → keys (not while typing)
  document.addEventListener("change", function (e) {
    if (e.target.classList && e.target.classList.contains("pgbox")) {
      var n = Math.max(1, Math.min(state.dpages || 1, parseInt(e.target.value, 10) || 1));
      state.dpage = n - 1; render(); window.scrollTo(0, 0);
    }
  });
  document.addEventListener("keydown", function (e) {
    if (state.tab !== "sents" || !state.dpages || state.dpages < 2 || e.altKey || e.ctrlKey || e.metaKey) return;
    var tag = (e.target.tagName || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") return;
    var pg = state.dpage || 0;
    if (e.key === "ArrowRight" && pg < state.dpages - 1) state.dpage = pg + 1;
    else if (e.key === "ArrowLeft" && pg > 0) state.dpage = pg - 1;
    else return;
    e.preventDefault(); render(); window.scrollTo(0, 0);
  });
  document.getElementById("menu").addEventListener("click", function () {
    var open = document.body.classList.toggle("sideopen"); this.setAttribute("aria-expanded", open);
  });
  document.getElementById("side").addEventListener("click", function (e) {
    if (e.target.closest("[data-tab],[data-palace]")) document.body.classList.remove("sideopen");
  });
  document.getElementById("beatsToggle").addEventListener("change", render);
  // A bookmark opens a specific scene without writing to the learner's progress.
  var route = location.hash.match(/^#(nature|everyday|russia)\/([a-z]+)\/([a-z]+)$/);
  if (route) {
    var start = D.palaces.find(function (x) { return x.id === route[2]; });
    var walk = start && findWing(start, route[1]);
    var first = walk && walk.stations.find(function (x) { return x.nature === route[3]; });
    if (first) { state.palace = start.id; state.wing = walk.id; state.station = first.id; }
  }
  if (location.hash === "#contexts") state.tab = "contexts";
  // Streamlit shows one browser room at a time (app/app.py browser_room).
  if (window.BASHTAT_START) {
    if (D.palaces.some(function (x) { return x.id === window.BASHTAT_START.palace; })) state.palace = window.BASHTAT_START.palace;
    if (ROOMS.some(function (r) { return r[0] === window.BASHTAT_START.tab; })) state.tab = window.BASHTAT_START.tab;
  }
  function loadedUsage(pack) {
    usage = pack || {};
    if (state.tab === "contexts") render();
  }
  if (!HOSTED && !WEB && onServer()) {
    fetch("/usage-local", {headers:{"X-BashTat-Usage":"1"}}).then(function (r) {
      if (r.ok) return r.json();
    }).then(loadedUsage).catch(function () { /* local pack is optional */ });
  } else if (location.protocol === "file:" && document.currentScript && document.currentScript.src) {
    var localPack = document.createElement("script");
    localPack.src = new URL("usage.local.js", document.currentScript.src).href;
    localPack.onload = function () { loadedUsage(window.BASHTAT_USAGE); };
    document.head.appendChild(localPack);
  }
  render();
})();
