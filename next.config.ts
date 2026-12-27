import type { NextConfig } from "next";

const config: NextConfig = {
  devIndicators: false,
  turbopack: { root: __dirname },
  images: { formats: ["image/avif", "image/webp"], qualities: [75, 85] },
};

export default config;
