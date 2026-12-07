// Homepage featured-listing slider. The static build embeds a quality pool;
// this shuffles it on each page load and prefers paid/claimed listings when
// /api/hero-listings returns any, so a static/ISR page still rotates.
(function () {
  var root = document.getElementById("hero-feature");
  if (!root) return;

  var SLIDE_COUNT = 5;
  var INTERVAL = 5000;
  var SWIPE = 40;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var dataEl = document.getElementById("hero-feature-data");
  var pool = [];
  try {
    pool = JSON.parse((dataEl && dataEl.textContent) || "[]") || [];
  } catch (err) {
    pool = [];
  }

  var index = 0;
  var timer = 0;
  var slides = [];
  var dots = [];
  var touchStartX = 0;
  var touchStartY = 0;
  var swiping = false;
  var wired = false;

  function shuffle(list) {
    var arr = list.slice();
    for (var i = arr.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = arr[i];
      arr[i] = arr[j];
      arr[j] = tmp;
    }
    return arr;
  }

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function usable(item) {
    return item && item.path && item.name && item.photo;
  }

  function unique(items) {
    var seen = Object.create(null);
    var out = [];
    for (var i = 0; i < items.length; i++) {
      var item = items[i];
      if (!usable(item) || seen[item.path]) continue;
      seen[item.path] = true;
      out.push(item);
    }
    return out;
  }

  function mergeClaimed(claimed) {
    var byPath = Object.create(null);
    pool.forEach(function (item) { byPath[item.path] = item; });
    return (claimed || []).map(function (item) {
      var base = byPath[item.path] || {};
      var photo = item.photo || base.photo;
      if (!photo) return null;
      return {
        path: item.path || base.path,
        name: item.name || base.name,
        city: item.city || base.city || "",
        photo: photo,
        rating: base.rating != null ? base.rating : item.rating,
        reviews: base.reviews != null ? base.reviews : item.reviews,
        claimed: true,
        priority: !!(item.priority || item.featured)
      };
    }).filter(usable);
  }

  function pick(claimed) {
    var claimedFirst = unique(shuffle(mergeClaimed(claimed)));
    // Prefer any future "featured" flag from the claims API, then the rest of the claimed list.
    claimedFirst.sort(function (a, b) {
      return Number(!!b.priority) - Number(!!a.priority);
    });
    var rest = unique(shuffle(pool));
    var have = Object.create(null);
    var cities = Object.create(null);
    var picked = [];
    function add(item) {
      if (!item || have[item.path] || picked.length >= SLIDE_COUNT) return;
      have[item.path] = true;
      if (item.city) cities[item.city] = true;
      picked.push(item);
    }
    claimedFirst.forEach(add);
    var overflow = [];
    rest.forEach(function (item) {
      if (have[item.path]) return;
      if (item.city && cities[item.city]) overflow.push(item);
      else add(item);
    });
    overflow.forEach(add);
    return picked;
  }

  function slideHtml(item, i, total) {
    var first = i === 0;
    var hidden = first ? "" : " aria-hidden=\"true\" inert";
    var current = first ? " is-active" : "";
    var loading = first ? "fetchpriority=\"high\"" : "loading=\"lazy\"";
    var rating = "";
    if (item.rating != null && item.rating !== "") {
      var reviews = Number(item.reviews) || 0;
      var tail = "";
      if (reviews) {
        tail = "<span class=\"hero-feature-reviews\"> (" + reviews + " review" + (reviews === 1 ? "" : "s") + ")</span>";
      }
      rating = "<p class=\"hero-feature-rating\"><span aria-hidden=\"true\">★</span> " + Number(item.rating).toFixed(1) + tail + "</p>";
    }
    var city = item.city ? "<p class=\"hero-feature-city\">" + escapeHtml(item.city) + ", TX</p>" : "";
    var alt = escapeHtml(item.name + (item.city ? " in " + item.city + ", Texas" : ""));
    return (
      "<article class=\"hero-feature-slide" + current + "\" role=\"group\" aria-roledescription=\"slide\" aria-label=\"" + (i + 1) + " of " + total + "\"" + hidden + ">" +
        "<a class=\"hero-feature-media\" href=\"" + escapeHtml(item.path) + "\">" +
          "<img src=\"" + escapeHtml(item.photo) + "\" alt=\"" + alt + "\" width=\"800\" height=\"500\" " + loading + " decoding=\"async\" referrerpolicy=\"no-referrer\">" +
        "</a>" +
        "<div class=\"hero-feature-caption\">" +
          "<p class=\"hero-feature-label\">Featured</p>" +
          "<p class=\"hero-feature-name\">" + escapeHtml(item.name) + "</p>" +
          city +
          rating +
          "<a class=\"hero-feature-link\" href=\"" + escapeHtml(item.path) + "\">View studio <span aria-hidden=\"true\">→</span></a>" +
        "</div>" +
      "</article>"
    );
  }

  function dotsHtml(total) {
    var html = "";
    for (var i = 0; i < total; i++) {
      html += "<button type=\"button\" data-hero-feature-dot=\"" + i + "\" aria-label=\"Featured studio " + (i + 1) + "\"" + (i === 0 ? " aria-current=\"true\"" : "") + "></button>";
    }
    return html;
  }

  function show(next) {
    if (!slides.length) return;
    index = (next + slides.length) % slides.length;
    slides.forEach(function (slide, i) {
      var on = i === index;
      slide.classList.toggle("is-active", on);
      slide.setAttribute("aria-hidden", on ? "false" : "true");
      if (on) slide.removeAttribute("inert");
      else slide.setAttribute("inert", "");
    });
    dots.forEach(function (dot, i) {
      if (i === index) dot.setAttribute("aria-current", "true");
      else dot.removeAttribute("aria-current");
    });
  }

  function stop() {
    if (timer) window.clearInterval(timer);
    timer = 0;
  }

  function start() {
    if (reduce || timer || slides.length < 2) return;
    timer = window.setInterval(function () { show(index + 1); }, INTERVAL);
  }

  function collect() {
    slides = Array.prototype.slice.call(root.querySelectorAll(".hero-feature-slide"));
    dots = Array.prototype.slice.call(root.querySelectorAll("[data-hero-feature-dot]"));
  }

  function render(items) {
    if (!items.length) return;
    var viewport = root.querySelector(".hero-feature-viewport");
    var dotsWrap = root.querySelector(".hero-feature-dots");
    if (!viewport) return;
    viewport.innerHTML = items.map(function (item, i) { return slideHtml(item, i, items.length); }).join("");
    if (dotsWrap) dotsWrap.innerHTML = dotsHtml(items.length);
    collect();
    index = 0;
  }

  function wire() {
    if (wired) return;
    wired = true;
    var prev = root.querySelector("[data-hero-feature-prev]");
    var next = root.querySelector("[data-hero-feature-next]");
    if (prev) prev.addEventListener("click", function () { show(index - 1); stop(); start(); });
    if (next) next.addEventListener("click", function () { show(index + 1); stop(); start(); });
    root.addEventListener("click", function (event) {
      var dot = event.target.closest("[data-hero-feature-dot]");
      if (!dot || !root.contains(dot)) return;
      show(Number(dot.getAttribute("data-hero-feature-dot")) || 0);
      stop();
      start();
    });
    root.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft") { show(index - 1); stop(); start(); }
      if (event.key === "ArrowRight") { show(index + 1); stop(); start(); }
    });
    root.addEventListener("mouseenter", stop);
    root.addEventListener("mouseleave", start);
    root.addEventListener("focusin", stop);
    root.addEventListener("focusout", function (event) {
      if (!root.contains(event.relatedTarget)) start();
    });
    root.addEventListener("touchstart", function (event) {
      if (!event.changedTouches || !event.changedTouches.length) return;
      touchStartX = event.changedTouches[0].clientX;
      touchStartY = event.changedTouches[0].clientY;
      swiping = false;
    }, { passive: true });
    root.addEventListener("touchmove", function (event) {
      if (!event.changedTouches || !event.changedTouches.length) return;
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 8) swiping = true;
    }, { passive: true });
    root.addEventListener("touchend", function (event) {
      if (!event.changedTouches || !event.changedTouches.length) return;
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      if (Math.abs(dx) >= SWIPE && Math.abs(dx) > Math.abs(dy)) {
        show(index + (dx < 0 ? 1 : -1));
        stop();
        start();
      }
    }, { passive: true });
    root.addEventListener("click", function (event) {
      if (!swiping) return;
      var link = event.target.closest("a");
      if (link && root.contains(link)) event.preventDefault();
      swiping = false;
    }, true);
  }

  function mount(claimed) {
    var items = pick(claimed);
    if (items.length) render(items);
    else collect();
    wire();
    show(0);
    start();
  }

  function loadClaimed() {
    return fetch("/api/hero-listings", { headers: { Accept: "application/json" } })
      .then(function (res) { return res.ok ? res.json() : { claimed: [] }; })
      .then(function (data) {
        var claimed = (data && data.claimed) || [];
        return claimed.map(function (item) {
          if (item && (item.featured === true || item.priority === true)) item.priority = true;
          return item;
        });
      })
      .catch(function () { return []; });
  }

  mount([]);
  loadClaimed().then(function (claimed) {
    if (!claimed.length) return;
    stop();
    mount(claimed);
  });
})();
