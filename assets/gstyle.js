/* Search-first layout for PhotoStudiosTexas: theme switch, search suggestions, the near-you
   carousel, open-now pills, list-and-map browser, studio mini map. Plain JS, no build step. */
(function () {
  "use strict";

  var root = document.documentElement;
  var PST = window.PST = window.PST || {};

  /* ---------------------------------------------------------------- theme */
  function theme() { return root.getAttribute("data-theme") === "dark" ? "dark" : "light"; }
  PST.theme = theme;
  function syncToggle() {
    var dark = theme() === "dark";
    document.querySelectorAll("[data-theme-toggle]").forEach(function (b) {
      b.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
      b.setAttribute("aria-pressed", dark ? "true" : "false");
    });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-theme-toggle]");
    if (!b) { return; }
    var next = theme() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("pst-theme", next); } catch (err) {}
    syncToggle();
    document.dispatchEvent(new CustomEvent("pst:theme", { detail: next }));
  });
  syncToggle();

  /* ---------------------------------------------------------------- helpers */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  PST.esc = esc;
  PST.miles = function (a, b, c, d) {
    var r = 3958.8, p1 = a * Math.PI / 180, p2 = c * Math.PI / 180;
    var dp = (c - a) * Math.PI / 180, dl = (d - b) * Math.PI / 180;
    var x = Math.sin(dp / 2) * Math.sin(dp / 2) + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) * Math.sin(dl / 2);
    return 2 * r * Math.asin(Math.sqrt(x));
  };
  PST.fmtMiles = function (m) { return m < 10 ? m.toFixed(1) + " mi" : Math.round(m) + " mi"; };
  PST.directions = function (lat, lng) {
    return "https://www.google.com/maps/dir/?api=1&destination=" + lat.toFixed(6) + "%2C" + lng.toFixed(6);
  };
  PST.star = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" focusable="false"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z" fill="currentColor"/></svg>';
  PST.initials = function (name) {
    var w = String(name).replace(/&/g, " ").split(/\s+/).filter(function (x) { return /^[A-Za-z0-9]/.test(x); });
    return (w.slice(0, 2).map(function (x) { return x[0]; }).join("") || "PS").toUpperCase();
  };

  /* open now, in the studio's own time zone */
  function parseHours(v) {
    var week = {};
    (v || "").split(";").forEach(function (part) {
      var p = part.split("=");
      if (p.length !== 2) { return; }
      week[p[0]] = p[1].split(",").map(function (r) { var b = r.split("-"); return [Number(b[0]), Number(b[1])]; });
    });
    return week;
  }
  function nowIn(tz) {
    var map = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
    try {
      var parts = new Intl.DateTimeFormat("en-US", { timeZone: tz || "America/Chicago", weekday: "short", hour: "numeric", minute: "numeric", hourCycle: "h23" }).formatToParts(new Date());
      var o = { day: 0, minutes: 0 }, h = 0, m = 0;
      parts.forEach(function (p) {
        if (p.type === "weekday") { o.day = map[p.value]; }
        if (p.type === "hour") { h = Number(p.value) % 24; }
        if (p.type === "minute") { m = Number(p.value); }
      });
      o.minutes = h * 60 + m;
      return o;
    } catch (e) { var d = new Date(); return { day: d.getDay(), minutes: d.getHours() * 60 + d.getMinutes() }; }
  }
  function clock(min) {
    min = min % 1440;
    var h = Math.floor(min / 60), m = min % 60;
    return (h % 12 || 12) + (m ? ":" + (m < 10 ? "0" : "") + m : "") + " " + (h < 12 ? "AM" : "PM");
  }
  /* returns null when hours are unknown, else {open, text, short} */
  PST.openStatus = function (hours, tz) {
    if (!hours) { return null; }
    var week = parseHours(hours), now = nowIn(tz), i, r;
    var today = week[String(now.day)] || [], yest = week[String((now.day + 6) % 7)] || [];
    for (i = 0; i < yest.length; i += 1) {
      r = yest[i];
      if (r[1] > 1440 && now.minutes < r[1] - 1440) { return { open: true, text: "Open · closes " + clock(r[1]), short: "Open until " + clock(r[1]) }; }
    }
    for (i = 0; i < today.length; i += 1) {
      r = today[i];
      if (now.minutes >= r[0] && now.minutes < r[1]) {
        if (r[0] === 0 && r[1] >= 1440) { return { open: true, text: "Open 24 hours", short: "Open 24 hours" }; }
        return { open: true, text: "Open · closes " + clock(r[1]), short: "Open until " + clock(r[1]) };
      }
    }
    for (i = 0; i < today.length; i += 1) {
      if (now.minutes < today[i][0]) { return { open: false, text: "Closed · opens " + clock(today[i][0]), short: "Opens " + clock(today[i][0]) }; }
    }
    for (var k = 1; k < 7; k += 1) {
      var next = week[String((now.day + k) % 7)];
      if (next && next.length) {
        var day = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"][(now.day + k) % 7];
        return { open: false, text: "Closed · opens " + (k === 1 ? "tomorrow " : day + " ") + clock(next[0][0]), short: "Closed" };
      }
    }
    return { open: false, text: "Closed", short: "Closed" };
  };

  /* ---------------------------------------------------------------- data */
  var placesPromise = null;
  PST.places = function () {
    if (placesPromise) { return placesPromise; }
    placesPromise = fetch("/assets/places.json", { credentials: "same-origin" }).then(function (r) {
      if (!r.ok) { throw new Error("places " + r.status); }
      return r.json();
    }).then(function (d) {
      var cities = d.cities.map(function (c, i) {
        return { i: i, name: c[0], slug: c[1], url: c[2], lat: c[3], lng: c[4], count: c[5], blog: c[6] };
      });
      var studios = d.s.map(function (r, i) {
        var city = cities[r[2]];
        return {
          i: i, name: r[0], slug: r[1], city: city, url: "/tx/" + city.slug + "/" + r[1] + "/",
          lat: r[3], lng: r[4], rating: r[5] || null, reviews: r[6], hasPhoto: !!r[7],
          tags: r[8].map(function (t) { return d.tagIds[t]; }), hours: d.hours[r[9]], tz: d.tz[r[10]],
          street: r[11], cat: d.cats[r[12]], closed: !!r[13], score: r[14], zip: r[15],
          lname: r[0].toLowerCase()
        };
      });
      studios.forEach(function (s) {
        s.address = s.street ? (s.street.indexOf(s.city.name) > -1 ? s.street : s.street + ", " + s.city.name + ", TX" + (s.zip ? " " + s.zip : "")) : s.city.name + ", TX";
      });
      return { tags: d.tags, tagIds: d.tagIds, specSlugs: d.specSlugs, specPages: d.specPages, cities: cities, studios: studios, guides: d.guides, photo: d.photo };
    });
    return placesPromise;
  };
  var photoChunks = {};
  PST.photoFor = function (s) {
    if (!s.hasPhoto) { return Promise.resolve(""); }
    var slug = s.city.slug;
    if (!photoChunks[slug]) {
      photoChunks[slug] = Promise.all([PST.places(), fetch("/assets/photos/" + slug + ".json").then(function (r) { return r.ok ? r.json() : {}; })])
        .then(function (both) { return { pre: both[0].photo, map: both[1] }; })
        .catch(function () { return { pre: ["", ""], map: {} }; });
    }
    return photoChunks[slug].then(function (c) {
      var v = c.map[s.slug] || "";
      return v.charAt(0) === "~" ? c.pre[0] + v.slice(1) + c.pre[1] : v;
    });
  };
  /* fills <img data-photo-for> holders after rows render */
  PST.fillPhotos = function (scope, list) {
    var holders = scope.querySelectorAll("[data-photo-i]");
    Array.prototype.forEach.call(holders, function (h) {
      var s = list[Number(h.getAttribute("data-photo-i"))];
      if (!s) { return; }
      PST.photoFor(s).then(function (src) {
        if (!src || h.querySelector("img")) { return; }
        var img = new Image();
        img.alt = ""; img.loading = "lazy"; img.decoding = "async"; img.referrerPolicy = "no-referrer";
        img.onerror = function () { img.remove(); };
        img.src = src;
        h.appendChild(img);
      });
    });
  };

  /* ---------------------------------------------------------------- location */
  var LOC_KEY = "pst:loc", LOC_MAX = 30 * 864e5;
  PST.savedLoc = function () {
    try {
      var v = JSON.parse(localStorage.getItem(LOC_KEY) || "null");
      if (v && Date.now() - v.t < LOC_MAX && isFinite(v.lat)) { return v; }
    } catch (e) {}
    return null;
  };
  PST.saveLoc = function (lat, lng, label) {
    var v = { lat: lat, lng: lng, label: label || "", t: Date.now(), precise: 1 };
    try { localStorage.setItem(LOC_KEY, JSON.stringify(v)); } catch (e) {}
    document.dispatchEvent(new CustomEvent("pst:location", { detail: v }));
    return v;
  };
  var ipPromise = null;
  PST.ipLoc = function () {
    if (!ipPromise) {
      ipPromise = fetch("/api/geo", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; })
        .then(function (g) {
          if (!g || !isFinite(g.latitude) || g.latitude === null) { return null; }
          return { lat: Number(g.latitude), lng: Number(g.longitude), label: g.city || "", ip: 1, region: g.region, country: g.country };
        }).catch(function () { return null; });
    }
    return ipPromise;
  };
  PST.bestLoc = function () {
    var saved = PST.savedLoc();
    return saved ? Promise.resolve(saved) : PST.ipLoc();
  };
  PST.geolocate = function () {
    return new Promise(function (resolve, reject) {
      if (!navigator.geolocation) { reject(new Error("no geolocation")); return; }
      navigator.geolocation.getCurrentPosition(function (p) {
        resolve(PST.saveLoc(p.coords.latitude, p.coords.longitude, ""));
      }, reject, { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 });
    });
  };
  /* nearest city name for a point */
  PST.nearestCity = function (data, lat, lng) {
    var best = null, bd = 1e9;
    data.cities.forEach(function (c) { var d = PST.miles(lat, lng, c.lat, c.lng); if (d < bd) { bd = d; best = c; } });
    return { city: best, miles: bd };
  };
  PST.inTexas = function (lat, lng) { return lat > 25.5 && lat < 36.7 && lng > -106.8 && lng < -93.4; };

  /* ---------------------------------------------------------------- maps */
  var MAPLIBRE = "https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl";
  var mlPromise = null;
  PST.webgl = function () {
    try {
      var c = document.createElement("canvas");
      return !!(window.WebGLRenderingContext && (c.getContext("webgl2") || c.getContext("webgl")));
    } catch (e) { return false; }
  };
  PST.maplibre = function () {
    if (mlPromise) { return mlPromise; }
    mlPromise = new Promise(function (resolve, reject) {
      if (!PST.webgl()) { reject(new Error("WebGL is off")); return; }
      if (window.maplibregl) { resolve(window.maplibregl); return; }
      var css = document.createElement("link");
      css.rel = "stylesheet"; css.href = MAPLIBRE + ".css";
      document.head.insertBefore(css, document.head.querySelector('link[href^="/assets/gstyle.css"]'));
      var js = document.createElement("script");
      js.src = MAPLIBRE + ".js"; js.async = true;
      js.onload = function () { window.maplibregl ? resolve(window.maplibregl) : reject(new Error("maplibre")); };
      js.onerror = function () { reject(new Error("maplibre load")); };
      document.head.appendChild(js);
    });
    return mlPromise;
  };
  PST.mapStyle = function () {
    return theme() === "dark" ? "https://tiles.openfreemap.org/styles/dark" : "https://tiles.openfreemap.org/styles/liberty";
  };

  function popupHTML(p) {
    var line = [];
    if (p.rating) { line.push("★ " + Number(p.rating).toFixed(1) + (p.reviews ? " (" + p.reviews + ")" : "")); }
    if (p.sub) { line.push(p.sub); }
    var st = p.hours ? PST.openStatus(p.hours, p.tz) : null;
    return '<div class="pin-pop"><a class="pin-pop-name" href="' + esc(p.url) + '">' + esc(p.name) + "</a>" +
      (line.length ? "<p>" + esc(line.join(" · ")) + "</p>" : "") +
      (st ? '<p class="pin-pop-status ' + (st.open ? "is-open" : "is-closed") + '">' + esc(st.text) + "</p>" : "") +
      '<p class="pin-pop-links"><a href="' + esc(p.url) + '">Hours &amp; details →</a><a href="' +
      esc(PST.directions(p.lat, p.lng)) + '" target="_blank" rel="noopener noreferrer nofollow">Directions</a></p></div>';
  }
  PST.popupHTML = popupHTML;

  /* A map controller over MapLibre, or over plain OSM raster tiles when WebGL is off.
     opts: {points:[{lat,lng,name,url,id,rating,reviews,hours,tz,main}], cluster, labels, interactive,
            onMove(bounds), onPick(id), cooperative} */
  PST.makeMap = function (el, opts) {
    opts = opts || {};
    var ctl = { el: el, kind: "pending", points: opts.points || [] };
    var ready = PST.maplibre().then(function (ml) { return glMap(ml, el, opts, ctl); })
      .catch(function () { return rasterMap(el, opts, ctl); });
    ctl.ready = ready;
    return ctl;
  };

  function toGeo(points) {
    return {
      type: "FeatureCollection",
      features: points.map(function (p, i) {
        return { type: "Feature", id: i, geometry: { type: "Point", coordinates: [p.lng, p.lat] },
          properties: { i: i, name: p.name, main: p.main ? 1 : 0 } };
      })
    };
  }
  function bboxOf(points) {
    var b = [180, 90, -180, -90];
    points.forEach(function (p) {
      b[0] = Math.min(b[0], p.lng); b[1] = Math.min(b[1], p.lat); b[2] = Math.max(b[2], p.lng); b[3] = Math.max(b[3], p.lat);
    });
    if (b[0] === b[2]) { b[0] -= 0.02; b[2] += 0.02; }
    if (b[1] === b[3]) { b[1] -= 0.02; b[3] += 0.02; }
    return b;
  }
  PST.bboxOf = bboxOf;

  function glMap(ml, el, opts, ctl) {
    el.classList.add("is-gl");
    var pts = ctl.points;
    var start = pts.length ? bboxOf(pts) : [-106.6, 25.8, -93.5, 36.5];
    var map = new ml.Map({
      container: el, style: PST.mapStyle(), bounds: [[start[0], start[1]], [start[2], start[3]]],
      fitBoundsOptions: { padding: opts.padding || 48, maxZoom: opts.maxZoom || 14 },
      attributionControl: { compact: true }, cooperativeGestures: !!opts.cooperative,
      dragRotate: false, pitchWithRotate: false
    });
    map.touchZoomRotate.disableRotation();
    if (opts.controls !== false) { map.addControl(new ml.NavigationControl({ showCompass: false }), "bottom-right"); }
    ctl.kind = "gl"; ctl.map = map;
    var popup = null;
    function addLayers() {
      if (map.getSource("pts")) { return; }
      map.addSource("pts", { type: "geojson", data: toGeo(ctl.points), cluster: !!opts.cluster, clusterMaxZoom: 9, clusterRadius: 42 });
      if (opts.cluster) {
        map.addLayer({ id: "clusters", type: "circle", source: "pts", filter: ["has", "point_count"],
          paint: { "circle-color": "#e85d04", "circle-opacity": 0.9, "circle-stroke-color": "#fff", "circle-stroke-width": 2,
            "circle-radius": ["step", ["get", "point_count"], 15, 20, 19, 100, 24] } });
        map.addLayer({ id: "cluster-count", type: "symbol", source: "pts", filter: ["has", "point_count"],
          layout: { "text-field": ["get", "point_count_abbreviated"], "text-font": ["Noto Sans Bold"], "text-size": 12, "text-allow-overlap": true },
          paint: { "text-color": "#fff" } });
      }
      var single = ["!", ["has", "point_count"]];
      map.addLayer({ id: "pt", type: "circle", source: "pts", filter: single,
        paint: { "circle-color": ["case", ["==", ["get", "main"], 1], "#111111", "#e85d04"],
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 5, 4.5, 10, 7, 14, 9],
          "circle-stroke-color": "#fff", "circle-stroke-width": 2 } });
      map.addLayer({ id: "pt-active", type: "circle", source: "pts", filter: ["==", ["get", "i"], -1],
        paint: { "circle-color": "#111", "circle-radius": 11, "circle-stroke-color": "#e85d04", "circle-stroke-width": 4 } });
      if (opts.labels !== false) {
        map.addLayer({ id: "pt-label", type: "symbol", source: "pts", filter: single, minzoom: opts.labelZoom || 10,
          layout: { "text-field": ["get", "name"], "text-font": ["Noto Sans Regular"], "text-size": 12, "text-offset": [0, 1.1],
            "text-anchor": "top", "text-max-width": 10, "text-optional": true },
          paint: { "text-color": theme() === "dark" ? "#f2ede6" : "#3b2410", "text-halo-color": theme() === "dark" ? "#111" : "#fff", "text-halo-width": 1.6 } });
      }
      ["pt", "pt-active"].forEach(function (layer) {
        map.on("click", layer, function (e) {
          var f = e.features && e.features[0];
          if (f) { pick(f.properties.i, true); }
        });
        map.on("mouseenter", layer, function () { map.getCanvas().style.cursor = "pointer"; });
        map.on("mouseleave", layer, function () { map.getCanvas().style.cursor = ""; });
      });
      if (opts.cluster) {
        map.on("click", "clusters", function (e) {
          var f = map.queryRenderedFeatures(e.point, { layers: ["clusters"] })[0];
          map.getSource("pts").getClusterExpansionZoom(f.properties.cluster_id).then(function (z) {
            map.easeTo({ center: f.geometry.coordinates, zoom: z + 0.3 });
          }).catch(function () {});
        });
      }
    }
    function pick(i, fromMap) {
      var p = ctl.points[i];
      if (!p) { return; }
      if (popup) { popup.remove(); }
      popup = new ml.Popup({ offset: 12, maxWidth: "260px", closeButton: true }).setLngLat([p.lng, p.lat]).setHTML(popupHTML(p)).addTo(map);
      ctl.highlight(i);
      if (opts.onPick) { opts.onPick(i, fromMap); }
    }
    map.on("load", addLayers);
    map.on("styledata", function () { if (map.isStyleLoaded()) { addLayers(); } });
    map.on("moveend", function () { if (opts.onMove) { opts.onMove(ctl.bounds()); } });
    map.on("error", function (e) {
      if (!ctl.failed && /style|Failed to fetch/i.test(String(e && e.error && e.error.message))) {
        ctl.failed = true;
      }
    });
    document.addEventListener("pst:theme", function () {
      map.setStyle(PST.mapStyle());
      map.once("styledata", function () { setTimeout(addLayers, 30); });
    });
    ctl.setPoints = function (points, fit) {
      ctl.points = points;
      var src = map.getSource("pts");
      if (src) { src.setData(toGeo(points)); }
      if (fit && points.length) { ctl.fit(points); }
    };
    ctl.fit = function (points) {
      var b = bboxOf(points || ctl.points);
      map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: opts.padding || 48, maxZoom: opts.maxZoom || 14, duration: 400 });
    };
    ctl.bounds = function () {
      var b = map.getBounds();
      return { w: b.getWest(), s: b.getSouth(), e: b.getEast(), n: b.getNorth() };
    };
    ctl.highlight = function (i) {
      if (map.getLayer("pt-active")) { map.setFilter("pt-active", ["==", ["get", "i"], i == null ? -1 : i]); }
    };
    ctl.pick = pick;
    ctl.center = function (lat, lng, zoom) { map.easeTo({ center: [lng, lat], zoom: zoom || 11 }); };
    ctl.resize = function () { map.resize(); };
    return ctl;
  }

  /* -------- fallback: OSM raster tiles with HTML pins, drag to pan, buttons to zoom */
  var TILE = 256;
  function project(lng, lat, z) {
    var s = TILE * Math.pow(2, z), sin = Math.sin(lat * Math.PI / 180);
    return { x: (lng + 180) / 360 * s, y: (0.5 - Math.log((1 + sin) / (1 - sin)) / (4 * Math.PI)) * s };
  }
  function unproject(x, y, z) {
    var s = TILE * Math.pow(2, z), lng = x / s * 360 - 180;
    var n = Math.PI - 2 * Math.PI * y / s;
    return { lng: lng, lat: 180 / Math.PI * Math.atan(0.5 * (Math.exp(n) - Math.exp(-n))) };
  }
  function rasterMap(el, opts, ctl) {
    el.classList.add("is-raster");
    el.innerHTML = '<div class="rm-tiles"></div><div class="rm-pins"></div><div class="rm-zoom"><button type="button" data-z="1" aria-label="Zoom in">+</button><button type="button" data-z="-1" aria-label="Zoom out">−</button></div><p class="rm-attr">© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a></p><div class="rm-pop" hidden></div>';
    var tiles = el.querySelector(".rm-tiles"), pins = el.querySelector(".rm-pins"), pop = el.querySelector(".rm-pop");
    var st = { lat: 31.2, lng: -99.3, z: 5 }, active = -1;
    ctl.kind = "raster";
    function size() { return { w: el.clientWidth || 600, h: el.clientHeight || 400 }; }
    function fitState(points) {
      var b = bboxOf(points), sz = size(), pad = opts.padding || 40, z;
      for (z = Math.min(opts.maxZoom || 14, 16); z > 3; z -= 1) {
        var a = project(b[0], b[3], z), c = project(b[2], b[1], z);
        if (c.x - a.x < sz.w - pad * 2 && c.y - a.y < sz.h - pad * 2) { break; }
      }
      st = { lat: (b[1] + b[3]) / 2, lng: (b[0] + b[2]) / 2, z: z };
    }
    function draw() {
      var sz = size(), c = project(st.lng, st.lat, st.z), left = c.x - sz.w / 2, top = c.y - sz.h / 2, max = Math.pow(2, st.z);
      var html = "";
      for (var tx = Math.floor(left / TILE); tx <= Math.floor((left + sz.w) / TILE); tx += 1) {
        for (var ty = Math.floor(top / TILE); ty <= Math.floor((top + sz.h) / TILE); ty += 1) {
          if (ty < 0 || ty >= max) { continue; }
          var wx = ((tx % max) + max) % max;
          html += '<img alt="" draggable="false" src="https://tile.openstreetmap.org/' + st.z + "/" + wx + "/" + ty + '.png" style="left:' + Math.round(tx * TILE - left) + "px;top:" + Math.round(ty * TILE - top) + 'px">';
        }
      }
      tiles.innerHTML = html;
      var ph = "";
      ctl.points.forEach(function (p, i) {
        var q = project(p.lng, p.lat, st.z), x = q.x - left, y = q.y - top;
        if (x < -20 || y < -20 || x > sz.w + 20 || y > sz.h + 20) { return; }
        ph += '<button type="button" class="rm-pin' + (p.main ? " is-main" : "") + (i === active ? " is-active" : "") + '" data-i="' + i + '" style="left:' + Math.round(x) + "px;top:" + Math.round(y) + 'px" aria-label="' + esc(p.name) + '"></button>' +
          (st.z >= 11 && opts.labels !== false ? '<span class="rm-label" style="left:' + Math.round(x) + "px;top:" + Math.round(y + 8) + 'px">' + esc(p.name) + "</span>" : "");
      });
      pins.innerHTML = ph;
    }
    function moved() { draw(); if (opts.onMove) { opts.onMove(ctl.bounds()); } }
    pins.addEventListener("click", function (e) {
      var b = e.target.closest(".rm-pin");
      if (b) { pick(Number(b.getAttribute("data-i")), true); }
    });
    function pick(i, fromMap) {
      var p = ctl.points[i];
      if (!p) { return; }
      active = i; draw();
      var sz = size(), c = project(st.lng, st.lat, st.z), q = project(p.lng, p.lat, st.z);
      pop.innerHTML = '<button type="button" class="rm-pop-x" aria-label="Close">×</button>' + popupHTML(p);
      pop.style.left = Math.max(8, Math.min(sz.w - 248, q.x - c.x + sz.w / 2 - 120)) + "px";
      pop.style.top = Math.max(8, q.y - c.y + sz.h / 2 + 14) + "px";
      pop.hidden = false;
      if (opts.onPick) { opts.onPick(i, fromMap); }
    }
    pop.addEventListener("click", function (e) { if (e.target.closest(".rm-pop-x")) { pop.hidden = true; active = -1; draw(); } });
    el.querySelector(".rm-zoom").addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) { return; }
      st.z = Math.max(3, Math.min(17, st.z + Number(b.getAttribute("data-z"))));
      pop.hidden = true; moved();
    });
    var drag = null;
    tiles.parentNode.addEventListener("pointerdown", function (e) {
      if (e.target.closest(".rm-pin,.rm-zoom,.rm-pop,a,button")) { return; }
      if (opts.cooperative && e.pointerType === "touch") { return; }
      drag = { x: e.clientX, y: e.clientY, c: project(st.lng, st.lat, st.z) };
      el.setPointerCapture && el.setPointerCapture(e.pointerId);
    });
    el.addEventListener("pointermove", function (e) {
      if (!drag) { return; }
      var ll = unproject(drag.c.x - (e.clientX - drag.x), drag.c.y - (e.clientY - drag.y), st.z);
      st.lat = Math.max(-80, Math.min(80, ll.lat)); st.lng = ll.lng; pop.hidden = true; draw();
    });
    el.addEventListener("pointerup", function () { if (drag) { drag = null; moved(); } });
    if (ctl.points.length) { fitState(ctl.points); }
    ctl.setPoints = function (points, fit) { ctl.points = points; active = -1; pop.hidden = true; if (fit && points.length) { fitState(points); } draw(); };
    ctl.fit = function (points) { fitState(points || ctl.points); moved(); };
    ctl.bounds = function () {
      var sz = size(), c = project(st.lng, st.lat, st.z);
      var nw = unproject(c.x - sz.w / 2, c.y - sz.h / 2, st.z), se = unproject(c.x + sz.w / 2, c.y + sz.h / 2, st.z);
      return { w: nw.lng, n: nw.lat, e: se.lng, s: se.lat };
    };
    ctl.highlight = function (i) { active = i == null ? -1 : i; draw(); };
    ctl.pick = pick;
    ctl.center = function (lat, lng, zoom) { st = { lat: lat, lng: lng, z: zoom || 11 }; moved(); };
    ctl.resize = function () { draw(); };
    if (window.ResizeObserver) { new ResizeObserver(function () { draw(); }).observe(el); }
    draw();
    return ctl;
  }

  /* ---------------------------------------------------------------- search box */
  var SERVICE_WORDS = [
    ["headshots", "Headshots"], ["portraits", "Portraits"], ["family", "Family photos"], ["newborn", "Newborn & baby photos"],
    ["maternity", "Maternity photos"], ["weddings", "Wedding photographers"], ["rental", "Studio rental"],
    ["self-photo", "Self photo studios"], ["boudoir", "Boudoir"], ["quinceanera", "Quinceañera photos"],
    ["seniors", "Senior & graduation photos"], ["commercial", "Commercial & product photos"], ["passport", "Passport & ID photos"],
    ["video", "Video production"], ["drone", "Aerial & drone"], ["pets", "Pet photography"], ["events", "Event photographers"],
    ["photo-booth", "Photo booths"], ["classes", "Photography classes"], ["models", "Model portfolios"]
  ];
  PST.SERVICE_WORDS = SERVICE_WORDS;
  function initSearchBox(form) {
    var input = form.querySelector('input[name="q"]'), list = form.querySelector(".gsug");
    if (!input || !list) { return; }
    var items = [], cur = -1, data = null;
    function close() { list.hidden = true; input.setAttribute("aria-expanded", "false"); cur = -1; }
    function render(q) {
      q = q.trim().toLowerCase();
      items = [];
      if (!q) {
        items.push({ label: "Photo studios near me", q: "photo studios near me", kind: "near" });
        SERVICE_WORDS.slice(0, 5).forEach(function (w) { items.push({ label: w[1] + " near me", q: w[1].toLowerCase() + " near me", kind: "svc" }); });
      } else if (data) {
        SERVICE_WORDS.forEach(function (w) {
          if (items.length < 3 && w[1].toLowerCase().indexOf(q) === 0) { items.push({ label: w[1] + " near me", q: w[1].toLowerCase() + " near me", kind: "svc" }); }
        });
        data.cities.filter(function (c) { return c.name.toLowerCase().indexOf(q) === 0; })
          .sort(function (a, b) { return b.count - a.count; }).slice(0, 4)
          .forEach(function (c) { items.push({ label: "Photo studios in " + c.name + ", TX", q: "photo studios in " + c.name, kind: "city", sub: c.count + " studios" }); });
        var words = q.split(/\s+/);
        data.studios.filter(function (s) {
          return words.every(function (w) { return s.lname.indexOf(w) > -1; });
        }).sort(function (a, b) { return (b.reviews || 0) - (a.reviews || 0); }).slice(0, 5)
          .forEach(function (s) { items.push({ label: s.name, url: s.url, kind: "studio", sub: s.city.name + ", TX" }); });
      }
      if (!items.length) { close(); return; }
      list.innerHTML = items.map(function (it, i) {
        var ico = it.kind === "studio" ? "◉" : it.kind === "city" ? "⌖" : "⌕";
        return '<li role="option" id="' + list.id + "-" + i + '" data-i="' + i + '"><span class="gsug-ico" aria-hidden="true">' + ico + "</span><span>" + esc(it.label) +
          (it.sub ? ' <small class="muted">' + esc(it.sub) + "</small>" : "") + "</span></li>";
      }).join("");
      list.hidden = false;
      input.setAttribute("aria-expanded", "true");
    }
    function choose(it) {
      if (!it) { return; }
      if (it.url) { location.href = it.url; return; }
      input.value = it.q;
      form.submit();
    }
    function load() { PST.places().then(function (d) { data = d; if (document.activeElement === input) { render(input.value); } }).catch(function () {}); }
    input.addEventListener("focus", function () { load(); render(input.value); });
    input.addEventListener("input", function () { render(input.value); });
    input.addEventListener("keydown", function (e) {
      if (list.hidden) { return; }
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        cur = (cur + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
        Array.prototype.forEach.call(list.children, function (li, i) { li.classList.toggle("is-cur", i === cur); });
        input.setAttribute("aria-activedescendant", list.id + "-" + cur);
      } else if (e.key === "Enter" && cur > -1) {
        e.preventDefault(); choose(items[cur]);
      } else if (e.key === "Escape") { close(); }
    });
    list.addEventListener("mousedown", function (e) {
      var li = e.target.closest("li");
      if (li) { e.preventDefault(); choose(items[Number(li.getAttribute("data-i"))]); }
    });
    input.addEventListener("blur", function () { setTimeout(close, 120); });
    form.addEventListener("submit", function (e) {
      if (!input.value.trim()) { e.preventDefault(); input.value = "photo studios near me"; form.submit(); }
    });
    var locate = form.querySelector("[data-locate]");
    if (locate) {
      locate.addEventListener("click", function () {
        locate.classList.add("is-busy");
        PST.geolocate().then(function (v) {
          location.href = "/search/?q=" + encodeURIComponent(input.value.trim() || "photo studios near me") + "&lat=" + v.lat.toFixed(4) + "&lng=" + v.lng.toFixed(4);
        }).catch(function () {
          locate.classList.remove("is-busy");
          location.href = "/search/?q=" + encodeURIComponent(input.value.trim() || "photo studios near me");
        });
      });
    }
  }
  document.querySelectorAll("[data-gsearch]").forEach(initSearchBox);
  document.querySelectorAll("[data-gsubmit]").forEach(function (b) {
    b.addEventListener("click", function () { var f = document.querySelector("[data-gsearch]"); if (f) { f.requestSubmit ? f.requestSubmit() : f.submit(); } });
  });
  document.querySelectorAll("[data-lucky]").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = document.querySelector("[data-gsearch]"), v = f ? f.querySelector('input[name="q"]').value.trim() : "";
      location.href = "/search/?lucky=1&q=" + encodeURIComponent(v || "best photo studios near me");
    });
  });

  /* ---------------------------------------------------------------- open pills on static markup */
  function paintOpen(scope) {
    (scope || document).querySelectorAll("[data-open-pill][data-hours]").forEach(function (el) {
      var st = PST.openStatus(el.getAttribute("data-hours"), el.getAttribute("data-tz"));
      if (!st) { return; }
      el.textContent = st.text; el.hidden = false;
      el.classList.toggle("is-open", st.open); el.classList.toggle("is-closed", !st.open);
    });
    (scope || document).querySelectorAll(".nc-card[data-hours]").forEach(function (card) {
      var st = PST.openStatus(card.getAttribute("data-hours"), card.getAttribute("data-tz")), line = card.querySelector(".nc-open");
      if (!st || !line) { return; }
      line.textContent = st.open ? st.short : "Closed now";
      line.className = "nc-open " + (st.open ? "is-open" : "is-closed");
      line.hidden = false;
    });
  }
  PST.paintOpen = paintOpen;
  paintOpen(document);

  /* ---------------------------------------------------------------- near-you carousel */
  function initCarousel(box) {
    var track = box.querySelector("[data-nc-track]"), title = box.querySelector("[data-nc-title]"), note = box.querySelector("[data-nc-note]");
    function step(dir) { track.scrollBy({ left: dir * Math.max(240, track.clientWidth * 0.85), behavior: "smooth" }); }
    box.querySelector("[data-nc-prev]").addEventListener("click", function () { step(-1); });
    box.querySelector("[data-nc-next]").addEventListener("click", function () { step(1); });
    function show(loc) {
      if (!loc || !PST.inTexas(loc.lat, loc.lng)) { return; }
      PST.places().then(function (d) {
        var list = d.studios.filter(function (s) { return !s.closed && s.rating && s.reviews >= 3; })
          .map(function (s) { return { s: s, d: PST.miles(loc.lat, loc.lng, s.lat, s.lng) }; })
          .filter(function (x) { return x.d < 60; })
          .sort(function (a, b) { return (a.d - b.d) || (b.s.score - a.s.score); }).slice(0, 14);
        if (list.length < 4) { return; }
        var near = PST.nearestCity(d, loc.lat, loc.lng).city;
        var studios = list.map(function (x) { return x.s; });
        track.innerHTML = list.map(function (x, i) {
          var s = x.s;
          return '<li><a class="nc-card" href="' + esc(s.url) + '"' + (s.hours ? ' data-hours="' + esc(s.hours) + '" data-tz="' + esc(s.tz) + '"' : "") + ">" +
            '<span class="nc-thumb" data-photo-i="' + i + '"><span class="nc-mono" aria-hidden="true">' + esc(PST.initials(s.name)) + "</span></span>" +
            '<span class="nc-body"><span class="nc-name">' + esc(s.name) + '</span><span class="nc-loc muted">' + esc(s.city.name) + ", TX · " + PST.fmtMiles(x.d) + "</span>" +
            '<span class="nc-rate"><span class="nc-star">' + PST.star + "</span><b>" + s.rating.toFixed(1) + '</b> <span class="muted">(' + s.reviews + ")</span></span>" +
            '<span class="nc-open" hidden></span></span></a></li>';
        }).join("");
        PST.fillPhotos(track, studios);
        paintOpen(track);
        track.scrollLeft = 0;
        title.textContent = "Photo studios near " + (loc.label && !loc.ip ? loc.label : near ? near.name : "you");
        note.innerHTML = (loc.ip ? "Based on your approximate location. " : "Based on your location. ") +
          '<button type="button" class="link-btn" data-nc-precise>' + (loc.ip ? "Use my precise location" : "Update my location") + "</button>";
        var link = box.querySelector("[data-nc-map]");
        if (link) { link.href = "/map/?lat=" + loc.lat.toFixed(3) + "&lng=" + loc.lng.toFixed(3); }
      }).catch(function () {});
    }
    box.addEventListener("click", function (e) {
      if (!e.target.closest("[data-nc-precise]")) { return; }
      PST.geolocate().then(show).catch(function () { note.textContent = "Location is off, so these are nearest to your approximate area."; });
    });
    document.addEventListener("pst:location", function (e) { show(e.detail); });
    var go = function () { PST.bestLoc().then(show); };
    if ("requestIdleCallback" in window) { requestIdleCallback(go, { timeout: 2500 }); } else { setTimeout(go, 600); }
  }
  document.querySelectorAll("[data-nc]").forEach(initCarousel);

  /* ---------------------------------------------------------------- list + map browser (city hubs, ranked guides) */
  function initBrowser(box) {
    var list = box.querySelector("[data-lb-list]"), rows = Array.prototype.slice.call(list.children);
    var count = box.querySelector("[data-lb-count]"), sortSel = box.querySelector("[data-lb-sort]"), none = box.querySelector("[data-lb-none]");
    var openBtn = box.querySelector("[data-lb-open]"), tagBtns = Array.prototype.slice.call(box.querySelectorAll("[data-lb-tag]"));
    var label = (count.textContent.match(/Showing \d+ (.*)$/) || [0, "studios"])[1];
    var points = rows.map(function (r, i) {
      r.setAttribute("data-i", i);
      return { lat: Number(r.getAttribute("data-lat")), lng: Number(r.getAttribute("data-lng")), name: r.getAttribute("data-name"),
        url: r.getAttribute("data-url"), rating: Number(r.getAttribute("data-rating")) || null, reviews: Number(r.getAttribute("data-reviews")),
        hours: r.getAttribute("data-hours"), tz: r.getAttribute("data-tz") || "America/Chicago", i: i };
    });
    var loc = null, ctl = null, visible = points.slice();
    rows.forEach(function (r) {
      var st = PST.openStatus(r.getAttribute("data-hours"), r.getAttribute("data-tz"));
      var pill = r.querySelector(".lb-open");
      r._open = !!(st && st.open);
      if (st && pill) { pill.textContent = st.open ? st.short : "Closed now"; pill.className = "lb-open " + (st.open ? "is-open" : "is-closed"); pill.hidden = false; }
    });
    function apply() {
      var want = tagBtns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).map(function (b) { return b.getAttribute("data-lb-tag"); });
      var onlyOpen = openBtn && openBtn.getAttribute("aria-pressed") === "true";
      var shown = rows.filter(function (r) {
        var tags = " " + r.getAttribute("data-tags") + " ";
        var ok = want.every(function (t) { return tags.indexOf(" " + t + " ") > -1; }) && (!onlyOpen || r._open);
        r.hidden = !ok;
        return ok;
      });
      var how = sortSel.value;
      var key = function (r) {
        if (how === "rating") { return [-Number(r.getAttribute("data-rating")), -Number(r.getAttribute("data-reviews"))]; }
        if (how === "reviews") { return [-Number(r.getAttribute("data-reviews")), 0]; }
        if (how === "distance" && loc) { return [PST.miles(loc.lat, loc.lng, Number(r.getAttribute("data-lat")), Number(r.getAttribute("data-lng"))), 0]; }
        return [Number(r.getAttribute("data-i")), 0];
      };
      rows.slice().sort(function (a, b) { var x = key(a), y = key(b); return (x[0] - y[0]) || (x[1] - y[1]); })
        .forEach(function (r) { list.appendChild(r); });
      count.textContent = "Showing " + shown.length + " " + label;
      none.hidden = shown.length > 0;
      visible = shown.map(function (r) { return points[Number(r.getAttribute("data-i"))]; });
      if (ctl && ctl.setPoints) { ctl.setPoints(visible, true); }
    }
    tagBtns.concat(openBtn ? [openBtn] : []).forEach(function (b) {
      b.addEventListener("click", function () { b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true"); apply(); });
    });
    var reset = box.querySelector("[data-lb-reset]");
    if (reset) { reset.addEventListener("click", function () { tagBtns.concat(openBtn ? [openBtn] : []).forEach(function (b) { b.setAttribute("aria-pressed", "false"); }); apply(); }); }
    sortSel.addEventListener("change", function () {
      if (sortSel.value === "distance" && !loc) {
        PST.geolocate().catch(function () { return PST.ipLoc(); }).then(function (v) { loc = v; apply(); });
        return;
      }
      apply();
    });
    var mapEl = box.querySelector("[data-lb-map]");
    function startMap() {
      if (ctl) { return; }
      ctl = PST.makeMap(mapEl, { points: visible, cluster: visible.length > 60, labelZoom: 11, cooperative: true, padding: 36,
        onPick: function (i) {
          var r = list.querySelector('[data-i="' + i + '"]');
          rows.forEach(function (x) { x.classList.toggle("is-active", x === r); });
        } });
    }
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { startMap(); io.disconnect(); } }, { rootMargin: "300px" });
      io.observe(mapEl);
    } else { startMap(); }
    list.addEventListener("mouseover", function (e) {
      var r = e.target.closest(".lb-row");
      if (r && ctl && ctl.highlight) { ctl.highlight(Number(r.getAttribute("data-i"))); }
    });
  }
  document.querySelectorAll("[data-lb]").forEach(initBrowser);

  /* ---------------------------------------------------------------- studio page mini map */
  document.querySelectorAll("[data-minimap]").forEach(function (el) {
    var pins;
    try { pins = JSON.parse(el.getAttribute("data-minimap")); } catch (e) { return; }
    var start = function () {
      var main = pins[0];
      PST.makeMap(el, { points: pins, cooperative: true, labelZoom: 12, padding: 30, maxZoom: 13, controls: true }).ready.then(function (ctl) {
        if (ctl.kind === "gl") { ctl.map.once("idle", function () { ctl.highlight(0); }); }
        else { ctl.center(main.lat, main.lng, 13); ctl.highlight(0); }
      });
    };
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { start(); io.disconnect(); } }, { rootMargin: "200px" });
      io.observe(el);
    } else { start(); }
  });
})();
