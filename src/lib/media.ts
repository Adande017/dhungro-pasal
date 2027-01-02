import { asset } from "./shop";

const RASTER_PHOTOS = new Set([
  "product/closeup-bright.jpg",
  "product/basket-bright.jpg",
  "product/bulk-bright.jpg",
]);

export function brandLogoSrc(): string {
  return asset("brand/pipemark-192.webp");
}

export function brandLogoFallbackSrc(): string {
  return asset("brand/pipemark-192.png");
}

export function photoSources(path: string): {
  src: string;
  srcSet?: string;
  webpSrcSet?: string;
} {
  if (!RASTER_PHOTOS.has(path)) {
    return { src: asset(path) };
  }
  const stem = path.replace(/\.jpg$/i, "");
  return {
    src: asset(path),
    webpSrcSet: `${asset(`${stem}-800.webp`)} 800w, ${asset(`${stem}.webp`)} 1400w`,
  };
}
