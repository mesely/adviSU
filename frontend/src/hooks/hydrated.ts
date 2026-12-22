import { useCallback, useMemo, useState, useSyncExternalStore } from "react";

const subscribe = () => () => {};

/**
 * False while the prerendered HTML is being hydrated, true right after (and true from the first
 * render when a component mounts in the browser). Anything read from localStorage waits for it, so
 * the first client render always matches the static page.
 */
export function useHydrated(): boolean {
  return useSyncExternalStore(subscribe, () => true, () => false);
}

/** State whose initial value lives in the browser: `serverValue` until hydrated, then `read()`. */
export function useBrowserState<T>(read: () => T, serverValue: T): [T, (next: T) => void] {
  const hydrated = useHydrated();
  const [override, setOverride] = useState<{ value: T } | null>(null);
  // eslint-disable-next-line react-hooks/exhaustive-deps -- read once, when the browser is available
  const initial = useMemo(() => (hydrated ? read() : serverValue), [hydrated]);
  const set = useCallback((value: T) => setOverride({ value }), []);
  return [override ? override.value : initial, set];
}
