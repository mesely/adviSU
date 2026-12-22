import { useSyncExternalStore } from "react";

/** In-memory stand-in for `next/navigation` (jsdom has no App Router). */
let current = "/";
const listeners = new Set<() => void>();
const subscribe = (listener: () => void) => {
  listeners.add(listener);
  return () => listeners.delete(listener);
};

export function setRoute(route: string) {
  current = route;
  listeners.forEach((listener) => listener());
}

const router = { push: setRoute, replace: setRoute, back: () => {}, forward: () => {}, refresh: () => {}, prefetch: () => {} };
const useRoute = () => useSyncExternalStore(subscribe, () => current, () => current);

export const useRouter = () => router;
export const usePathname = () => useRoute().split("?")[0];
export const useSearchParams = () => new URLSearchParams(useRoute().split("?")[1] ?? "");
