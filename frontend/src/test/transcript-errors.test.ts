import { afterEach, describe, expect, it, vi } from "vitest";

import { uploadTranscript } from "@/lib/api";
import { translate } from "@/localization/resources";

describe("transcript upload errors", () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each([
    ["No courses were recognised in this transcript", "transcript.noCourses"],
    ["This PDF is a scan without readable text", "transcript.scan"],
    ["something new", "errors.http"],
  ] as const)("shows '%s' in the interface language", async (detail, key) => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ detail }), { status: 422 })));
    localStorage.setItem("advisu-locale", "tr");
    const file = new File(["%PDF-"], "t.pdf", { type: "application/pdf" });
    await expect(uploadTranscript("student", file)).rejects.toThrow(translate("tr", key, { status: 422 }));
  });
});
