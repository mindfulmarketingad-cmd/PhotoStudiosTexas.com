(function () {
  var app = document.getElementById("hs-app");
  if (!app) return;

  var TOKEN_KEY = "pst-hs-token";
  var EMAIL_KEY = "pst-hs-email";
  var PHOTO_KEY = "pst-hs-photo";
  var DEFAULT_LOOK = "corporate-gray";
  var state = {
    token: localStorage.getItem(TOKEN_KEY) || "",
    email: localStorage.getItem(EMAIL_KEY) || "",
    image: "",
    look: "",
    account: null,
    gallery: [],
    busy: false
  };
  var progressTimer = null;

  function $(id) { return document.getElementById(id); }

  function show(step, move) {
    ["upload", "email", "look", "result", "paywall"].forEach(function (name) {
      var el = $("hs-step-" + name);
      if (el) el.hidden = name !== step;
    });
    var gallery = $("hs-gallery-wrap");
    if (gallery) gallery.hidden = !(state.gallery.length && (step === "look" || step === "result"));
    if (step === "look" && !state.look) pickLook(DEFAULT_LOOK);
    if (move) {
      var current = $("hs-step-" + step);
      var heading = current && (current.querySelector("h2") || current);
      if (heading) {
        heading.setAttribute("tabindex", "-1");
        heading.focus({ preventScroll: true });
      }
      if (current && current.scrollIntoView) current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function setStatus(message, kind) {
    var el = $("hs-status");
    el.textContent = message || "";
    el.className = "pet-status" + (kind ? " is-" + kind : "");
  }

  function balanceText(account) {
    if (!account) return "Your first previews are free.";
    if (account.credits > 0) {
      return account.credits + (account.credits === 1 ? " headshot" : " headshots") + " left. Full resolution, no watermark.";
    }
    if (account.freeRemaining > 0) {
      return account.freeRemaining + (account.freeRemaining === 1 ? " free preview" : " free previews") + " left. Previews are low resolution and watermarked.";
    }
    return "Your free previews are used. Unlock full-resolution headshots to continue.";
  }

  function paintBalance() {
    var text = balanceText(state.account);
    document.querySelectorAll("[data-hs-balance]").forEach(function (el) { el.textContent = text; });
    var who = $("hs-who");
    if (who) who.textContent = state.email ? "Headshots for " + state.email : "";
  }

  function api(path, body) {
    return fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body)
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        data.status = res.status;
        return data;
      });
    });
  }

  function rememberSession(token, email) {
    state.token = token;
    state.email = email;
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(EMAIL_KEY, email);
  }

  function setPhoto(dataUrl) {
    state.image = dataUrl;
    try { sessionStorage.setItem(PHOTO_KEY, dataUrl); } catch (e) { /* quota */ }
    ["hs-preview", "hs-preview-look"].forEach(function (id) {
      var img = $(id);
      if (img) img.src = dataUrl;
    });
  }

  function prepareFile(file) {
    return new Promise(function (resolve, reject) {
      if (!file) { reject(new Error("Choose a photo.")); return; }
      var okType = /^image\/(jpeg|png|webp)$/.test(file.type) || /\.(jpe?g|png|webp)$/i.test(file.name);
      if (!okType) { reject(new Error("Use a JPG, PNG, or WebP photo.")); return; }
      if (file.size > 8 * 1024 * 1024) { reject(new Error("That photo is larger than 8 MB.")); return; }
      var img = new Image();
      var url = URL.createObjectURL(file);
      img.onload = function () {
        var max = 1280;
        var scale = Math.min(1, max / Math.max(img.naturalWidth || 1, img.naturalHeight || 1));
        var canvas = document.createElement("canvas");
        canvas.width = Math.max(1, Math.round(img.naturalWidth * scale));
        canvas.height = Math.max(1, Math.round(img.naturalHeight * scale));
        canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
        URL.revokeObjectURL(url);
        canvas.toBlob(function (blob) {
          if (!blob) { reject(new Error("That photo could not be read.")); return; }
          var reader = new FileReader();
          reader.onload = function () { resolve(String(reader.result)); };
          reader.onerror = function () { reject(new Error("That photo could not be read.")); };
          reader.readAsDataURL(blob);
        }, "image/jpeg", 0.88);
      };
      img.onerror = function () {
        URL.revokeObjectURL(url);
        reject(new Error("That photo could not be read. iPhone HEIC photos need to be saved as JPG first."));
      };
      img.src = url;
    });
  }

  function pickLook(id) {
    var card = app.querySelector('[data-look="' + id + '"]');
    if (!card) return;
    state.look = id;
    app.querySelectorAll("[data-look]").forEach(function (el) {
      el.setAttribute("aria-pressed", el === card ? "true" : "false");
    });
    $("hs-generate").disabled = state.busy;
  }

  function lookName(id) {
    var el = app.querySelector('[data-look="' + id + '"] strong');
    return el ? el.textContent : "Headshot";
  }

  function refreshAccount() {
    if (!state.token) return Promise.resolve(null);
    return api("/api/headshot-account/", { token: state.token }).then(function (data) {
      if (data.ok) {
        state.account = data.account;
        paintBalance();
        return data.account;
      }
      if (data.status === 401) {
        state.token = "";
        localStorage.removeItem(TOKEN_KEY);
        show("email");
      }
      return null;
    }).catch(function () { return null; });
  }

  function afterPhoto() {
    setStatus("");
    if (state.token) {
      show("look", true);
      paintBalance();
      refreshAccount();
    } else {
      show("email", true);
    }
  }

  function onFile(file) {
    setStatus("Reading the photo…");
    prepareFile(file).then(function (dataUrl) {
      setPhoto(dataUrl);
      afterPhoto();
    }).catch(function (error) { setStatus(error.message, "error"); });
  }

  $("hs-file").addEventListener("change", function () {
    if (this.files && this.files[0]) onFile(this.files[0]);
  });

  var drop = $("hs-step-upload");
  ["dragenter", "dragover"].forEach(function (name) {
    drop.addEventListener(name, function (event) { event.preventDefault(); drop.classList.add("is-over"); });
  });
  ["dragleave", "drop"].forEach(function (name) {
    drop.addEventListener(name, function (event) { event.preventDefault(); drop.classList.remove("is-over"); });
  });
  drop.addEventListener("drop", function (event) {
    var file = event.dataTransfer && event.dataTransfer.files && event.dataTransfer.files[0];
    if (file) onFile(file);
  });

  $("hs-email-form").addEventListener("submit", function (event) {
    event.preventDefault();
    if (state.busy) return;
    var email = $("hs-email").value.trim();
    state.busy = true;
    setStatus("Saving your email…");
    api("/api/headshot-lead/", {
      email: email,
      website_url: ($("hs-website") && $("hs-website").value) || ""
    }).then(function (data) {
      state.busy = false;
      if (!data.ok || !data.token) {
        setStatus(data.error || "That email could not be saved.", "error");
        return;
      }
      rememberSession(data.token, email.toLowerCase());
      state.account = data.account || null;
      paintBalance();
      setStatus("");
      show("look", true);
    }).catch(function () {
      state.busy = false;
      setStatus("The email could not be saved. Try again.", "error");
    });
  });

  function startProgress(name) {
    var bar = $("hs-progress");
    var steps = [
      [0, "Sending your photo…"],
      [5, "Creating your " + name + " headshot…"],
      [25, "Still working. Busy times can take up to a minute."],
      [45, "Almost there. Please keep this page open."]
    ];
    var started = Date.now();
    bar.hidden = false;
    function tick() {
      var seconds = (Date.now() - started) / 1000;
      var message = steps[0][1];
      steps.forEach(function (item) { if (seconds >= item[0]) message = item[1]; });
      setStatus(message);
    }
    tick();
    progressTimer = setInterval(tick, 1000);
  }

  function stopProgress() {
    clearInterval(progressTimer);
    progressTimer = null;
    $("hs-progress").hidden = true;
  }

  function showResult(item) {
    $("hs-result-img").src = item.src;
    $("hs-result-img").alt = "Your " + item.name + " professional headshot";
    $("hs-result-before").src = state.image;
    $("hs-result-caption").textContent = item.name;
    var download = $("hs-download");
    download.href = item.src + "&download=1";
    download.textContent = item.watermarked ? "Download preview" : "Download full resolution";
    $("hs-preview-note").hidden = !item.watermarked;
    var unlock = $("hs-unlock-inline");
    if (unlock) unlock.hidden = !item.watermarked;
    show("result", true);
  }

  function addToGallery(item) {
    state.gallery.push(item);
    var li = document.createElement("li");
    var button = document.createElement("button");
    var img = document.createElement("img");
    var label = document.createElement("span");
    button.type = "button";
    button.setAttribute("aria-label", "Open your " + item.name + " headshot");
    img.src = item.src;
    img.alt = "";
    img.width = 96;
    img.height = 96;
    label.textContent = item.name;
    button.appendChild(img);
    button.appendChild(label);
    button.addEventListener("click", function () { showResult(item); });
    li.appendChild(button);
    $("hs-gallery").appendChild(li);
  }

  app.addEventListener("click", function (event) {
    var look = event.target.closest("[data-look]");
    if (look && app.contains(look)) pickLook(look.getAttribute("data-look"));
    var id = event.target.id;
    if (id === "hs-change-email") {
      event.preventDefault();
      state.token = "";
      localStorage.removeItem(TOKEN_KEY);
      show("email", true);
    }
    if (id === "hs-change-photo") {
      event.preventDefault();
      show("upload", true);
    }
    if (id === "hs-another") show("look", true);
    if (id === "hs-start-over") {
      event.preventDefault();
      state.image = "";
      state.look = "";
      state.gallery = [];
      $("hs-gallery").innerHTML = "";
      sessionStorage.removeItem(PHOTO_KEY);
      show("upload", true);
    }
    if (id === "hs-back") {
      event.preventDefault();
      show("look", true);
    }
  });

  $("hs-generate").addEventListener("click", function () {
    if (state.busy) return;
    if (!state.token) { show("email", true); return; }
    if (!state.image) { show("upload", true); setStatus("Upload a photo first.", "error"); return; }
    if (!state.look) { setStatus("Choose a look.", "error"); return; }
    state.busy = true;
    $("hs-generate").disabled = true;
    var chosen = state.look;
    var chosenName = lookName(chosen);
    startProgress(chosenName);
    api("/api/headshot-generate/", { token: state.token, look: chosen, image: state.image }).then(function (data) {
      state.busy = false;
      stopProgress();
      $("hs-generate").disabled = !state.look;
      if (data.account) state.account = data.account;
      paintBalance();
      if (data.status === 402) {
        setStatus("");
        show("paywall", true);
        return;
      }
      if (!data.ok || !data.id) {
        setStatus(data.error || "The headshot did not finish.", "error");
        return;
      }
      var src = "/api/headshot-image/?id=" + encodeURIComponent(data.id) + "&token=" + encodeURIComponent(state.token);
      var item = { src: src, name: chosenName, watermarked: !!data.watermarked };
      setStatus("");
      addToGallery(item);
      showResult(item);
    }).catch(function () {
      state.busy = false;
      stopProgress();
      $("hs-generate").disabled = false;
      setStatus("The headshot did not finish. Try again.", "error");
    });
  });

  function referenceFor(email) {
    var bytes = unescape(encodeURIComponent(email.toLowerCase()));
    var b64 = btoa(bytes).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    var ref = "hs_" + b64;
    return ref.length <= 200 ? ref : "";
  }

  // The Stripe link must carry the email used on this page, so the purchase is credited to it.
  document.addEventListener("click", function (event) {
    var link = event.target.closest("a[data-buy]");
    if (!link) return;
    if (!state.email || !state.token) {
      event.preventDefault();
      show(state.image ? "email" : "upload", true);
      setStatus("Upload a photo and enter your email first. Your headshots are added to that email after you pay.", "error");
      return;
    }
    var url = new URL(link.getAttribute("href"), window.location.href);
    url.searchParams.set("prefilled_email", state.email);
    var ref = referenceFor(state.email);
    if (ref) url.searchParams.set("client_reference_id", ref);
    link.href = url.toString();
  });

  function waitForCredits(tries) {
    refreshAccount().then(function (account) {
      if (account && account.credits > 0) {
        $("hs-paid-copy").textContent = "Your headshots were added: " + account.credits + " ready. Choose a look below and generate.";
        setStatus("Payment confirmed.", "ok");
        return;
      }
      if (tries <= 0) {
        $("hs-paid-copy").textContent = "Your payment was received. Your headshots can take a few minutes to appear. Reload this page shortly. If they are not there within 14 days, contact us and we will fix it or refund you.";
        return;
      }
      setTimeout(function () { waitForCredits(tries - 1); }, 3000);
    });
  }

  var params = new URLSearchParams(window.location.search);
  try { state.image = sessionStorage.getItem(PHOTO_KEY) || ""; } catch (e) { state.image = ""; }
  if (state.image) {
    ["hs-preview", "hs-preview-look"].forEach(function (id) {
      var img = $(id);
      if (img) img.src = state.image;
    });
  }
  if (state.token && state.image) show("look");
  paintBalance();
  if (state.token) refreshAccount();
  if (params.get("paid") === "1" && $("hs-paid")) {
    $("hs-paid").hidden = false;
    if (state.token) {
      $("hs-paid-copy").textContent = "Thanks. We are adding your headshots to your email now…";
      waitForCredits(20);
    } else {
      $("hs-paid-copy").textContent = "Thanks. Upload a photo and enter the email you used on this page to see your headshots.";
    }
  }
})();
