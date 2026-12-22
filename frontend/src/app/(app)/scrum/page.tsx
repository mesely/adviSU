import { Suspense } from "react";
import { RequireAuth } from "@/components/layout/guards";
import RouteFallback from "@/components/layout/RouteFallback";
import ScrumPage from "@/screens/ScrumPage";

export default function Page() {
  return (
    <RequireAuth role="admin">
      {/* The open tab is in the query string, which a static export only knows in the browser. */}
      <Suspense fallback={<RouteFallback />}>
        <ScrumPage />
      </Suspense>
    </RequireAuth>
  );
}
