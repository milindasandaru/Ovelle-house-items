"use client";

import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import tall from "@/lib/hotspots-tall.json";
import wide from "@/lib/hotspots-wide.json";
import { bySlug, money } from "@/lib/products";

gsap.registerPlugin(useGSAP, ScrollTrigger);

const STAGES = [
  { time: 400, title: "Ovellé", text: "Objects for a slower home.", href: "", cta: "" },
  { time: 555, title: "Vases", text: "Hand-turned stoneware. One branch is enough.", href: "/shop?in=vases", cta: "See the vases" },
  { time: 725, title: "Throws", text: "For the arm of the sofa, and for cold feet.", href: "/shop?in=throws", cta: "See the throws" },
  { time: 860, title: "Cushions", text: "Linen, bouclé and velvet, filled to be leaned on.", href: "/shop?in=cushions", cta: "See the cushions" },
  { time: 1000, title: "Tableware", text: "Plates that stack and glass that holds the afternoon.", href: "/shop?in=tableware", cta: "See the tableware" },
  { time: 1100, title: "Candles", text: "Light them a little before you need them.", href: "/shop?in=candles", cta: "See the candles" },
  { time: 1250, title: "Stay in.", text: "Everything in this room is in the shop.", href: "/shop", cta: "Shop the room" },
];

// The stage at which each object has arrived in the room.
const ARRIVES: Record<string, number> = {
  "tall-reed-vase": 1, "moon-vase": 1, "fringe-wool-throw": 2, "ticking-stripe-cushion": 3, "moss-velvet-cushion": 3,
  "ridge-plates": 4, "smoke-carafe": 4, "cedar-bowl-candle": 5, "umber-candle": 5,
};
const HOLD = 1.1; // how long each picture rests, against 1 for each change
const clock = (m: number) => `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(Math.floor(m % 60)).padStart(2, "0")}`;

export function Room() {
  const root = useRef<HTMLElement>(null);
  const time = useRef<HTMLSpanElement>(null);
  const [stage, setStage] = useState(0);

  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const lenis = new Lenis({ lerp: 0.09 });
    lenis.on("scroll", ScrollTrigger.update);
    const tick = (t: number) => {
      if (document.documentElement.hasAttribute("data-locked")) lenis.stop();
      else lenis.start();
      lenis.raf(t * 1000);
    };
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  }, []);

  useGSAP(
    () => {
      const html = document.documentElement;
      const pics = gsap.utils.toArray<HTMLElement>(".room-pic");
      const words = gsap.utils.toArray<HTMLElement>(".room-word");
      const last = STAGES.length - 1;
      const step = 1 + HOLD;
      const total = last * step + HOLD;

      const tl = gsap.timeline({ defaults: { ease: "none" } });
      for (let i = 1; i <= last; i++) {
        const at = (i - 1) * step + HOLD;
        tl.to(pics[i], { opacity: 1, duration: 1, ease: "sine.inOut" }, at);
        tl.to(words[i - 1], { opacity: 0, yPercent: -14, duration: 0.4, ease: "sine.in" }, at - 0.05);
        tl.fromTo(words[i], { opacity: 0, yPercent: 16 }, { opacity: 1, yPercent: 0, duration: 0.5, ease: "sine.out" }, at + 0.5);
      }
      if (!matchMedia("(prefers-reduced-motion: reduce)").matches) tl.fromTo(".room-cover", { scale: 1 }, { scale: 1.07, duration: total }, 0);
      tl.set({}, {}, total);

      let now = -1;
      let night = false; // the room is dark
      let passed = false; // the dark text below the room is behind us
      const paint = () => html.toggleAttribute("data-dark", night && !passed);
      ScrollTrigger.create({
        trigger: root.current,
        start: "top top",
        end: "bottom bottom",
        scrub: 0.4,
        animation: tl,
        onUpdate: (self) => {
          const t = self.progress * total;
          const f = Math.min(last, Math.max(0, (t - HOLD * 0.5) / step));
          const i = Math.floor(f);
          const a = STAGES[i].time;
          const b = STAGES[Math.min(last, i + 1)].time;
          if (time.current) time.current.textContent = clock(a + (b - a) * (f - i));
          const next = Math.max(0, Math.min(last, Math.floor((t - HOLD - 0.6) / step) + 1));
          if (next !== now) setStage((now = next));
          night = t > last * step - 0.45;
          paint();
          html.toggleAttribute("data-scrolled", t > HOLD);
        },
      });
      // Header colours follow the dark text under the room.
      const statement = document.querySelector(".statement");
      const measure = () => {
        const box = statement?.getBoundingClientRect();
        if (!box) return;
        passed = box.bottom < 60;
        html.toggleAttribute("data-past", box.top < 72);
        paint();
      };
      window.addEventListener("scroll", measure, { passive: true });
      measure();
      return () => {
        window.removeEventListener("scroll", measure);
        html.removeAttribute("data-past");
        html.removeAttribute("data-dark");
        html.removeAttribute("data-scrolled");
      };
    },
    { scope: root },
  );

  const spots = (map: Record<string, number[]>, cls: string) =>
    Object.entries(map).filter(([, [x]]) => x > 0.05 && x < 0.95).map(([slug, [x, y]]) => {
      const p = bySlug(slug);
      const on = p && stage >= ARRIVES[slug];
      if (!p) return null;
      return (
        <Link key={cls + slug} href={`/shop/${slug}`} className={`spot ${cls} ${on ? "on" : ""} ${x > 0.72 ? "spot-left" : ""}`} style={{ left: `${x * 100}%`, top: `${y * 100}%` }} tabIndex={on ? 0 : -1} aria-hidden={!on}>
          <i /><span>{p.name}<b>{money(p.price)}</b></span>
        </Link>
      );
    });

  return (
    <section className="room" ref={root} aria-label="The Ovellé room, from morning to night">
      <div className="room-stick">
        <div className="room-cover">
          {STAGES.map((s, i) => (
            <picture key={s.title}>
              <source media="(max-aspect-ratio: 1/1)" srcSet={`/room/tall-${i}.webp`} />
              <img className="room-pic" src={`/room/wide-${i}.webp`} alt={i === 0 ? "A quiet plastered room with a linen sofa and a low stone table in morning light" : ""} fetchPriority={i === 0 ? "high" : "low"} decoding="async" />
            </picture>
          ))}
          {spots(wide, "spot-wide")}
          {spots(tall, "spot-tall")}
        </div>
        <div className="room-words">
          {STAGES.map((s, i) => (
            <div key={s.title} className={`room-word ${i === 0 ? "room-first" : ""}`} data-on={stage === i || undefined}>
              {i === 0 ? <h1>{s.title}</h1> : <h2>{s.title}</h2>}
              <p>{s.text}</p>
              {s.href ? <Link className="line" href={s.href} tabIndex={stage === i ? 0 : -1}>{s.cta}</Link> : null}
            </div>
          ))}
        </div>
        <p className="room-time"><span ref={time}>{clock(STAGES[0].time)}</span><em>Scroll to let the day pass</em></p>
      </div>
    </section>
  );
}
