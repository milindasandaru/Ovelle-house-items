import Link from "next/link";
import { CATEGORIES } from "@/lib/products";

export function Footer() {
  return (
    <footer className="foot">
      <div className="foot-cols">
        <p className="foot-line">Objects for a slower home.</p>
        <nav aria-label="Shop by category">
          {CATEGORIES.map((c) => <Link key={c.id} href={`/shop?in=${c.id}`}>{c.name}</Link>)}
        </nav>
        <nav aria-label="Your things">
          <Link href="/account">Account</Link>
          <Link href="/account#saved">Saved items</Link>
          <Link href="/checkout">Checkout</Link>
        </nav>
        <p className="foot-note">Ovellé is a showcase website, designed and built by Milinda Senarath. The products are not available to buy.</p>
      </div>
      <p className="foot-mark" aria-hidden>Ovellé</p>
    </footer>
  );
}
