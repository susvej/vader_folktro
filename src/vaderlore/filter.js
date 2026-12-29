// The filter panel on "Alla ordspråk". It reads the choices and the data- attributes of the
// lines on the page and hides the lines that do not match: it stores nothing and sends nothing
// (NFR-PRIV-01). Without it the panel stays hidden and the whole list shows.
(function () {
  "use strict";
  var panel = document.getElementById("filter");
  var list = document.getElementById("sayings");
  var events = document.getElementById("events");
  if (!panel || !list) return;

  function field(key) { return document.getElementById("filter-" + key); }
  function words(value) { return value ? value.split(" ") : []; }
  function fold(value) { return value.toLocaleLowerCase("sv"); }
  // Whether a line's text has the search words, anywhere or bound to the edges of words.
  function finder(search, mode) {
    if (!mode) return function (text) { return text.indexOf(search) >= 0; };
    var edge = "[\\p{L}\\p{M}\\p{N}]";
    var pattern = new RegExp("(?<!" + edge + ")" + search.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") +
      (mode === "word" ? "(?!" + edge + ")" : ""), "u");
    return function (text) { return pattern.test(text); };
  }
  var boxes = Array.prototype.slice.call(panel.querySelectorAll('input[name="filter-t"]'));
  var lines = Array.prototype.map.call(list.children, function (li) {
    var data = li.dataset, translation = li.querySelector(".translation");
    return {
      li: li,
      topics: words(data.t),
      day: data.d || "",
      names: words(data.n),
      sources: words(data.k),
      languages: words(data.l),
      // The wording is the link's text; the language name after it is not searched.
      text: fold([li.firstElementChild.textContent, data.x || "",
        translation ? translation.textContent : ""].join(" "))
    };
  });

  function count(n) { return n.toLocaleString("sv-SE"); }

  function apply() {
    var topics = boxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; });
    var month = field("m").value, day = field("d").value, name = field("n").value;
    var source = field("k").value, language = field("l").value;
    var search = fold(field("q").value.trim());
    var found = finder(search, field("w").value);
    var shown = 0;
    // The filters are about sayings, so the events show only when none is on.
    if (events) events.hidden = !!(topics.length || month || day || name || source || language || search);
    lines.forEach(function (line) {
      var match = (!topics.length || topics.some(function (t) { return line.topics.indexOf(t) >= 0; })) &&
        (!month || line.day.slice(0, 2) === month) &&
        (!day || line.day.slice(2) === day) &&
        (!name || line.names.indexOf(name) >= 0) &&
        (!source || line.sources.indexOf(source) >= 0) &&
        (!language || line.languages.indexOf(language) >= 0) &&
        (!search || found(line.text));
      if (line.li.hidden === match) line.li.hidden = !match;
      if (match) shown++;
    });
    field("count").textContent = shown
      ? "Visar " + count(shown) + " av " + count(lines.length) + " ordspråk."
      : "Inga ordspråk matchar.";
  }

  panel.addEventListener("input", apply);
  panel.addEventListener("change", apply);
  field("clear").addEventListener("click", function () {
    boxes.forEach(function (b) { b.checked = false; });
    ["q", "w", "m", "d", "n", "k", "l"].forEach(function (key) { field(key).value = ""; });
    apply();
  });
  // Going back to the page, the browser may restore the choices after this script has run.
  window.addEventListener("pageshow", apply);
  panel.hidden = false;
  apply();
})();
