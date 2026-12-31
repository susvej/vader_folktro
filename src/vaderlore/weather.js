// Today's weather beside the same date in earlier years (story 7.6), on the start page under
// "Dagens väder". It reads two kinds of file from this site, vader/idag.json (written every
// hour from SMHI's data) and vader/MM-DD.json (the history of a date). It calls no other
// address, stores nothing and sends nothing (NFR-PRIV-01). Without fresh data it shows nothing.
(function () {
  "use strict";
  var MAX_AGE = 6 * 3600 * 1000;
  var MONTHS = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti",
    "september", "oktober", "november", "december"];
  var SVG = "http://www.w3.org/2000/svg";

  function num(v) { return typeof v === "number" && isFinite(v) && Math.abs(v) !== 9999; }
  function sv(v) { return v.toFixed(1).replace(".", ",").replace("-", "−"); }
  function deg(v) { return sv(v) + " °C"; }
  function day(iso) { return Number(iso.slice(8, 10)) + " " + MONTHS[Number(iso.slice(5, 7)) - 1]; }
  function before(iso) { return new Date(Date.parse(iso) - 86400000).toISOString().slice(0, 10); }

  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.setAttribute("class", cls);
    return node;
  }

  function shape(tag, attributes, text) {
    var node = document.createElementNS(SVG, tag);
    for (var name in attributes) node.setAttribute(name, attributes[name]);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  // A part that shows only its heading until the reader opens it, as on the other pages.
  function fold(level, heading) {
    var details = el("details", undefined, "fold"), summary = el("summary");
    summary.append(el(level, heading));
    details.append(summary);
    return details;
  }

  function table(heads, rows) {
    var out = el("table"), head = el("tr"), body = el("tbody"), top = el("thead");
    heads.forEach(function (h) { var th = el("th", h); th.setAttribute("scope", "col"); head.append(th); });
    top.append(head);
    rows.forEach(function (row) {
      var tr = el("tr");
      row.forEach(function (cell, i) { var td = el(i ? "td" : "th", cell); if (!i) td.setAttribute("scope", "row"); tr.append(td); });
      body.append(tr);
    });
    out.append(top, body);
    var wrap = el("div", undefined, "table-scroll");
    wrap.append(out);
    return wrap;
  }

  function forecast(box, towns, date) {
    box.append(el("h3", "Prognos för " + day(date)));
    var partly = towns.some(function (t) { return !t.prognos.heldag; });
    var numbers = table(["Ort", "Medel °C", "Lägst / högst °C", "Regn och snö mm", "Risk", "Moln"], towns.map(function (t) {
      var p = t.prognos;
      return [t.namn + (p.heldag ? "" : " *"),
        num(p.medel) ? sv(p.medel) : "–",
        num(p.min) && num(p.max) ? sv(p.min) + " / " + sv(p.max) : "–",
        num(p.nederbord) ? sv(p.nederbord) : "–",
        num(p.sannolikhet) ? p.sannolikhet + " %" : "–",
        num(p.moln) ? p.moln + "/8" : "–"];
    }));
    numbers.setAttribute("class", "table-scroll forecast");
    box.append(numbers);
    if (partly) box.append(el("p", "* Gäller bara en del av dagen.", "meta"));
    var terms = fold("h4", "Termer");
    terms.append(el("p", "Risk: högsta risken för regn eller snö någon timme. Moln: hur många åttondelar av himlen som är molntäckta.", "meta"));
    box.append(terms);
  }

  // The dot-per-year graph of one town: every year's mean on the date, the mean of all years
  // as a line and today's forecast as the one marked point.
  function graph(box, town, history, date, range, width) {
    var h = history.temp, year = Number(date.slice(0, 4)), today = town.prognos.medel;
    var height = 210, left = 34, right = 12, top = 18, bottom = 22;
    function x(y) { return left + (width - left - right) * (y - h.fran) / Math.max(1, year - h.fran); }
    function y(v) { return top + (height - top - bottom) * (range[1] - v) / (range[1] - range[0]); }
    var summary = "Medeltemperaturen den " + day(date) + " i " + town.namn + " år " + h.fran + "–" + h.till +
      ": medel " + deg(h.medel) + ", kallast " + deg(h.kallast[0]) + " år " + h.kallast[1] +
      ", varmast " + deg(h.varmast[0]) + " år " + h.varmast[1] + "." +
      (num(today) ? " Prognos för " + year + ": " + deg(today) + "." : "");
    var svg = shape("svg", { "class": "dots", viewBox: "0 0 " + width + " " + height, role: "img", "aria-label": summary });
    var step = range[1] - range[0] > 25 ? 10 : 5;
    for (var v = Math.ceil(range[0] / step) * step; v <= range[1]; v += step) {
      svg.append(shape("line", { "class": "grid", x1: left, x2: width - right, y1: y(v), y2: y(v) }));
      svg.append(shape("text", { x: left - 6, y: y(v) + 4, "text-anchor": "end" }, String(v).replace("-", "−") + "°"));
    }
    [h.fran, Math.round((h.fran + year) / 2), year].forEach(function (at, i) {
      svg.append(shape("text", { x: x(at), y: height - 6, "text-anchor": ["start", "middle", "end"][i] }, String(at)));
    });
    h.varden.forEach(function (value, i) {
      if (!num(value)) return;
      var extreme = h.fran + i === h.kallast[1] || h.fran + i === h.varmast[1];
      svg.append(shape("circle", { "class": extreme ? "year extreme" : "year", cx: x(h.fran + i), cy: y(value), r: extreme ? 4 : 2.2 }));
    });
    svg.append(shape("line", { "class": "mean", x1: left, x2: width - right, y1: y(h.medel), y2: y(h.medel) }));
    if (num(today)) {
      svg.append(shape("circle", { "class": "today", cx: x(year), cy: y(today), r: 7 }));
      svg.append(shape("text", { "class": "label", x: x(year), y: y(today) - 12, "text-anchor": "end" }, "prognos " + sv(today) + "°"));
    }
    var pointer = shape("circle", { "class": "pointer", r: 5, cx: -20, cy: -20 });
    svg.append(pointer);
    var readout = el("p", "Peka på diagrammet för att se ett år.", "meta");
    function show(event) {
      var frame = svg.getBoundingClientRect();
      var at = (event.clientX - frame.left) * width / frame.width;
      var i = Math.round((at - left) / (width - left - right) * (year - h.fran));
      i = Math.max(0, Math.min(h.varden.length - 1, i));
      var value = h.varden[i];
      readout.textContent = (h.fran + i) + ": " + (num(value) ? deg(value) : "inget värde");
      pointer.setAttribute("cx", num(value) ? x(h.fran + i) : -20);
      pointer.setAttribute("cy", num(value) ? y(value) : -20);
    }
    svg.addEventListener("pointermove", show);
    svg.addEventListener("pointerdown", show);
    var rows = [];
    h.varden.forEach(function (value, i) { if (num(value)) rows.push([String(h.fran + i), deg(value)]); });
    var details = el("details");
    details.append(el("summary", "Alla år som tabell"), table(["År", "Medeltemperatur"], rows));
    box.append(svg, readout, details);
  }

  function compare(box, towns, histories, date, width) {
    var past = histories[0], earlier = histories[1];
    var shown = towns.filter(function (t) { return t.historik && past && past.orter[t.id] && past.orter[t.id].temp; });
    if (!shown.length) return;
    box.append(el("h3", "Den " + day(date) + " genom åren"));
    var method = fold("h4", "Metod");
    method.append(el("p", "Ungefärlig jämförelse: mätplatser och mätmetoder har ändrats genom åren. " +
      "Kallast och varmast är rekord för dygnets medeltemperatur.", "meta"));
    method.append(el("p", "I diagrammen är varje prick ett år, den streckade linjen medel för alla år, de tydligaste " +
      "prickarna det kallaste och varmaste året och den stora färgade pricken dagens prognos.", "meta"));
    box.append(method);
    // One temperature scale for both towns.
    var all = [];
    shown.forEach(function (t) {
      var h = past.orter[t.id].temp;
      all.push(h.kallast[0], h.varmast[0]);
      if (num(t.prognos.medel)) all.push(t.prognos.medel);
    });
    var range = [Math.min.apply(null, all) - 2, Math.max.apply(null, all) + 2];
    shown.forEach(function (t) {
      var town = past.orter[t.id], h = town.temp, rain = town.nederbord, snow = town.sno;
      var p = t.prognos;
      // Uppsala's whole block waits behind its heading; the other towns' stay open.
      var block = box;
      if (t.id === "uppsala") box.append(block = fold("h4", t.namn));
      else box.append(el("h4", t.namn));
      var list = el("ul");
      list.append(el("li", (num(p.medel) ? "Prognos " + day(date) + ": " + deg(p.medel) + ". " : "") +
        "Medel för datumet " + h.fran + "–" + h.till + ": " + deg(h.medel) + " (" + h.station + ")."));
      list.append(el("li", "Kallast: " + deg(h.kallast[0]) + " (" + h.kallast[1] + "). Varmast: " +
        deg(h.varmast[0]) + " (" + h.varmast[1] + ")."));
      var then = earlier && earlier.orter[t.id], yesterday = t.igar;
      if (yesterday && then && num(yesterday.temp) && then.temp) {
        list.append(el("li", "Uppmätt " + day(yesterday.datum) + " (" + yesterday.temp_station + "): " + deg(yesterday.temp) +
          ", medel för datumet " + deg(then.temp.medel) + " (" + then.temp.station + ", " + then.temp.fran + "–" + then.temp.till + ")."));
      }
      if (yesterday && then && num(yesterday.nederbord) && then.nederbord) {
        list.append(el("li", "Nederbörd " + day(yesterday.datum) + " (" + yesterday.nederbord_station + "): " + sv(yesterday.nederbord) +
          " mm, medel för datumet " + sv(then.nederbord.medel) + " mm (" + then.nederbord.station + ", " +
          then.nederbord.fran + "–" + then.nederbord.till + ")."));
      }
      if (rain && num(p.nederbord)) {
        list.append(el("li", "Nederbörd " + day(date) + (p.heldag ? "" : " (del av dagen)") + ": " + sv(p.nederbord) +
          " mm väntas. Medel för datumet " + sv(rain.medel) + " mm, nederbörd " + rain.andel + " % av åren, som mest " +
          sv(rain.mest[0]) + " mm (" + rain.mest[1] + "; " + rain.station + ", " + rain.fran + "–" + rain.till + ")."));
      }
      if (t.sno && num(t.sno.cm) && snow) {
        // The share belongs to the date of the measurement.
        var at = t.sno.datum === date ? snow : then && then.sno;
        list.append(el("li", (t.sno.cm > 0 ? "Snödjup " + Math.round(t.sno.cm) + " cm" : "Ingen snö") + " " +
          day(t.sno.datum) + " (" + t.sno.station + ")." + (at ? " Snö på marken det datumet: " +
          Math.round(100 * at.snoar / at.ar) + " % av de år " + at.fran + "–" + at.till + " som har ett mätvärde (" +
          at.snoar + " av " + at.ar + " år; " + at.station + ")." +
          (at.ar < 0.9 * (at.till - at.fran + 1) ? " Många år saknar värde, så snö kan vara ovanligare än så." : "") : "")));
      }
      block.append(list);
      graph(block, t, town, date, range, width);
    });
  }

  function render(data, towns, histories) {
    var corner = document.getElementById("vader");
    // The "Dagens väder" heading sits in the diary block of the visitor's date (story 7.9).
    var heading = document.querySelector(".diary:not([hidden]) > h2");
    if (heading) heading.after(corner);
    else corner.append(el("h2", "Dagens väder", "page-heading"));
    corner.hidden = false;
    var date = data.datum;
    forecast(corner, towns, date);
    compare(corner, towns, histories, date, Math.max(280, Math.min(640, corner.clientWidth || 360)));
    var sun = fold("h3", "Solen " + day(date));
    sun.append(table(["Ort", "Upp", "Ner", "Dagens längd"], towns.map(function (t) {
      return [t.namn, t.sol.upp, t.sol.ner, t.sol.langd];
    })));
    corner.append(sun);
    var fetched = new Date(towns[0].hamtad);
    var credit = el("p", "Källa: SMHI (prognos och mätningar, CC BY 4.0). Historik för Stockholm även " +
      "Stockholm Historical Weather Observations, A. Moberg, Bolin Centre (ODC-By). Uppsalas " +
      "temperaturserie är bearbetad av H. Bergström, Uppsala universitet (Bergström & Moberg 2002). " +
      "Uppgifterna är bearbetade av oss. Prognosen hämtad " + fetched.getDate() + " " + MONTHS[fetched.getMonth()] + " kl. " +
      ("0" + fetched.getHours()).slice(-2) + "." + ("0" + fetched.getMinutes()).slice(-2) + ". ", "meta");
    var link = el("a", "Alla källor");
    link.setAttribute("href", "/kallor");
    credit.append(link);
    corner.append(credit);
  }

  function json(url) {
    return fetch(url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(String(r.status));
      return r.json();
    });
  }

  json("/vader/idag.json").then(function (data) {
    var now = Date.now();
    var towns = data.orter.filter(function (t) {
      return t.prognos && t.sol && now - Date.parse(t.hamtad) <= MAX_AGE;
    });
    if (!towns.length || !/^\d{4}-\d{2}-\d{2}$/.test(data.datum)) return;
    function history(iso) { return json("/vader/" + iso.slice(5) + ".json").catch(function () { return null; }); }
    return Promise.all([history(data.datum), history(before(data.datum))]).then(function (histories) {
      render(data, towns, histories);
    });
  }).catch(function () {
    // No file, or not one we can read: the page stays as it is (NFR-OPS-01).
    var corner = document.getElementById("vader");
    if (corner) corner.hidden = true;
  });
})();
