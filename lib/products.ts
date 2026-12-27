import tones from "./tones.json";

export const CATEGORIES = [
  { id: "candles", name: "Candles", line: "Light them a little before you need them." },
  { id: "tableware", name: "Tableware", line: "Plates that stack and glass that holds the afternoon." },
  { id: "vases", name: "Vases", line: "Hand-turned stoneware. One branch is enough." },
  { id: "cushions", name: "Cushions", line: "Linen, bouclé and velvet, filled to be leaned on." },
  { id: "throws", name: "Throws", line: "For the arm of the sofa, and for cold feet." },
  { id: "gifts", name: "Accessories", line: "Small things for a shelf, or for someone else’s." },
] as const;

export type CategoryId = (typeof CATEGORIES)[number]["id"];

export const COLOURS = {
  Ivory: "#e4dac9",
  Sand: "#c9b595",
  Clay: "#a9795c",
  Cocoa: "#5f4637",
  Moss: "#75704f",
  Amber: "#b9793d",
  Smoke: "#94897a",
} as const;
export type Colour = keyof typeof COLOURS;

export type Material = "Stoneware" | "Glass" | "Wax" | "Linen" | "Wool" | "Cotton" | "Velvet" | "Bouclé" | "Wood" | "Stone" | "Brass" | "Paper";

export type Product = {
  slug: string;
  name: string;
  category: CategoryId;
  price: number;
  colour: Colour;
  material: Material;
  size: string;
  text: string;
  care: string;
  tone: string;
};

type Row = [string, string, CategoryId, number, Colour, Material, string, string, string];

