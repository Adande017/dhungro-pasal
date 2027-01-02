import { photoSources } from "@/lib/media";
import { cn } from "@/lib/utils";

export function ProductPhoto({
  path,
  alt,
  className,
  width,
  height,
  priority = false,
  sizes = "(max-width: 640px) 92vw, (max-width: 1024px) 46vw, 360px",
}: {
  path: string;
  alt: string;
  className?: string;
  width?: number;
  height?: number;
  priority?: boolean;
  sizes?: string;
}) {
  const sources = photoSources(path);
  const img = (
    <img
      src={sources.src}
      sizes={sources.webpSrcSet ? sizes : undefined}
      draggable={false}
      alt={alt}
      width={width}
      height={height}
      loading={priority ? "eager" : "lazy"}
      decoding={priority ? "sync" : "async"}
      fetchPriority={priority ? "high" : "auto"}
      className={cn(className)}
    />
  );

  if (!sources.webpSrcSet) return img;

  return (
    <picture className="contents">
      <source type="image/webp" srcSet={sources.webpSrcSet} sizes={sizes} />
      {img}
    </picture>
  );
}
