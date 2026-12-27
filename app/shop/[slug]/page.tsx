import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ViewTransition } from "react";
import { Buy } from "@/components/buy";
import { Tile } from "@/components/tile";
import { PRODUCTS, bySlug, categoryName, goesWith, money } from "@/lib/products";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => PRODUCTS.map((p) => ({ slug: p.slug }));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const p = bySlug((await params).slug);
  return p ? { title: p.name, description: p.text, openGraph: { images: [`/p/${p.slug}.webp`] } } : {};
}

export default async function Page({ params }: Props) {
  const p = bySlug((await params).slug);
  if (!p) notFound();
  return (
    <>
      <article className="prod">
        <div className="prod-pics">
          <div style={{ background: p.tone }}>
            <ViewTransition name={`product-${p.slug}`} share="morph" default="none">
              <Image src={`/p/${p.slug}.webp`} alt={`${p.name} in ${p.colour.toLowerCase()} ${p.material.toLowerCase()}`} width={1000} height={1250} sizes="(max-width: 900px) 100vw, 55vw" quality={85} priority />
            </ViewTransition>
          </div>
          <div style={{ background: p.tone }}>
            <Image src={`/p/${p.slug}-2.webp`} alt={`${p.name}, seen close`} width={1000} height={1250} sizes="(max-width: 900px) 100vw, 55vw" quality={85} />
          </div>
        </div>
        <div className="prod-info">
          <Link className="back" href={`/shop?in=${p.category}`}>{categoryName(p.category)}</Link>
          <h1>{p.name}</h1>
          <p className="prod-price">{money(p.price)}</p>
          <p className="prod-text">{p.text}</p>
          <Buy slug={p.slug} name={p.name} />
          <dl>
            <div><dt>Size</dt><dd>{p.size}</dd></div>
            <div><dt>Material</dt><dd>{p.material}, {p.colour.toLowerCase()}</dd></div>
            <div><dt>Care</dt><dd>{p.care}</dd></div>
            <div><dt>Delivery</dt><dd>$12, or free over $150. Returns within 30 days.</dd></div>
          </dl>
        </div>
      </article>
      <section className="with">
        <h2>Sits well with</h2>
        <div className="grid">{goesWith(p).map((q) => <Tile key={q.slug} p={q} />)}</div>
      </section>
    </>
  );
}