const rows: Row[] = [
  ["umber-candle", "Umber candle", "candles", 48, "Clay", "Stoneware", "9 × 10 cm, burns 45 hours", "Black tea, cedar and a little smoke, poured into a stoneware cup with an oak lid. When the wax is gone, the cup stays.", "Trim the wick to 5 mm. Let the wax melt to the edge the first time."],
  ["fig-shade-candle", "Fig Shade candle", "candles", 42, "Sand", "Glass", "9 × 11 cm, burns 50 hours", "Green fig leaf and warm earth. The tinted glass turns the flame a deeper gold as it burns down.", "Trim the wick to 5 mm. Rinse the glass and reuse it as a tumbler."],
  ["cedar-bowl-candle", "Cedar bowl candle", "candles", 78, "Ivory", "Stoneware", "21 × 12 cm, burns 60 hours", "Three wicks in a wide, low bowl. Made for the middle of a table, where it lights faces and not eyes.", "Light all three wicks together so the wax melts evenly."],
  ["pillar-trio", "Pillar trio", "candles", 36, "Sand", "Wax", "7, 12 and 18 cm tall", "Three solid pillars in ivory, sand and clay. Unscented, so they can sit beside food.", "Stand on a plate or tray. Keep out of direct sun."],
  ["amber-diffuser", "Amber diffuser", "candles", 54, "Amber", "Glass", "200 ml, lasts 3 months", "Orange peel, vetiver and amber in a small apothecary bottle. For rooms where a flame can’t be left alone.", "Turn the reeds once a week for a stronger scent."],
  ["taper-pair", "Taper pair", "candles", 64, "Amber", "Brass", "Holders 5 and 9 cm tall", "Two turned brass holders at different heights, with a pair of long ivory tapers. The brass darkens with handling.", "Wipe with a dry cloth. Polish only if you miss the shine."],

  ["ridge-plates", "Ridge plate set", "tableware", 128, "Clay", "Stoneware", "3 dinner, 3 side, 1 bowl", "Seven pieces in three glazes that are meant to be mixed. The rim is raised just enough to stop a sauce.", "Dishwasher and microwave safe."],
  ["hollow-bowls", "Hollow bowls", "tableware", 86, "Ivory", "Stoneware", "Set of 4, 13 to 18 cm", "Four nesting bowls, deep enough for soup and wide enough for salad. Each is thrown by hand, so no two rims match.", "Dishwasher and microwave safe."],
  ["morning-cups", "Morning cups", "tableware", 44, "Ivory", "Stoneware", "Set of 2, 300 ml", "A pair of heavy cups with a handle that fits three fingers. One pale, one dark, so you know whose is whose.", "Dishwasher and microwave safe."],
  ["smoke-carafe", "Smoke carafe", "tableware", 72, "Smoke", "Glass", "1 litre, with 1 glass", "Mouth-blown smoked glass with a wide neck that pours without dripping. It comes with one glass for the bedside.", "Wash by hand in warm water."],
  ["dune-tumblers", "Dune tumblers", "tableware", 58, "Amber", "Glass", "Set of 3, 280 ml", "Softly ribbed tumblers in honey, smoke and rust. Put them near a window and they colour the table.", "Wash by hand in warm water."],
  ["poured-pitcher", "Poured pitcher", "tableware", 68, "Ivory", "Stoneware", "19 cm tall, 1.4 litres", "A generous jug for water, milk or a handful of garden stems. The spout is pulled by hand while the clay is wet.", "Dishwasher safe."],

  ["tall-reed-vase", "Tall reed vase", "vases", 96, "Cocoa", "Stoneware", "12 × 26 cm", "A narrow neck that holds two or three long branches exactly where you put them. Unglazed outside, sealed inside.", "Rinse with warm water. Dry upside down."],
  ["moon-vase", "Moon vase", "vases", 142, "Ivory", "Stoneware", "19 × 20 cm", "Round, a little uneven, and good with nothing in it at all. Thrown in two halves and joined by hand.", "Wipe with a damp cloth."],
  ["fluted-vase", "Fluted vase", "vases", 88, "Clay", "Stoneware", "12 × 22 cm", "Deep vertical ridges, carved one at a time, that change with the light through the day.", "Brush dust from the ridges with a soft brush."],
  ["halo-vase", "Halo vase", "vases", 110, "Sand", "Stoneware", "20 × 25 cm", "A hollow ring with a small neck for a single stem. It frames whatever stands behind it.", "Rinse with warm water."],
  ["footed-bowl", "Footed bowl", "vases", 92, "Cocoa", "Stoneware", "23 × 11 cm", "A wide bowl on a turned foot. It lifts fruit, keys or nothing in particular off the table.", "Wipe with a damp cloth."],
  ["balance-sculpture", "Balance sculpture", "vases", 164, "Sand", "Stone", "15 × 21 cm", "Three stones and a brass bead on a travertine base. They look stacked, but they are pinned, so you can dust.", "Dust with a dry cloth."],

  ["washed-linen-cushion", "Washed linen cushion", "cushions", 62, "Sand", "Linen", "45 × 45 cm", "Heavy linen, washed until it goes soft. It creases, and that is the point.", "Cover washes at 30°. Dry flat."],
  ["boucle-cushion", "Bouclé cushion", "cushions", 74, "Ivory", "Bouclé", "45 × 45 cm", "Looped wool with a deep, uneven pile. The one everybody picks up first.", "Dry clean the cover."],
  ["ticking-stripe-cushion", "Ticking stripe cushion", "cushions", 66, "Cocoa", "Linen", "45 × 45 cm", "The stripe of old mattress covers, woven rather than printed, in cocoa on oatmeal.", "Cover washes at 30°. Dry flat."],
  ["clay-lumbar-cushion", "Clay lumbar cushion", "cushions", 58, "Clay", "Linen", "60 × 35 cm", "Long and low, for the small of your back or the front of a bed.", "Cover washes at 30°. Dry flat."],
  ["moss-velvet-cushion", "Moss velvet cushion", "cushions", 78, "Moss", "Velvet", "45 × 45 cm", "Cotton velvet in a dry, dusty green. It goes from olive to grey as the evening comes in.", "Dry clean the cover."],
  ["cocoa-knit-pair", "Cocoa knit pair", "cushions", 118, "Cocoa", "Wool", "48 × 48 and 42 × 29 cm", "A chunky knitted square with a plain linen cushion to sit in front of it. Two textures, one decision.", "Dry clean the knit. Linen washes at 30°."],

  ["fringe-wool-throw", "Fringe wool throw", "throws", 148, "Sand", "Wool", "130 × 180 cm", "Soft lambswool with a hand-twisted fringe. Light enough to sleep under.", "Air it outside. Dry clean once a year."],
  ["waffle-blanket", "Waffle blanket", "throws", 112, "Ivory", "Cotton", "150 × 200 cm", "Deep cotton waffle that traps warm air. Good on a bed in July, and under a duvet in January.", "Washes at 40°. It gets softer."],
  ["field-stripe-throw", "Field stripe throw", "throws", 136, "Sand", "Wool", "130 × 180 cm", "Wide cocoa bands on undyed wool, like a ploughed field from far away.", "Air it outside. Dry clean once a year."],
  ["draped-linen-throw", "Draped linen throw", "throws", 98, "Clay", "Linen", "140 × 220 cm", "A long piece of plain linen for the end of a bed, a table or a warm evening outside.", "Washes at 40°. Do not iron."],
  ["cocoa-knit-throw", "Cocoa knit throw", "throws", 172, "Cocoa", "Wool", "120 × 170 cm", "The heavy one. A thick rib knit that stays where you put it.", "Fold it, never hang it. Dry clean."],
  ["rolled-quilts", "Rolled quilt", "throws", 124, "Moss", "Cotton", "140 × 200 cm, one quilt", "A thin padded quilt that rolls up small. Comes in moss, clay or ivory.", "Washes at 40°. Dry flat."],

  ["travertine-tray", "Travertine tray", "gifts", 94, "Ivory", "Stone", "36 × 19 cm", "Cut from one block, with the holes left open. It turns a candle and a dish of keys into a place.", "Wipe with water only. Avoid lemon and vinegar."],
  ["oak-keepsake-box", "Oak keepsake box", "gifts", 86, "Clay", "Wood", "25 × 17 × 10 cm", "Oiled oak with a loose lid and a brass knob. For letters, chargers, or whatever needs hiding.", "Oil once a year."],
  ["arch-bookends", "Arch bookends", "gifts", 118, "Clay", "Stone", "Pair, 14 × 17 cm", "Two solid arches in rose travertine. Heavy enough for cookbooks.", "Wipe with a damp cloth."],
  ["evening-gift-set", "Evening gift set", "gifts", 130, "Sand", "Paper", "Box 25 × 19 × 10 cm", "An Umber candle, a linen napkin and long matches, boxed and tied with a cloth ribbon. A small second box is for something of yours.", "Keep the box. It is made to be used again."],
  ["brass-snuffer-set", "Brass snuffer set", "gifts", 56, "Amber", "Brass", "Snuffer 24 cm", "A brass snuffer, a jar of long matches and a dish to rest them on. No more blowing wax across the table.", "Wipe with a dry cloth."],
  ["round-stone-mirror", "Round stone mirror", "gifts", 156, "Amber", "Brass", "26 × 31 cm", "A round mirror in a brass rim, held up by a block of travertine. For a hallway, or a desk that needs light.", "Clean with a dry microfibre cloth."],
];

