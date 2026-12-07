// Claim page: step 1 (free claim form) -> step 2 (optional Featured upgrade or "No thanks").
(function () {
  var root = document.getElementById("claim-flow");
  var form = document.getElementById("claim-flow-form");
  if (!root || !form) { return; }
  var q = new URLSearchParams(window.location.search);
  if (q.get("type") === "removal") {
    root.hidden = true;
    var other = document.getElementById("claim-other");
    if (other && other.scrollIntoView) { other.scrollIntoView(); }
    return;
  }
  var status = form.querySelector(".form-status");
  var button = form.querySelector('button[type="submit"]');
  var payLink = root.getAttribute("data-pay-link") || "";

  if (q.get("studio")) { form.elements.studioName.value = q.get("studio"); }
  var pre = q.get("url") || "";
  if (/^\/tx\/[a-z0-9-]+\/[a-z0-9-]+\/?$/.test(pre)) { form.elements.listingUrl.value = window.location.origin + pre; }

  function say(msg, bad) { status.textContent = msg; status.className = "form-status" + (bad ? " is-error" : ""); }
  function pathOf(v) {
    var m = /\/tx\/([a-z0-9-]+)\/([a-z0-9-]+)\/?(?:[?#].*)?$/i.exec(String(v || "").trim());
    return m ? "/tx/" + m[1].toLowerCase() + "/" + m[2].toLowerCase() + "/" : "";
  }
  function upgradeHref(email, path) {
    try {
      var u = new URL(payLink);
      if (email) { u.searchParams.set("prefilled_email", email); }
      var m = /^\/tx\/([a-z0-9-]+)\/([a-z0-9-]+)\/$/.exec(path || "");
      if (m) { u.searchParams.set("client_reference_id", (m[1] + "--" + m[2]).slice(0, 190)); }
      return u.toString();
    } catch (e) { return payLink; }
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var path = pathOf(form.elements.listingUrl.value);
    if (!path) { say("Paste the address of your studio's page on this site (it contains /tx/city/studio/). You can find it from the Cities page.", true); return; }
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var data = {
      path: path,
      studioName: form.elements.studioName.value,
      ownerName: form.elements.ownerName.value,
      email: form.elements.email.value,
      phone: form.elements.phone.value,
      role: form.elements.role.value,
      confirm: form.elements.confirm.checked,
      website_url: form.elements.website_url.value
    };
    button.disabled = true;
    say("Sending...", false);
    fetch("/api/claim-request/", {
      method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data)
    }).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok && j.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok) { say((res.j && res.j.error) || "We could not send that. Please try again.", true); button.disabled = false; return; }
        document.getElementById("claim-step-1").hidden = true;
        var step2 = document.getElementById("claim-step-2");
        Array.prototype.forEach.call(step2.querySelectorAll(".cf-email"), function (n) { n.textContent = data.email; });
        var up = document.getElementById("claim-upgrade");
        up.href = res.j.upgradeUrl || upgradeHref(data.email, path);
        if (res.j.paid) { document.getElementById("claim-upsell").hidden = true; document.getElementById("claim-step-3").hidden = false; }
        step2.hidden = false;
        if (step2.scrollIntoView) { step2.scrollIntoView({ block: "start" }); }
      })
      .catch(function () { say("We could not send that. Please check your connection and try again.", true); button.disabled = false; });
  });

  var skip = document.getElementById("claim-skip");
  if (skip) {
    skip.addEventListener("click", function () {
      document.getElementById("claim-upsell").hidden = true;
      document.getElementById("claim-step-3").hidden = false;
    });
  }
})();
