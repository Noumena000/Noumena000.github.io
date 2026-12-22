document.documentElement.classList.add("js");

const navToggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".nav");

navToggle?.addEventListener("click", () => {
  nav?.classList.toggle("open");
  navToggle.setAttribute("aria-expanded", nav?.classList.contains("open") ? "true" : "false");
});

if (navToggle && nav) {
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && nav.classList.contains("open")) {
      nav.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
      navToggle.focus();
    }
  });
}
document.getElementById("print-resume")?.addEventListener("click", () => window.print());

const year = document.getElementById("year");
if (year) year.textContent = new Date().getFullYear();

const navLinks = document.querySelectorAll(".nav a");
navLinks.forEach((link) => {
  link.addEventListener("click", () => {
    nav?.classList.remove("open");
    navToggle?.setAttribute("aria-expanded", "false");
  });
});

const revealItems = document.querySelectorAll(".reveal");
const sections = Array.from(document.querySelectorAll("main section[id]"));

const setActiveNavLink = () => {
  const marker = window.scrollY + 140;
  let activeSection = "top";
  sections.forEach((section) => {
    if (section.offsetTop <= marker) activeSection = section.id;
  });
  navLinks.forEach((link) => {
    const isActive = link.getAttribute("href") === `#${activeSection}` || (link.getAttribute("href") === "#selected-work" && ["open-institute","current-work","open-education","projects","education","engineering"].includes(activeSection));
    if (isActive) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  });
};

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  revealItems.forEach((item) => observer.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add("visible"));
}

setActiveNavLink();
window.addEventListener("scroll", setActiveNavLink, { passive: true });

const lightbox = document.getElementById("projectLightbox");
const lightboxImage = document.getElementById("lightboxImage");
const lightboxCaption = document.getElementById("lightboxCaption");
const lightboxTriggers = document.querySelectorAll("[data-lightbox-image]");

if (lightbox && lightboxImage && lightboxCaption && lightboxTriggers.length) {
  let activeTrigger = null;
  const closeLightbox = () => {
    lightbox.hidden = true;
    document.body.classList.remove("lightbox-open");
    if (activeTrigger) {
      activeTrigger.setAttribute("aria-expanded", "false");
      activeTrigger.focus();
      activeTrigger = null;
    }
  };
  const openLightbox = (trigger) => {
    const imageSrc = trigger.getAttribute("data-lightbox-image");
    const caption = trigger.getAttribute("data-lightbox-caption") || "";
    if (!imageSrc) return;
    activeTrigger = trigger;
    lightboxImage.src = imageSrc;
    lightboxImage.alt = caption;
    lightboxCaption.textContent = caption;
    lightbox.hidden = false;
    document.body.classList.add("lightbox-open");
    trigger.setAttribute("aria-expanded", "true");
    lightbox.querySelector(".lightbox-close")?.focus();
  };
  lightboxTriggers.forEach((trigger) => trigger.addEventListener("click", () => openLightbox(trigger)));
  lightbox.addEventListener("click", (event) => {
    if (event.target.closest("[data-lightbox-close='true']")) closeLightbox();
  });
  document.addEventListener("keydown", (event) => {
    if (lightbox.hidden) return;
    if (event.key === "Escape") closeLightbox();
    if (event.key === "Tab") {
      const focusable = [...lightbox.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), [tabindex="0"]')].filter(el => el.getClientRects().length);
      const first = focusable[0], last = focusable[focusable.length - 1];
      if (!first) return;
      if (!lightbox.contains(document.activeElement) || (event.shiftKey && document.activeElement === first) || (!event.shiftKey && document.activeElement === last)) {
        event.preventDefault();
        (event.shiftKey ? last : first).focus();
      }
    }
  });
}
