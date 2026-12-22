import type { ReactNode } from "react";
import { RequireAuth } from "@/components/layout/guards";
import TranscriptImportProvider from "@/contexts/TranscriptImportContext";

export default function SignedInLayout({ children }: { children: ReactNode }) {
  return (
    <RequireAuth>
      <TranscriptImportProvider>{children}</TranscriptImportProvider>
    </RequireAuth>
  );
}
