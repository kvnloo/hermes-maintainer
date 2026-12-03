/* Hermes network page. Renders network.json (built from the GitHub API at Pages build time). */
(() => {
  const SRC = document.body.dataset.networkSrc || "/network.json";
  const $ = (id) => document.getElementById(id);

  function el(tag, attrs, ...kids) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") node.className = v;
      else if (k === "text") node.textContent = v;
      else node.setAttribute(k, v === true ? "" : String(v));
    }
    for (const kid of kids.flat()) {
      if (kid === null || kid === undefined || kid === false) continue;
      node.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
    return node;
  }

  function ago(iso) {
    const ms = Date.now() - Date.parse(iso);
    if (!Number.isFinite(ms)) return "";
    const d = Math.floor(ms / 86400000);
    if (d < 1) return "today";
    if (d === 1) return "1 day ago";
    if (d < 60) return d + " days ago";
    return Math.floor(d / 30) + " months ago";
  }

  function fmt(n) {
    return Number(n).toLocaleString("en-US");
  }

  function link(href, text, cls) {
    return el("a", { href, class: cls, target: "_blank", rel: "noopener noreferrer", text });
  }

  function repoStrip(repos) {
    return repos.map((r) => {
      const short = r.full_name.split("/")[1];
      return el(
        "a",
        { class: "repo" + (r.group === "core" ? " core" : ""), href: r.url, target: "_blank", rel: "noopener noreferrer" },
        el("div", { class: "name", text: short }),
        el("div", { class: "desc", text: r.description || r.relation }),
        el("div", { class: "counts" },
          el("span", {}, el("b", { text: fmt(r.open_issues) }), r.open_issues === 1 ? " issue" : " issues"),
          el("span", {}, el("b", { text: fmt(r.open_prs) }), " PRs"),
          el("span", {}, "★ ", el("b", { text: fmt(r.stars) })))
      );
    });
  }

  function threadItem(t) {
    const num = t.ref.split("#")[1];
    const repo = t.ref.split("#")[0].split("/")[1];
    const label = (repo === "hermes-agent" ? "#" : repo + "#") + num;
    const kind = t.kind === "pr" ? (t.draft ? "draft PR" : "PR") : "issue";
    const meta = el("div", { class: "t-meta" },
      el("span", {}, el("span", { class: "dot " + t.state }), t.state),
      el("span", { text: kind }),
      t.author ? el("span", { text: "by " + t.author }) : null,
      el("span", { text: t.comments + (t.comments === 1 ? " comment" : " comments") }),
      el("span", { text: "active " + ago(t.last_activity) }));
    const linked = t.linked && t.linked.length
      ? el("ul", { class: "linked" },
          t.linked.map((l) => el("li", {},
            l.relation + " ",
            link(l.url, l.ref.replace("NousResearch/hermes-agent", "") || l.ref, ""),
            " (" + l.state + ")")),
          t.linked_total > t.linked.length ? el("li", { text: "+" + (t.linked_total - t.linked.length) + " more" }) : null)
      : null;
    return el("div", { class: "thread" },
      link(t.url, label + " " + t.title, "t-title"), meta, linked);
  }

  function person(p) {
    const a = link("https://github.com/" + encodeURIComponent(p.login), p.login, "person " + p.role);
    a.append(el("small", { text: p.role }));
    if (p.on && p.on.length) a.title = "on " + p.on.join(", ") + (p.note ? " · " + p.note : "");
    else if (p.note) a.title = p.note;
    return a;
  }

  function card(p) {
    const s = p.summary;
    const chips = [
      s.open ? el("span", { class: "chip open", text: s.open + " open" }) : null,
      s.merged ? el("span", { class: "chip merged", text: s.merged + " merged" }) : null,
      s.closed ? el("span", { class: "chip closed", text: s.closed + " closed" }) : null,
      el("span", { class: "chip", text: s.issues + (s.issues === 1 ? " issue" : " issues") + " · " + s.prs + (s.prs === 1 ? " PR" : " PRs") }),
      el("span", { class: "chip", text: "active " + ago(s.last_activity) }),
    ];
    const details = el("details", { class: "threads" },
      el("summary", {}, el("span", { text: "Threads (" + s.total + ")" })),
      p.threads.map(threadItem));
    return el("article", { class: "card", id: "pattern-" + p.id, "data-pattern": p.id },
      el("div", { class: "card-top" },
        el("div", { class: "num", text: p.id }),
        el("h3", {}, el("a", { href: "?pattern=" + p.id, "data-deep": p.id, text: p.title }))),
      el("p", { class: "why", text: p.why }),
      p.share
        ? el("div", { class: "share" },
            el("div", { class: "big", text: p.share }),
            p.share_note ? el("div", { class: "meta", text: p.share_note }) : null)
        : null,
      p.status ? el("div", { class: "status-line", text: "Status: " + p.status }) : null,
      el("div", { class: "chips" }, chips),
      el("div", { class: "people-label", text: "People" }),
      el("div", { class: "people" }, p.people.map(person)),
      details);
  }

  function focusPattern(id, push) {
    document.querySelectorAll(".card.is-target").forEach((c) => c.classList.remove("is-target"));
    const target = id ? $("pattern-" + id) : null;
    if (!target) return;
    target.classList.add("is-target");
    target.querySelector("details.threads").open = true;
    target.scrollIntoView({ block: "start" });
    if (push) {
      const url = new URL(location.href);
      url.searchParams.set("pattern", id);
      history.replaceState(null, "", url);
    }
  }

  function render(data) {
    $("status").hidden = true;
    $("measured").textContent = data.measured_by || "";
    $("repo-count").textContent = data.repos.length + " repos";
    $("repo-strip").replaceChildren(...repoStrip(data.repos));
    $("repos-section").hidden = false;
    $("pattern-count").textContent = data.patterns.length + " patterns · " + data.totals.threads + " threads";
    $("patterns").replaceChildren(...data.patterns.map(card));
    $("patterns-section").hidden = false;
    $("generated").textContent = "Read from GitHub at build time: " + data.generated_at.replace("T", " ").replace("Z", " UTC");
    document.querySelectorAll("[data-deep]").forEach((a) =>
      a.addEventListener("click", (ev) => {
        ev.preventDefault();
        focusPattern(a.dataset.deep, true);
      }));
    const wanted = new URLSearchParams(location.search).get("pattern");
    if (wanted) focusPattern(wanted, false);
  }

  function fail(message) {
    const s = $("status");
    s.hidden = false;
    s.textContent = message;
  }

  fetch(SRC, { cache: "no-cache" })
    .then((r) => {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    })
    .then(render)
    .catch((err) =>
      fail("Network data is not available here (" + err.message + "). The published site builds it from the GitHub API."));
})();
