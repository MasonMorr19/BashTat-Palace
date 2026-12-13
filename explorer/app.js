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
  function palace() { return D.palaces.filter(function (p) { return p.id === state.palace; })[0]; }
  function findWing(p, id) { return p.wings.filter(function (w) { return w.id === id; })[0]; }
  function findStation(w, id) { return w.stations.filter(function (s) { return s.id === id; })[0]; }

  // Clips: next to the page on your computer, from the public repo when hosted.
  function clipUrls(p, clip) {
    var local = CLIPROOT + p.clipBase + clip + ".mp3", online = D.raw + p.clipBase + clip + ".mp3";
    return HOSTED ? [online] : [local, online];
  }
  function play(p, clip) {
    var urls = clipUrls(p, clip), i = 0;
    (function next() {
      if (i >= urls.length) return;
      var a = new Audio(urls[i++]);
      a.onerror = next;
      a.play().catch(next);
    })();
  }

  function wordCard(p, x) {
    var btn = x.clip
      ? '<button class="btn play" data-clip="' + esc(x.clip) + '">▶ Listen</button>'
      : '<button class="btn play" disabled title="No recorded clip yet">▶ No clip yet</button>';
    return '<div class="word"><div class="w" lang="' + (p.id === "bashkir" ? "ba" : "tt") + '">' + esc(x.w) + "</div>" +
      (x.beats && x.beats !== x.w ? '<div class="beats">' + esc(x.beats) + "</div>" : "") +
      '<div class="en">' + esc(x.en || "") + "</div>" +
      (x.ipa || x.pos ? '<div class="meta">' + esc([x.ipa, x.pos].filter(Boolean).join(" · ")) + "</div>" : "") +
      (x.note ? '<div class="note">' + esc(x.note) + "</div>" : "") + btn + "</div>";
  }

  function viewWings(p) {
    var lit = store();
    var h = p.route ? '<p class="crumbs">' + esc(p.route) + "</p>" : "";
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
    var q = state.q.toLowerCase(), hits = [];
    p.wings.forEach(function (w) { w.stations.forEach(function (s) { s.words.forEach(function (x) {
      if (x.w.toLowerCase().indexOf(q) >= 0 || (x.en || "").toLowerCase().indexOf(q) >= 0) hits.push(x);
    }); }); });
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
    return h + "</div>";
  }

  function viewStation(p, w, s) {
    var lit = store();
    var h = '<p class="crumbs"><a data-home>' + esc(p.name) + "</a> › <a data-wing-back>" + esc(w.name) + "</a> › " + esc(s.title) + "</p>";
    if (s.intro) h += '<div class="panel">' + esc(s.intro) + "</div>";
    if (s.seal && s.seal.root) {
      h += '<div class="panel"><h4>Seal</h4><div class="big">' + esc(s.seal.root) + " · " + esc(s.seal.en) + "</div>" +
        "<div>Peg: " + esc(s.seal.peg) + "</div><div>Statue: " + esc(s.seal.statue) + "</div><div>Action: " + esc(s.seal.action) + "</div>" +
        '<div class="big">' + esc(s.seal.sentence_tt) + "</div><div>" + esc(s.seal.sentence_en) + "</div></div>";
    }
    h += '<div class="grid">' + s.words.map(function (x) { return wordCard(p, x); }).join("") + "</div>";
    if (s.lines && s.lines.length) {
      h += '<div class="panel"><h4>Say it here</h4>' + s.lines.map(function (l) {
        return '<div class="big">' + esc(l.tt) + '</div><div class="beats">' + esc(l.beats) + "</div><div>" + esc(l.en) + "</div>";
      }).join("") + "</div>";
    }
    ["listen", "speak"].forEach(function (k) {
      var x = s[k];
      if (x && x.tt) h += '<div class="panel"><h4>' + (k === "listen" ? "Listen" : "Speak") + '</h4><div class="big">' + esc(x.tt) + "</div><div>" + esc(x.en) + "</div></div>";
    });
    if (s.more && s.more.length) {
      h += '<div class="panel"><h4>More words at this station (glosses to come)</h4><div class="chips">' +
        s.more.map(function (m) { return "<span>" + esc(m.w) + "</span>"; }).join("") + "</div></div>";
    }
    if (s.outro) h += '<div class="panel">' + esc(s.outro) + "</div>";
    h += '<button class="btn" id="light">' + (lit[s.id] ? "🏮 Lantern lit. Walk it again any time" : "Light a lantern here (I walked this station)") + "</button>";
    return h;
  }

  // ---- Review: gentle Leitner boxes. No streaks, no "due" pressure. ----
  function allWords(p) {
    var out = [];
    p.wings.forEach(function (w) { w.stations.forEach(function (s) { s.words.forEach(function (x) {
      if (x.en) out.push(x);
    }); }); });
    return out;
  }
  function rstore() { try { return JSON.parse(localStorage.getItem(RKEY) || "{}"); } catch (e) { return {}; } }
  function rsave(r) { try { localStorage.setItem(RKEY, JSON.stringify(r)); } catch (e) { /* private mode */ } }
  function today() { return Math.floor(Date.now() / 86400000); }
  function cardKey(p, x) { return p.id + ":" + x.w; }
  var recent = []; // the last two cards graded this visit: shown again only if nothing else is ready
  function nextCard(p) {
    var r = rstore(), t = today(), ready = [];
    allWords(p).forEach(function (x) {
      var c = r[cardKey(p, x)];
      if (!c || c.next <= t) ready.push({ x: x, c: c });
    });
    var fresh = ready.filter(function (o) { return recent.indexOf(cardKey(p, o.x)) < 0; });
    var pool = fresh.length ? fresh : ready;
    var seen = pool.filter(function (o) { return o.c; }).sort(function (a, b) { return a.c.box - b.c.box; });
    var pick = seen.length ? seen[0] : pool[0]; // shaky cards first, then new ones in walk order
    return pick && pick.x;
  }
  function viewReview(p) {
    if (!state.flip || !state.card) state.card = nextCard(p);
    var x = state.card, r = rstore(), words = allWords(p);
    var boxes = [0, 0, 0, 0, 0, 0];
    words.forEach(function (w) { var c = r[cardKey(p, w)]; boxes[c ? c.box : 0]++; });
    var h = '<div class="panel"><h4>Review · ' + esc(p.name) + "</h4>" +
      "<div>New " + boxes[0] + " · Box 1: " + boxes[1] + " · 2: " + boxes[2] + " · 3: " + boxes[3] + " · 4: " + boxes[4] +
      " · 5: " + boxes[5] + "</div>" +
      '<label><input type="checkbox" id="revToggle"' + (state.rev ? " checked" : "") + "> Start from English</label></div>";
    if (!x) return h + '<div class="panel big">Every card is resting. 🏮 Come back tomorrow, or walk the palace.</div>';
    var front = state.rev ? '<div class="en big">' + esc(x.en) + "</div>" : '<div class="w">' + esc(x.w) + "</div>" +
      (x.beats && x.beats !== x.w ? '<div class="beats">' + esc(x.beats) + "</div>" : "");
    h += '<div class="word card">' + front;
    if (state.flip) {
      h += "<hr>" + (state.rev ? '<div class="w">' + esc(x.w) + "</div>" + (x.beats && x.beats !== x.w ? '<div class="beats">' + esc(x.beats) + "</div>" : "")
                                : '<div class="en big">' + esc(x.en) + "</div>") +
        (x.note ? '<div class="note">' + esc(x.note) + "</div>" : "") +
        '<div class="row"><button class="btn" data-grade="again">↺ Again</button><button class="btn good" data-grade="good">✓ Knew it</button></div>';
    } else {
      h += '<div class="row"><button class="btn" id="flip">Show answer</button></div>';
    }
    if (x.clip) h += '<button class="btn play" data-clip="' + esc(x.clip) + '">▶ Listen</button>';
    return h + "</div>";
  }
  function grade(p, how) {
    var x = state.card; if (!x) return;
    var r = rstore(), k = cardKey(p, x), c = r[k] || { box: 0 };
    c.box = how === "good" ? Math.min(5, c.box + 1) : 1;
    c.next = today() + (how === "good" ? DAYS[c.box] : 0);
    r[k] = c; rsave(r); state.flip = false;
    recent.push(k); if (recent.length > 2) recent.shift();
  }

  // ---- Verb Lab (Tatar Mind): the masterlist, chains and rules, as written in the vault. ----
  function viewVerbs() {
    var v = D.verblab || {}, q = (state.q || "").toLowerCase();
    var h = '<input class="search" id="q" placeholder="Search verbs (Tatar or English)" value="' + esc(state.q) + '">';
    var verbs = (v.verbs || []).filter(function (x) {
      return !q || (x.stem + " " + x.en + " " + (x.p3 || "")).toLowerCase().indexOf(q) >= 0;
    });
    h += '<div class="grid">' + verbs.map(function (x) {
      return '<div class="word"><div class="w" lang="tt">' + esc(x.stem) + '-</div><div class="beats">' + esc(x.p3 || "") +
        ' <small>(he/she/it, now)</small></div><div class="en">' + esc(x.en) + "</div>" +
        (x.sc ? '<div class="note">🔑 ' + esc(x.kw || "") + " · " + esc(x.sc) + "</div>" : "") + "</div>";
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

  // ---- TV: this palace's channel plus World TV. Links open in VLC or the browser. ----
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
    h += "<h3>" + esc(p.id === "tatar" ? "Tatar Mind" : "Bashkort Mind") + '</h3><div class="grid">' + own.map(card).join("") + "</div>";
    var groups = [];
    world.forEach(function (c) { if (groups.indexOf(c.group) < 0) groups.push(c.group); });
    groups.forEach(function (g) {
      var cs = world.filter(function (c) { return c.group === g; });
      h += "<details><summary>" + esc(g) + " (" + cs.length + ")</summary><div class='grid'>" + cs.map(card).join("") + "</div></details>";
    });
    return h;
  }

  function render() {
    var p = palace();
    document.body.className = p.id + (document.getElementById("beatsToggle").checked ? "" : " nobeats");
    document.getElementById("switch").innerHTML = D.palaces.map(function (x) {
      return '<button data-palace="' + x.id + '" aria-pressed="' + (x.id === p.id) + '">' + esc(x.native) + " · " + esc(x.name) + "</button>";
    }).join("");
    var tabs = [["palace", "🏛 Palace"], ["review", "🔁 Review"], ["verbs", "🧩 Verb Lab"], ["tv", "📺 TV"]]
      .filter(function (t) { return t[0] !== "verbs" || p.id === "tatar"; });
    if (state.tab === "verbs" && p.id !== "tatar") state.tab = "palace";
    document.getElementById("tabs").innerHTML = tabs.map(function (t) {
      return '<button data-tab="' + t[0] + '" aria-pressed="' + (t[0] === state.tab) + '">' + t[1] + "</button>";
    }).join("");
    var w = state.wing && findWing(p, state.wing), s = w && state.station && findStation(w, state.station);
    document.getElementById("main").innerHTML =
      state.tab === "review" ? viewReview(p) : state.tab === "verbs" ? viewVerbs() : state.tab === "tv" ? viewTv(p) :
      s ? viewStation(p, w, s) : w ? viewWing(p, w) : viewWings(p);
    var lit = store(), n = Object.keys(lit).length;
    document.getElementById("lanterns").textContent = n ? "🏮 " + n + " lantern" + (n > 1 ? "s" : "") + " lit across both palaces" : "No lanterns lit yet. No rush.";
    var q = document.getElementById("q");
    if (q && state.q) { q.focus(); q.setSelectionRange(q.value.length, q.value.length); }
  }

  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-palace],[data-tab],[data-grade],#flip,[data-wing],[data-station],[data-home],[data-wing-back],[data-clip],#light");
    if (!t) return;
    if (t.dataset.palace) { state = { palace: t.dataset.palace, tab: state.tab, wing: null, station: null, q: "", flip: false, rev: state.rev }; }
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
    if (e.target.id === "q") { state.q = e.target.value; render(); }
    if (e.target.id === "revToggle") { state.rev = e.target.checked; state.flip = false; render(); }
  });
  document.getElementById("beatsToggle").addEventListener("change", render);
  render();
})();
