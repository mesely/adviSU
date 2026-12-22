import type { NextConfig } from "next";

/**
 * The web app is exported as static files: every page is client-side behind the FastAPI token, so
 * production needs no Node process. nginx (Dockerfile) serves `out/` and proxies `/api`.
 */
const config: NextConfig = {
  output: "export",
  reactStrictMode: true,
  // `next dev` accepts live-reload connections from localhost only; the docs also use 127.0.0.1.
  allowedDevOrigins: ["127.0.0.1"],
  // Bottom left is the sign-out button.
  devIndicators: { position: "bottom-right" },
  // CLAUDE.md at the repository root is the one guide for coding agents.
  agentRules: false,
  experimental: { agentUpgrade: false },
  // The repository root has its own package.json (npm script aliases); pin the workspace here.
  turbopack: { root: __dirname },
};

export default config;
