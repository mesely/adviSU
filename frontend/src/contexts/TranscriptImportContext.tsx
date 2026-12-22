"use client";

import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import ScanReview, { type ScanState } from "@/components/transcript/ScanReview";
import {
  confirmTranscriptDraft,
  readTranscriptLines,
  TranscriptError,
  uploadTranscript,
  type TranscriptUploadResult,
} from "@/lib/api";

/** The student closed the picture dialog; nothing was saved and nothing went wrong. */
export class TranscriptCancelled extends TranscriptError {
  constructor() {
    super("scan.cancelled");
  }
}

type ImportTranscript = (username: string, file: File) => Promise<TranscriptUploadResult>;

const TranscriptImportContext = createContext<ImportTranscript>(uploadTranscript);

/**
 * The one way every screen imports a transcript. A PDF with text goes to the server and is saved at
 * once. A pictured one is read here, shown for confirmation, and only then saved; the caller gets the
 * same result either way.
 */
export function useTranscriptImport(): ImportTranscript {
  return useContext(TranscriptImportContext);
}

interface Job {
  username: string;
  filename: string;
  abort: AbortController;
  resolve: (result: TranscriptUploadResult) => void;
  reject: (error: unknown) => void;
}

export default function TranscriptImportProvider({ children }: { children: ReactNode }) {
  const [scan, setScan] = useState<ScanState | null>(null);
  const job = useRef<Job | null>(null);
  const release = useRef<() => void>(() => {});

  const finish = useCallback(() => {
    job.current?.abort.abort();
    job.current = null;
    release.current();
    release.current = () => {};
    setScan(null);
  }, []);

  useEffect(() => finish, [finish]);

  const readScan = useCallback(
    (username: string, file: File) =>
      new Promise<TranscriptUploadResult>((resolve, reject) => {
        finish();
        const current: Job = { username, filename: file.name, abort: new AbortController(), resolve, reject };
        job.current = current;
        setScan({ kind: "reading", done: 0, total: 0 });
        void (async () => {
          let read = false;
          try {
            const { readPictures, releasePictures } = await import("@/lib/transcript-picture");
            const pages = await readPictures(file, {
              signal: current.abort.signal,
              onProgress: (done, total) => job.current === current && setScan({ kind: "reading", done, total }),
            });
            if (job.current !== current) return releasePictures(pages);
            release.current = () => releasePictures(pages);
            read = true;
            const draft = await readTranscriptLines(username, pages.map((page) => page.lines.map((line) => line.text)));
            if (job.current === current) setScan({ kind: "review", draft, pages });
          } catch (error) {
            if (job.current !== current) return;
            finish();
            reject(error instanceof TranscriptError ? error : new TranscriptError(read ? "errors.http" : "transcript.scan"));
          }
        })();
      }),
    [finish],
  );

  const importTranscript = useCallback<ImportTranscript>(
    async (username, file) => {
      const { hasReadableText } = await import("@/lib/transcript-picture");
      if (!(await hasReadableText(file))) return readScan(username, file);
      try {
        return await uploadTranscript(username, file);
      } catch (error) {
        // Some scans carry a little text (a page number, a stamp) and no readable course.
        const pictured = error instanceof TranscriptError && ["transcript.scan", "transcript.noCourses"].includes(error.reason);
        if (!pictured) throw error;
        return readScan(username, file);
      }
    },
    [readScan],
  );

  function cancel() {
    const current = job.current;
    finish();
    current?.reject(new TranscriptCancelled());
  }

  async function save(courses: { code: string; grade: string }[]) {
    const current = job.current;
    if (!current || scan?.kind !== "review") return;
    const { program, first_term } = scan.draft;
    const result = await confirmTranscriptDraft(current.username, { filename: current.filename, courses, program, first_term });
    finish();
    current.resolve(result);
  }

  return (
    <TranscriptImportContext.Provider value={importTranscript}>
      {children}
      {scan && <ScanReview scan={scan} onCancel={cancel} onSave={save} />}
    </TranscriptImportContext.Provider>
  );
}
