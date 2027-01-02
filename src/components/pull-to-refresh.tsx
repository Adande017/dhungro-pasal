import { useEffect, useRef, useState, type ReactNode } from "react";
import { brandLogoFallbackSrc, brandLogoSrc } from "@/lib/media";

const THRESHOLD = 98;
const MAX_PULL = 156;

function resist(distance: number): number {
  const raw = Math.max(0, distance);
  return MAX_PULL * (1 - Math.exp(-raw / 110));
}

function pageScrollTop(): number {
  return window.scrollY || document.documentElement.scrollTop || 0;
}

function isInteractiveTarget(target: EventTarget | null): boolean {
  if (!(target instanceof Element)) return false;
  return Boolean(
    target.closest(
      "a, button, input, textarea, select, label, summary, [role='button'], [role='link'], [contenteditable='true']",
    ),
  );
}

function nestedScroller(target: EventTarget | null): HTMLElement | null {
  if (!(target instanceof Element)) return null;
  let node: HTMLElement | null = target instanceof HTMLElement ? target : target.parentElement;
  while (node && node !== document.body && node !== document.documentElement) {
    const style = window.getComputedStyle(node);
    const overflowY = style.overflowY;
    const canScroll =
      (overflowY === "auto" || overflowY === "scroll" || overflowY === "overlay") &&
      node.scrollHeight > node.clientHeight + 1;
    if (canScroll) return node;
    node = node.parentElement;
  }
  return null;
}

function isBlockedTarget(target: EventTarget | null): boolean {
  if (!(target instanceof Element)) return false;
  if (
    target.closest(
      ".pack-shelf, input, textarea, select, [role='dialog'], [role='menu'], .game-fs-stage, .apple-dock, #pasal-assistant-panel",
    )
  ) {
    return true;
  }
  const scroller = nestedScroller(target);
  return Boolean(scroller && scroller.scrollTop > 0);
}

