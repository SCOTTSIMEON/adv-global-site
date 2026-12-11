(function () {
  "use strict";

  document.documentElement.classList.remove("no-js");

  var toggle = document.querySelector("[data-nav-toggle]");
  var nav = document.querySelector("[data-nav]");

  function closeNav() {
    if (!toggle || !nav) return;
    toggle.setAttribute("aria-expanded", "false");
    nav.setAttribute("data-open", "false");
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", open ? "false" : "true");
      nav.setAttribute("data-open", open ? "false" : "true");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeNav();
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeNav();
    });

    document.addEventListener("click", function (event) {
      if (!nav.contains(event.target) && !toggle.contains(event.target)) closeNav();
    });

    window.addEventListener("resize", function () {
      if (window.innerWidth > 860) closeNav();
    });
  }

  var year = document.querySelector("[data-year]");
  if (year) year.textContent = String(new Date().getFullYear());

  var form = document.querySelector("[data-contact-form]");
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();

      var name = form.querySelector("#name");
      var email = form.querySelector("#email");
      var organisation = form.querySelector("#organisation");
      var interest = form.querySelector("#interest");
      var message = form.querySelector("#message");
      var status = form.querySelector("[data-form-status]");

      if (!name || !email || !message) return;

      if (!name.value.trim() || !email.value.trim() || !message.value.trim()) {
        if (status) status.textContent = "Please complete your name, email address, and message.";
        return;
      }

      var subject = "ADV website enquiry" + (interest && interest.value ? " — " + interest.value : "");
      var body = [
        "Name: " + name.value.trim(),
        "Email: " + email.value.trim(),
        "Organisation: " + (organisation ? organisation.value.trim() : ""),
        "Area of interest: " + (interest ? interest.value : ""),
        "",
        message.value.trim(),
        "",
        "Sent from the ADV Global website contact form."
      ].join("\n");

      var href = "mailto:Scottkim400@gmail.com"
        + "?subject=" + encodeURIComponent(subject)
        + "&body=" + encodeURIComponent(body);

      if (status) {
        status.textContent = "Opening your email app. If nothing opens, email Scottkim400@gmail.com directly.";
      }

      window.location.href = href;
    });
  }
})();
