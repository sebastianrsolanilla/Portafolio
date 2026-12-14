const manifestUrl = "/images/optimized/manifest.json";
let manifestPromise;

const loadManifest = () => {
  if (!manifestPromise) {
    manifestPromise = fetch(manifestUrl)
      .then((response) => response.ok ? response.json() : Promise.reject(new Error(`Image manifest ${response.status}`)))
      .then((manifest) => new Map(manifest.entries
        .filter((entry) => entry.mainVariant && entry.srcset)
        // The HTML now points straight at a WebP variant (so the heavy original
        // is never downloaded); match both the original and every variant.
        .flatMap((entry) => [entry.original, ...entry.variants.map((variant) => variant.src)]
          .map((key) => [key, entry]))));
  }
  return manifestPromise;
};

const getSizes = (image) => {
  if (image.closest(".hero-editorial__statement")) return "25vw";
  if (image.closest(".orbit-card-media")) return "(max-width: 700px) 80vw, 60vw";
  if (image.closest(".xp-slide__media, .sago-experience-test__company-preview")) return "(max-width: 700px) 90vw, 320px";
  if (image.closest(".about")) return "(max-width: 800px) 90vw, 35vw";
  return "100vw";
};

const enhanceImage = (image, entries) => {
  if (image.dataset.optimized === "true") return;
  const source = image.getAttribute("src");
  if (!source) return;
  const original = new URL(source, window.location.origin).pathname;
  const entry = entries.get(original);
  if (!entry) return;

  image.dataset.optimized = "true";
  image.width = entry.originalWidth;
  image.height = entry.originalHeight;
  image.decoding = "async";

  // srcset directly on the <img>: the browser picks the right width and any
  // <source media> already present (mobile covers) keeps priority.
  image.sizes = getSizes(image);
  image.srcset = entry.srcset;
};

export const enhanceManifestImages = async (root = document) => {
  const entries = await loadManifest();
  root.querySelectorAll?.("img").forEach((image) => enhanceImage(image, entries));
};

void enhanceManifestImages();
new MutationObserver((records) => {
  records.forEach((record) => record.addedNodes.forEach((node) => {
    if (!(node instanceof Element)) return;
    if (node.matches("img")) void enhanceManifestImages(node.parentElement);
    else void enhanceManifestImages(node);
  }));
}).observe(document.documentElement, { childList: true, subtree: true });
