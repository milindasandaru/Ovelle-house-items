"use client";

import Image from "next/image";
import Link from "next/link";
import { bySlug, money } from "@/lib/products";
import { useStore } from "@/lib/store";
import { Tile } from "./tile";

export function Account() {
  const { ready, user, signIn, signOut, orders, saved } = useStore();
  if (!ready) return <section className="plain" />;

  if (!user)
    return (
      <div className="door">
        <div className="door-pic"><Image src="/room/wide-6.webp" alt="" fill sizes="60vw" priority /></div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const name = String(new FormData(e.currentTarget).get("name")).trim();
            signIn(name || "Guest");
          }}
        >
          <h1>Come in</h1>
          <p>Sign in to see your orders and the things you saved.</p>
          <label>First name<input name="name" autoComplete="off" maxLength={24} defaultValue="Guest" required /></label>
          <label>Password<input type="password" autoComplete="off" value="demo-password" readOnly /></label>
          <button className="btn full">Sign in</button>
          <p className="demo">This is a demo account. The password is filled in for you, and your name stays in this browser.</p>
        </form>
      </div>
    );

  const keep = saved.flatMap((s) => bySlug(s) ?? []);
  return (
    <section className="acc">
      <div className="acc-top"><h1>Hello, {user}</h1><button type="button" className="line" onClick={signOut}>Sign out</button></div>
      <h2>Orders</h2>
      {orders.length ? (
        <ul className="orders">
          {orders.map((o) => (
            <li key={o.id}>
              <div><b>{o.id}</b><small>{new Date(o.date).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}</small></div>
              <div className="orders-pics">{o.lines.map((l) => <Image key={l.slug} src={`/p/${l.slug}.webp`} alt={bySlug(l.slug)?.name ?? ""} width={120} height={150} sizes="70px" />)}</div>
              <span>{money(o.total)}</span>
            </li>
          ))}
        </ul>
      ) : <p>No orders yet. <Link className="line" href="/shop">Find something for the room</Link></p>}
      <h2 id="saved">Saved</h2>
      {keep.length ? <div className="grid">{keep.map((p) => <Tile key={p.slug} p={p} />)}</div> : <p>Nothing saved yet. Open a product and choose “Save for later”.</p>}
    </section>
  );
}
