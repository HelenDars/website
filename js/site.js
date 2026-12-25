(function () {
  var WA = "77022681777";
  function waLink(text) {
    return "https://api.whatsapp.com/send?phone=" + WA + "&text=" + encodeURIComponent(text);
  }

  // year
  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  // mobile menu
  var burger = document.getElementById("burger");
  var mobileNav = document.getElementById("mobileNav");
  if (burger && mobileNav) {
    burger.addEventListener("click", function () {
      var open = mobileNav.classList.toggle("open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function (e) {
      if (!mobileNav.contains(e.target) && e.target !== burger) {
        mobileNav.classList.remove("open");
        burger.setAttribute("aria-expanded", "false");
      }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") mobileNav.classList.remove("open");
    });
    Array.prototype.forEach.call(mobileNav.querySelectorAll("a"), function (a) {
      a.addEventListener("click", function () { mobileNav.classList.remove("open"); });
    });
  }

  // lead form -> WhatsApp with filled text; nothing is stored on the site
  Array.prototype.forEach.call(document.querySelectorAll("form.leadForm"), function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var lines = ["Здравствуйте, Елена.", "", "Хочу получить предварительную оценку инвестиционного проекта.", ""];
      Array.prototype.forEach.call(form.querySelectorAll("[data-label]"), function (f) {
        var v = (f.value || "").trim();
        if (v) lines.push(f.getAttribute("data-label") + ": " + v);
      });
      var page = form.getAttribute("data-page");
      if (page) lines.push("", "Страница: " + page);
      window.open(waLink(lines.join("\n")), "_blank", "noopener");
    });
  });
})();
