// Studio pages: shows the "Claimed" badge and the owner-supplied profile for claimed listings.
(function () {
  var slot = document.getElementById("owner-profile");
  if (!slot) { return; }
  var path = slot.getAttribute("data-path");
  // Count this page view (the server skips bots, counts one view per visitor per day, and only stores it for listings with a claim request).
  try {
    if (document.visibilityState !== "prerender") {
      fetch("/api/listing-view/", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ path: path }), keepalive: true, credentials: "omit" }).catch(function () {});
    }
  } catch (e) {}
  fetch("/api/listing/?path=" + encodeURIComponent(path), { credentials: "omit" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (data) { if (data && data.claimed) { render(data); } })
    .catch(function () {});

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) { n.className = cls; }
    if (text != null) { n.textContent = text; }
    return n;
  }
  function link(href, label) {
    var a = el("a", "", label);
    a.href = href; a.rel = "nofollow noopener"; a.target = "_blank";
    return a;
  }
  function safeHttp(u) { return /^https?:\/\//i.test(u || "") ? u : ""; }
  function row(dl, k, node) {
    dl.appendChild(el("dt", "", k));
    var dd = el("dd");
    dd.appendChild(typeof node === "string" ? document.createTextNode(node) : node);
    dl.appendChild(dd);
  }

  function render(data) {
    var h1 = document.querySelector(".sp-head h1, .studio-main h1");
    if (h1 && !document.querySelector(".claimed-badge")) {
      var b = el("p", "claimed-badge", "\u2713 Claimed listing");
      b.title = "The studio's owner has claimed and manages this listing.";
      h1.parentNode.insertBefore(b, h1);
      var f = el("p", "claimed-badge featured-badge", "\u2605 Featured listing");
      f.title = "This studio has a Featured listing.";
      b.parentNode.insertBefore(f, h1);
    }
    var p = data.profile;
    if (!p) { return; }
    var sec = el("section", "owner-profile");
    sec.appendChild(el("h2", "", "From the Owner"));
    if (p.photos && p.photos.length) {
      var grid = el("div", "owner-photos");
      p.photos.forEach(function (ph) {
        if (!safeHttp(ph.url)) { return; }
        var a = el("a"); a.href = ph.url; a.target = "_blank"; a.rel = "noopener";
        var img = el("img"); img.src = ph.url; img.loading = "lazy";
        img.alt = ph.alt || "Photo from the studio"; a.appendChild(img); grid.appendChild(a);
      });
      sec.appendChild(grid);
    }
    if (p.description) {
      p.description.split(/\n{2,}/).forEach(function (para) { sec.appendChild(el("p", "", para)); });
    }
    var dl = el("dl", "facts");
    if (p.address) { row(dl, "Address", p.address); }
    if (p.phone) { row(dl, "Phone", link("tel:" + p.phone.replace(/[^0-9+]/g, ""), p.phone)); }
    if (p.email) { row(dl, "Email", link("mailto:" + p.email, p.email)); }
    if (safeHttp(p.website)) { row(dl, "Website", link(p.website, p.website.replace(/^https?:\/\/(www\.)?/i, "").replace(/\/$/, ""))); }
    if (safeHttp(p.bookingUrl)) { row(dl, "Booking", link(p.bookingUrl, "Book online")); }
    if (p.rates) { row(dl, "Rates", el("span", "pre", p.rates)); }
    var social = p.social || {};
    var names = Object.keys(social).filter(function (k) { return safeHttp(social[k]); });
    if (names.length) {
      var span = el("span");
      names.forEach(function (k, i) {
        if (i) { span.appendChild(document.createTextNode(" \u00b7 ")); }
        span.appendChild(link(social[k], k.charAt(0).toUpperCase() + k.slice(1)));
      });
      row(dl, "Social", span);
    }
    if (dl.children.length) { sec.appendChild(dl); }
    if (p.amenities && p.amenities.length) {
      sec.appendChild(el("h3", "", "Amenities"));
      var ul = el("ul", "plain-list");
      p.amenities.forEach(function (a) { ul.appendChild(el("li", "", a)); });
      sec.appendChild(ul);
    }
    var days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    var hrs = p.hours || {};
    if (days.some(function (d) { return hrs[d]; })) {
      sec.appendChild(el("h3", "", "Hours (Owner-Provided)"));
      var hl = el("dl", "facts");
      days.forEach(function (d) { if (hrs[d]) { row(hl, d, hrs[d]); } });
      sec.appendChild(hl);
    }
    slot.appendChild(sec);
  }
})();
