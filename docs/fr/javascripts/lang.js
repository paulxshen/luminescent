// language: ?hl=<lang> (language menu links) saves the choice; English docs pages go to the chosen language, English by
// default (zh: zh.luminescentai.com/docs, only by choice). Browser language detection hidden
(function () {
  var LANGS = ["en", "es", "fr", "zh"];
  var q = new URLSearchParams(location.search).get("hl");
  try { if (LANGS.indexOf(q) >= 0) localStorage.setItem("hl", q); } catch (e) {}
  if (location.hostname !== "docs.luminescentai.com") return;  // zh mirror, local builds
  var p = location.pathname, first = p.split("/")[1];
  if (LANGS.indexOf(first) >= 0) return;  // a translated page
  var hl = null;
  try { hl = localStorage.getItem("hl"); } catch (e) {}
  // if (!hl) {
  //   hl = "en";
  //   var ls = navigator.languages || [navigator.language || ""];
  //   for (var i = 0; i < ls.length; i++) {
  //     var l = (ls[i] || "").slice(0, 2).toLowerCase();
  //     if (l === "zh") break;  // English
  //     if (LANGS.indexOf(l) >= 0) { hl = l; break; }
  //   }
  // }
  if (LANGS.indexOf(hl) < 0) hl = "en";  // none, or a dropped language saved earlier
  if (hl === "en") return;
  location.replace(hl === "zh" ? "https://zh.luminescentai.com/docs" + p : "/" + hl + p + location.hash);
})();
