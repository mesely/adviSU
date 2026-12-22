import type { ReactNode } from "react";
import { RequireAuth } from "@/components/layout/guards";

export default function SignedInLayout({ children }: { children: ReactNode }) {
  return <RequireAuth>{children}</RequireAuth>;
}
