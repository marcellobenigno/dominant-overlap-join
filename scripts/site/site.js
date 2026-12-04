// Alpine.js components of the documentation site (loaded before Alpine, both deferred).
//   site            menu button, active section in the top menu, remembered language
//   copyable        copy button of the code blocks
//   rulePlayground  the winner rule of the plugin, live (same as dominant_overlap_join/core.py)
document.addEventListener("alpine:init", function () {
  var STORAGE_KEY = "dominant-overlap-doc-lang";

  Alpine.data("site", function () {
    return {
      menu: false,
      active: "",
      init: function () {
        var self = this;
        window.matchMedia("(min-width: 1280px)").addEventListener("change", function () {
          self.menu = false;
        });
        if (!("IntersectionObserver" in window)) return;
        var observer = new IntersectionObserver(function (entries) {
          entries.forEach(function (e) { if (e.isIntersecting) self.active = e.target.id; });
        }, { rootMargin: "-40% 0px -55% 0px" });
        document.querySelectorAll("section[id]").forEach(function (s) { observer.observe(s); });
      },
      remember: function (lang) {
        try { localStorage.setItem(STORAGE_KEY, lang); } catch (e) { /* private mode */ }
      }
    };
  });

  Alpine.data("copyable", function () {
    return {
      done: false,
      get label() { return this.done ? "✓" : (document.documentElement.dataset.copy || "Copy"); },
      copy: function () {
        var self = this;
        var text = this.$root.querySelector("code").innerText;
        navigator.clipboard.writeText(text).then(function () {
          self.done = true;
          setTimeout(function () { self.done = false; }, 1400);
        });
      }
    };
  });

  // Same rule as core.decide(): tolerance in percentage points of the input area (here
  // A = 100, so shares are areas), plus a relative floor of 1e-12; slivers <= threshold are
  // ignored; a1 - a2 <= threshold is a tie.
  var NOISE_FLOOR = 1e-12;
  var COLORS = { atribuido: "#4daf4a", empate: "#ff7f00", sem_intersecao: "#9e9e9e" };

  Alpine.data("rulePlayground", function (presets, notes) {
    return {
      shares: presets[0].slice(),
      tolerance: 0.001,
      presets: presets,
      notes: notes,
      names: ["A", "B", "C"],
      load: function (i) { this.shares = this.presets[i].slice(); },
      maxFor: function (i) {
        var others = 0;
        for (var j = 0; j < this.shares.length; j++) if (j !== i) others += this.shares[j];
        return Math.max(0, 100 - others);
      },
      fmt: function (v) {
        var lang = document.documentElement.lang || "en";
        return Number(v).toLocaleString(lang, { maximumFractionDigits: 4 });
      },
      get uncovered() {
        return Math.max(0, 100 - this.shares.reduce(function (a, b) { return a + b; }, 0));
      },
      get result() {
        var tol = Math.max(Number(this.tolerance) || 0, 0);
        var threshold = (tol / 100 + NOISE_FLOOR) * 100;
        var names = this.names;
        var ranked = this.shares
          .map(function (area, i) { return { area: area, name: names[i] }; })
          .filter(function (o) { return o.area > threshold; })
          .sort(function (a, b) { return b.area - a.area; });
        if (!ranked.length) return { status: "sem_intersecao", value: null, percent: null };
        var best = ranked[0].area;
        var tied = ranked.filter(function (o) { return best - o.area <= threshold; }).length;
        if (tied > 1) return { status: "empate", value: null, percent: null };
        return { status: "atribuido", value: ranked[0].name, percent: Math.min(100, best) };
      },
      get color() { return COLORS[this.result.status]; },
      get note() {
        var r = this.result;
        if (r.status === "empate") return this.notes.tie;
        if (r.status === "sem_intersecao") return this.notes.none;
        return r.percent < 50 ? this.notes.small : this.notes.ok;
      }
    };
  });
});
