"use client";

import { useState } from "react";
import { useStore } from "@/lib/store";
import { Qty } from "./bag";

export function Buy({ slug, name }: { slug: string; name: string }) {
  const { add, saved, toggleSaved, ready } = useStore();
  const [n, setN] = useState(1);
  const kept = ready && saved.includes(slug);
  return (
    <div className="buy">
      <Qty value={n} name={name} onChange={(v) => setN(Math.max(1, v))} />
      <button type="button" className="btn" onClick={() => add(slug, n)}>Add to bag</button>
      <button type="button" className="line" aria-pressed={kept} onClick={() => toggleSaved(slug)}>{kept ? "Saved" : "Save for later"}</button>
    </div>
  );
}
