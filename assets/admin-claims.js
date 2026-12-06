// Admin page for paid listing claims. The admin token is kept only in this browser tab (sessionStorage).
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var token = "";
  try { token = sessionStorage.getItem("pst-admin-token") || ""; } catch (e) {}
  function say(m, bad) { $("adm-status").textContent = m; $("adm-status").style.color = bad ? "#b00020" : ""; }
  function call(body) {
    return fetch("/api/claim-admin/", {
      method: "POST", headers: { "Authorization": "Bearer " + token, "Content-Type": "application/json" }, body: JSON.stringify(body)
    }).then(function (r) { return r.json(); });
  }
  function el(tag, text, cls) { var n = document.createElement(tag); if (text != null) { n.textContent = text; } if (cls) { n.className = cls; } return n; }

  $("adm-login").addEventListener("submit", function (e) {
    e.preventDefault(); token = $("adm-token").value.trim();
    call({ action: "list" }).then(function (r) {
      if (!r.ok) { say("Wrong admin token.", true); return; }
      try { sessionStorage.setItem("pst-admin-token", token); } catch (x) {}
      $("adm-token").value = ""; show(); list(r);
    });
  });
  function show() { $("adm-login").hidden = true; $("adm-main").hidden = false; }
  function refresh() { call({ action: "list" }).then(list); }

  function list(r) {
    var box = $("adm-list"); box.textContent = "";
    $("adm-ns").textContent = r.namespace || "";
    if (!r.items || !r.items.length) { box.appendChild(el("p", "No claimed listings yet.")); return; }
    r.items.forEach(function (it) {
      var d = el("div", null, "panel adm-item");
      d.appendChild(el("h3", it.studioName + (it.pending ? " \u2014 changes pending" : "") + (it.status !== "active" ? " (" + it.status + ")" : "")));
      var a = el("a", it.path); a.href = it.path; a.target = "_blank"; d.appendChild(a);
      d.appendChild(el("p", it.ownerName + " \u00b7 " + it.ownerEmail, "note"));
      var actions = el("p");
      var view = el("button", "View submission", "btn btn-small btn-ghost"); view.type = "button";
      view.onclick = function () { call({ action: "get", studioKey: it.studioKey }).then(function (g) { pre.textContent = g.ok ? JSON.stringify({ draft: g.record.draft, live: g.record.approved }, null, 2) : g.error; pre.hidden = false; }); };
      actions.appendChild(view);
      if (it.pending) {
        var ap = el("button", "Approve", "btn btn-small"); ap.type = "button";
        ap.onclick = function () { call({ action: "approve", studioKey: it.studioKey }).then(function (x) { say(x.ok ? "Approved and live." : x.error, !x.ok); refresh(); }); };
        var rj = el("button", "Reject", "btn btn-small btn-ghost"); rj.type = "button";
        rj.onclick = function () { var n = prompt("Note to the owner (optional)") || ""; call({ action: "reject", studioKey: it.studioKey, note: n }).then(function (x) { say(x.ok ? "Rejected." : x.error, !x.ok); refresh(); }); };
        actions.appendChild(ap); actions.appendChild(rj);
      }
      if (it.status === "active") {
        var rv = el("button", "Revoke", "btn btn-small btn-ghost"); rv.type = "button";
        rv.onclick = function () { if (confirm("Revoke the claim, badge and edit link for " + it.studioName + "?")) { call({ action: "revoke", studioKey: it.studioKey }).then(refresh); } };
        actions.appendChild(rv);
      }
      d.appendChild(actions);
      var pre = el("pre", ""); pre.hidden = true; pre.className = "adm-pre"; d.appendChild(pre);
      box.appendChild(d);
    });
  }

  $("adm-issue").addEventListener("submit", function (e) {
    e.preventDefault();
    var f = e.target.elements;
    call({ action: "issue", path: f.path.value.trim(), studioName: f.studioName.value.trim(), ownerName: f.ownerName.value.trim(), ownerEmail: f.ownerEmail.value.trim() })
      .then(function (r) {
        if (!r.ok) { say(r.error || "Failed", true); return; }
        $("adm-link").value = r.editUrl; $("adm-link-wrap").hidden = false;
        say("Edit link created. Send it to the owner only after payment. Creating a new link replaces the old one."); refresh();
      });
  });
  $("adm-copy").addEventListener("click", function () { $("adm-link").select(); document.execCommand("copy"); say("Copied."); });

  if (token) { call({ action: "list" }).then(function (r) { if (r.ok) { show(); list(r); } }); }
})();
