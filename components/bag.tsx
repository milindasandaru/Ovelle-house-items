"use client";

import Image from "next/image";
import Link from "next/link";
import { money } from "@/lib/products";
import { FREE_OVER, useStore } from "@/lib/store";
import { Panel } from "./panel";

export function Qty({ value, onChange, name }: { value: number; onChange: (n: number) => void; name: string }) {
  return (
    <span className="qty">
      <button type="button" aria-label={`One less ${name}`} onClick={() => onChange(value - 1)}>−</button>
      <span aria-live="polite">{value}</span>
      <button type="button" aria-label={`One more ${name}`} onClick={() => onChange(value + 1)} disabled={value >= 9}>+</button>
    </span>
  );
}

export function Bag() {
  const { bagOpen, setBagOpen, items, setQty, subtotal } = useStore();
  const close = () => setBagOpen(false);
  const left = FREE_OVER - subtotal;

  return (
    <Panel open={bagOpen} onClose={close} label="Your bag">
      <div className="panel-top">
        <h2>Your bag</h2>
        <button type="button" className="quiet" onClick={close}>Close</button>
      </div>
      {items.length === 0 ? (
        <div className="bag-empty">
          <p>Your bag is empty.</p>
          <Link className="btn" href="/shop" onClick={close}>Look around the shop</Link>
        </div>
      ) : (
        <>
          <ul className="bag-list">
            {items.map(({ product: p, qty }) => (
              <li key={p.slug}>
                <Link href={`/shop/${p.slug}`} onClick={close}>
                  <Image src={`/p/${p.slug}.webp`} alt="" width={160} height={200} sizes="110px" />
                </Link>
                <div>
                  <Link href={`/shop/${p.slug}`} onClick={close}>{p.name}</Link>
                  <small>{p.colour} {p.material.toLowerCase()}</small>
                  <Qty value={qty} name={p.name} onChange={(n) => setQty(p.slug, n)} />
                </div>
                <div className="bag-side">
                  <span>{money(p.price * qty)}</span>
                  <button type="button" className="quiet" onClick={() => setQty(p.slug, 0)}>Remove</button>
                </div>
              </li>
            ))}
          </ul>
          <div className="bag-foot">
            <p className="bag-free">{left > 0 ? `${money(left)} more for free delivery` : "Delivery is free on this order"}</p>
            <div className="ship" aria-hidden><i style={{ transform: `scaleX(${Math.min(1, subtotal / FREE_OVER)})` }} /></div>
            <p className="row big"><span>Subtotal</span><span>{money(subtotal)}</span></p>
            <Link className="btn full" href="/checkout" onClick={close}>Go to checkout</Link>
          </div>
        </>
      )}
    </Panel>
  );
}
