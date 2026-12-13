// The Tatar verb engine for the browser: a line-by-line copy of tools/tatar_verbs.py.
// Both must give the same forms (tests/test_tatar_verbs.py runs this file under node).
(function (root) {
  "use strict";
  var VOWELS = "аәоөуүыиеэяюё", VOICELESS = "пфктшсчщхцһ";
  var TENSES = [
    ["pres", "Present", "Хәзерге заман"],
    ["dpast", "Definite past", "Билгеле үткән заман"],
    ["ipast", "Indefinite past", "Билгесез үткән заман"],
    ["catfut", "Definite future", "Билгеле киләчәк заман"],
    ["auxfut", "Indefinite future (will, may)", "Билгесез киләчәк заман"],
    ["cond", "Conditional (if)", "Шарт фигыль"],
    ["imp", "Imperative (command)", "Боерык фигыль"]
  ];
  var PERSONS = [["Мин", "I"], ["Син", "you"], ["Ул", "he/she"], ["Без", "we"], ["Сез", "you all"], ["Алар", "they"]];
  var FUSE = { "йа": "я", "йә": "я", "йу": "ю", "йү": "ю", "йы": "е", "йе": "е" };

  function h(back, b, f) { return back ? b : f; }
  function last(s) { return s.charAt(s.length - 1); }
  function fuse(left, right) {
    if (last(left) === "й" && right && FUSE["й" + right.charAt(0)]) {
      return [left.slice(0, -1), FUSE["й" + right.charAt(0)] + right.slice(1)];
    }
    return [left, right];
  }
  function vowelFinal(s) { return VOWELS.indexOf(last(s)) >= 0; }
  function voiceless(s) { return VOICELESS.indexOf(last(s)) >= 0; }
  function uFinal(s) { return "уүю".indexOf(last(s)) >= 0; }
  // Burbiel §968: one-syllable stems in л, р, т follow the book's word list
  var AR_LRT = "ат бат бет бүл ват ит йот кит көл көт сат сүт тит тот шыт эт ят өт үл үт җит".split(" ");
  var YR_LRT = "ал бар бел бир бор бул ер кайт кал кер кил кор кыл кыр күр ор сал сул сыр сөр тор тул ур чал әйт өр үр".split(" ");
  var AR_END = "зйкмнңпсчшщв";
  function willStem(stem, vstem, b) {  // [stem piece, marker, check]
    var one = syllables(stem) === 1, l = last(stem), f;
    if (!vowelFinal(stem) && vowelFinal(vstem)) return [vstem, "р", false];
    if (vowelFinal(stem)) {
      if (one && l === "и") return [stem, "яр", false];
      if (one && "уүю".indexOf(l) >= 0 && stem.length <= 2) return [stem, h(b, "ар", "әр"), false];
      if (one && (/ау$|әү$/).test(stem)) return [stem.slice(0, -1) + "в", h(b, "ар", "әр"), false];
      return [stem, "р", false];
    }
    if (one && (AR_END.indexOf(l) >= 0 || AR_LRT.indexOf(stem) >= 0)) { f = fuse(vstem, h(b, "ар", "әр")); return [f[0], f[1], false]; }
    f = fuse(vstem, h(b, "ыр", "ер"));
    if (one && "лрт".indexOf(l) >= 0 && YR_LRT.indexOf(stem) < 0) return [f[0], f[1], true];
    if (one && "лрт".indexOf(l) < 0) return [f[0], f[1], true];
    return [f[0], f[1], false];
  }
  function syllables(s) { var n = 0; for (var i = 0; i < s.length; i++) if (VOWELS.indexOf(s.charAt(i)) >= 0) n++; return n; }
  function persA(b) { return ["м", h(b, "сың", "сең"), "", h(b, "быз", "без"), h(b, "сыз", "сез"), h(b, "лар", "ләр")]; }
  function persB(b) { return ["м", "ң", "", "к", h(b, "гыз", "гез"), h(b, "лар", "ләр")]; }
  function persC(b) { return [h(b, "мын", "мен"), h(b, "сың", "сең"), "", h(b, "быз", "без"), h(b, "сыз", "сез"), h(b, "лар", "ләр")]; }

  // {form, parts: [[kind, text]], check}. kind: pre stem neg tense pers.
  function form(verb, tense, person, negative) {
    var b = verb.back, stem = verb.stem, vstem = verb.vstem || verb.stem, check = false, parts, f, p, n;
    if (tense === "pres") {
      parts = negative ? [["stem", stem], ["neg", h(b, "мый", "ми")], ["pers", persA(b)[person]]]
                       : [["stem", verb.pres], ["pers", persA(b)[person]]];
    } else if (tense === "dpast") {
      var t = voiceless(stem) ? h(b, "ты", "те") : h(b, "ды", "де");
      if (negative) t = h(b, "ды", "де");
      parts = [["stem", stem]].concat(negative ? [["neg", h(b, "ма", "мә")]] : [], [["tense", t], ["pers", persB(b)[person]]]);
    } else if (tense === "ipast") {
      p = persC(b); p[5] = h(b, "нар", "нәр");
      parts = negative ? [["stem", stem], ["neg", h(b, "ма", "мә")], ["tense", h(b, "ган", "гән")], ["pers", p[person]]]
                       : [["stem", stem], ["tense", voiceless(stem) ? h(b, "кан", "кән") : h(b, "ган", "гән")], ["pers", p[person]]];
    } else if (tense === "catfut") {
      if (negative) parts = [["stem", stem], ["neg", h(b, "ма", "мә")], ["tense", h(b, "ячак", "ячәк")], ["pers", persC(b)[person]]];
      else if (uFinal(stem)) parts = [["stem", (/ау$|әү$/).test(stem) ? stem.slice(0, -1) + "в" : stem], ["tense", h(b, "ачак", "әчәк")], ["pers", persC(b)[person]]];
      else if (vowelFinal(vstem)) parts = [["stem", vstem], ["tense", h(b, "ячак", "ячәк")], ["pers", persC(b)[person]]];
      else { f = fuse(vstem, h(b, "ачак", "әчәк")); parts = [["stem", f[0]], ["tense", f[1]], ["pers", persC(b)[person]]]; }
    } else if (tense === "auxfut") {
      if (negative) {
        n = h(b, "ма", "мә");
        if (person === 0) parts = [["stem", stem], ["neg", n], ["pers", "м"]];
        else if (person === 3) parts = [["stem", stem], ["neg", n], ["pers", h(b, "быз", "без")]];
        else parts = [["stem", stem], ["neg", n], ["tense", "с"], ["pers", persA(b)[person]]];
      } else if (verb.aux) {
        var base = verb.aux, s = base.indexOf(vstem) === 0 ? base.slice(0, vstem.length) : base.slice(0, -2);
        parts = [["stem", s], ["tense", base.slice(s.length)], ["pers", persC(b)[person]]];
      } else {
        f = willStem(stem, vstem, b);
        parts = [["stem", f[0]], ["tense", f[1]], ["pers", persC(b)[person]]];
        check = f[2];
      }
    } else if (tense === "cond") {
      parts = [["stem", stem]].concat(negative ? [["neg", h(b, "ма", "мә")]] : [], [["tense", h(b, "са", "сә")], ["pers", persB(b)[person]]]);
    } else if (tense === "imp") {
      var plural = person >= 3;
      if (person !== 1 && person !== 4) return { form: "", parts: [], check: false };
      if (negative) parts = [["stem", stem], ["neg", h(b, "ма", "мә")]].concat(plural ? [["pers", h(b, "гыз", "гез")]] : []);
      else if (!plural) parts = [["stem", stem]];
      else if (vowelFinal(vstem)) parts = [["stem", vstem], ["pers", h(b, "гыз", "гез")]];
      else { f = fuse(vstem, h(b, "ыгыз", "егез")); parts = [["stem", f[0]], ["pers", f[1]]]; }
    } else {
      throw new Error("unknown tense " + tense);
    }
    if (verb.pre) parts = [["pre", verb.pre]].concat(parts);
    parts = parts.filter(function (x) { return x[1]; });
    return { form: parts.map(function (x) { return x[1]; }).join(""), parts: parts, check: check };
  }

  var api = { form: form, TENSES: TENSES, PERSONS: PERSONS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TatarVerbs = api;
})(this);
