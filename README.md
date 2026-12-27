# Ovellé

A showcase website for an invented home and lifestyle brand, by Milinda Senarath. The landing page is one
room that fills with objects as the day passes from morning to candle light.

The products are not available to buy. Bag, saved items, sign in and orders live in the visitor's
own browser, so the site needs no database, keys or payment account.

## Run it

    npm install
    npm run dev        # http://localhost:3040
    npm run build

## Where things are

- `lib/products.ts` holds all 36 products, colours and search.
- `lib/store.tsx` holds the bag, saved items, sign in and demo orders.
- `components/room.tsx` is the scrolling room.
- `render/` builds every picture as a 3D model in Blender's Python package.

## Pictures

Web pictures are in `public/p` and `public/room`. To make them again:

    cd render
    python -m venv .venv
    .venv/Scripts/python -m pip install bpy==5.3.1 pillow
    bash all.sh                      # every picture, takes a while
    cd .. && npm run pictures        # converts them for the web

One product only: `python products.py moon-vase`
