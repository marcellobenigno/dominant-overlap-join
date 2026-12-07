// Alpine.js components of the documentation site (loaded before Alpine, both deferred).
//   site            menu button, active section in the top menu, remembered language
//   copyable        copy button of the code blocks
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
});
