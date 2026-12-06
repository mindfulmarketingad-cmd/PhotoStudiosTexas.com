// Owner edit page. The edit token comes from the link fragment (#k=...) and is sent as a Bearer header.
(function () {
  var form = document.getElementById("edit-form");
  if (!form) { return; }
  var status = document.getElementById("edit-status");
  var DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  var SOCIAL = ["instagram", "facebook", "tiktok", "youtube", "pinterest", "x", "linkedin"];
  var token = (/[#&]k=([^&]+)/.exec(location.hash) || [])[1] || "";
  try { if (token) { sessionStorage.setItem("pst-edit-token", token); } else { token = sessionStorage.getItem("pst-edit-token") || ""; } } catch (e) {}
  var photos = [];
  var prefix = "";

  function say(msg, kind) { status.textContent = msg; status.className = "form-status " + (kind || ""); }
  function api(method, url, body) {
    return fetch(url, {
      method: method,
      headers: { "Authorization": "Bearer " + token, "Content-Type": "application/json" },
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) { return r.json().then(function (j) { j.status = r.status; return j; }); });
  }
  function f(name) { return form.elements[name]; }

  function fill(p) {
    p = p || {};
    ["description", "phone", "email", "website", "bookingUrl", "address", "rates"].forEach(function (k) { f(k).value = p[k] || ""; });
    f("amenities").value = (p.amenities || []).join("\n");
    DAYS.forEach(function (d) { f("hours_" + d).value = (p.hours || {})[d] || ""; });
    SOCIAL.forEach(function (s) { f("social_" + s).value = (p.social || {})[s] || ""; });
    photos = (p.photos || []).slice();
    drawPhotos();
  }

  function collect() {
    var p = { hours: {}, social: {}, photos: photos };
    ["description", "phone", "email", "website", "bookingUrl", "address", "rates", "amenities"].forEach(function (k) { p[k] = f(k).value; });
    DAYS.forEach(function (d) { p.hours[d] = f("hours_" + d).value; });
    SOCIAL.forEach(function (s) { p.social[s] = f("social_" + s).value; });
    return p;
  }

  function drawPhotos() {
    var box = document.getElementById("photo-list");
    box.textContent = "";
    photos.forEach(function (ph, i) {
      var fig = document.createElement("figure");
      var img = document.createElement("img"); img.src = ph.url; img.alt = ph.alt || "";
      var alt = document.createElement("input"); alt.type = "text"; alt.maxLength = 160; alt.placeholder = "Short description (optional)"; alt.value = ph.alt || "";
      alt.addEventListener("input", function () { ph.alt = alt.value; });
      var rm = document.createElement("button"); rm.type = "button"; rm.className = "btn btn-small btn-ghost"; rm.textContent = "Remove";
      rm.addEventListener("click", function () { photos.splice(i, 1); drawPhotos(); });
      fig.appendChild(img); fig.appendChild(alt); fig.appendChild(rm); box.appendChild(fig);
    });
  }

  function loadBlob() {
    if (window.PSTUpload) { return Promise.resolve(); }
    return new Promise(function (resolve, reject) {
      var t = document.createElement("script"); t.src = "/assets/blob-upload.js"; t.onload = resolve;
      t.onerror = function () { reject(new Error("Could not load the uploader.")); }; document.head.appendChild(t);
    });
  }

  document.getElementById("photo-input").addEventListener("change", function (ev) {
    var files = Array.prototype.slice.call(ev.target.files || []);
    ev.target.value = "";
    if (!files.length) { return; }
    if (photos.length + files.length > 12) { say("You can have up to 12 photos.", "error"); return; }
    var bad = files.filter(function (x) { return !/^image\/(jpeg|png|webp)$/.test(x.type) || x.size > 10 * 1024 * 1024; });
    if (bad.length) { say("Photos must be JPG, PNG or WebP and under 10 MB each.", "error"); return; }
    loadBlob().then(function () {
      var chain = Promise.resolve();
      files.forEach(function (file, i) {
        chain = chain.then(function () {
          say("Uploading photo " + (i + 1) + " of " + files.length + "\u2026", "info");
          var safe = file.name.replace(/[^A-Za-z0-9._-]+/g, "_").slice(-80) || "photo.jpg";
          return window.PSTUpload.upload(prefix + safe, file, {
            access: "public", handleUploadUrl: "/api/listing-upload/", clientPayload: token, contentType: file.type
          }).then(function (blob) { photos.push({ url: blob.url, alt: "" }); drawPhotos(); });
        });
      });
      return chain;
    }).then(function () { say("Photos uploaded. Press Save to submit your changes.", "ok"); })
      .catch(function (e) { say("Upload failed: " + ((e && e.message) || e), "error"); });
  });

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var btn = form.querySelector("button[type=submit]"); btn.disabled = true; say("Saving\u2026", "info");
    api("POST", "/api/listing-edit/", { profile: collect() }).then(function (r) {
      btn.disabled = false;
      if (!r.ok) { say(r.error || "Could not save.", "error"); return; }
      say(r.live ? "Saved. Your changes are live." : "Saved. Your changes will appear on your listing after a quick review.", "ok");
      refreshState();
    }).catch(function () { btn.disabled = false; say("Network error. Please try again.", "error"); });
  });

  var stateEl = document.getElementById("edit-state");
  function refreshState() {
    api("GET", "/api/listing-edit/").then(function (r) {
      if (!r.ok) { return; }
      var bits = [];
      if (r.pending) { bits.push("Your latest changes are waiting for review."); }
      else if (r.approvedAt) { bits.push("Your latest changes are live."); }
      if (r.rejectedNote) { bits.push("Review note: " + r.rejectedNote); }
      stateEl.textContent = bits.join(" ");
    });
  }

  if (!token) { document.getElementById("edit-invalid").hidden = false; return; }
  api("GET", "/api/listing-edit/").then(function (r) {
    if (!r.ok) { document.getElementById("edit-invalid").hidden = false; return; }
    prefix = r.uploadPrefix;
    document.getElementById("edit-studio").textContent = r.studioName;
    var v = document.getElementById("edit-view"); v.href = r.path;
    fill(r.draft || r.approved);
    refreshState();
    form.hidden = false;
    document.getElementById("edit-intro").hidden = false;
  }).catch(function () { document.getElementById("edit-invalid").hidden = false; });
})();
