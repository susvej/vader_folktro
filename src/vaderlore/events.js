// The filter panel on "Väderhistoria" (story 6.3). It reads the choices and the data-
// attributes of the events on the timeline and hides those that do not match: it stores
// nothing and sends nothing (NFR-PRIV-01). Without it the panel stays hidden and every
// event shows.
(function () {
  "use strict";
  var panel = document.getElementById("events-filter");
  var list = document.getElementById("events");
  if (!panel || !list) return;

  function field(key) { return document.getElementById("events-" + key); }
  function words(value) { return value ? value.split(" ") : []; }
  function fold(value) { return value.toLocaleLowerCase("sv"); }
  var entries = Array.prototype.map.call(list.children, function (li) {
    return {
      li: li,
      months: words(li.dataset.m),
      years: words(li.dataset.y),
      // The title is the link's text; the story is carried with the entry.
      text: fold(li.querySelector("a").textContent + " " + (li.dataset.x || ""))
    };
  });

  function apply() {
    var month = field("m").value, year = field("y").value;
    var search = fold(field("q").value.trim());
    var shown = 0;
    entries.forEach(function (entry) {
      var match = (!month || entry.months.indexOf(month) >= 0) &&
        (!year || entry.years.indexOf(year) >= 0) &&
        (!search || entry.text.indexOf(search) >= 0);
      entry.li.hidden = !match;
      if (match) shown++;
    });
    field("count").textContent = shown
      ? "Visar " + shown + " av " + entries.length + " händelser."
      : "Inga händelser matchar.";
  }

  panel.addEventListener("input", apply);
  panel.addEventListener("change", apply);
  field("clear").addEventListener("click", function () {
    ["q", "m", "y"].forEach(function (key) { field(key).value = ""; });
    apply();
  });
  // Going back to the page, the browser may restore the choices after this script has run.
  window.addEventListener("pageshow", apply);
  panel.hidden = false;
  apply();
})();
