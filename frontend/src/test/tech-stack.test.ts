import { existsSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { LAYERS, METHOD_GROUPS, TECH_GROUPS } from "@/data/techStack";

const ROOT = path.resolve(__dirname, "../../..");
const items = [...TECH_GROUPS.flatMap((g) => g.items), ...METHOD_GROUPS.flatMap((g) => g.items)];
// The web container holds only frontend/, so the rest of the repository is not there to check.
const inRepository = existsSync(path.join(ROOT, "server"));

describe("architecture and technology guide", () => {
  it.runIf(inRepository)("points at files that exist in the repository", () => {
    for (const where of [...LAYERS.map((layer) => layer.where), ...items.flatMap((item) => item.where ?? [])]) {
      expect(existsSync(path.join(ROOT, where)), where).toBe(true);
    }
  });

  it.runIf(inRepository)("links course notes that exist", () => {
    for (const { learn } of items) {
      const [, file] = learn.split("/blob/dev/");
      if (file) expect(existsSync(path.join(ROOT, file)), file).toBe(true);
      expect(learn).toMatch(/^https:\/\//);
    }
  });
});
