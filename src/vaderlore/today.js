// Shows the start page's block for the visitor's own date (story 7.3). It reads the date and
// nothing else: it stores nothing and sends nothing (NFR-PRIV-01).
(function () {
  "use strict";
  function two(n) { return n < 10 ? "0" + n : "" + n; }
  var now = new Date();
  var year = now.getFullYear(), month = now.getMonth() + 1, day = now.getDate();
  var block = document.querySelector('[data-day="' + year + "-" + two(month) + "-" + two(day) + '"]');
  if (!block) {
    // The same rule as fallback_number in schedule.py: days since 1970-01-01.
    var spare = document.querySelectorAll("[data-fallback]");
    if (spare.length) block = spare[Math.floor(Date.UTC(year, month - 1, day) / 86400000) % spare.length];
  }
  if (block) block.hidden = false;
  // Årstafrun's notes belong to the calendar date, whatever the year (story 7.9).
  var diary = document.querySelector('[data-diary="' + two(month) + "-" + two(day) + '"]');
  if (diary) diary.hidden = false;
})();
