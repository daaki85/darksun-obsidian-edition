/* The manual's search and the bar's menus (manualsearch.py puts the index, window.MANUAL_SEARCH, before this). A
   section is found when it, its headings or its page's name hold every word typed, in any of its
   forms ("saves", "saving") or by its synonym (manualsearch.py's list); question words ("how do I")
   are left out. When no section holds every word, those holding the most are shown. The sections
   where the words stand in a heading, or together as typed, come first. A result opens its page at
   that section, with the words marked there. Keys: / to search, the arrows to pick, Enter to open, Escape to close. */
(function () {
  "use strict";
  // The bar stays at the window's top: the page's headings stop under it (--bar) and its lists end in the window (--room).
  var bar = document.querySelector("nav.manual");
  function fit() {
    var root = document.documentElement, at = bar.getBoundingClientRect();
    root.style.setProperty("--bar", Math.ceil(at.height) + "px");
    root.style.setProperty("--room", Math.max(120, Math.floor(root.clientHeight - at.bottom - 12)) + "px");
  }
  fit();
  window.addEventListener("scroll", fit, { passive: true });
  window.addEventListener("resize", fit);
  if (window.ResizeObserver) new ResizeObserver(fit).observe(bar);  // (the fonts loaded, the row wrapped)

  // The bar's drop-down menus: one open at a time, closed by a click elsewhere, on one of its links or by Escape.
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
    menus.forEach(function (m) { if (m.open && (!m.contains(ev.target) || ev.target.closest("a"))) m.open = false; });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") menus.forEach(function (m) { if (m.open) { m.open = false; m.querySelector("summary").focus(); } });
  });

  var data = window.MANUAL_SEARCH, pages = data[0], entries = data[1], synonyms = data[2], prepared = null, LIMIT = 40;
  var form = document.querySelector("form.search"), box = form && form.querySelector("input");
  if (!box) return;
  form.hidden = false;
  var find = bar.querySelector(".find");  // (a narrow screen's: the search box in the menus' place, and back)
  find.hidden = false;
  function searching(on) {
    bar.classList.toggle("searching", on);
    find.setAttribute("aria-expanded", String(on));
    find.setAttribute("aria-label", on ? "Close the search" : "Search the manual");
  }
  find.addEventListener("click", function () {
    var on = !bar.classList.contains("searching");
    searching(on);
    if (on) { box.focus(); box.select(); } else panel.hidden = true;
  });
  var panel = document.createElement("div");
  panel.className = "search-results";
  panel.id = "search-results";
  panel.hidden = true;
  panel.setAttribute("role", "listbox");
  panel.setAttribute("aria-label", "Search results");
  bar.appendChild(panel);
  box.setAttribute("aria-controls", panel.id);

  function fold(s) {  // (case, accents and curly quotes don't matter)
    return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[\u2018\u2019]/g, "'");
  }
  function words(q) {
    return fold(q).split(/[^a-z0-9'+]+/).map(function (w) { return w.replace(/^'+|'+$/g, ""); })
      .filter(function (w) { return w.length; });
  }
  // Words that say nothing of what is looked for: left out unless nothing else was typed.
  var ASIDE = ("a an and any are as at be by can could did do does for from get has have how i if in is it its me "
    + "mean means my of on or should that the there this to was what when where which who why will with work "
    + "works would you your").split(" ");
  function telling(ws) {
    var keep = ws.filter(function (w) { return w.length > 1 && ASIDE.indexOf(w) < 0; });
    return keep.length ? keep : ws;
  }
  function forms(w) {  // (a pattern for the word in the singular, the plural, -ing and -ed, British or American)
    var stem = w.replace(/ies$/, "y").replace(/(ss|sh|ch)es$/, "$1").replace(/([^su'])s$/, "$1"), ends = "(?:s|es|ed|ing)?";
    var cut = /^(.*[aeiouy].*)(?:ing|ed)$/.exec(stem);
    if (cut && cut[1].length > 2) { stem = cut[1].replace(/([bdgmnprt])\1$/, "$1"); ends = "(?:e|s|es|ed|ing)?"; }
    else if (/[^aeiou]y$/.test(stem)) { stem = stem.slice(0, -1); ends = "(?:y|ies|ied|ying)"; }
    else if (/..e$/.test(stem)) { stem = stem.slice(0, -1); ends = "(?:e|es|ed|ing)"; }
    if (stem.length < 2) return w.replace(/\+/g, "\\+");
    stem = stem.replace(/([bdgmnprt])$/, "$1$1?");  // (run, running)
    return stem.replace(/(..)ou?r/, "$1ou?r").replace(/(..)i[sz](?=$|at)/, "$1i[sz]") + ends;
  }
  function term(w) {  // (a word typed: the patterns that find it, as typed or in another form, and its synonyms)
    var form = forms(w), whole = new RegExp("^(?:" + form + ")$"), others = [];
    Object.keys(synonyms).forEach(function (k) { if (whole.test(k)) others = others.concat(synonyms[k]); });
    var own = form + "(?![a-z0-9])|" + w.replace(/\+/g, "\\+");
    var also = others.map(function (o) { return forms(fold(o)) + "(?![a-z0-9])"; }).join("|");
    return { own: new RegExp(own, "g"), also: also && new RegExp(also, "g"), any: also ? own + "|" + also : own };
  }
  function anyOf(terms) { return new RegExp(terms.map(function (t) { return t.any; }).join("|"), "g"); }

  function prepare() {
    prepared = entries.map(function (e) {
      var page = pages[e[0]], own = e[2].length ? e[2][e[2].length - 1] : "";
      return { e: e, own: words(own).join(" "), head: words(e[2].join(" ")).join(" "),
        page: fold(page[1] + " " + page[2]), text: fold(e[3]) };
    });
  }
  var LETTER = /[a-z0-9]/;
  function places(hay, re) {  // (5 places at most; a whole word counts 1, a word's start less, its middle least)
    var best = 0, sum = 0, m;
    re.lastIndex = 0;
    while (sum < 5 && (m = re.exec(hay))) {
      var one = LETTER.test(hay.charAt(m.index - 1)) ? 0.1 : LETTER.test(hay.charAt(re.lastIndex)) ? 0.4 : 1;
      sum += one;
      if (one > best) best = one;
    }
    return { best: best, sum: sum };
  }
  function worth(p, re) {
    return 6 * places(p.own, re).best + 6 * places(p.head, re).best + places(p.text, re).sum + 2 * places(p.page, re).best;
  }
  function search(q) {
    var all = words(q), phrase = all.join(" "), ws = telling(all), found = [], most = 1;
    if (!all.length || phrase.length < 2) return null;
    if (!prepared) prepare();
    var terms = ws.map(term), bare = ws.join(" ");
    function together(hay) { return hay.indexOf(phrase) >= 0 || hay.indexOf(bare) >= 0; }
    prepared.forEach(function (p) {
      var score = 0, held = 0;
      terms.forEach(function (t) {
        var s = worth(p, t.own);
        if (t.also) s = Math.max(s, 0.8 * worth(p, t.also));
        if (s) held++;
        score += s;
      });
      if (held < most) return;
      if (held > most) { most = held; found = []; }
      if (ws.length > 1) {
        if (together(p.head)) score += 20;
        if (together(p.text)) score += 8;
      }
      if (p.own === phrase) score += 40;
      else if (p.own === bare) score += 30;
      found.push({ p: p, score: score });
    });
    found.sort(function (a, b) { return b.score - a.score || a.p.e[0] - b.p.e[0]; });
    return { marks: anyOf(terms), phrase: bare, found: found, every: most === terms.length, one: terms.length === 1 };
  }
  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function marked(s, marks) {  // (s with each word marked; the folded text keeps s's length, letter for letter)
    var f = fold(s), out = "", at = 0, m;
    if (f.length !== s.length) return esc(s);
    marks.lastIndex = 0;
    while ((m = marks.exec(f))) {
      out += esc(s.slice(at, m.index)) + "<mark>" + esc(s.slice(m.index, marks.lastIndex)) + "</mark>";
      at = marks.lastIndex;
    }
    return out + esc(s.slice(at));
  }
  function snippet(p, r) {
    var text = p.e[3], at = p.text.indexOf(r.phrase);
    if (at < 0) at = p.text.search(r.marks);
    if (at < 0) return marked(text.slice(0, 180), r.marks) + (text.length > 180 ? "…" : "");
    var start = Math.max(0, at - 70), end = Math.min(text.length, at + 150);
    if (start > 0) start = text.indexOf(" ", start) + 1 || start;
    return (start > 0 ? "…" : "") + marked(text.slice(start, end), r.marks) + (end < text.length ? "…" : "");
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
    var head = '<p class="search-count">' + (!r.found.length ? "Nothing in the manual has " + (r.one ? "that word" : "any of those words")
      : (r.every ? "" : "No place has all of those words. The nearest: ") + r.found.length
      + (r.found.length === 1 ? " place" : " places") + " in the manual") + "</p>";
    panel.innerHTML = head + "<ol>" + list.map(function (x, n) {
      var e = x.p.e, page = pages[e[0]], trail = e[2].length ? e[2] : [page[2]];
      return '<li><a id="search-hit-' + n + '" role="option" href="' + esc(target(e, q)) + '"><span class="where">' + esc(page[1])
        + "</span> <b>" + marked(trail.join(" › "), r.marks) + "</b><span class=\"snip\">" + snippet(x.p, r) + "</span></a></li>";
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
    else if (ev.key === "Escape") { panel.hidden = true; box.blur(); searching(false); }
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
      ev.preventDefault(); searching(true); box.focus(); box.select();
    }
  });
  document.addEventListener("click", function (ev) {
    if (panel.contains(ev.target) || form.contains(ev.target) || find.contains(ev.target)) return;
    panel.hidden = true;
    searching(false);
  });

  // Opened from a result: the words marked in the page.
  var q = new URLSearchParams(location.search).get("q");
  if (q) {
    box.value = q;
    var ws = telling(words(q)), main = document.querySelector("main");
    if (main && ws.length) {
      var marks = anyOf(ws.map(term));
      var walk = document.createTreeWalker(main, NodeFilter.SHOW_TEXT), node, nodes = [];
      while ((node = walk.nextNode())) nodes.push(node);
      nodes.forEach(function (n) {
        var html = marked(n.nodeValue, marks);
        if (html.indexOf("<mark>") < 0) return;
        var span = document.createElement("span");
        span.innerHTML = html;
        span.querySelectorAll("mark").forEach(function (m) { m.className = "found"; });
        n.parentNode.replaceChild(span, n);
      });
      if (location.hash) {
        var at = document.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (at) at.scrollIntoView();
      }
    }
  }
})();

// A table wider than its page scrolls sideways. A line over it tells so while columns are out of sight to the right.
(function () {
  function look(wrap) { wrap.previousSibling.hidden = wrap.scrollLeft + wrap.clientWidth > wrap.scrollWidth - 4; }
  var wraps = document.querySelectorAll(".tablewrap");
  wraps.forEach(function (wrap) {
    var cue = document.createElement("p");
    cue.className = "more-columns";
    cue.textContent = "Swipe for more columns \u2192";
    wrap.parentNode.insertBefore(cue, wrap);
    wrap.addEventListener("scroll", function () { look(wrap); }, { passive: true });
  });
  function all() { wraps.forEach(look); }
  all();
  window.addEventListener("resize", all);
  window.addEventListener("load", all);
})();
