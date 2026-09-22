const fs = require("node:fs/promises");
const path = require("node:path");

const readWebpDimensions = async (file) => {
  const data = await fs.readFile(file);
  if (data.toString("ascii", 0, 4) !== "RIFF" || data.toString("ascii", 8, 12) !== "WEBP") {
    throw new Error(`WebP inválido: ${file}`);
  }
  const format = data.toString("ascii", 12, 16);
  if (format === "VP8X") {
    return {
      width: 1 + data.readUIntLE(24, 3),
      height: 1 + data.readUIntLE(27, 3)
    };
  }
  if (format === "VP8L" && data[20] === 0x2f) {
    return {
      width: 1 + (data[21] | ((data[22] & 0x3f) << 8)),
      height: 1 + ((data[22] >> 6) | (data[23] << 2) | ((data[24] & 0x0f) << 10))
    };
  }
  if (format === "VP8 " && data[23] === 0x9d && data[24] === 0x01 && data[25] === 0x2a) {
    return {
      width: data.readUInt16LE(26) & 0x3fff,
      height: data.readUInt16LE(28) & 0x3fff
    };
  }
  throw new Error(`Formato WebP no reconocido: ${file}`);
};

const root = path.resolve(__dirname, "../..");
const exists = async (src) => fs.stat(path.join(root, src.replace(/^\//, ""))).then(() => true).catch(() => false);

(async () => {
  const manifest = JSON.parse(await fs.readFile(path.join(__dirname, "manifest.json"), "utf8"));
  const problems = [];
  const seen = new Set();

  for (const entry of manifest.entries) {
    if (!await exists(entry.original)) problems.push(`Original inexistente: ${entry.original}`);
    const expectedSrcset = entry.variants.map((variant) => `${variant.src} ${variant.width}w`).join(", ");
    if (entry.srcset !== expectedSrcset) problems.push(`srcset inválido: ${entry.original}`);
    for (const variant of entry.variants) {
      if (seen.has(variant.src)) problems.push(`Ruta duplicada: ${variant.src}`);
      seen.add(variant.src);
      if (!await exists(variant.src)) {
        problems.push(`Derivado inexistente: ${variant.src}`);
        continue;
      }
      const metadata = await readWebpDimensions(path.join(root, variant.src.replace(/^\//, "")));
      if (metadata.width !== variant.width || metadata.height !== variant.height) {
        problems.push(`Dimensiones distintas: ${variant.src}`);
      }
    }
  }

  console.log(JSON.stringify({ entries: manifest.entries.length, variants: seen.size, problems }, null, 2));
  process.exitCode = problems.length ? 1 : 0;
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
