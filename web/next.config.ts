import type { NextConfig } from "next";

// The browser calls /api/desk/...; Next.js forwards it to the desk's FastAPI server. Same origin, so no CORS setup,
// and the API address lives in one place (DESK_API_URL) for local runs and hosting.
const DESK_API_URL = process.env.DESK_API_URL ?? "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  devIndicators: false, // no Next.js badge in screenshots and demos
  async rewrites() {
    return {
      // the marketing website (copied from ../site into public/ by scripts/sync-site.mjs) is the home page
      beforeFiles: [{ source: "/", destination: "/index.html" }],
      afterFiles: [{ source: "/api/desk/:path*", destination: `${DESK_API_URL}/v1/:path*` }],
    };
  },
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
