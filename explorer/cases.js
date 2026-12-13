// Tatar noun cases for the browser: a line-by-line copy of tools/tatar_cases.py.
(function (root) {
  "use strict";
  var BACK = "аоуыяюё", FRONT = "әеиөүэ", VOICELESS = "пфктшсчщхцһ", NASAL = "мнң";
  var CASES = ["nom", "gen", "acc", "dat", "loc", "abl"];
  function isBack(word, loan) {
    var w = word.toLowerCase();
    if (/(ия|ие|ея|ль)$/.test(w)) return false;
    if (loan && BACK.indexOf(w.slice(-1)) < 0 && FRONT.indexOf(w.slice(-1)) < 0) return true;
    for (var i = w.length - 1; i >= 0; i--) {
      if (BACK.indexOf(w[i]) >= 0) return true;
      if (FRONT.indexOf(w[i]) >= 0) return false;
    }
    return true;
  }
  function sound(word) {
    var w = word.toLowerCase().replace(/[ьъ]+$/, ""), c = w.slice(-1);
    return VOICELESS.indexOf(c) >= 0 ? "voiceless" : NASAL.indexOf(c) >= 0 ? "nasal" : "voiced";
  }
  function ending(word, kase, back, loan) {
    var b = back == null ? isBack(word, !!loan) : back, s = sound(word);
    function h(x, y) { return b ? x : y; }
    return {
      nom: "", gen: h("ның", "нең"), acc: h("ны", "не"),
      dat: s === "voiceless" ? h("ка", "кә") : h("га", "гә"),
      loc: s === "voiceless" ? h("та", "тә") : h("да", "дә"),
      abl: s === "nasal" ? h("нан", "нән") : s === "voiceless" ? h("тан", "тән") : h("дан", "дән")
    }[kase];
  }
  function decline(word, kase, back, loan) { return word + ending(word, kase, back, loan); }
  var api = { CASES: CASES, isBack: isBack, sound: sound, ending: ending, decline: decline };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TatarCases = api;
})(this);
