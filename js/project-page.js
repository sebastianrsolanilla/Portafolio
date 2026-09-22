import { enhanceManifestImages } from "/js/image-manifest.js";

const gallery = document.querySelector(".project-page-gallery");
void enhanceManifestImages();

// Project pages share the home navigation styles. Add the same mobile control
// here so the off-canvas navigation is never unreachable on narrow screens.
const projectHeader = document.querySelector(".project-page .site-header");
const projectNavigation = projectHeader?.querySelector("#main-navigation");
if (projectHeader && projectNavigation && !projectHeader.querySelector(".menu-toggle")) {
  const menuToggle = document.createElement("button");
  menuToggle.className = "menu-toggle";
  menuToggle.type = "button";
  menuToggle.setAttribute("aria-controls", "main-navigation");
  menuToggle.setAttribute("aria-expanded", "false");
  menuToggle.setAttribute("aria-label", "Abrir menú");
  menuToggle.innerHTML = '<span aria-hidden="true"></span><span aria-hidden="true"></span><span aria-hidden="true"></span>';
  projectNavigation.before(menuToggle);

  const closeMenu = () => {
    document.body.classList.remove("menu-open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Abrir menú");
  };
  menuToggle.addEventListener("click", () => {
    const isOpen = document.body.classList.toggle("menu-open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Cerrar menú" : "Abrir menú");
  });
  projectNavigation.querySelectorAll("a").forEach((link) => link.addEventListener("click", closeMenu));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeMenu();
  });
  window.addEventListener("pagehide", closeMenu, { once: true });
}

const createVideo = (placeholder) => {
  const iframe = document.createElement("iframe");
  iframe.className = "project-gallery-video";
  iframe.src = placeholder.dataset.videoSrc;
  iframe.title = placeholder.dataset.videoTitle;
  iframe.loading = "lazy";
  iframe.allow = "autoplay; fullscreen; picture-in-picture";
  iframe.frameBorder = "0";
  iframe.sandbox.add("allow-same-origin", "allow-scripts", "allow-pointer-lock", "allow-forms", "allow-popups", "allow-popups-to-escape-sandbox");
  iframe.style.aspectRatio = placeholder.style.aspectRatio;
  placeholder.replaceWith(iframe);
};

if (gallery) {
  gallery.classList.add("is-ready");
  const placeholders = [...gallery.querySelectorAll(".project-gallery-video-placeholder")];
  if (placeholders.length && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries, instance) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        createVideo(entry.target);
        instance.unobserve(entry.target);
      });
    }, { root: null, rootMargin: "200px 0px" });
    placeholders.forEach((placeholder) => observer.observe(placeholder));
    window.addEventListener("pagehide", () => observer.disconnect(), { once: true });
  } else {
    placeholders.forEach(createVideo);
  }
}
