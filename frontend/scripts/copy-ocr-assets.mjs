/**
 * Puts the files that read a pictured transcript in the browser under `public/ocr` (git-ignored, 20 MB).
 * They are served by us, not by a CDN: no other site learns that a transcript is being read.
 * Runs before `npm run dev` and `npm run build`; a phone downloads about 5 MB, only when it is needed.
 */
import { cpSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const target = join(root, "public", "ocr");

const files = {
  // Named .js: not every web server sends .mjs as JavaScript.
  "pdfjs-dist/legacy/build/pdf.worker.min.mjs": "pdf.worker.js",
  "pdfjs-dist/wasm/jbig2.wasm": "pdf/jbig2.wasm",
  "pdfjs-dist/wasm/openjpeg.wasm": "pdf/openjpeg.wasm",
  "pdfjs-dist/wasm/qcms_bg.wasm": "pdf/qcms_bg.wasm",
  "tesseract.js/dist/worker.min.js": "worker.min.js",
  "tesseract.js/dist/worker.min.js.LICENSE.txt": "worker.min.js.LICENSE.txt",
  "tesseract.js-core/tesseract-core-lstm.wasm.js": "core/tesseract-core-lstm.wasm.js",
  "tesseract.js-core/tesseract-core-simd-lstm.wasm.js": "core/tesseract-core-simd-lstm.wasm.js",
  "tesseract.js-core/tesseract-core-relaxedsimd-lstm.wasm.js": "core/tesseract-core-relaxedsimd-lstm.wasm.js",
  "@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz": "lang/eng.traineddata.gz",
};

rmSync(target, { recursive: true, force: true });
for (const [from, to] of Object.entries(files)) {
  mkdirSync(dirname(join(target, to)), { recursive: true });
  cpSync(join(root, "node_modules", from), join(target, to));
}
