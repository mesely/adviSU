"use client";

import { createContext, useContext, useEffect, useMemo, type ReactNode } from "react";
import { useBrowserState, useHydrated } from "@/hooks/hydrated";
import { getStoredLocale, translate, type Locale, type TranslationKey } from "@/localization/resources";

interface LocaleContextValue {
  locale: Locale;
  setLocale: (locale: Locale) => void;
  toggleLocale: () => void;
  t: (key: TranslationKey, values?: Record<string, string | number>) => string;
}

const LocaleContext = createContext<LocaleContextValue | undefined>(undefined);

export function LocaleProvider({ children }: { children: ReactNode }) {
  const hydrated = useHydrated();
  const [locale, setLocale] = useBrowserState<Locale>(getStoredLocale, "tr");
  useEffect(() => {
    if (!hydrated) return;
    localStorage.setItem("advisu-locale", locale);
    document.documentElement.lang = locale;
  }, [hydrated, locale]);
  const value = useMemo<LocaleContextValue>(() => ({
    locale,
    setLocale,
    toggleLocale: () => setLocale(locale === "tr" ? "en" : "tr"),
    t: (key, values) => translate(locale, key, values),
  }), [locale, setLocale]);
  return <LocaleContext.Provider value={value}>{children}</LocaleContext.Provider>;
}

export function useLocale(): LocaleContextValue {
  const value = useContext(LocaleContext);
  if (!value) throw new Error("useLocale must be used inside LocaleProvider");
  return value;
}