export function PullToRefresh({ children }: { children: ReactNode }) {
  const pullRef = useRef(0);
  const startYRef = useRef(0);
  const startXRef = useRef(0);
  const trackingRef = useRef(false);
  const pullingRef = useRef(false);
  const refreshingRef = useRef(false);
  const frameRef = useRef(0);
  const wheelTimerRef = useRef(0);
  const contentRef = useRef<HTMLDivElement | null>(null);
  const logoRef = useRef<HTMLImageElement | null>(null);
  const indicatorRef = useRef<HTMLDivElement | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    const content = contentRef.current;
    const logo = logoRef.current;
    const indicator = indicatorRef.current;
    if (!content || !logo || !indicator) return;

    const apply = (pull: number, spinning: boolean) => {
      pullRef.current = pull;
      const progress = Math.min(1, pull / THRESHOLD);
      if (pull > 0 || spinning) {
        content.style.transform = `translate3d(0, ${pull}px, 0)`;
        content.style.willChange = "transform";
      } else {
        content.style.transform = "";
        content.style.willChange = "";
      }
      indicator.style.opacity = pull > 2 || spinning ? "1" : "0";
      const stretchY = 1 + progress * 0.55;
      const squashX = 1 - progress * 0.2;
      logo.style.transform = `translate3d(0, ${Math.max(0, pull * 0.22)}px, 0) scale(${squashX}, ${stretchY})`;
    };

    const snapBack = (from: number) => {
      const start = performance.now();
      const duration = 420;
      const tick = (now: number) => {
        const t = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - t, 3);
        const bounce = Math.sin(t * Math.PI) * 10 * (1 - t);
        apply(Math.max(0, from * (1 - eased) - bounce * 0.12), false);
        if (t < 1) {
          frameRef.current = requestAnimationFrame(tick);
        } else {
          apply(0, false);
        }
      };
      cancelAnimationFrame(frameRef.current);
      frameRef.current = requestAnimationFrame(tick);
    };

    const beginRefresh = () => {
      refreshingRef.current = true;
      setRefreshing(true);
      apply(THRESHOLD, true);
      logo.classList.add("ptr-logo-spin");
      window.setTimeout(() => {
        window.location.reload();
      }, 520);
    };

    const startGesture = (x: number, y: number, target: EventTarget | null, fromMouse: boolean) => {
      if (refreshingRef.current) return;
      if (pageScrollTop() > 0) return;
      if (isBlockedTarget(target)) return;
      if (fromMouse && isInteractiveTarget(target)) return;
      trackingRef.current = true;
      pullingRef.current = false;
      startYRef.current = y;
      startXRef.current = x;
    };

    const moveGesture = (x: number, y: number, event: Event, fromMouse: boolean) => {
      if (!trackingRef.current || refreshingRef.current) return false;
      const dy = y - startYRef.current;
      const dx = x - startXRef.current;
      if (!pullingRef.current) {
        if (Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) {
          trackingRef.current = false;
          return false;
        }
        const startPullAt = fromMouse ? 16 : 8;
        if (dy < startPullAt || pageScrollTop() > 0) return false;
        if (fromMouse && window.getSelection()?.toString()) {
          trackingRef.current = false;
          return false;
        }
        pullingRef.current = true;
      }
      if (dy <= 0) {
        apply(0, false);
        return false;
      }
      event.preventDefault();
      apply(resist(dy), false);
      return true;
    };

    const endGesture = () => {
      if (!trackingRef.current) return;
      const pull = pullRef.current;
      const wasPulling = pullingRef.current;
      trackingRef.current = false;
      pullingRef.current = false;
      if (!wasPulling) return;
      if (pull >= THRESHOLD) beginRefresh();
      else snapBack(pull);
    };

    const onTouchStart = (event: TouchEvent) => {
      if (event.touches.length !== 1) return;
      const touch = event.touches[0];
      startGesture(touch.clientX, touch.clientY, event.target, false);
    };
    const onTouchMove = (event: TouchEvent) => {
      if (event.touches.length !== 1) return;
      const touch = event.touches[0];
      moveGesture(touch.clientX, touch.clientY, event, false);
    };
    const onTouchEnd = () => endGesture();

    const onMouseDown = (event: MouseEvent) => {
      if (event.button !== 0) return;
      startGesture(event.clientX, event.clientY, event.target, true);
    };
    const onMouseMove = (event: MouseEvent) => {
      if (!trackingRef.current) return;
      moveGesture(event.clientX, event.clientY, event, true);
    };
    const onMouseUp = () => endGesture();

    const onWheel = (event: WheelEvent) => {
      if (event.ctrlKey || event.metaKey) return;
      if (refreshingRef.current || pageScrollTop() > 0) return;
      if (event.deltaY >= 0) return;
      if (isBlockedTarget(event.target)) return;
      event.preventDefault();
      const next = resist(-event.deltaY * 0.35 + pullRef.current);
      apply(Math.min(THRESHOLD - 8, next), false);
      window.clearTimeout(wheelTimerRef.current);
      wheelTimerRef.current = window.setTimeout(() => {
        if (refreshingRef.current) return;
        snapBack(pullRef.current);
      }, 90);
    };

    window.addEventListener("touchstart", onTouchStart, { passive: true });
    window.addEventListener("touchmove", onTouchMove, { passive: false });
    window.addEventListener("touchend", onTouchEnd);
    window.addEventListener("touchcancel", onTouchEnd);
    window.addEventListener("mousedown", onMouseDown);
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);
    window.addEventListener("wheel", onWheel, { passive: false });
    return () => {
      cancelAnimationFrame(frameRef.current);
      window.clearTimeout(wheelTimerRef.current);
      window.removeEventListener("touchstart", onTouchStart);
      window.removeEventListener("touchmove", onTouchMove);
      window.removeEventListener("touchend", onTouchEnd);
      window.removeEventListener("touchcancel", onTouchEnd);
      window.removeEventListener("mousedown", onMouseDown);
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseup", onMouseUp);
      window.removeEventListener("wheel", onWheel);
    };
  }, []);

  return (
    <div className="ptr-root">
      <div ref={indicatorRef} className="ptr-indicator" aria-hidden={!refreshing}>
        <picture className="contents">
          <source srcSet={brandLogoSrc()} type="image/webp" />
          <img
            ref={logoRef}
            src={brandLogoFallbackSrc()}
            alt=""
            width={56}
            height={56}
            draggable={false}
            className="ptr-logo"
          />
        </picture>
        <span className="sr-only">{refreshing ? "Refreshing" : "Pull to refresh"}</span>
      </div>
      <div ref={contentRef} className="ptr-content">
        {children}
      </div>
    </div>
  );
}
