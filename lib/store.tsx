"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { bySlug, type Product } from "./products";

// Everything lives in the visitor's own browser: this is a showcase, so there
// is no server, no real account and no real payment.

export type Line = { slug: string; qty: number };
export type Order = { id: string; date: string; lines: Line[]; total: number };
type Saved = { bag: Line[]; saved: string[]; user: string | null; orders: Order[] };

const EMPTY: Saved = { bag: [], saved: [], user: null, orders: [] };
const KEY = "ovelle";

type Store = Saved & {
  ready: boolean;
  bagOpen: boolean;
  setBagOpen: (v: boolean) => void;
  add: (slug: string, qty?: number) => void;
  setQty: (slug: string, qty: number) => void;
  toggleSaved: (slug: string) => void;
  signIn: (name: string) => void;
  signOut: () => void;
  placeOrder: () => Order;
  items: { product: Product; qty: number }[];
  count: number;
  subtotal: number;
};

const Ctx = createContext<Store | null>(null);

export function StoreProvider({ children }: { children: ReactNode }) {
  const [s, set] = useState<Saved>(EMPTY);
  const [ready, setReady] = useState(false);
  const [bagOpen, setBagOpen] = useState(false);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) set({ ...EMPTY, ...JSON.parse(raw) });
    } catch {
      // Private windows can block storage; the shop still works for this visit.
    }
    setReady(true);
  }, []);

  useEffect(() => {
    if (!ready) return;
    try {
      localStorage.setItem(KEY, JSON.stringify(s));
    } catch {}
  }, [s, ready]);

  const add = useCallback((slug: string, qty = 1) => {
    set((p) => {
      const has = p.bag.find((l) => l.slug === slug);
      const bag = has ? p.bag.map((l) => (l.slug === slug ? { ...l, qty: Math.min(9, l.qty + qty) } : l)) : [...p.bag, { slug, qty }];
      return { ...p, bag };
    });
    setBagOpen(true);
  }, []);

  const setQty = useCallback((slug: string, qty: number) => {
    set((p) => ({ ...p, bag: qty < 1 ? p.bag.filter((l) => l.slug !== slug) : p.bag.map((l) => (l.slug === slug ? { ...l, qty: Math.min(9, qty) } : l)) }));
  }, []);

  const value = useMemo<Store>(() => {
    const items = s.bag.flatMap((l) => {
      const product = bySlug(l.slug);
      return product ? [{ product, qty: l.qty }] : [];
    });
    const subtotal = items.reduce((n, i) => n + i.product.price * i.qty, 0);
    return {
      ...s, ready, bagOpen, setBagOpen, add, setQty, items, subtotal,
      count: items.reduce((n, i) => n + i.qty, 0),
      toggleSaved: (slug) => set((p) => ({ ...p, saved: p.saved.includes(slug) ? p.saved.filter((x) => x !== slug) : [slug, ...p.saved] })),
      signIn: (user) => set((p) => ({ ...p, user })),
      signOut: () => set((p) => ({ ...p, user: null })),
      placeOrder: () => {
        const order: Order = { id: `OV-${String(Date.now()).slice(-6)}`, date: new Date().toISOString(), lines: s.bag, total: subtotal + delivery(subtotal) };
        set((p) => ({ ...p, bag: [], orders: [order, ...p.orders] }));
        return order;
      },
    };
  }, [s, ready, bagOpen, add, setQty]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export const FREE_OVER = 150;
export const delivery = (subtotal: number) => (subtotal === 0 || subtotal >= FREE_OVER ? 0 : 12);

export function useStore() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useStore needs StoreProvider");
  return v;
}
