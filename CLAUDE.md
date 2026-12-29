# apwebsite: A&P Infotech company website

This repo holds only the company website. The products (DormBook, Apka PG, Retail Book, FBOS) have their own repos; this site describes them and links to them. Never add product app code here.

## Where things are
- `source/build.py`: every page's words, links, email and app URLs. Change it, then run `python3 source/build.py website`. Never edit the `.html` files by hand.
- Home page: the walk-in building. `website/walk.js` and `walk.css` (written by hand) move between outside, lobby and the four shops; `clock.js` runs first and picks day (6 am to 6 pm on the visitor's clock) or night. Shop words and links are in `places` in `walk.js`; the plain copy for visitors without JavaScript is in `build.py`.
- `website/styles.css`, `website/main.js`: written by hand, for the product, contact and legal pages. The contact form lives on `contact.html`; old `/#contact` links are sent there.
- `source/building/`: the headquarters, lobby and shops, modelled in Blender. `headquarters.py` and `inside.py` make one picture each, `develop.py` cleans it and writes `website/assets/building/`. `/assets` is cached for 7 days, so after a change give the pictures new names. Door positions in `walk.css` must match the pictures.
- `website/assets/building/`: `-l` is for wide screens, `-p` for upright ones. Only the outside view has day and night.
- `website/assets/shots/`: real app screens filled with made-up names. Never use real customer data.
- `vercel.json`: output folder and security policy.

## Rules
- DormBook, Apka PG (आपका PG) and Retail Book are live. FBOS is coming soon: no price, trial or "live" claim for it.
- DormBook: free for 30 days, then the owner quotes a price. The app is the source of truth for prices.
- Animate only `transform` and `opacity`. Every image has width, height, AVIF and WebP; below the first screen it is lazy.
- The headquarters is an illustration. Never describe it as the real office.
- No invented customers, numbers, reviews or logos. List a feature only if the product has it.
- The security policy blocks inline scripts, inline styles and files from other sites. Keep every file in `website/`.
- The page must be complete with JavaScript off and with reduced motion. There is no live 3D on the site: it caused lag, so keep it that way.
- Check 320, 390, 768, 1280 and 1920 px for sideways scroll before finishing.
- This repo is public: no keys, passwords, customer data or private business notes.

## Still to do
- Real text for the privacy policy, terms and refund pages.
