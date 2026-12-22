"use client";

import type { ReactNode } from "react";
import { Toaster } from "sonner";
import { IconAlert, IconCircleCheck, IconCircleX, IconInfo, IconSpinner } from "@/components/icons";
import { AuthProvider } from "@/contexts/AuthContext";
import { LocaleProvider } from "@/contexts/LocaleContext";
import { ThemeProvider, useTheme } from "@/contexts/ThemeContext";

/** Toasts use the product's own status glyphs and follow the resolved theme. */
function BrandToaster() {
  const { resolvedTheme } = useTheme();
  return (
    <Toaster
      position="top-right"
      theme={resolvedTheme}
      richColors
      closeButton
      icons={{
        success: <IconCircleCheck className="h-[18px] w-[18px]" />,
        info: <IconInfo className="h-[18px] w-[18px]" />,
        warning: <IconAlert className="h-[18px] w-[18px]" />,
        error: <IconCircleX className="h-[18px] w-[18px]" />,
        loading: <IconSpinner className="h-[18px] w-[18px] animate-spin" />,
      }}
      toastOptions={{ style: { borderRadius: 14, fontFamily: "inherit" } }}
    />
  );
}

export default function Providers({ children }: { children: ReactNode }) {
  return (
    <LocaleProvider>
      <ThemeProvider>
        <AuthProvider>
          {children}
          <BrandToaster />
        </AuthProvider>
      </ThemeProvider>
    </LocaleProvider>
  );
}
