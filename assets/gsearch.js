/* /search/ : search results page in a familiar results layout, built in the browser from places.json. */
(function () {
  "use strict";
  var box = document.querySelector("[data-gs]");
  if (!box) { return; }

  var SYN = [
    ["headshots", ["headshot", "headshots", "linkedin", "corporate headshot", "business headshot", "actor headshot", "professional photo"]],
    ["portraits", ["portrait", "portraits", "photoshoot", "photo shoot"]],
    ["family", ["family", "families", "family photo", "family photos", "family portrait"]],
    ["newborn", ["newborn", "baby", "babies", "infant", "cake smash", "milestone"]],
    ["maternity", ["maternity", "pregnancy", "pregnant", "bump"]],
    ["weddings", ["wedding", "weddings", "bridal", "bride", "engagement", "elopement"]],
    ["rental", ["studio rental", "rent a studio", "rental", "rentals", "rent", "studio space", "hourly studio", "for rent"]],
    ["self-photo", ["self photo", "self portrait", "selfie", "self studio", "self-photo"]],
    ["boudoir", ["boudoir"]],
    ["quinceanera", ["quinceanera", "quinceañera", "quince", "xv"]],
    ["seniors", ["senior", "seniors", "senior photos"]],
    ["graduation", ["graduation", "grad", "cap and gown"]],
    ["prom", ["prom", "homecoming"]],
    ["christmas", ["christmas", "holiday", "santa"]],
    ["couples", ["couple", "couples", "anniversary"]],
    ["commercial", ["commercial", "product", "products", "ecommerce", "branding", "brand", "advertising", "food photography"]],
    ["real-estate", ["real estate", "realestate", "listing photos", "property"]],
    ["events", ["event", "events", "party", "corporate event"]],
    ["pets", ["pet", "pets", "dog", "dogs", "cat", "cats"]],
    ["passport", ["passport", "visa photo", "id photo"]],
    ["video", ["video", "videography", "videographer", "film", "podcast"]],
    ["drone", ["drone", "aerial"]],
    ["photo-booth", ["photo booth", "photobooth", "booth"]],
    ["restoration", ["restoration", "restore", "photo restoration", "old photos"]],
    ["classes", ["class", "classes", "workshop", "lessons", "course"]],
    ["models", ["model", "models", "modeling", "portfolio", "comp card"]],
    ["natural-light", ["natural light", "daylight"]],
    ["prop-rental", ["props", "prop rental", "backdrop", "backdrops"]]
  ];
  var STOP = ("photo photos photography photographer photographers studio studios in near me best top rated the a an of for and " +
    "tx texas around close nearby cheap affordable good great local area find with open now").split(" ");
  var PER = 10;

  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 2) { return 9; }
    var dp = [], i, j;
    for (i = 0; i <= b.length; i += 1) { dp[i] = i; }
    for (i = 1; i <= a.length; i += 1) {
      var prev = dp[0]; dp[0] = i;
      for (j = 1; j <= b.length; j += 1) {
        var t = dp[j];
        dp[j] = Math.min(dp[j] + 1, dp[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
        prev = t;
      }
    }
    return dp[b.length];
  }

  function boot() {
    var PST = window.PST;
    if (!PST || !PST.places) { setTimeout(boot, 50); return; }
    var esc = PST.esc;
    var params = new URLSearchParams(location.search);
    var raw = (params.get("q") || "").trim(), tab = params.get("tab") || "all", page = Math.max(1, parseInt(params.get("page"), 10) || 1);
    var input = box.querySelector('input[name="q"]');
    if (input) { input.value = raw; }
    box.querySelectorAll("[data-gs-tabs] a").forEach(function (a) {
      var t = a.getAttribute("data-tab");
      if (t !== "maps") { a.href = "/search/?q=" + encodeURIComponent(raw) + (t === "all" ? "" : "&tab=" + t); }
      else { a.href = "/map/" + (raw ? "?q=" + encodeURIComponent(raw) : ""); }
      if (t === tab) { a.setAttribute("aria-current", "page"); } else { a.removeAttribute("aria-current"); }
    });
    document.title = (raw ? raw + " - " : "") + "Search Photo Studios in Texas | PhotoStudiosTexas.com";

    var about = box.querySelector("[data-gs-about]"), fix = box.querySelector("[data-gs-fix]"), filters = box.querySelector("[data-gs-filters]");
    var sortSel = box.querySelector("[data-gs-sort]"), results = box.querySelector("[data-gs-results]"), places = box.querySelector("[data-gs-places]");
    var pager = box.querySelector("[data-gs-pager]"), images = box.querySelector("[data-gs-images]"), h1 = box.querySelector("[data-gs-h1]");
    var state = { open: params.get("open") === "1", r4: params.get("r4") === "1", tag: params.get("tag") || "", sort: params.get("sort") || "best" };
    sortSel.value = state.sort;

    PST.places().then(function (d) { run(d); }).catch(function () {
      about.textContent = "Results didn't load. Refresh the page to try again.";
    });

    function parse(d, q) {
      var out = { q: q, text: q.toLowerCase().replace(/[^\w\s'ñé-]/g, " ").replace(/\s+/g, " ").trim(), city: null, zip: "", tag: "", near: false, open: false, r4: false, fixed: "", words: [] };
      var t = " " + out.text + " ";
      if (/\bnear me\b|\bnearby\b|\bclose to me\b|\baround me\b/.test(t)) { out.near = true; }
      if (/\bopen now\b|\bopen today\b|\bopen late\b/.test(t)) { out.open = true; }
      if (/\btop rated\b|\bhighly rated\b|\b(4|5) stars?\b/.test(t)) { out.r4 = true; }
      var zm = t.match(/\b(7[5-9]\d{3}|885\d{2})\b/);
      if (zm) { out.zip = zm[1]; t = t.replace(zm[1], " "); }
      var cities = d.cities.slice().sort(function (a, b) { return b.name.length - a.name.length; });
      for (var i = 0; i < cities.length; i += 1) {
        var n = " " + cities[i].name.toLowerCase() + " ";
        if (t.indexOf(n) > -1) { out.city = cities[i]; t = t.replace(n, " "); break; }
      }
      var best = null;
      SYN.forEach(function (row) {
        row[1].forEach(function (w) {
          var k = " " + w + " ";
          if (t.indexOf(k) > -1 && (!best || w.length > best.w.length)) { best = { id: row[0], w: w }; }
        });
      });
      if (best && d.tags[best.id]) { out.tag = best.id; t = t.replace(" " + best.w + " ", " "); }
      out.words = t.split(" ").filter(function (w) { return w && STOP.indexOf(w) === -1 && !/^\d+$/.test(w); });
      /* spelling fixes for cities and services */
      if ((!out.city || !out.tag) && params.get("exact") !== "1") {
        var fixedWords = [], changed = false;
        out.words.forEach(function (w) {
          if (w.length < 4) { fixedWords.push(w); return; }
          var hit = null;
          if (!out.city) {
            d.cities.forEach(function (c) {
              var cn = c.name.toLowerCase();
              if (cn.indexOf(" ") === -1 && lev(w, cn) <= (cn.length > 6 ? 2 : 1) && (!hit || c.count > hit.c.count)) { hit = { c: c }; }
            });
          }
          if (hit) { out.city = hit.c; changed = true; fixedWords.push(hit.c.name.toLowerCase()); return; }
          var sh = null;
          if (!out.tag) {
            SYN.forEach(function (row) {
              row[1].forEach(function (s) { if (s.indexOf(" ") === -1 && s.length > 4 && lev(w, s) <= 2 && !sh) { sh = { id: row[0], s: s }; } });
            });
          }
          if (sh && d.tags[sh.id]) { out.tag = sh.id; changed = true; fixedWords.push(sh.s); return; }
          fixedWords.push(w);
        });
        if (changed) {
          var parts = [];
          if (out.tag) { parts.push(d.tags[out.tag].toLowerCase()); } else { parts.push("photo studios"); }
          if (out.city) { parts.push("in " + out.city.name); }
          out.fixed = parts.join(" ");
          out.words = fixedWords.filter(function (w) { return (!out.city || w !== out.city.name.toLowerCase()) && (!sh || w !== sh.s); });
          out.words = out.words.filter(function (w) { return !(out.city && w === out.city.name.toLowerCase()); });
          if (out.tag) {
            out.words = out.words.filter(function (w) {
              return !SYN.some(function (r) { return r[0] === out.tag && r[1].indexOf(w) > -1; });
            });
          }
        }
      }
      return out;
    }

    function run(d) {
      var p = parse(d, raw);
      if (p.open && params.get("open") !== "0") { state.open = true; }
      if (p.r4 && params.get("r4") !== "0") { state.r4 = true; }
      if (p.tag && !params.get("tag")) { state.tag = p.tag; }
      var lat = parseFloat(params.get("lat")), lng = parseFloat(params.get("lng"));
      var origin = isFinite(lat) && isFinite(lng) ? { lat: lat, lng: lng, label: "your location" } : null;
      var originPromise;
      if (origin) { originPromise = Promise.resolve(origin); }
      else if (p.city) { originPromise = Promise.resolve({ lat: p.city.lat, lng: p.city.lng, label: p.city.name, city: 1 }); }
      else if (p.zip) {
        var zs = d.studios.filter(function (s) { return s.zip === p.zip; });
        if (zs.length) {
          originPromise = Promise.resolve({ lat: zs.reduce(function (a, s) { return a + s.lat; }, 0) / zs.length, lng: zs.reduce(function (a, s) { return a + s.lng; }, 0) / zs.length, label: p.zip });
        } else { originPromise = PST.bestLoc(); }
      } else { originPromise = PST.bestLoc().then(function (v) { return v && PST.inTexas(v.lat, v.lng) ? v : null; }); }
      originPromise.then(function (o) { render(d, p, o); });
    }

    function nameMatch(s, words) {
      if (!words.length) { return 0; }
      var hits = words.filter(function (w) { return s.lname.indexOf(w) > -1 || s.city.name.toLowerCase() === w || (s.cat || "").toLowerCase().indexOf(w) > -1; });
      return hits.length / words.length;
    }

    function render(d, p, origin) {
      var nameOnly = p.words.length && !p.city && !p.tag && !p.zip && !p.near;
      var base = d.studios.filter(function (s) { return !s.closed; });
      var list = base.map(function (s) {
        var m = nameMatch(s, p.words);
        var dist = origin ? PST.miles(origin.lat, origin.lng, s.lat, s.lng) : null;
        return { s: s, m: m, d: dist };
      });
      if (nameOnly) {
        var named = list.filter(function (x) { return x.m >= 0.99; });
        if (!named.length) { named = list.filter(function (x) { return x.m >= 0.5; }); }
        if (named.length) { list = named; }
      }
      if (p.city) {
        var inCity = list.filter(function (x) { return x.s.city === p.city; });
        list = inCity.length >= 4 ? inCity : list.filter(function (x) { return x.d < 30; });
      } else if (p.zip && origin) { list = list.filter(function (x) { return x.d < 15; }); }
      else if (origin && !nameOnly) { list = list.filter(function (x) { return x.d < 40; }); }
      var all = list.slice();
      list = list.filter(function (x) {
        var s = x.s;
        if (state.tag && s.tags.indexOf(state.tag) === -1) { return false; }
        if (state.r4 && !(s.rating >= 4)) { return false; }
        if (state.open) { var st = PST.openStatus(s.hours, s.tz); if (!st || !st.open) { return false; } }
        return true;
      });
      var relaxed = "";
      if (!list.length && all.length) {
        relaxed = "No studios matched every filter, so these are the closest matches without them.";
        list = all;
      }
      if (!list.length) {
        relaxed = "Nothing matched that search, so these are top-rated studios" + (origin ? " near " + esc(origin.label || "you") : " in Texas") + ".";
        list = base.map(function (s) { return { s: s, m: 0, d: origin ? PST.miles(origin.lat, origin.lng, s.lat, s.lng) : null }; });
        if (origin) { list = list.filter(function (x) { return x.d < 60; }); }
      }
      var how = state.sort;
      if (how === "best" && (p.near || p.zip || (origin && !p.city && !nameOnly))) { how = "nearbest"; }
      list.sort(function (a, b) {
        if (how === "distance" && a.d != null) { return a.d - b.d; }
        if (how === "rating") { return ((b.s.rating || 0) - (a.s.rating || 0)) || (b.s.reviews - a.s.reviews); }
        if (how === "reviews") { return b.s.reviews - a.s.reviews; }
        if (how === "nearbest" && a.d != null) { return (b.s.score - b.d * 0.04) - (a.s.score - a.d * 0.04); }
        return (b.m - a.m) || (b.s.score - a.s.score);
      });

      if (params.get("lucky") === "1" && list.length) { location.replace(list[0].s.url); return; }

      /* heading + spelling */
      var label = (state.tag ? d.tags[state.tag] : "Photo studios") + (p.city ? " in " + p.city.name + ", TX" : origin && (p.near || p.zip) ? " near " + (origin.label || "you") : "");
      h1.textContent = raw ? "Results for " + raw : label;
      if (p.fixed) {
        fix.hidden = false;
        fix.innerHTML = 'Showing results for <a href="/search/?q=' + encodeURIComponent(p.fixed) + '"><b><i>' + esc(p.fixed) + '</i></b></a><br><span class="muted">Search instead for</span> <a href="/search/?q=' + encodeURIComponent(raw) + '&exact=1">' + esc(raw) + "</a>";
      }
      about.innerHTML = (relaxed ? esc(relaxed) + " " : "") + "About " + list.length.toLocaleString() + (list.length === 1 ? " studio" : " studios") +
        (origin && origin.ip ? ' · <button type="button" class="link-btn" data-gs-precise>Use precise location</button>' : "");

      /* filters */
      var tagCounts = {};
      all.forEach(function (x) { x.s.tags.forEach(function (t) { if (t.indexOf("f-") !== 0) { tagCounts[t] = (tagCounts[t] || 0) + 1; } }); });
      var topTags = Object.keys(tagCounts).sort(function (a, b) { return tagCounts[b] - tagCounts[a]; }).slice(0, 6);
      if (state.tag && topTags.indexOf(state.tag) === -1) { topTags.unshift(state.tag); }
      filters.innerHTML = '<button type="button" class="chip" data-f="open" aria-pressed="' + state.open + '">Open now</button>' +
        '<button type="button" class="chip" data-f="r4" aria-pressed="' + state.r4 + '">Rating 4+</button>' +
        topTags.map(function (t) { return '<button type="button" class="chip" data-f="tag" data-tag="' + esc(t) + '" aria-pressed="' + (state.tag === t) + '">' + esc(d.tags[t] || t) + "</button>"; }).join("");

      if (tab === "images") { renderImages(list); return; }
      if (tab === "guides") { renderGuides(d, p); return; }

      /* Places pack */
      var top = list.slice(0, 4);
      if (page === 1 && top.length) {
        places.hidden = false;
        box.querySelector("#gp-title").textContent = label;
        var plist = box.querySelector("[data-gp-list]");
        plist.innerHTML = top.map(function (x, i) {
          var s = x.s, st = PST.openStatus(s.hours, s.tz);
          return '<li class="gp-item" data-i="' + i + '"><a class="gp-link" href="' + esc(s.url) + '"><span class="gp-name">' + esc(s.name) + "</span>" +
            (s.rating ? '<span class="gp-rate"><b>' + s.rating.toFixed(1) + '</b> <span class="nc-star">' + PST.star + '</span> <span class="muted">(' + s.reviews + ")</span></span>" : "") +
            '<span class="gp-meta muted">' + esc(s.cat) + " · " + esc(s.street || s.city.name) + (x.d != null ? " · " + PST.fmtMiles(x.d) : "") + "</span>" +
            (st ? '<span class="gp-open ' + (st.open ? "is-open" : "is-closed") + '">' + esc(st.text) + "</span>" : "") +
            '</a><span class="gp-acts"><a href="' + esc(s.url) + '#book">Book</a><a href="' + esc(PST.directions(s.lat, s.lng)) + '" target="_blank" rel="noopener noreferrer nofollow">Directions</a></span>' +
            '<span class="gp-thumb" data-photo-i="' + i + '"><span class="nc-mono">' + esc(PST.initials(s.name)) + "</span></span></li>";
        }).join("");
        PST.fillPhotos(plist, top.map(function (x) { return x.s; }));
        var mapHref = "/map/?" + (p.city ? "q=" + encodeURIComponent(p.city.name) : origin ? "lat=" + origin.lat.toFixed(3) + "&lng=" + origin.lng.toFixed(3) : "") + (state.tag ? "&tag=" + encodeURIComponent(state.tag) : "") + (state.open ? "&open=1" : "") + (state.r4 ? "&r4=1" : "");
        box.querySelector("[data-gp-open]").href = mapHref;
        box.querySelector("[data-gp-more]").href = mapHref;
        var mapCtl = PST.makeMap(box.querySelector("[data-gp-canvas]"), {
          points: top.map(function (x) { var s = x.s; return { lat: s.lat, lng: s.lng, name: s.name, url: s.url, rating: s.rating, reviews: s.reviews, hours: s.hours, tz: s.tz, sub: s.city.name }; }),
          labels: false, cooperative: true, padding: 36, maxZoom: 13, controls: false
        });
        plist.addEventListener("mouseover", function (e) { var li = e.target.closest(".gp-item"); if (li && mapCtl.highlight) { mapCtl.highlight(Number(li.getAttribute("data-i"))); } });
      } else { places.hidden = true; }

      /* organic results: hub pages first, then studios */
      var hubs = [];
      if (page === 1) {
        if (p.city) {
          if (state.tag && d.specPages[p.city.slug] && d.specPages[p.city.slug].indexOf(state.tag) > -1 && d.specSlugs[state.tag]) {
            hubs.push({ url: p.city.url + d.specSlugs[state.tag] + "/", title: d.tags[state.tag] + " in " + p.city.name + ", TX", snip: "Studios in " + p.city.name + " that list " + d.tags[state.tag].toLowerCase() + ", with ratings, hours, and booking requests." });
          }
          if (p.city.blog) { hubs.push({ url: p.city.blog, title: "Best photo studios in " + p.city.name + ", TX", snip: "Our ranked guide to the top-rated photo studios in " + p.city.name + ", with a map, filters, and what each studio offers." }); }
          hubs.push({ url: p.city.url, title: "Photo studios in " + p.city.name + ", TX (" + p.city.count + ")", snip: "Every photo studio we list in " + p.city.name + ": ratings, reviews, hours, services, and a free booking request." });
        }
        var qw = p.words.concat(state.tag ? [String(d.tags[state.tag]).toLowerCase().split(" ")[0]] : []);
        d.guides.forEach(function (g) {
          var tl = g[0].toLowerCase();
          if (hubs.length < 5 && qw.length && qw.some(function (w) { return w.length > 3 && tl.indexOf(w) > -1; }) && !hubs.some(function (h) { return h.url === g[1]; })) {
            hubs.push({ url: g[1], title: g[0], snip: "Guide from PhotoStudiosTexas.com." });
          }
        });
      }
      var start = (page - 1) * PER, slice = list.slice(page === 1 ? 4 : start, page === 1 ? PER + 4 - hubs.length : start + PER);
      if (page === 1 && list.length <= 4) { slice = []; }
      var html = hubs.map(function (h) {
        return '<li class="gs-r gs-hub"><a class="gs-link" href="' + esc(h.url) + '"><span class="gs-site"><span class="gs-fav" aria-hidden="true">P</span><span><span class="gs-sitename">PhotoStudiosTexas.com</span><span class="gs-crumb">photostudiostexas.com' + esc(h.url.replace(/\/$/, "").replace(/\//g, " › ")) + '</span></span></span><h3>' + esc(h.title) + '</h3></a><p class="gs-snip">' + esc(h.snip) + "</p></li>";
      }).join("") + slice.map(function (x, i) {
        var s = x.s, st = PST.openStatus(s.hours, s.tz);
        return '<li class="gs-r"><div class="gs-r-main"><a class="gs-link" href="' + esc(s.url) + '"><span class="gs-site"><span class="gs-fav" aria-hidden="true">P</span><span><span class="gs-sitename">PhotoStudiosTexas.com</span><span class="gs-crumb">photostudiostexas.com › tx › ' + esc(s.city.slug) + " › " + esc(s.slug) + "</span></span></span><h3>" + esc(s.name) + " | " + esc(s.city.name) + ', TX</h3></a>' +
          '<p class="gs-snip">' + (s.rating ? '<span class="gs-stars" aria-label="Rated ' + s.rating.toFixed(1) + '">' + "★★★★★".slice(0, Math.round(s.rating)) + '</span> Rating: ' + s.rating.toFixed(1) + " · " + s.reviews + " reviews · " : "") +
          esc(s.cat) + (s.address ? " at " + esc(s.address) : "") + (x.d != null ? " · " + PST.fmtMiles(x.d) + " away" : "") + ". " +
          (s.tags.filter(function (t) { return t.indexOf("f-") !== 0; }).slice(0, 3).map(function (t) { return esc(d.tags[t]); }).join(", ") || "") + "</p>" +
          '<p class="gs-acts">' + (st ? '<span class="' + (st.open ? "is-open" : "is-closed") + '">' + esc(st.text) + "</span>" : "") +
          '<a href="' + esc(s.url) + '#book">Request booking</a><a href="' + esc(PST.directions(s.lat, s.lng)) + '" target="_blank" rel="noopener noreferrer nofollow">Directions</a></p></div>' +
          '<a class="gs-thumb" href="' + esc(s.url) + '" tabindex="-1" aria-hidden="true" data-photo-i="' + i + '"></a></li>';
      }).join("");
      results.innerHTML = html;
      PST.fillPhotos(results, slice.map(function (x) { return x.s; }));
      var pages = Math.ceil(Math.max(0, list.length - 4) / PER) + (list.length > 4 ? 0 : 0);
      if (pages > 1) {
        pager.hidden = false;
        var links = [];
        for (var n = 1; n <= Math.min(pages, 10); n += 1) {
          links.push(n === page ? '<span aria-current="page">' + n + "</span>" : '<a href="' + pageHref(n) + '">' + n + "</a>");
        }
        pager.innerHTML = (page > 1 ? '<a href="' + pageHref(page - 1) + '">‹ Previous</a>' : "") + links.join("") + (page < pages ? '<a href="' + pageHref(page + 1) + '">Next ›</a>' : "");
      }
    }

    function pageHref(n) { var q = new URLSearchParams(location.search); q.set("page", n); return "/search/?" + q.toString(); }

    function renderImages(list) {
      places.hidden = true; results.innerHTML = "";
      images.hidden = false;
      var withPhoto = list.filter(function (x) { return x.s.hasPhoto; }).slice(0, 60);
      images.innerHTML = withPhoto.map(function (x, i) {
        return '<a class="gi" href="' + esc(x.s.url) + '"><span class="gi-img" data-photo-i="' + i + '"></span><span class="gi-cap">' + esc(x.s.name) + '<small class="muted">' + esc(x.s.city.name) + ", TX</small></span></a>";
      }).join("") || '<p class="muted">No photos for these studios yet.</p>';
      PST.fillPhotos(images, withPhoto.map(function (x) { return x.s; }));
    }

    function renderGuides(d, p) {
      places.hidden = true;
      var qw = p.words.concat(p.city ? [p.city.name.toLowerCase()] : []).concat(state.tag ? [String(d.tags[state.tag]).toLowerCase().split(" ")[0]] : []);
      var gs = d.guides.map(function (g) {
        var tl = g[0].toLowerCase(), score = qw.filter(function (w) { return tl.indexOf(w) > -1; }).length;
        return { g: g, score: score };
      }).sort(function (a, b) { return b.score - a.score; }).slice(0, 30);
      results.innerHTML = gs.map(function (x) {
        return '<li class="gs-r gs-hub"><a class="gs-link" href="' + esc(x.g[1]) + '"><span class="gs-site"><span class="gs-fav" aria-hidden="true">P</span><span><span class="gs-sitename">PhotoStudiosTexas.com</span><span class="gs-crumb">photostudiostexas.com' + esc(x.g[1].replace(/\/$/, "").replace(/\//g, " › ")) + "</span></span></span><h3>" + esc(x.g[0]) + "</h3></a></li>";
      }).join("");
    }

    filters.addEventListener("click", function (e) {
      var b = e.target.closest("[data-f]");
      if (!b) { return; }
      var q = new URLSearchParams(location.search), f = b.getAttribute("data-f");
      q.delete("page");
      if (f === "tag") {
        var t = b.getAttribute("data-tag");
        if (state.tag === t) { q.set("tag", ""); } else { q.set("tag", t); }
        if (!q.get("tag")) { q.set("tag", "none"); }
      } else {
        if (state[f]) { q.delete(f); q.set(f, "0"); } else { q.set(f, "1"); }
      }
      location.href = "/search/?" + q.toString();
    });
    if (params.get("tag") === "none") { state.tag = ""; }
    if (params.get("open") === "0") { state.open = false; }
    if (params.get("r4") === "0") { state.r4 = false; }
    sortSel.addEventListener("change", function () {
      var q = new URLSearchParams(location.search);
      q.set("sort", sortSel.value); q.delete("page");
      location.href = "/search/?" + q.toString();
    });
    box.addEventListener("click", function (e) {
      if (!e.target.closest("[data-gs-precise]")) { return; }
      PST.geolocate().then(function (v) {
        var q = new URLSearchParams(location.search);
        q.set("lat", v.lat.toFixed(4)); q.set("lng", v.lng.toFixed(4));
        location.href = "/search/?" + q.toString();
      }).catch(function () {});
    });
  }
  boot();
})();
