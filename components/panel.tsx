"use client";

import { useEffect, useRef, type ReactNode } from "react";

/** Side or top panel on a native dialog, so focus and Escape work by themselves. */
export function Panel({ open, onClose, side = "right", label, children }: { open: boolean; onClose: () => void; side?: "right" | "top" | "bottom"; label: string; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
    document.documentElement.toggleAttribute("data-locked", open);
    return () => document.documentElement.removeAttribute("data-locked");
  }, [open]);

  return (
    <dialog ref={ref} className={`panel panel-${side}`} aria-label={label} data-lenis-prevent onClose={onClose} onClick={(e) => e.target === ref.current && onClose()}>
      <div className="panel-in">{children}</div>
    </dialog>
  );
}
