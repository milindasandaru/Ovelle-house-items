import Link from "next/link";

export default function NotFound() {
  return (
    <section className="plain">
      <h1>This shelf is empty</h1>
      <p>The page you asked for isn’t here.</p>
      <div className="acts"><Link className="btn" href="/shop">Go to the shop</Link></div>
    </section>
  );
}
