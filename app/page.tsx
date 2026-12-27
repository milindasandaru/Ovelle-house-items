import Image from "next/image";
import Link from "next/link";
import { Categories } from "@/components/categories";
import { Room } from "@/components/room";
import { Tile } from "@/components/tile";
import { bySlug } from "@/lib/products";

const PICKS = ["moon-vase", "cedar-bowl-candle", "fringe-wool-throw", "dune-tumblers", "boucle-cushion", "travertine-tray"].map((s) => bySlug(s)!);

const MATERIALS = [
  { slug: "moon-vase", name: "Stoneware", text: "Fired until it rings when you tap it. The dark flecks are iron in the clay, and they land wherever they like." },
  { slug: "boucle-cushion", name: "Bouclé", text: "Looped yarn, woven loosely, so the surface is never flat and never quite the same twice." },
  { slug: "dune-tumblers", name: "Glass", text: "Coloured in the furnace, not painted. The thicker the wall, the deeper the honey." },
];

export default function Home() {
  return (
    <>
      <Room />
      <section className="statement">
        <p>We make the things a room is missing: something to light, something to pour from, something soft to fall asleep under. <em>Six kinds of object, one quiet set of colours,</em> so anything here can stand next to anything else.</p>
      </section>
      <Categories />
      <section className="mats">
        {MATERIALS.map((m) => (
          <Link key={m.slug} href={`/shop/${m.slug}`} className="mat">
            <Image src={`/p/${m.slug}-2.webp`} alt={`${m.name}, seen close`} width={1000} height={1250} sizes="(max-width: 700px) 100vw, 45vw" quality={85} />
            <h2>{m.name}</h2>
            <p>{m.text}</p>
          </Link>
        ))}
      </section>
      <section className="shelf" aria-labelledby="shelf-title">
        <div className="shelf-top">
          <h2 id="shelf-title">Start with one of these</h2>
          <Link className="line" href="/shop">See all 36 pieces</Link>
        </div>
        <div className="shelf-row" tabIndex={0} aria-label="Picked products, scroll sideways">
          {PICKS.map((p) => <Tile key={p.slug} p={p} />)}
        </div>
      </section>
    </>
  );
}
