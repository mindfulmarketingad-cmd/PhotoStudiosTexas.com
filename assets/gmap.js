/* /map/ : full-screen studio map with the list of studios in view. Uses window.PST from gstyle.js. */
(function () {
  "use strict";
  var box = document.querySelector("[data-gmap]");
  if (!box) { return; }
  function boot() {
    var PST = window.PST;
    if (!PST || !PST.places) { setTimeout(boot, 50); return; }
    var esc = PST.esc;
    var listEl = box.querySelector("[data-gm-list]"), countEl = box.querySelector("[data-gm-count]");
    var sortSel = box.querySelector("[data-gm-sort]"), follow = box.querySelector("[data-gm-follow]");
    var tagSel = box.querySelector("[data-gm-tag]"), canvas = box.querySelector("[data-gm-canvas]");
    var params = new URLSearchParams(location.search);
    var state = { r4: params.get("r4") === "1", open: params.get("open") === "1", tag: params.get("tag") || "", sort: params.get("sort") || "best" };
    var loc = null, data = null, ctl = null, pool = [], inView = [], LIMIT = 60;

    if (isFinite(parseFloat(params.get("lat"))) && isFinite(parseFloat(params.get("lng")))) {
      loc = { lat: parseFloat(params.get("lat")), lng: parseFloat(params.get("lng")) };
    }
    sortSel.value = state.sort;

    function passes(s) {
      if (s.closed) { return false; }
      if (state.r4 && !(s.rating >= 4)) { return false; }
      if (state.tag && s.tags.indexOf(state.tag) === -1) { return false; }
      if (state.open) { var st = PST.openStatus(s.hours, s.tz); if (!st || !st.open) { return false; } }
      return true;
    }
    function toPoint(s) {
      return { lat: s.lat, lng: s.lng, name: s.name, url: s.url, rating: s.rating, reviews: s.reviews, hours: s.hours, tz: s.tz, sub: s.city.name, s: s };
    }
    function sortList(list) {
      var how = state.sort;
      return list.sort(function (a, b) {
        if (how === "distance" && loc) { return PST.miles(loc.lat, loc.lng, a.lat, a.lng) - PST.miles(loc.lat, loc.lng, b.lat, b.lng); }
        if (how === "rating") { return ((b.rating || 0) - (a.rating || 0)) || (b.reviews - a.reviews); }
        if (how === "reviews") { return b.reviews - a.reviews; }
        return b.score - a.score;
      });
    }
    function syncUrl() {
      var p = new URLSearchParams();
      if (state.r4) { p.set("r4", "1"); }
      if (state.open) { p.set("open", "1"); }
      if (state.tag) { p.set("tag", state.tag); }
      if (state.sort !== "best") { p.set("sort", state.sort); }
      if (ctl && ctl.bounds) {
        var b = ctl.bounds();
        p.set("lat", ((b.n + b.s) / 2).toFixed(4)); p.set("lng", ((b.e + b.w) / 2).toFixed(4));
        if (ctl.kind === "gl") { p.set("z", ctl.map.getZoom().toFixed(1)); }
      }
      history.replaceState(null, "", "/map/" + (p.toString() ? "?" + p.toString() : ""));
    }
    function row(s, i) {
      var st = PST.openStatus(s.hours, s.tz);
      var dist = loc ? '<span class="muted"> · ' + PST.fmtMiles(PST.miles(loc.lat, loc.lng, s.lat, s.lng)) + "</span>" : "";
      return '<li class="gm-row" data-i="' + i + '">' +
        '<div class="gm-row-main"><a class="gm-name" href="' + esc(s.url) + '">' + esc(s.name) + "</a>" +
        (s.rating ? '<p class="gm-rate"><b>' + s.rating.toFixed(1) + '</b> <span class="nc-star">' + PST.star + '</span> <span class="muted">(' + s.reviews + ")</span></p>" : '<p class="gm-rate muted">No reviews yet</p>') +
        '<p class="gm-meta">' + esc(s.cat) + " · " + esc(s.city.name) + dist + "</p>" +
        (st ? '<p class="gm-open ' + (st.open ? "is-open" : "is-closed") + '">' + esc(st.text) + "</p>" : "") +
        '<p class="gm-acts"><a href="' + esc(s.url) + '#book">Request booking</a><a href="' + esc(PST.directions(s.lat, s.lng)) + '" target="_blank" rel="noopener noreferrer nofollow">Directions</a></p></div>' +
        '<a class="gm-thumb" href="' + esc(s.url) + '" tabindex="-1" aria-hidden="true" data-photo-i="' + i + '"><span class="nc-mono">' + esc(PST.initials(s.name)) + "</span></a></li>";
    }
    function renderList() {
      var b = ctl && ctl.bounds ? ctl.bounds() : null;
      inView = pool.filter(function (s) {
        return !b || !follow.checked || (s.lat <= b.n && s.lat >= b.s && s.lng <= b.e && s.lng >= b.w);
      });
      sortList(inView);
      var shown = inView.slice(0, LIMIT);
      if (!shown.length) {
        listEl.innerHTML = '<li class="gm-empty"><p>No studios in this part of the map match.</p><p><button type="button" class="btn" data-gm-reset>Clear filters</button> <button type="button" class="btn btn-light" data-gm-zoomout>Show all of Texas</button></p></li>';
      } else {
        listEl.innerHTML = shown.map(row).join("");
        PST.fillPhotos(listEl, shown);
      }
      countEl.textContent = inView.length > LIMIT ? "Showing " + LIMIT + " of " + inView.length.toLocaleString() + " studios in this area" :
        inView.length + (inView.length === 1 ? " studio" : " studios") + " in this area";
    }
    function refreshPool(fit) {
      pool = data.studios.filter(passes);
      if (ctl && ctl.setPoints) { ctl.setPoints(pool.map(toPoint), fit); }
      renderList();
      paintChips();
      syncUrl();
    }
    function paintChips() {
      box.querySelectorAll("[data-gm-chip]").forEach(function (c) {
        c.setAttribute("aria-pressed", state[c.getAttribute("data-gm-chip")] ? "true" : "false");
      });
      tagSel.value = state.tag;
      tagSel.parentNode.classList.toggle("is-on", !!state.tag);
    }

    box.addEventListener("click", function (e) {
      var chip = e.target.closest("[data-gm-chip]");
      if (chip) { var k = chip.getAttribute("data-gm-chip"); state[k] = !state[k]; refreshPool(false); return; }
      if (e.target.closest("[data-gm-reset]")) { state.r4 = false; state.open = false; state.tag = ""; refreshPool(false); return; }
      if (e.target.closest("[data-gm-zoomout]")) { ctl.fit(pool.map(toPoint)); return; }
      if (e.target.closest("[data-gm-collapse]")) {
        var b = e.target.closest("[data-gm-collapse]"), hide = !box.classList.contains("is-collapsed");
        box.classList.toggle("is-collapsed", hide);
        b.setAttribute("aria-expanded", hide ? "false" : "true");
        b.setAttribute("aria-label", hide ? "Show the results list" : "Hide the results list");
        b.textContent = hide ? "›" : "‹";
        setTimeout(function () { if (ctl && ctl.resize) { ctl.resize(); } }, 220);
        return;
      }
      if (e.target.closest("[data-gm-locate]")) {
        var lb = e.target.closest("[data-gm-locate]");
        lb.classList.add("is-busy");
        PST.geolocate().catch(function () { return PST.ipLoc(); }).then(function (v) {
          lb.classList.remove("is-busy");
          if (!v) { countEl.textContent = "Location is off. Search a city or ZIP instead."; return; }
          loc = v; state.sort = "distance"; sortSel.value = "distance";
          if (ctl) { ctl.center(v.lat, v.lng, 11); }
          renderList();
        });
        return;
      }
      if (e.target.closest("[data-gm-share]")) {
        var btn = e.target.closest("[data-gm-share]");
        syncUrl();
        var url = location.href;
        var done = function () { btn.textContent = "Link copied"; setTimeout(function () { btn.textContent = "Share"; }, 1800); };
        if (navigator.share && matchMedia("(pointer: coarse)").matches) { navigator.share({ title: document.title, url: url }).catch(function () {}); }
        else if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done, done); }
        else { prompt("Copy this link", url); }
      }
    });
    listEl.addEventListener("mouseover", function (e) {
      var r = e.target.closest(".gm-row");
      if (!r || !ctl || !ctl.highlight) { return; }
      var s = inView[Number(r.getAttribute("data-i"))];
      ctl.highlight(pool.indexOf(s));
    });
    listEl.addEventListener("mouseleave", function () { if (ctl && ctl.highlight) { ctl.highlight(null); } });
    sortSel.addEventListener("change", function () {
      state.sort = sortSel.value;
      if (state.sort === "distance" && !loc) {
        PST.bestLoc().then(function (v) { loc = v; renderList(); syncUrl(); });
        return;
      }
      renderList(); syncUrl();
    });
    tagSel.addEventListener("change", function () { state.tag = tagSel.value; refreshPool(false); });
    follow.addEventListener("change", renderList);

    PST.places().then(function (d) {
      data = d;
      var counts = {};
      d.studios.forEach(function (s) { if (!s.closed) { s.tags.forEach(function (t) { counts[t] = (counts[t] || 0) + 1; }); } });
      d.tagIds.filter(function (t) { return counts[t]; }).sort(function (a, b) { return counts[b] - counts[a]; }).forEach(function (t) {
        var o = document.createElement("option");
        o.value = t; o.textContent = d.tags[t] + " (" + counts[t] + ")";
        tagSel.appendChild(o);
      });
      /* a ?focus=slug&city=slug link opens on that studio */
      var focus = null, fslug = params.get("focus"), fcity = params.get("city");
      if (fslug) {
        focus = d.studios.filter(function (s) { return s.slug === fslug && (!fcity || s.city.slug === fcity); })[0] || null;
      }
      var q = (params.get("q") || "").trim().toLowerCase();
      var city = q ? d.cities.filter(function (c) { return q.indexOf(c.name.toLowerCase()) > -1; }).sort(function (a, b) { return b.name.length - a.name.length; })[0] : null;
      pool = d.studios.filter(passes);
      var startPts = pool.map(toPoint);
      ctl = PST.makeMap(canvas, {
        points: startPts, cluster: true, labelZoom: 11, padding: 40,
        onMove: function () { renderList(); syncUrl(); },
        onPick: function (i, fromMap) {
          var s = pool[i], k = inView.indexOf(s);
          listEl.querySelectorAll(".gm-row").forEach(function (r) { r.classList.toggle("is-active", Number(r.getAttribute("data-i")) === k); });
          var el = listEl.querySelector('.gm-row[data-i="' + k + '"]');
          if (el && fromMap) { el.scrollIntoView({ block: "nearest", behavior: "smooth" }); }
        }
      });
      ctl.ready.then(function () {
        var z = parseFloat(params.get("z"));
        if (focus) {
          ctl.center(focus.lat, focus.lng, 14);
          setTimeout(function () { ctl.pick(pool.indexOf(focus), false); }, 700);
        } else if (city) {
          ctl.center(city.lat, city.lng, 11);
        } else if (loc) {
          ctl.center(loc.lat, loc.lng, isFinite(z) ? z : 11);
        } else {
          PST.bestLoc().then(function (v) {
            if (v && PST.inTexas(v.lat, v.lng) && !v.ip) { loc = v; ctl.center(v.lat, v.lng, 10); }
            else if (v && PST.inTexas(v.lat, v.lng)) { loc = v; }
            renderList();
          });
        }
        if (ctl.kind === "raster") { box.classList.add("is-raster"); }
        renderList();
        paintChips();
      });
    }).catch(function () {
      countEl.textContent = "The studio list didn't load. Refresh the page to try again.";
    });
  }
  boot();
})();
