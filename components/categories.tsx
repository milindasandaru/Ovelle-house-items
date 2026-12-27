"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { CATEGORIES, PRODUCTS } from "@/lib/products";

const FACE: Record<string, string> = {
  candles: "umber-candle", tableware: "poured-pitcher", vases: "halo-vase", cushions: "ticking-stripe-cushion", throws: "rolled-quilts", gifts: "arch-bookends",
};

export function Categories() {
  const [on, setOn] = useState(0);
  return (
    <section className="cats" aria-label="Shop by category">
      <ul>
        {CATEGORIES.map((c, i) => (
          <li key={c.id} data-on={on === i || undefined}>
            <Link href={`/shop?in=${c.id}`} onMouseEnter={() => setOn(i)} onFocus={() => setOn(i)}>
              <Image className="cats-small" src={`/p/${FACE[c.id]}.webp`} alt="" width={300} height={375} sizes="30vw" />
              <span className="cats-name">{c.name}</span>
              <span className="cats-line">{c.line}</span>
              <span className="cats-n">{PRODUCTS.filter((p) => p.category === c.id).length} pieces</span>
            </Link>
          </li>
        ))}
      </ul>
      <div className="cats-pic" aria-hidden>
        {CATEGORIES.map((c, i) => (
          <Image key={c.id} src={`/p/${FACE[c.id]}.webp`} alt="" fill sizes="40vw" quality={85} data-on={on === i || undefined} />
        ))}
      </div>
    </section>
  );
}
