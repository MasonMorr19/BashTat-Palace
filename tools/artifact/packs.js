var BASE = window.BASHTAT_BASE || "";  // the version folder all files sit in (tools/build_artifact.py)
// BashTat artifact copy: clips are packed into audio/<palace>-NN.mp3 bundles (one file per clip
// would be 39,000 files). app.js still asks for "palaces/.../word.mp3"; this swaps in a stand-in
// Audio that fetches the bundle the first time a ▶ needs it, cuts the clip out and plays it.
(function () {
  "use strict";
  var RealAudio = window.Audio, index = null, packs = {};
  function loadIndex() {
    if (!index) index = fetch(BASE + "audio/index.json").then(function (r) { if (!r.ok) throw new Error("audio/index.json " + r.status); return r.json(); });
    return index;
  }
  function pack(name) {
    if (!packs[name]) packs[name] = fetch(BASE + "audio/" + name).then(function (r) { if (!r.ok) throw new Error(name + " " + r.status); return r.arrayBuffer(); });
    return packs[name];
  }
  // "palaces/tatar/audio_tat/x.mp3" -> blob: URL, or null when the clip is not in any bundle.
  function blobUrl(src) {
    var key = String(src || "").replace(/^(\.\.\/)+/, "").replace(/^\.\//, "");
    return loadIndex().then(function (ix) {
      var hit = ix.map[key];
      if (!hit) return null;
      return pack(ix.packs[hit[0]]).then(function (buf) {
        return URL.createObjectURL(new Blob([buf.slice(hit[1], hit[1] + hit[2])], { type: "audio/mpeg" }));
      });
    });
  }
  function PackedAudio(src) {
    var a = new RealAudio();
    if (!src || !/\.mp3(\?|$)/.test(src) || /^(blob|data):/.test(src)) { if (src) a.src = src; return a; }
    if (/^https?:/.test(src)) {  // online copies are blocked here: play() fails and app.js moves on
      a.play = function () { return Promise.reject(new Error("offline copy")); };
      return a;
    }
    var ready = blobUrl(src).then(function (u) { if (!u) throw new Error("no clip " + src); a.src = u; return a; });
    ready.catch(function () {});  // play() reports it; app.js moves on from play().catch
    var realPlay = a.play.bind(a);
    a.play = function () { return ready.then(function () { return realPlay(); }); };
    return a;
  }
  window.Audio = PackedAudio;

  // Pictures: packed as base64 into pictures/pics-NN.json (an artifact may hold at most 512 files).
  // app.js asks for "palaces/<palace>/pictures/<id>.jpg" by <img src> (in HTML it builds, or by
  // setting .src); both are caught here and given a blob: URL. A picture that is not in a pack
  // (not painted yet, or a .vN alternate, left out of the web copy) keeps its path, fails to load,
  // and app.js hides it as it does on the PC.
  var PIC = /(^|\/)(palaces\/[a-z]+\/pictures\/[^\/?#]+\.jpg)(\?.*)?$/;
  var srcDesc = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src");
  var picIndex = null, picPacks = {}, picUrls = {};
  var BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";
  function picUrl(key) {
    if (picUrls[key]) return picUrls[key];
    if (!picIndex) picIndex = fetch(BASE + "pictures/index.json").then(function (r) { if (!r.ok) throw new Error("pictures/index.json " + r.status); return r.json(); });
    picUrls[key] = picIndex.then(function (ix) {
      if (!(key in ix.map)) return null;
      var name = ix.packs[ix.map[key]];
      if (!picPacks[name]) picPacks[name] = fetch(BASE + "pictures/" + name).then(function (r) { if (!r.ok) throw new Error(name + " " + r.status); return r.json(); });
      return picPacks[name].then(function (pk) {
        var bin = atob(pk[key]), a = new Uint8Array(bin.length);
        for (var i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i);
        return URL.createObjectURL(new Blob([a], { type: "image/jpeg" }));
      });
    }).catch(function () { return null; });
    return picUrls[key];
  }
  function redirect(img, value) {
    var m = PIC.exec(String(value || "")), key = m && m[2];
    if (!key || /^(blob|data):/.test(value) || /^\.\.\//.test(value)) return false;
    // what 🔁 needs to find the other versions: the path, not the blob: URL
    img.dataset.base = key.replace(/(\.v\d+)?\.jpg$/, ""); if (!img.dataset.v) img.dataset.v = "0";
    if (img.isConnected) srcDesc.set.call(img, BLANK);  // stops the request for the bare path (and its error)
    picUrl(key).then(function (u) {
      if (u) srcDesc.set.call(img, u);
      else srcDesc.set.call(img, key);  // not packed: let it fail so app.js hides it
    });
    return true;
  }
  Object.defineProperty(HTMLImageElement.prototype, "src", {
    configurable: true, enumerable: srcDesc.enumerable,
    get: function () { return srcDesc.get.call(this); },
    set: function (v) { if (!redirect(this, v)) srcDesc.set.call(this, v); }
  });
  function scan(root) {
    if (root.nodeType !== 1) return;
    var list = root.tagName === "IMG" ? [root] : root.querySelectorAll("img");
    for (var i = 0; i < list.length; i++) {
      var raw = list[i].getAttribute("src");
      if (raw && PIC.test(raw) && !/^(blob|data):/.test(raw)) redirect(list[i], raw);
    }
  }
  new MutationObserver(function (muts) {
    muts.forEach(function (mu) { for (var i = 0; i < mu.addedNodes.length; i++) scan(mu.addedNodes[i]); });
  }).observe(document.documentElement, { childList: true, subtree: true });

  window.BashTatPacks = { url: blobUrl, picture: picUrl };
})();
