(function () {
  var app = document.getElementById("pet-app");
  if (!app) return;

  var TOKEN_KEY = "pst-pet-token";
  var EMAIL_KEY = "pst-pet-email";
  var PHOTO_KEY = "pst-pet-photo";
  var state = {
    token: localStorage.getItem(TOKEN_KEY) || "",
    email: localStorage.getItem(EMAIL_KEY) || "",
    image: "",
    style: "",
    account: null,
    gallery: [],
    busy: false
  };

  function $(id) { return document.getElementById(id); }

  var DEFAULT_STYLE = "bold-line";
  var progressTimer = null;

  function show(step, move) {
    ["upload", "email", "style", "result", "paywall"].forEach(function (name) {
      var el = $("pet-step-" + name);
      if (el) el.hidden = name !== step;
    });
    var gallery = $("pet-gallery-wrap");
    if (gallery) gallery.hidden = !(state.gallery.length && (step === "style" || step === "result"));
    if (step === "style" && !state.style) pickStyle(DEFAULT_STYLE);
    if (move) {
      var current = $("pet-step-" + step);
      var heading = current && (current.querySelector("h2") || current);
      if (heading) {
        heading.setAttribute("tabindex", "-1");
        heading.focus({ preventScroll: true });
      }
      if (current && current.scrollIntoView) current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function pickStyle(id) {
    var card = app.querySelector('[data-style="' + id + '"]');
    if (!card) return;
    state.style = id;
    app.querySelectorAll("[data-style]").forEach(function (el) {
      el.setAttribute("aria-pressed", el === card ? "true" : "false");
    });
    $("pet-generate").disabled = state.busy;
  }

  function styleName(id) {
    var card = app.querySelector('[data-style="' + id + '"] span');
    return card ? card.textContent : "Portrait";
  }

  function startProgress(name) {
    var bar = $("pet-progress");
    var steps = [
      [0, "Sending your photo…"],
      [5, "Painting your " + name + " portrait…"],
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
    $("pet-progress").hidden = true;
  }

  function showResult(item) {
    $("pet-result-img").src = item.src;
    $("pet-result-img").alt = "Your " + item.name + " pet portrait";
    $("pet-result-before").src = state.image;
    $("pet-result-caption").textContent = item.name;
    var download = $("pet-download");
    download.href = item.src + "&download=1";
    download.textContent = item.watermarked ? "Download watermarked portrait" : "Download full resolution";
    $("pet-watermark-note").hidden = !item.watermarked;
    show("result", true);
  }

  function addToGallery(item) {
    state.gallery.push(item);
    var list = $("pet-gallery");
    var li = document.createElement("li");
    var button = document.createElement("button");
    var img = document.createElement("img");
    button.type = "button";
    button.setAttribute("aria-label", "Open your " + item.name + " portrait");
    img.src = item.src;
    img.alt = "";
    img.width = 96;
    img.height = 96;
    var label = document.createElement("span");
    label.textContent = item.name;
    button.appendChild(img);
    button.appendChild(label);
    button.addEventListener("click", function () { showResult(item); });
    li.appendChild(button);
    list.appendChild(li);
  }

  function setStatus(message, kind) {
    var el = $("pet-status");
    el.textContent = message || "";
    el.className = "pet-status" + (kind ? " is-" + kind : "");
  }

  function balanceText(account) {
    if (!account) return "The first 3 portraits are free.";
    if (account.freeRemaining > 0) {
      return account.freeRemaining === 1
        ? "1 free portrait left. It includes a Photo Studios Texas watermark."
        : account.freeRemaining + " free portraits left. They include a Photo Studios Texas watermark.";
    }
    if (account.credits > 0) {
      return account.credits + (account.credits === 1 ? " credit. " : " credits. ") + "Paid portraits have no watermark.";
    }
    return "The free portraits are used. A credit pack removes the watermark.";
  }

  function paintBalance() {
    var text = balanceText(state.account);
    document.querySelectorAll("[data-pet-balance]").forEach(function (el) { el.textContent = text; });
    var who = $("pet-who");
    if (who) who.textContent = state.email ? "Portraits for " + state.email : "";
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
    try { sessionStorage.setItem(PHOTO_KEY, dataUrl); } catch (e) { /* private mode quota */ }
    ["pet-preview", "pet-preview-style"].forEach(function (id) {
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
        }, "image/jpeg", 0.86);
      };
      img.onerror = function () {
        URL.revokeObjectURL(url);
        reject(new Error("That photo could not be read. iPhone HEIC photos need to be saved as JPG first."));
      };
      img.src = url;
    });
  }

  function afterPhoto() {
    setStatus("");
    if (state.token) {
      show("style", true);
      paintBalance();
      refreshAccount();
    } else {
      show("email", true);
    }
  }

  function refreshAccount() {
    if (!state.token) return Promise.resolve();
    return api("/api/pet-account/", { token: state.token }).then(function (data) {
      if (data.ok) {
        state.account = data.account;
        if (data.account && data.account.email) state.email = data.account.email;
        paintBalance();
      } else if (data.status === 401) {
        state.token = "";
        localStorage.removeItem(TOKEN_KEY);
        show("email");
      }
    });
  }

  function onFile(file) {
    setStatus("Reading the photo…");
    prepareFile(file).then(function (dataUrl) {
      setPhoto(dataUrl);
      afterPhoto();
    }).catch(function (error) {
      setStatus(error.message, "error");
    });
  }

  $("pet-file").addEventListener("change", function () {
    if (this.files && this.files[0]) onFile(this.files[0]);
  });

  var drop = $("pet-step-upload");
  ["dragenter", "dragover"].forEach(function (name) {
    drop.addEventListener(name, function (event) {
      event.preventDefault();
      drop.classList.add("is-over");
    });
  });
  ["dragleave", "drop"].forEach(function (name) {
    drop.addEventListener(name, function (event) {
      event.preventDefault();
      drop.classList.remove("is-over");
    });
  });
  drop.addEventListener("drop", function (event) {
    var file = event.dataTransfer && event.dataTransfer.files && event.dataTransfer.files[0];
    if (file) onFile(file);
  });

  $("pet-email-form").addEventListener("submit", function (event) {
    event.preventDefault();
    if (state.busy) return;
    var email = $("pet-email").value.trim();
    state.busy = true;
    setStatus("Saving your email…");
    api("/api/pet-lead/", {
      email: email,
      website_url: ($("pet-website") && $("pet-website").value) || ""
    }).then(function (data) {
      state.busy = false;
      if (!data.ok || !data.token) {
        setStatus(data.error || "That email could not be saved.", "error");
        return;
      }
      rememberSession(data.token, email);
      state.account = data.account || null;
      paintBalance();
      setStatus("");
      show("style", true);
    }).catch(function () {
      state.busy = false;
      setStatus("The email could not be saved. Try again.", "error");
    });
  });

  app.addEventListener("click", function (event) {
    var cat = event.target.closest("[data-cat]");
    if (cat && app.contains(cat)) {
      app.querySelectorAll("[data-cat]").forEach(function (el) {
        el.setAttribute("aria-pressed", el === cat ? "true" : "false");
      });
      app.querySelectorAll("[data-style]").forEach(function (card) {
        card.hidden = card.getAttribute("data-cats").split(/\s+/).indexOf(cat.getAttribute("data-cat")) === -1;
      });
    }
    var style = event.target.closest("[data-style]");
    if (style && app.contains(style)) {
      pickStyle(style.getAttribute("data-style"));
    }
    if (event.target.id === "pet-change-email" || event.target.id === "pet-change-email-2") {
      event.preventDefault();
      state.token = "";
      localStorage.removeItem(TOKEN_KEY);
      show("email");
    }
    if (event.target.id === "pet-change-photo" || event.target.id === "pet-another") {
      event.preventDefault();
      if (event.target.id === "pet-another") show("style", true);
      else show(state.image ? "style" : "upload", true);
    }
    if (event.target.id === "pet-start-over") {
      event.preventDefault();
      state.image = "";
      state.style = "";
      state.gallery = [];
      $("pet-gallery").innerHTML = "";
      sessionStorage.removeItem(PHOTO_KEY);
      show("upload", true);
    }
    if (event.target.id === "pet-back") {
      event.preventDefault();
      show("style");
    }
  });

  $("pet-generate").addEventListener("click", function () {
    if (state.busy) return;
    if (!state.token) { show("email"); return; }
    if (!state.image) { show("upload"); setStatus("Upload a photo first.", "error"); return; }
    if (!state.style) { setStatus("Choose a style.", "error"); return; }
    state.busy = true;
    $("pet-generate").disabled = true;
    var chosen = state.style;
    var chosenName = styleName(chosen);
    startProgress(chosenName);
    api("/api/pet-generate/", { token: state.token, style: chosen, image: state.image }).then(function (data) {
      state.busy = false;
      stopProgress();
      $("pet-generate").disabled = !state.style;
      if (data.account) state.account = data.account;
      paintBalance();
      if (data.status === 402) {
        setStatus("");
        show("paywall");
        return;
      }
      if (!data.ok || !data.id) {
        setStatus(data.error || "The portrait did not finish.", "error");
        return;
      }
      var src = "/api/pet-image/?id=" + encodeURIComponent(data.id) + "&token=" + encodeURIComponent(state.token);
      var item = { src: src, name: chosenName, watermarked: !!data.watermarked };
      setStatus("");
      addToGallery(item);
      showResult(item);
    }).catch(function () {
      state.busy = false;
      stopProgress();
      $("pet-generate").disabled = false;
      setStatus("The portrait did not finish. Try again.", "error");
    });
  });

  document.addEventListener("click", function (event) {
    var link = event.target.closest("a[data-pack]");
    if (!link || !state.email) return;
    var url = new URL(link.getAttribute("href"), window.location.href);
    url.searchParams.set("prefilled_email", state.email);
    link.href = url.toString();
  });

  var params = new URLSearchParams(window.location.search);
  var paidPack = params.get("paid");
  var paidNames = {
    starter: "Starter pack ($12 for 150 credits)",
    standard: "Standard pack ($25 for 350 credits)"
  };
  if (paidNames[paidPack] && params.get("session_id")) {
    var paidBox = $("pet-paid");
    if (paidBox) {
      paidBox.hidden = false;
      $("pet-paid-copy").textContent = "Your " + paidNames[paidPack] + " payment was received. Credits will be applied to your email shortly. This page cannot add them automatically.";
    }
    setStatus("Payment received. Credits will be applied shortly.", "ok");
  }
  try { state.image = sessionStorage.getItem(PHOTO_KEY) || ""; } catch (e) { state.image = ""; }
  if (state.image) {
    ["pet-preview", "pet-preview-style"].forEach(function (id) {
      var img = $(id);
      if (img) img.src = state.image;
    });
  }
  if (state.token && state.image) show("style");
  paintBalance();
  if (state.token) refreshAccount();
})();
