const gallery = document.querySelector(".project-page-gallery");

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
