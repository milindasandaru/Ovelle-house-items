"use client";

import Image from "next/image";
import Link from "next/link";
import { ViewTransition } from "react";
import { COLOURS, money, type Product } from "@/lib/products";
import { useStore } from "@/lib/store";

export function Tile({ p, priority = false, shared = true }: { p: Product; priority?: boolean; shared?: boolean }) {
  const { add } = useStore();
  const main = <Image className="tile-a" src={`/p/${p.slug}.webp`} alt={`${p.name} in ${p.colour.toLowerCase()} ${p.material.toLowerCase()}`} width={800} height={1000} sizes="(max-width: 700px) 50vw, 30vw" priority={priority} />;
  return (
    <article className="tile">
      <div className="tile-pic" style={{ background: p.tone }}>
        <Link href={`/shop/${p.slug}`} tabIndex={-1} aria-hidden>
          {shared ? <ViewTransition name={`product-${p.slug}`} share="morph" default="none">{main}</ViewTransition> : main}
          <Image className="tile-b" src={`/p/${p.slug}-2.webp`} alt="" width={800} height={1000} sizes="(max-width: 700px) 50vw, 30vw" />
        </Link>
        <button type="button" className="tile-add" onClick={() => add(p.slug)} aria-label={`Add ${p.name} to bag`}>Add to bag</button>
      </div>
      <h3><Link href={`/shop/${p.slug}`}>{p.name}</Link></h3>
      <p><i style={{ background: COLOURS[p.colour] }} />{p.material}<span>{money(p.price)}</span></p>
    </article>
  );
}
