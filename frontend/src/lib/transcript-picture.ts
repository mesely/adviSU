/**
 * Reads a transcript that is a picture (a scan, photos saved as PDF) in the browser. The picture never
 * leaves the device: only the lines of text go to the server, without student or identity numbers.
 * pdf.js draws the pages and Tesseract reads them; both load only when a transcript is chosen.
 */

/** Width in pixels a page is drawn at: about 200 dpi on A4, where the reader is most accurate. */
const PAGE_WIDTH = 1650;
const MAX_PAGES = 20;
const ASSETS = "/ocr";

export interface PictureLine {
  text: string;
  box: { x0: number; y0: number; x1: number; y1: number };
}

export interface PicturePage {
  /** Object URL of the page, for showing a line next to what was read from it. */
  image: string;
  width: number;
  height: number;
  lines: PictureLine[];
}

async function openPdf(file: File) {
  const pdfjs = await import("pdfjs-dist/legacy/build/pdf.mjs");
  pdfjs.GlobalWorkerOptions.workerSrc = `${ASSETS}/pdf.worker.js`;
  const task = pdfjs.getDocument({ data: new Uint8Array(await file.arrayBuffer()), wasmUrl: `${ASSETS}/pdf/` });
  return { pdf: await task.promise, close: () => task.destroy() };
}

/** True when the PDF holds text the server can read. Anything we cannot open is left to the server. */
export async function hasReadableText(file: File): Promise<boolean> {
  try {
    const { pdf, close } = await openPdf(file);
    try {
      for (let number = 1; number <= Math.min(pdf.numPages, 3); number++) {
        const { items } = await (await pdf.getPage(number)).getTextContent();
        if (items.some((item) => "str" in item && item.str.trim().length > 2)) return true;
      }
      return false;
    } finally {
      void close();
    }
  } catch {
    return true;
  }
}

/** Student and identity numbers are not needed to read courses, so they are not sent. */
export function withoutPersonalNumbers(text: string): string {
  return text.replace(/\d{7,}/g, "#");
}

export async function readPictures(
  file: File,
  { onProgress, signal }: { onProgress: (done: number, total: number) => void; signal: AbortSignal },
): Promise<PicturePage[]> {
  const { createWorker, PSM } = await import("tesseract.js");
  const { pdf, close } = await openPdf(file);
  const total = Math.min(pdf.numPages, MAX_PAGES);
  const pages: PicturePage[] = new Array(total);
  // Two readers at a time: twice as fast, and still within a phone's memory.
  const readers = Array.from({ length: Math.min(2, total, navigator.hardwareConcurrency || 1) }, () =>
    createWorker("eng", 1, {
      workerPath: `${ASSETS}/worker.min.js`,
      corePath: `${ASSETS}/core`,
      langPath: `${ASSETS}/lang`,
      workerBlobURL: false,
    }),
  );
  let next = 0;
  let done = 0;
  onProgress(0, total);
  try {
    await Promise.all(
      readers.map(async (starting) => {
        const reader = await starting;
        // A transcript is one table; the default layout analysis splits it into columns.
        await reader.setParameters({ tessedit_pageseg_mode: PSM.SINGLE_BLOCK });
        while (next < total) {
          signal.throwIfAborted();
          const index = next++;
          const page = await pdf.getPage(index + 1);
          const viewport = page.getViewport({ scale: PAGE_WIDTH / page.getViewport({ scale: 1 }).width });
          const canvas = document.createElement("canvas");
          canvas.width = Math.round(viewport.width);
          canvas.height = Math.round(viewport.height);
          await page.render({ canvas, viewport }).promise;
          const { data } = await reader.recognize(canvas, {}, { blocks: true, text: false });
          const picture = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.8));
          pages[index] = {
            image: picture ? URL.createObjectURL(picture) : "",
            width: canvas.width,
            height: canvas.height,
            lines: (data.blocks ?? [])
              .flatMap((block) => block.paragraphs)
              .flatMap((paragraph) => paragraph.lines)
              .slice(0, 250)
              .map((line) => ({ text: withoutPersonalNumbers(line.text.trim()).slice(0, 400), box: line.bbox })),
          };
          // Give the drawing's memory back at once; phones limit it.
          canvas.width = canvas.height = 0;
          signal.throwIfAborted();
          onProgress(++done, total);
        }
      }),
    );
    return pages;
  } catch (error) {
    releasePictures(pages);
    throw error;
  } finally {
    for (const starting of readers) void starting.then((reader) => reader.terminate()).catch(() => {});
    void close();
  }
}

export function releasePictures(pages: PicturePage[]) {
  for (const page of pages) if (page?.image) URL.revokeObjectURL(page.image);
}
