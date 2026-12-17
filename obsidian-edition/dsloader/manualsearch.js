/* The manual's search and the bar's menus (manualsearch.py puts the index, window.MANUAL_SEARCH, before this). Every
   word typed must be in a section, its headings or its page's name; the sections where the words
   stand in a heading, or together as typed, come first. A result opens its page at that section,
   with the words marked there. Keys: / to search, the arrows to pick, Enter to open, Escape to close. */
(function () {
  "use strict";
  // The bar's drop-down menus: one open at a time, closed by a click elsewhere or Escape.
  var menus = document.querySelectorAll("details.menu");
  menus.forEach(function (m) {
    m.addEventListener("toggle", function () {
      if (!m.open) return;
      menus.forEach(function (o) { if (o !== m) o.open = false; });
      var list = m.querySelector("ol");  // (kept inside the window: a menu near its right edge opens leftwards)
      m.classList.remove("flip");
      if (list.getBoundingClientRect().right > document.documentElement.clientWidth - 8) m.classList.add("flip");
    });
  });
  document.addEventListener("click", function (ev) {
    menus.forEach(function (m) { if (m.open && !m.contains(ev.target)) m.open = false; });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") menus.forEach(function (m) { if (m.open) { m.open = false; m.querySelector("summary").focus(); } });
  });

  var data = window.MANUAL_SEARCH, pages = data[0], entries = data[1], prepared = null, LIMIT = 40;
  var form = document.querySelector("form.search"), box = form && form.querySelector("input");
  if (!box) return;
  form.hidden = false;
  var panel = document.createElement("div");
  panel.className = "search-results";
  panel.id = "search-results";
  panel.hidden = true;
  panel.setAttribute("role", "listbox");
  panel.setAttribute("aria-label", "Search results");
  form.closest("nav").insertAdjacentElement("afterend", panel);
  box.setAttribute("aria-controls", panel.id);

  function fold(s) {  // (case, accents and curly quotes don't matter)
    return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[\u2018\u2019]/g, "'");
  }
  function words(q) {
    return fold(q).split(/[^a-z0-9'+]+/).map(function (w) { return w.replace(/^'+|'+$/g, ""); })
      .filter(function (w) { return w.length; });
  }
  function prepare() {
    prepared = entries.map(function (e) {
      var page = pages[e[0]];
      return { e: e, head: fold(e[2].join(" ")), page: fold(page[1] + " " + page[2]), text: fold(e[3]) };
    });
  }
  function count(hay, w) {
    var n = 0, at = hay.indexOf(w);
    while (at >= 0 && n < 5) { n++; at = hay.indexOf(w, at + w.length); }
    return n;
  }
  function search(q) {
    var ws = words(q), phrase = ws.join(" "), found = [];
    if (!ws.length || phrase.length < 2) return null;
    if (!prepared) prepare();
    prepared.forEach(function (p) {
      var score = 0;
      for (var i = 0; i < ws.length; i++) {
        var w = ws[i], inHead = p.head.indexOf(w) >= 0, inText = count(p.text, w);
        if (!inHead && !inText && p.page.indexOf(w) < 0) return;
        score += (inHead ? 10 : 0) + inText + (p.page.indexOf(w) >= 0 ? 2 : 0);
      }
      if (ws.length > 1) {
        if (p.head.indexOf(phrase) >= 0) score += 20;
        if (p.text.indexOf(phrase) >= 0) score += 8;
      }
      if (p.head === phrase) score += 15;
      found.push({ p: p, score: score });
    });
    found.sort(function (a, b) { return b.score - a.score || a.p.e[0] - b.p.e[0]; });
    return { ws: ws, phrase: phrase, found: found };
  }
  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  var STOP = ["a", "an", "and", "as", "at", "by", "for", "in", "is", "it", "of", "on", "or", "the", "to", "with"];
  function markable(ws) {  // (the words worth marking: "of" in "bracers of defense" would light up every page)
    var keep = ws.filter(function (w) { return w.length > 1 && STOP.indexOf(w) < 0; });
    return keep.length ? keep : ws;
  }
  function marked(s, ws) {  // (s with each word marked; the folded text keeps s's length, letter for letter)
    var f = fold(s), out = "", i = 0;
    if (f.length !== s.length) return esc(s);
    ws = markable(ws);
    while (i < s.length) {
      var best = 0;
      ws.forEach(function (w) { if (w.length > best && f.substr(i, w.length) === w) best = w.length; });
      if (best) { out += "<mark>" + esc(s.substr(i, best)) + "</mark>"; i += best; }
      else { out += esc(s[i]); i++; }
    }
    return out;
  }
  function snippet(p, r) {
    var text = p.e[3], at = p.text.indexOf(r.phrase);
    if (at < 0) {
      at = Infinity;
      r.ws.forEach(function (w) { var k = p.text.indexOf(w); if (k >= 0 && k < at) at = k; });
    }
    if (at === Infinity) return marked(text.slice(0, 180), r.ws) + (text.length > 180 ? "…" : "");
    var start = Math.max(0, at - 70), end = Math.min(text.length, at + 150);
    if (start > 0) start = text.indexOf(" ", start) + 1 || start;
    return (start > 0 ? "…" : "") + marked(text.slice(start, end), r.ws) + (end < text.length ? "…" : "");
  }
  function target(e, q) {
    return pages[e[0]][0] + "?q=" + encodeURIComponent(q) + (e[1] ? "#" + e[1] : "");
  }
  var shown = [], current = -1, shownFor = null;  // (the query the results shown were made for)
  function show(all) {
    var q = box.value.trim(), r = search(q);
    current = -1;
    shownFor = q;
    if (!r) { panel.hidden = true; panel.innerHTML = ""; shown = []; return; }
    var list = all ? r.found : r.found.slice(0, LIMIT);
    shown = list;
    var head = '<p class="search-count">' + (r.found.length ? r.found.length + (r.found.length === 1 ? " place" : " places")
      + " in the manual" : "Nothing in the manual has " + (r.ws.length > 1 ? "all of those words" : "that word")) + "</p>";
    panel.innerHTML = head + "<ol>" + list.map(function (x, n) {
      var e = x.p.e, page = pages[e[0]], trail = e[2].length ? e[2] : [page[2]];
      return '<li><a id="search-hit-' + n + '" role="option" href="' + esc(target(e, q)) + '"><span class="where">' + esc(page[1])
        + "</span> <b>" + marked(trail.join(" › "), r.ws) + "</b><span class=\"snip\">" + snippet(x.p, r) + "</span></a></li>";
    }).join("") + "</ol>" + (list.length < r.found.length ? '<button type="button" class="search-more">Show all '
      + r.found.length + "</button>" : "");
    panel.hidden = false;
    var more = panel.querySelector(".search-more");
    if (more) more.addEventListener("click", function () { show(true); });
  }
  function pick(n) {
    var links = panel.querySelectorAll("ol a");
    if (!links.length) return;
    current = (n + links.length) % links.length;
    links.forEach(function (a, i) { a.classList.toggle("picked", i === current); });
    links[current].scrollIntoView({ block: "nearest" });
    box.setAttribute("aria-activedescendant", links[current].id);
  }
  var timer;
  box.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { show(false); }, 120); });
  box.addEventListener("focus", function () { if (box.value.trim() && panel.hidden) show(false); });
  box.addEventListener("keydown", function (ev) {
    if (ev.key === "ArrowDown") { ev.preventDefault(); if (panel.hidden) show(false); pick(current + 1); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); pick(current - 1); }
    else if (ev.key === "Escape") { panel.hidden = true; box.blur(); }
  });
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    clearTimeout(timer);
    // (the results made again if they are for another query: an edit and Enter within the input's 120 ms
    // left the last query's links up, and Enter opened one of them, Codex's #1046; the same query keeps the
    // result picked with the arrows)
    if (!shown.length || panel.hidden || shownFor !== box.value.trim()) show(false);
    var links = panel.querySelectorAll("ol a");
    if (links.length) location.href = links[current >= 0 ? current : 0].href;
  });
  document.addEventListener("keydown", function (ev) {
    var t = ev.target.tagName;
    if (ev.key === "/" && t !== "INPUT" && t !== "TEXTAREA" && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
      ev.preventDefault(); box.focus(); box.select();
    }
  });
  document.addEventListener("click", function (ev) {
    if (!panel.hidden && !panel.contains(ev.target) && !form.contains(ev.target)) panel.hidden = true;
  });

  // Opened from a result: the words marked in the page.
  var q = new URLSearchParams(location.search).get("q");
  if (q) {
    box.value = q;
    var ws = markable(words(q)), main = document.querySelector("main"), hits = [];
    if (main && ws.length) {
      var walk = document.createTreeWalker(main, NodeFilter.SHOW_TEXT), node, nodes = [];
      while ((node = walk.nextNode())) nodes.push(node);
      nodes.forEach(function (n) {
        var html = marked(n.nodeValue, ws);
        if (html.indexOf("<mark>") < 0) return;
        var span = document.createElement("span");
        span.innerHTML = html;
        span.querySelectorAll("mark").forEach(function (m) { m.className = "found"; hits.push(m); });
        n.parentNode.replaceChild(span, n);
      });
      if (location.hash) {
        var at = document.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (at) at.scrollIntoView();
      }
    }
  }
})();
