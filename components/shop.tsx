"use client";

import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";
import { CATEGORIES, COLOURS, PRODUCTS, categoryName, money, search, type Colour } from "@/lib/products";
import { Panel } from "./panel";
import { Tile } from "./tile";

const TOP = Math.ceil(Math.max(...PRODUCTS.map((p) => p.price)) / 10) * 10;
const LOW = Math.floor(Math.min(...PRODUCTS.map((p) => p.price)) / 10) * 10;
const SORTS = { picked: "Our order", low: "Price, low to high", high: "Price, high to low", name: "Name, A to Z" } as const;
const list = (v: string | null) => (v ? v.split(",").filter(Boolean) : []);

export function Shop() {
  const params = useSearchParams();
  const [sheet, setSheet] = useState(false);
  const cat = params.get("in") ?? "";
  const q = params.get("q") ?? "";
  const colours = list(params.get("colour"));
  const materials = list(params.get("material"));
  const max = Number(params.get("max")) || TOP;
  const sort = (params.get("sort") ?? "picked") as keyof typeof SORTS;

  // The box keeps its own text while typing, and follows the address otherwise.
  const box = useRef<HTMLInputElement>(null);
  const [typed, setTyped] = useState(q);
  useEffect(() => {
    if (document.activeElement !== box.current) setTyped(q);
  }, [q]);

  // The address holds every choice, so a filtered view can be shared.
  const put = (change: Record<string, string | null>) => {
    const next = new URLSearchParams(window.location.search);
    for (const [k, v] of Object.entries(change)) {
      if (v) next.set(k, v);
      else next.delete(k);
    }
    const s = next.toString();
    window.history.replaceState(null, "", s ? `?${s}` : window.location.pathname);
  };
  const toggle = (key: string, now: string[], v: string) => put({ [key]: (now.includes(v) ? now.filter((x) => x !== v) : [...now, v]).join(",") });

  const key = params.toString();
  const { shown, inCat } = useMemo(() => {
    const inCat = search(q).filter((p) => !cat || p.category === cat);
    const shown = inCat.filter((p) => (!colours.length || colours.includes(p.colour)) && (!materials.length || materials.includes(p.material)) && p.price <= max);
    if (sort === "low") shown.sort((a, b) => a.price - b.price);
    if (sort === "high") shown.sort((a, b) => b.price - a.price);
    if (sort === "name") shown.sort((a, b) => a.name.localeCompare(b.name));
    return { shown, inCat };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const allMaterials = [...new Set(PRODUCTS.map((p) => p.material))].sort();
  const active = colours.length + materials.length + (max < TOP ? 1 : 0);
  const clear = () => put({ colour: null, material: null, max: null });
  const count = (test: (p: (typeof PRODUCTS)[number]) => boolean) => inCat.filter(test).length;

  const filters = (
    <div className="filters">
      <fieldset>
        <legend>Colour</legend>
        {(Object.keys(COLOURS) as Colour[]).map((c) => (
          <label key={c} className={count((p) => p.colour === c) ? "" : "none"}>
            <input type="checkbox" checked={colours.includes(c)} onChange={() => toggle("colour", colours, c)} />
            <i style={{ background: COLOURS[c] }} />{c}<small>{count((p) => p.colour === c)}</small>
          </label>
        ))}
      </fieldset>
      <fieldset>
        <legend>Material</legend>
        {allMaterials.map((m) => (
          <label key={m} className={count((p) => p.material === m) ? "" : "none"}>
            <input type="checkbox" checked={materials.includes(m)} onChange={() => toggle("material", materials, m)} />
            <b />{m}<small>{count((p) => p.material === m)}</small>
          </label>
        ))}
      </fieldset>
      <fieldset className="price">
        <legend>Price</legend>
        <input type="range" min={LOW} max={TOP} step={10} value={max} aria-label="Highest price" aria-valuetext={`Up to ${money(max)}`} onChange={(e) => put({ max: Number(e.target.value) >= TOP ? null : e.target.value })} />
        <p>Up to {money(max)}</p>
      </fieldset>
      {active ? <button type="button" className="line" onClick={clear}>Clear filters</button> : null}
    </div>
  );

  const title = q ? `“${q}”` : cat ? categoryName(cat) : "Everything";
  const line = CATEGORIES.find((c) => c.id === cat)?.line;

  return (
    <div className="shop">
      <div className="shop-top">
        <h1>{title}</h1>
        {line && !q ? <p>{line}</p> : null}
      </div>

      <div className="shop-bar">
        <div className="tabs" role="group" aria-label="Category">
          <button type="button" aria-pressed={!cat} onClick={() => put({ in: null })}>All</button>
          {CATEGORIES.map((c) => <button type="button" key={c.id} aria-pressed={cat === c.id} onClick={() => put({ in: c.id })}>{c.name}</button>)}
        </div>
        <div className="shop-tools">
          <input type="search" ref={box} value={typed} placeholder="Search" aria-label="Search the shop" onChange={(e) => { setTyped(e.target.value); put({ q: e.target.value.trim() || null }); }} />
          <button type="button" className="only-small" onClick={() => setSheet(true)}>Filter{active ? ` (${active})` : ""}</button>
          <label className="sort">
            <span className="sr">Sort by</span>
            <select value={sort} onChange={(e) => put({ sort: e.target.value === "picked" ? null : e.target.value })}>
              {Object.entries(SORTS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </label>
        </div>
      </div>

      <div className="shop-body">
        <aside aria-label="Filters">{filters}</aside>
        <div>
          <p className="shop-n" aria-live="polite">{shown.length} {shown.length === 1 ? "piece" : "pieces"}</p>
          {shown.length ? (
            <div className="grid">{shown.map((p, i) => <Tile key={p.slug} p={p} priority={i < 3} />)}</div>
          ) : (
            <div className="none-found">
              <h2>Nothing fits all of that</h2>
              <p>Try fewer filters, or a wider price.</p>
              <button type="button" className="btn" onClick={() => put({ colour: null, material: null, max: null, q: null })}>Clear search and filters</button>
            </div>
          )}
        </div>
      </div>

      <Panel open={sheet} onClose={() => setSheet(false)} side="bottom" label="Filters">
        <div className="panel-top"><h2>Filter</h2><button type="button" className="quiet" onClick={() => setSheet(false)}>Close</button></div>
        {filters}
        <button type="button" className="btn full" onClick={() => setSheet(false)}>Show {shown.length} {shown.length === 1 ? "piece" : "pieces"}</button>
      </Panel>
    </div>
  );
}
