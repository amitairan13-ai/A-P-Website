# apwebsite: A&P Infotech company website

This repo holds only the company website. The products (DormBook, Apka PG, Retail Book, FBOS) have their own repos; this site describes them and links to them. Never add product app code here.

## Where things are
- `source/build.py`: every page's words, links, email and app URLs. Change it, then run `python3 source/build.py website`. Never edit the `.html` files by hand.
- `website/styles.css`, `website/main.js`, `website/clock.js`: written by hand. `clock.js` runs first and picks day (6 am to 6 pm on the visitor's clock) or night; a visitor's own choice lasts for that visit.
- `source/street/`: the street, modelled in Blender. `render.py` makes one picture, `develop.py` cleans it, mixes the lamps and writes `website/assets/street/`. `/assets` is cached for 7 days, so after a change give the pictures new names in `develop.py` and in `pic()` in `build.py`.
- `website/assets/street/`: five views (wide, dorm, pg, shop, cafe) by day and by night, plus the wide view with lamps off. `-l` is for wide screens, `-p` for upright ones. Only the set for the current time is downloaded.
- `website/assets/shots/`: real app screens filled with made-up names. Never use real customer data.
- `vercel.json`: output folder and security policy.

## Rules
- DormBook, Apka PG (आपका PG) and Retail Book are live. FBOS is coming soon: no price, trial or "live" claim for it.
- DormBook: free for 30 days, then the owner quotes a price. The app is the source of truth for prices.
- Animate only `transform` and `opacity`. Every image has width, height, AVIF and WebP; below the first screen it is lazy.
- No invented customers, numbers, reviews or logos. List a feature only if the product has it.
- The security policy blocks inline scripts, inline styles and files from other sites. Keep every file in `website/`.
- The page must be complete with JavaScript off and with reduced motion. There is no live 3D on the site: it caused lag, so keep it that way.
- Check 320, 390, 768, 1280 and 1920 px for sideways scroll before finishing.
- This repo is public: no keys, passwords, customer data or private business notes.

## Still to do
- Real text for the privacy policy, terms and refund pages.
