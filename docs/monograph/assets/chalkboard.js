(function () {
  "use strict";

  /* ---------------- 1. Full-Book Instant Search ---------------- */
  var searchInput = document.getElementById("bookSearchInput");
  var searchDrop = document.getElementById("bookSearchResults");
  var SEARCH_INDEX = window.MONOGRAPH_SEARCH_INDEX || [];

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  if (searchInput && searchDrop) {
    searchInput.addEventListener("input", function () {
      var q = searchInput.value.trim().toLowerCase();
      if (!q) {
        searchDrop.classList.remove("open");
        searchDrop.innerHTML = "";
        return;
      }
      var hits = [];
      for (var i = 0; i < SEARCH_INDEX.length; i++) {
        var it = SEARCH_INDEX[i];
        var hay = (it.title + " " + it.sub + " " + it.keywords).toLowerCase();
        var pos = hay.indexOf(q);
        if (pos !== -1) {
          hits.push({ item: it, score: it.title.toLowerCase().indexOf(q) !== -1 ? 0 : 1 });
        }
      }
      hits.sort(function (a, b) { return a.score - b.score; });
      hits = hits.slice(0, 14);
      if (!hits.length) {
        searchDrop.innerHTML = '<div class="sr-item"><strong>未找到匹配项</strong><small>尝试检索：本体论、108格、Waydroid、WMS、PMS、Plate 04、A01</small></div>';
      } else {
        searchDrop.innerHTML = hits.map(function (h) {
          var it = h.item;
          return '<a class="sr-item" href="' + escapeHtml(it.href) + '">' +
            '<strong>' + escapeHtml(it.title) + '</strong>' +
            '<small>' + escapeHtml(it.sub) + '</small></a>';
        }).join("");
      }
      searchDrop.classList.add("open");
    });
    document.addEventListener("click", function (ev) {
      if (!searchDrop.contains(ev.target) && ev.target !== searchInput) {
        searchDrop.classList.remove("open");
      }
    });
  }

  /* ---------------- 2. 3D Chalkboard Lightbox (with Keyboard Nav) ---------------- */
  var lb = document.getElementById("plateLightbox");
  var lbImg = document.getElementById("lbImg");
  var lbTitle = document.getElementById("lbTitle");
  var lbCap = document.getElementById("lbCap");
  var lbCards = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox-src]"));
  var lbIdx = -1;

  function openLightbox(idx) {
    if (!lb || idx < 0 || idx >= lbCards.length) return;
    lbIdx = idx;
    var el = lbCards[idx];
    lbImg.src = el.getAttribute("data-lightbox-src");
    lbImg.alt = el.getAttribute("data-lightbox-title") || "";
    lbTitle.textContent = el.getAttribute("data-lightbox-title") || "";
    lbCap.textContent = el.getAttribute("data-lightbox-cap") || "";
    lb.classList.add("open");
  }
  function closeLightbox() {
    if (lb) lb.classList.remove("open");
  }
  lbCards.forEach(function (el, idx) {
    el.addEventListener("click", function () { openLightbox(idx); });
  });
  var lbClose = document.getElementById("lbCloseBtn");
  var lbPrev = document.getElementById("lbPrevBtn");
  var lbNext = document.getElementById("lbNextBtn");
  if (lbClose) lbClose.addEventListener("click", closeLightbox);
  if (lbPrev) lbPrev.addEventListener("click", function () { openLightbox((lbIdx + lbCards.length - 1) % lbCards.length); });
  if (lbNext) lbNext.addEventListener("click", function () { openLightbox((lbIdx + 1) % lbCards.length); });
  if (lb) {
    lb.addEventListener("click", function (ev) { if (ev.target === lb) closeLightbox(); });
    document.addEventListener("keydown", function (ev) {
      if (!lb.classList.contains("open")) return;
      if (ev.key === "Escape") closeLightbox();
      if (ev.key === "ArrowLeft") openLightbox((lbIdx + lbCards.length - 1) % lbCards.length);
      if (ev.key === "ArrowRight") openLightbox((lbIdx + 1) % lbCards.length);
    });
  }

  /* ---------------- 3. Gallery Volume Filters ---------------- */
  var filterBtns = document.querySelectorAll("[data-gal-filter]");
  if (filterBtns.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-gal-filter");
        filterBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
        document.querySelectorAll("[data-plate-vol]").forEach(function (card) {
          var v = card.getAttribute("data-plate-vol");
          card.style.display = (f === "ALL" || v === f) ? "" : "none";
        });
      });
    });
  }

  /* ---------------- 4. Offline Zero-Dependency 3D Chalkboard Mermaid SVG Renderer ---------------- */
  function svgEsc(t) {
    return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function wrapLines(label, maxChars) {
    var clean = String(label || "").replace(/<br\s*\/?>/gi, "\n").replace(/"/g, "").trim();
    var rawLines = clean.split(/\n/);
    var out = [];
    rawLines.forEach(function (rl) {
      var cur = "";
      for (var i = 0; i < rl.length; i++) {
        cur += rl[i];
        if (cur.length >= maxChars) {
          out.push(cur);
          cur = "";
        }
      }
      if (cur) out.push(cur);
    });
    return out.slice(0, 4);
  }

  function parseMermaidFlow(src) {
    var lines = src.split(/\r?\n/);
    var dir = "LR";
    var nodes = {};
    var nodeOrder = [];
    var edges = [];

    function addNode(id, lbl) {
      id = id.trim();
      if (!id) return;
      if (!nodes[id]) {
        nodes[id] = { id: id, label: lbl ? lbl.trim() : id };
        nodeOrder.push(id);
      } else if (lbl && nodes[id].label === id) {
        nodes[id].label = lbl.trim();
      }
    }

    function parseEndpoint(raw) {
      raw = raw.trim();
      var m = raw.match(/^([A-Za-z0-9_.-]+)\s*(?:\[\s*"?([^"\]]+)"?\s*\]|\(\s*"?([^"\)]+)"?\s*\)|\{\s*"?([^"\}]+)"?\s*\})?/);
      if (!m) return null;
      var id = m[1];
      var lbl = m[2] || m[3] || m[4] || id;
      addNode(id, lbl);
      return id;
    }

    lines.forEach(function (ln) {
      var s = ln.trim();
      if (!s || s.indexOf("%%") === 0) return;
      var hm = s.match(/^(?:flowchart|graph)\s+(LR|RL|TD|TB|BT)/i);
      if (hm) { dir = hm[1].toUpperCase(); return; }
      if (/^(?:subgraph|end|style|classDef|class|linkStyle)\b/i.test(s)) return;
      // Match edge: A -->|label| B  or A --> B or A -.-> B
      var em = s.match(/^(.+?)\s*(?:--+>|-\.+->|==+>|---)\s*(?:\|([^|]+)\|)?\s*(.+)$/);
      if (em) {
        var u = parseEndpoint(em[1]);
        var v = parseEndpoint(em[3]);
        if (u && v) edges.push({ from: u, to: v, label: (em[2] || "").replace(/"/g, "").trim() });
        return;
      }
      // Standalone node declaration
      parseEndpoint(s);
    });
    return { dir: dir, nodes: nodes, order: nodeOrder, edges: edges };
  }

  function renderFlowSvg(parsed, uid) {
    var order = parsed.order;
    var edges = parsed.edges;
    if (!order.length) return null;

    // Assign topological layers via BFS relaxation
    var layer = {};
    var indeg = {};
    order.forEach(function (id) { layer[id] = 0; indeg[id] = 0; });
    edges.forEach(function (e) { indeg[e.to] = (indeg[e.to] || 0) + 1; });
    for (var pass = 0; pass < order.length; pass++) {
      edges.forEach(function (e) {
        if (layer[e.to] <= layer[e.from] && e.from !== e.to) {
          layer[e.to] = Math.min(layer[e.from] + 1, 6);
        }
      });
    }
    var groups = {};
    var maxLayer = 0;
    order.forEach(function (id) {
      var l = layer[id];
      if (l > maxLayer) maxLayer = l;
      if (!groups[l]) groups[l] = [];
      groups[l].push(id);
    });

    var horizontal = (parsed.dir === "LR" || parsed.dir === "RL");
    var boxW = 196;
    var boxH = 66;
    var gapX = horizontal ? 76 : 36;
    var gapY = horizontal ? 34 : 68;
    var pad = 34;

    var maxPerLayer = 1;
    Object.keys(groups).forEach(function (k) {
      if (groups[k].length > maxPerLayer) maxPerLayer = groups[k].length;
    });

    var width = horizontal
      ? pad * 2 + (maxLayer + 1) * boxW + maxLayer * gapX
      : Math.max(760, pad * 2 + maxPerLayer * boxW + (maxPerLayer - 1) * gapX);
    var height = horizontal
      ? Math.max(240, pad * 2 + maxPerLayer * boxH + (maxPerLayer - 1) * gapY)
      : pad * 2 + (maxLayer + 1) * boxH + maxLayer * gapY;

    var pos = {};
    Object.keys(groups).forEach(function (lk) {
      var l = Number(lk);
      var arr = groups[l];
      arr.forEach(function (id, idx) {
        if (horizontal) {
          var colH = arr.length * boxH + (arr.length - 1) * gapY;
          var startY = (height - colH) / 2;
          pos[id] = { x: pad + l * (boxW + gapX), y: startY + idx * (boxH + gapY) };
        } else {
          var rowW = arr.length * boxW + (arr.length - 1) * gapX;
          var startX = (width - rowW) / 2;
          pos[id] = { x: startX + idx * (boxW + gapX), y: pad + l * (boxH + gapY) };
        }
      });
    });

    var palette = ["#7dd3fc", "#fde047", "#86efac", "#fca5a5", "#f6f7f2"];
    var parts = [];
    parts.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + width + ' ' + height + '" width="' + width + '" height="' + height + '">');
    parts.push('<defs>');
    parts.push('<filter id="cf-' + uid + '"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.1"/></filter>');
    parts.push('<marker id="arr-' + uid + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#fde047"/></marker>');
    parts.push('</defs>');

    // Draw edges
    edges.forEach(function (e, ei) {
      var a = pos[e.from];
      var b = pos[e.to];
      if (!a || !b) return;
      var x1, y1, x2, y2;
      if (horizontal) {
        x1 = a.x + boxW; y1 = a.y + boxH / 2;
        x2 = b.x;        y2 = b.y + boxH / 2;
        if (b.x <= a.x) { x1 = a.x + boxW / 2; y1 = a.y + boxH; x2 = b.x + boxW / 2; y2 = b.y + boxH; }
      } else {
        x1 = a.x + boxW / 2; y1 = a.y + boxH;
        x2 = b.x + boxW / 2; y2 = b.y;
      }
      var mx = (x1 + x2) / 2;
      var my = (y1 + y2) / 2;
      var bend = (b.x <= a.x && horizontal) ? 28 : 0;
      var pathD = bend
        ? "M " + x1 + " " + y1 + " Q " + mx + " " + (Math.max(y1, y2) + bend) + " " + x2 + " " + y2
        : "M " + x1 + " " + y1 + " C " + (horizontal ? mx : x1) + " " + (horizontal ? y1 : my) + ", " + (horizontal ? mx : x2) + " " + (horizontal ? y2 : my) + ", " + x2 + " " + y2;
      var col = (e.label.toLowerCase().indexOf("refus") !== -1 || e.label.indexOf("拒") !== -1 || e.label.indexOf("bot") !== -1) ? "#fca5a5" : "#fde047";
      parts.push('<path d="' + pathD + '" fill="none" stroke="' + col + '" stroke-width="2" stroke-dasharray="7 4" marker-end="url(#arr-' + uid + ')" filter="url(#cf-' + uid + ')"/>');
      if (e.label) {
        var shortLbl = e.label.length > 26 ? e.label.slice(0, 25) + "…" : e.label;
        parts.push('<rect x="' + (mx - 68) + '" y="' + (my - 11 + bend / 2) + '" width="136" height="18" rx="4" fill="#0c231b" stroke="' + col + '" stroke-opacity="0.5"/>');
        parts.push('<text x="' + mx + '" y="' + (my + 2 + bend / 2) + '" text-anchor="middle" fill="' + col + '" font-size="10.5" font-family="Menlo, sans-serif">' + svgEsc(shortLbl) + '</text>');
      }
    });

    // Draw isometric-accented chalk nodes
    order.forEach(function (id, ni) {
      var p = pos[id];
      var col = palette[layer[id] % palette.length];
      var lines = wrapLines(parsed.nodes[id].label, 20);
      parts.push('<g filter="url(#cf-' + uid + ')">');
      // 3D depth shadow
      parts.push('<rect x="' + (p.x + 5) + '" y="' + (p.y + 5) + '" width="' + boxW + '" height="' + boxH + '" rx="8" fill="#071610" stroke="' + col + '" stroke-opacity="0.3"/>');
      parts.push('<rect x="' + p.x + '" y="' + p.y + '" width="' + boxW + '" height="' + boxH + '" rx="8" fill="#133428" stroke="' + col + '" stroke-width="2"/>');
      var baseY = p.y + boxH / 2 - ((lines.length - 1) * 7.5) + 4;
      lines.forEach(function (ln, li) {
        parts.push('<text x="' + (p.x + boxW / 2) + '" y="' + (baseY + li * 15) + '" text-anchor="middle" fill="' + (li === 0 ? col : "#f6f7f2") + '" font-size="11.5" font-weight="' + (li === 0 ? "700" : "500") + '" font-family="PingFang SC, Menlo, sans-serif">' + svgEsc(ln) + '</text>');
      });
      parts.push('</g>');
    });
    parts.push('</svg>');
    return parts.join("");
  }

  function renderSequenceSvg(src, uid) {
    var lines = src.split(/\r?\n/);
    var actors = [];
    var msgs = [];
    function ensureActor(a) {
      a = a.trim();
      if (a && actors.indexOf(a) === -1) actors.push(a);
    }
    lines.forEach(function (ln) {
      var s = ln.trim();
      var pm = s.match(/^participant\s+([A-Za-z0-9_.-]+)(?:\s+as\s+(.+))?$/i);
      if (pm) { ensureActor(pm[1]); return; }
      var mm = s.match(/^([A-Za-z0-9_.-]+)\s*(->>|-->>|->|-->|-x|--x)\s*([A-Za-z0-9_.-]+)\s*:\s*(.+)$/);
      if (mm) {
        ensureActor(mm[1]); ensureActor(mm[3]);
        msgs.push({ from: mm[1], to: mm[3], dashed: mm[2].indexOf("--") === 0, label: mm[4].trim() });
      }
    });
    if (!actors.length || !msgs.length) return null;
    var colW = 190;
    var width = Math.max(680, 80 + actors.length * colW);
    var height = 100 + msgs.length * 46;
    var ax = {};
    actors.forEach(function (a, i) { ax[a] = 40 + colW / 2 + i * colW; });

    var parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + width + ' ' + height + '" width="' + width + '" height="' + height + '">'];
    parts.push('<defs><marker id="sarr-' + uid + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#7dd3fc"/></marker></defs>');
    actors.forEach(function (a) {
      var x = ax[a];
      parts.push('<rect x="' + (x - 68) + '" y="16" width="136" height="34" rx="6" fill="#133428" stroke="#86efac" stroke-width="2"/>');
      parts.push('<text x="' + x + '" y="38" text-anchor="middle" fill="#86efac" font-size="12" font-weight="700">' + svgEsc(a) + '</text>');
      parts.push('<line x1="' + x + '" y1="50" x2="' + x + '" y2="' + (height - 16) + '" stroke="#9ab5a8" stroke-dasharray="5 5" stroke-opacity="0.5"/>');
    });
    msgs.forEach(function (m, i) {
      var y = 78 + i * 44;
      var x1 = ax[m.from], x2 = ax[m.to];
      parts.push('<line x1="' + x1 + '" y1="' + y + '" x2="' + x2 + '" y2="' + y + '" stroke="#7dd3fc" stroke-width="2" ' + (m.dashed ? 'stroke-dasharray="6 4"' : '') + ' marker-end="url(#sarr-' + uid + ')"/>');
      var lbl = m.label.length > 42 ? m.label.slice(0, 41) + "…" : m.label;
      parts.push('<text x="' + ((x1 + x2) / 2) + '" y="' + (y - 6) + '" text-anchor="middle" fill="#fde047" font-size="11">' + svgEsc(lbl) + '</text>');
    });
    parts.push('</svg>');
    return parts.join("");
  }

  document.querySelectorAll(".mermaid-chalk-wrap").forEach(function (wrap) {
    var mid = wrap.getAttribute("data-mermaid-id");
    var srcEl = document.getElementById(mid + "-src");
    var hostEl = document.getElementById(mid + "-svg");
    if (!srcEl || !hostEl) return;
    var raw = srcEl.textContent || "";
    var svgHtml = null;
    if (/^\s*sequenceDiagram/i.test(raw)) {
      svgHtml = renderSequenceSvg(raw, mid);
    } else {
      svgHtml = renderFlowSvg(parseMermaidFlow(raw), mid);
    }
    if (svgHtml) {
      hostEl.innerHTML = svgHtml;
    } else {
      srcEl.style.display = "block";
      hostEl.innerHTML = '<div style="font-size:12px;color:#fde047;padding:6px">（复杂语法图：已自动展开下方粉笔源码视图）</div>';
    }
  });

  document.querySelectorAll(".mmd-toggle-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-target");
      var srcEl = document.getElementById(target + "-src");
      if (!srcEl) return;
      var showing = srcEl.style.display !== "none";
      srcEl.style.display = showing ? "none" : "block";
      btn.textContent = showing ? "查看 Mermaid 源码" : "隐藏 Mermaid 源码";
    });
  });
})();
