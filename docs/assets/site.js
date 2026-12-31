// Size each embedded table to its content so it never scrolls inside the page.
(function () {
  function fit(f) {
    try {
      var d = f.contentDocument;
      if (!d || !d.body) return;
      d.documentElement.style.height = "auto"; d.body.style.height = "auto";
      var h = Math.ceil(d.body.getBoundingClientRect().height);
      if (h > 0) f.style.height = h + "px";
    } catch (e) { /* cross-origin embed: keep the saved height */ }
  }
  var frames = document.querySelectorAll("iframe.autoh");
  frames.forEach(function (f) {
    f.addEventListener("load", function () {
      fit(f);
      try {
        var d = f.contentDocument;
        if (window.ResizeObserver && d && d.body) {
          new ResizeObserver(function () { fit(f); }).observe(d.body);
        }
      } catch (e) {}
      setTimeout(function () { fit(f); }, 600);
    });
  });
  window.addEventListener("resize", function () { frames.forEach(fit); });
})();
