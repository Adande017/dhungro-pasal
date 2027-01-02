import { ChevronLeft, ChevronRight } from "lucide-react";
import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type PointerEvent as ReactPointerEvent,
  type ReactNode,
} from "react";
import { cn } from "@/lib/utils";

type DragState = {
  pointerId: number;
  startX: number;
  startScroll: number;
  lastX: number;
  lastT: number;
  velocity: number;
  moved: boolean;
};

export function PackShelf({
  children,
  label = "Product shelf",
  className,
}: {
  children: ReactNode;
  label?: string;
  className?: string;
}) {
  const scrollerRef = useRef<HTMLDivElement | null>(null);
  const dragRef = useRef<DragState | null>(null);
  const momentumRef = useRef<number>(0);
  const suppressClickRef = useRef(false);

  const suppressNextClick = useCallback(() => {
    suppressClickRef.current = true;
    window.setTimeout(() => {
      suppressClickRef.current = false;
    }, 80);
  }, []);
  const [canPrev, setCanPrev] = useState(false);
  const [canNext, setCanNext] = useState(true);

  const updateButtons = useCallback(() => {
    const node = scrollerRef.current;
    if (!node) return;
    const max = node.scrollWidth - node.clientWidth;
    setCanPrev(node.scrollLeft > 8);
    setCanNext(max > 8 && node.scrollLeft < max - 8);
  }, []);

  const stopMomentum = useCallback(() => {
    if (momentumRef.current) {
      cancelAnimationFrame(momentumRef.current);
      momentumRef.current = 0;
    }
  }, []);

  const runMomentum = useCallback(
    (velocity: number) => {
      const node = scrollerRef.current;
      if (!node) return;
      stopMomentum();
      let v = velocity;
      const step = () => {
        v *= 0.95;
        node.scrollLeft -= v;
        updateButtons();
        if (Math.abs(v) > 0.35) {
          momentumRef.current = requestAnimationFrame(step);
        } else {
          momentumRef.current = 0;
        }
      };
      momentumRef.current = requestAnimationFrame(step);
    },
    [stopMomentum, updateButtons],
  );

  useEffect(() => {
    const node = scrollerRef.current;
    if (!node) return;
    updateButtons();
    node.addEventListener("scroll", updateButtons, { passive: true });
    window.addEventListener("resize", updateButtons);

    const onWheel = (event: WheelEvent) => {
      if (event.ctrlKey || event.metaKey) return;
      const horizontal = Math.abs(event.deltaX) > Math.abs(event.deltaY);
      const delta = horizontal ? event.deltaX : event.deltaY;
      if (!delta) return;
      const max = node.scrollWidth - node.clientWidth;
      const next = Math.min(max, Math.max(0, node.scrollLeft + delta));
      if (next === node.scrollLeft) return;
      event.preventDefault();
      stopMomentum();
      node.scrollLeft = next;
      updateButtons();
    };
    node.addEventListener("wheel", onWheel, { passive: false });

    const observer = new MutationObserver(() => updateButtons());
    observer.observe(node, { childList: true, subtree: true });

    const releaseCapture = (pointerId: number) => {
      if (node.hasPointerCapture(pointerId)) {
        node.releasePointerCapture(pointerId);
      }
    };

    const finishDrag = (event: PointerEvent) => {
      const drag = dragRef.current;
      releaseCapture(event.pointerId);
      if (!drag || drag.pointerId !== event.pointerId) return;
      dragRef.current = null;
      if (drag.moved) {
        suppressNextClick();
        runMomentum(drag.velocity);
      }
    };
    window.addEventListener("pointerup", finishDrag);
    window.addEventListener("pointercancel", finishDrag);

    return () => {
      node.removeEventListener("scroll", updateButtons);
      node.removeEventListener("wheel", onWheel);
      window.removeEventListener("resize", updateButtons);
      window.removeEventListener("pointerup", finishDrag);
      window.removeEventListener("pointercancel", finishDrag);
      observer.disconnect();
      stopMomentum();
    };
  }, [runMomentum, stopMomentum, suppressNextClick, updateButtons]);

  function onPointerDown(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.pointerType === "touch") return;
    if (event.button !== 0) return;
    const node = scrollerRef.current;
    if (!node) return;
    stopMomentum();
    dragRef.current = {
      pointerId: event.pointerId,
      startX: event.clientX,
      startScroll: node.scrollLeft,
      lastX: event.clientX,
      lastT: performance.now(),
      velocity: 0,
      moved: false,
    };
  }

  function onPointerMove(event: ReactPointerEvent<HTMLDivElement>) {
    const drag = dragRef.current;
    const node = scrollerRef.current;
    if (!drag || !node || drag.pointerId !== event.pointerId) return;
    if (event.buttons === 0) {
      const moved = drag.moved;
      const velocity = drag.velocity;
      dragRef.current = null;
      if (node.hasPointerCapture(event.pointerId)) {
        node.releasePointerCapture(event.pointerId);
      }
      if (moved) {
        suppressNextClick();
        runMomentum(velocity);
      }
      return;
    }
    const dx = event.clientX - drag.startX;
    if (!drag.moved && Math.abs(dx) > 6) {
      drag.moved = true;
      node.setPointerCapture(event.pointerId);
    }
    if (!drag.moved) return;
    node.scrollLeft = drag.startScroll - dx;
    const now = performance.now();
    const dt = Math.max(8, now - drag.lastT);
    drag.velocity = ((event.clientX - drag.lastX) / dt) * 16;
    drag.lastX = event.clientX;
    drag.lastT = now;
  }

  function scrollByCard(direction: -1 | 1) {
    const node = scrollerRef.current;
    if (!node) return;
    stopMomentum();
    const card = node.querySelector<HTMLElement>("[data-shelf-card]");
    const amount = (card?.offsetWidth ?? 280) + 16;
    node.scrollBy({ left: direction * amount, behavior: "smooth" });
  }

  return (
    <div className={cn("pack-shelf-wrap", className)}>
      <div className="mb-3 flex items-center justify-between gap-3">
        <p className="text-xs font-medium text-muted">Swipe, drag, or scroll sideways</p>
        <div className="flex items-center gap-2">
          <button
            type="button"
            className="pack-shelf-btn"
            aria-label="Previous packs"
            disabled={!canPrev}
            onClick={() => scrollByCard(-1)}
          >
            <ChevronLeft className="size-4" />
          </button>
          <button
            type="button"
            className="pack-shelf-btn"
            aria-label="Next packs"
            disabled={!canNext}
            onClick={() => scrollByCard(1)}
          >
            <ChevronRight className="size-4" />
          </button>
        </div>
      </div>
      <div
        ref={scrollerRef}
        className="pack-shelf"
        role="region"
        aria-label={label}
        tabIndex={0}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onDragStart={(event) => event.preventDefault()}
        onClickCapture={(event) => {
          if (suppressClickRef.current) {
            event.preventDefault();
            event.stopPropagation();
          }
        }}
      >
        {children}
      </div>
    </div>
  );
}
