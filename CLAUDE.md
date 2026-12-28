# apwebsite: A&P Infotech company website

This repo holds only the company website. The products (DormBook, Apka PG, Retail Book, FBOS) have their own repos; this site describes them and links to them. Never add product app code here.

## Where things are
- `source/build.py`: every page's words, links, email and app URLs. Change it, then run `python3 source/build.py website`. Never edit the `.html` files by hand.
- `website/styles.css`, `website/main.js`: written by hand.
- `source/3d/street.js`: the 3D street. Build: `cd source/3d && npm install && npm run build`. `/assets` is cached for 7 days, so give the output a new number (next: `street-3.js`) in `package.json` and `main.js`.
- `website/assets/street-*.avif` and `.webp`: stills shown before 3D starts and wherever it cannot run. Retake them if the scene changes.
- `website/assets/shots/`: real app screens filled with made-up names. Never use real customer data.
- `vercel.json`: output folder and security policy.

## Rules
- DormBook, Apka PG (आपका PG) and Retail Book are live. FBOS is coming soon: no price, trial or "live" claim for it.
- DormBook: free for 30 days, then the owner quotes a price. The app is the source of truth for prices.
- Animate only `transform` and `opacity`. Every image has width, height, AVIF and WebP; below the first screen it is lazy.
- No invented customers, numbers, reviews or logos. List a feature only if the product has it.
- The security policy blocks inline scripts, inline styles and files from other sites. Keep every file in `website/`.
- The page must be complete with JavaScript off, with no WebGL and with reduced motion. 3D is an extra.
- 3D quality drops itself on slow devices: sharpness, road mirror, bloom, then shadows. Keep that.
- Check 320, 390, 768, 1280 and 1920 px for sideways scroll before finishing.
- This repo is public: no keys, passwords, customer data or private business notes.

## Still to do
- Real text for the privacy policy, terms and refund pages.