export const PRODUCTS: Product[] = rows.map(([slug, name, category, price, colour, material, size, text, care]) => ({
  slug, name, category, price, colour, material, size, text, care,
  tone: (tones as Record<string, string>)[slug] ?? "#c5bbad",
}));

export const bySlug = (slug: string) => PRODUCTS.find((p) => p.slug === slug);
export const categoryName = (id: string) => CATEGORIES.find((c) => c.id === id)?.name ?? "";
export const money = (n: number) => `$${n.toLocaleString("en-US")}`;

/** Products that suit this one: other categories first, nearest colour first. */
export function goesWith(p: Product, count = 3) {
  const order = Object.keys(COLOURS);
  const seen = new Set<string>([p.category]);
  const sorted = PRODUCTS.filter((q) => q.slug !== p.slug).sort(
    (a, b) => Math.abs(order.indexOf(a.colour) - order.indexOf(p.colour)) - Math.abs(order.indexOf(b.colour) - order.indexOf(p.colour)),
  );
  return sorted.filter((q) => !seen.has(q.category) && seen.add(q.category)).slice(0, count);
}

export function search(q: string, list = PRODUCTS) {
  const words = q.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").split(/\s+/).filter(Boolean);
  if (!words.length) return list;
  return list.filter((p) => {
    const hay = `${p.name} ${categoryName(p.category)} ${p.colour} ${p.material} ${p.text}`.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    return words.every((w) => hay.includes(w));
  });
}
