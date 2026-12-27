"use client";

import Image from "next/image";
import Link from "next/link";
import { useState, type FormEvent } from "react";
import { money } from "@/lib/products";
import { delivery, useStore, type Order } from "@/lib/store";

export function Checkout() {
  const { items, subtotal, ready, placeOrder, user } = useStore();
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState<Order | null>(null);
  const [pay, setPay] = useState<"card" | "cash">("card");
  const ship = delivery(subtotal);

  if (done)
    return (
      <section className="plain thanks">
        <h1>Thank you</h1>
        <p>Demo order {done.id} is placed, for {money(done.total)}. No money moved and nothing will be sent, but it would have been a good choice.</p>
        <div className="acts"><Link className="btn" href="/account">See the order</Link><Link className="line" href="/shop">Back to the shop</Link></div>
      </section>
    );
  if (!ready) return <section className="plain" />;
  if (!items.length)
    return (
      <section className="plain">
        <h1>Checkout</h1>
        <p>Your bag is empty, so there is nothing to pay for yet.</p>
        <div className="acts"><Link className="btn" href="/shop">Look around the shop</Link></div>
      </section>
    );

  const submit = (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    // A short wait stands in for the payment provider.
    setTimeout(() => {
      setDone(placeOrder());
      setBusy(false);
      window.scrollTo(0, 0);
    }, 1400);
  };

  return (
    <div className="check">
      <form onSubmit={submit}>
        <h1>Checkout</h1>
        <p className="demo">This is a demo. No payment is taken, and what you type stays in this browser tab.</p>
        <fieldset>
          <legend>Where should it go?</legend>
          <label className="wide">Full name<input name="name" autoComplete="off" required defaultValue={user ?? "Demo Guest"} /></label>
          <label className="wide">Email<input name="email" type="email" autoComplete="off" required defaultValue="guest@ovelle.example" /></label>
          <label className="wide">Address<input name="address" autoComplete="off" required defaultValue="12 Example Lane" /></label>
          <label>City<input name="city" autoComplete="off" required defaultValue="Colombo" /></label>
          <label>Postcode<input name="post" autoComplete="off" required defaultValue="00300" /></label>
        </fieldset>
        <fieldset>
          <legend>How would you like to pay?</legend>
          <div className="pays">
            <label><input type="radio" name="pay" checked={pay === "card"} onChange={() => setPay("card")} />Card</label>
            <label><input type="radio" name="pay" checked={pay === "cash"} onChange={() => setPay("cash")} />Cash on delivery</label>
          </div>
          {pay === "card" ? (
            <div className="card" role="img" aria-label="Sample payment card ending 4242">
              <span>Ovellé</span>
              <b>4242 4242 4242 4242</b>
              <small>Sample card</small><small>12/34</small>
            </div>
          ) : <p className="wide">You would pay the driver {money(subtotal + ship)} at the door.</p>}
        </fieldset>
        <button className="btn full" disabled={busy}>{busy ? "Placing your order…" : `Place demo order, ${money(subtotal + ship)}`}</button>
      </form>
      <aside aria-label="Order summary">
        <ul className="bag-list">
          {items.map(({ product: p, qty }) => (
            <li key={p.slug}>
              <Image src={`/p/${p.slug}.webp`} alt="" width={160} height={200} sizes="90px" />
              <div><span>{p.name}</span><small>{qty} × {money(p.price)}</small></div>
              <div className="bag-side"><span>{money(p.price * qty)}</span></div>
            </li>
          ))}
        </ul>
        <p className="row"><span>Subtotal</span><span>{money(subtotal)}</span></p>
        <p className="row"><span>Delivery</span><span>{ship ? money(ship) : "Free"}</span></p>
        <p className="row big"><span>Total</span><span>{money(subtotal + ship)}</span></p>
      </aside>
    </div>
  );
}
