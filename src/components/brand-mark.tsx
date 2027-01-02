import { brandLogoFallbackSrc, brandLogoSrc } from "@/lib/media";
import { cn } from "@/lib/utils";

export function BrandMark({ className }: { className?: string }) {
  return (
    <picture className="contents">
      <source srcSet={brandLogoSrc()} type="image/webp" />
      <img
        src={brandLogoFallbackSrc()}
        alt=""
        width={38}
        height={38}
        decoding="async"
        className={cn("media block shrink-0 rounded-[22%] object-cover", className)}
      />
    </picture>
  );
}
