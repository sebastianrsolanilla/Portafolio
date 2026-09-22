const manifestUrl = "/images/optimized/manifest.json";
let manifestPromise;

const loadManifest = () => {
  if (!manifestPromise) {
    manifestPromise = fetch(manifestUrl)
      .then((response) => response.ok ? response.json() : Promise.reject(new Error(`Image manifest ${response.status}`)))
      .then((manifest) => new Map(manifest.entries
        .filter((entry) => entry.mainVariant && entry.srcset)
        .map((entry) => [entry.original, entry])));
  }
  return manifestPromise;
};

const getSizes = (image) => {
  if (image.closest(".hero-editorial__statement")) return "25vw";
  if (image.closest(".orbit-card-media")) return "(max-width: 700px) 80vw, 60vw";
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

  const webp = document.createElement("source");
  webp.type = "image/webp";
  webp.srcset = entry.srcset;
  webp.sizes = getSizes(image);

  const picture = image.closest("picture");
  if (picture) {
    // Existing media sources (notably mobile covers) remain first.
    picture.insertBefore(webp, image);
  } else {
    const wrapper = document.createElement("picture");
    image.before(wrapper);
    wrapper.append(webp, image);
  }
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
