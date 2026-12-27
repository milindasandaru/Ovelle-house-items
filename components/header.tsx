"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { categoryName, money, search } from "@/lib/products";
import { useStore } from "@/lib/store";
import { Panel } from "./panel";

export function Header() {
  const { count, setBagOpen, user, ready } = useStore();
  const [searching, setSearching] = useState(false);
  const [q, setQ] = useState("");
  const path = usePathname();
  const router = useRouter();
  useEffect(() => setSearching(false), [path]);
  const hits = q.trim() ? search(q) : [];

  return (
    <header className={`head ${path === "/" ? "head-home" : ""}`}>
      <nav aria-label="Main">
        <Link href="/shop">Shop</Link>
        <button type="button" onClick={() => setSearching(true)}>Search</button>
      </nav>
      <Link href="/" className="mark" aria-label="Ovellé, home">Ovellé</Link>
      <div className="head-end">
        <Link href="/account">{ready && user ? user : "Sign in"}</Link>
        <button type="button" onClick={() => setBagOpen(true)}>
          Bag{ready && count > 0 ? <span className="count" key={count}>{count}</span> : null}
        </button>
      </div>

      <Panel open={searching} onClose={() => setSearching(false)} side="top" label="Search">
        <form
          className="find"
          role="search"
          onSubmit={(e) => {
            e.preventDefault();
            setSearching(false);
            router.push(`/shop${q.trim() ? `?q=${encodeURIComponent(q.trim())}` : ""}`);
          }}
        >
          <input autoFocus type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Try linen, amber or bowl" aria-label="Search products" />
          <button type="button" className="quiet" onClick={() => setSearching(false)}>Close</button>
        </form>
        <div aria-live="polite">
          {q.trim() && !hits.length ? <p className="find-none">Nothing matches “{q.trim()}”. Try a material, a colour or a room object.</p> : null}
          <ul className="find-hits">
            {hits.slice(0, 5).map((p) => (
              <li key={p.slug}>
                <Link href={`/shop/${p.slug}`} onClick={() => setSearching(false)}>
                  <Image src={`/p/${p.slug}.webp`} alt="" width={240} height={300} sizes="200px" />
                  <span>{p.name}</span>
                  <small>{categoryName(p.category)}, {money(p.price)}</small>
                </Link>
              </li>
            ))}
          </ul>
          {hits.length > 5 ? <Link className="more" href={`/shop?q=${encodeURIComponent(q.trim())}`} onClick={() => setSearching(false)}>See all {hits.length} results</Link> : null}
        </div>
      </Panel>
    </header>
  );
}
