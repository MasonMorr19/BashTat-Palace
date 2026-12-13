// BashTat Explorer: one page for both palaces. The same file runs when you open
// explorer/index.html on your computer and inside streamlit_app.py, so the two match.
(function () {
  "use strict";
  var D = window.BASHTAT;
  var HOSTED = !!window.BASHTAT_HOSTED; // set only by streamlit_app.py
  var KEY = "bashtat-lanterns-v1";
  var state = { palace: "bashkir", wing: null, station: null, q: "" };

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
    var local = "../" + p.clipBase + clip + ".mp3", online = D.raw + p.clipBase + clip + ".mp3";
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

  function render() {
    var p = palace();
    document.body.className = p.id + (document.getElementById("beatsToggle").checked ? "" : " nobeats");
    document.getElementById("switch").innerHTML = D.palaces.map(function (x) {
      return '<button data-palace="' + x.id + '" aria-pressed="' + (x.id === p.id) + '">' + esc(x.native) + " · " + esc(x.name) + "</button>";
    }).join("");
    var w = state.wing && findWing(p, state.wing), s = w && state.station && findStation(w, state.station);
    document.getElementById("main").innerHTML = s ? viewStation(p, w, s) : w ? viewWing(p, w) : viewWings(p);
    var lit = store(), n = Object.keys(lit).length;
    document.getElementById("lanterns").textContent = n ? "🏮 " + n + " lantern" + (n > 1 ? "s" : "") + " lit across both palaces" : "No lanterns lit yet. No rush.";
    var q = document.getElementById("q");
    if (q && state.q) { q.focus(); q.setSelectionRange(q.value.length, q.value.length); }
  }

  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-palace],[data-wing],[data-station],[data-home],[data-wing-back],[data-clip],#light");
    if (!t) return;
    if (t.dataset.palace) { state = { palace: t.dataset.palace, wing: null, station: null, q: "" }; }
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
  });
  document.getElementById("beatsToggle").addEventListener("change", render);
  render();
})();
