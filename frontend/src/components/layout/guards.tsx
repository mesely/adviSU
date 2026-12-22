"use client";

import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";
import RouteFallback from "@/components/layout/RouteFallback";
import { useAuth } from "@/contexts/AuthContext";
import { useHydrated } from "@/hooks/hydrated";

/** Client-side redirect with the branded loading state in between. */
export function Redirect({ to }: { to: string }) {
  const router = useRouter();
  useEffect(() => router.replace(to), [router, to]);
  return <RouteFallback />;
}

/**
 * Signed-in pages. First-time visitors meet the product before a password field. This only decides
 * what to draw: the API checks the token (and the role) on every request.
 */
export function RequireAuth({ role, children }: { role?: "admin"; children: ReactNode }) {
  const { isAuthenticated, user } = useAuth();
  if (!useHydrated()) return <RouteFallback />;
  if (!isAuthenticated) return <Redirect to="/welcome" />;
  if (role && user?.role !== role) return <Redirect to="/" />;
  return children;
}

/** Public pages that a signed-in student should skip. `prerender` keeps the page in the static HTML. */
export function RedirectIfAuthed({ prerender = false, children }: { prerender?: boolean; children: ReactNode }) {
  const { isAuthenticated } = useAuth();
  const hydrated = useHydrated();
  if (!hydrated && !prerender) return <RouteFallback />;
  if (isAuthenticated) return <Redirect to="/" />;
  return children;
}
