/** Static export: the whole showcase is plain files (Vercel, any static host, or a single-folder upload). */
const config = {
  output: "export",
  images: { unoptimized: true },
  trailingSlash: true,
  // Relative asset paths so the exported folder also works when served from a sub-path.
  assetPrefix: process.env.NEXT_ASSET_PREFIX ?? ".",
  reactStrictMode: true,
};
export default config;
