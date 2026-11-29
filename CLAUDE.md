# BoxingRise: instructions for Claude

Landing page for BoxingRise, private one-on-one boxing coaching for women in parks in Tel Aviv and central Israel.
Owner and coach: Avi Anihovich (Aviko). **Always answer Avi in Hebrew.**

## The one goal
Every visitor should book a **trial session for 49 ₪ (regular price 250 ₪, confirmed by the owner)** via WhatsApp to **972502734456**.
Everything on the page serves that goal. There is no online payment or booking system. Day and time are only a preference written into the message; the slot is confirmed on WhatsApp.

## Audience and voice
- Women only, 18+, mostly beginners. Hebrew copy addresses her in the feminine form (את, בואי, קובעת).
- Warm, short, confident. No macho tone, no kicks or crowds, no exaggerated promises. Self-defence copy stays realistic ("not a combat course, but a real foundation").
- **Never invent** testimonials, names, photos, prices, qualifications, locations or results. Ask Avi.
- Consent: Avi confirmed (Nov 2026) he has consent from the testimonial writers and the women in the gallery photos. All six gallery photos are real session photos (Yarkon Park and a rooftop), lightly colour-graded.
- Confirmed facts: 30 years in martial arts and combat sports (10 Muay Thai, 5 classic boxing, black belt in Japanese jiu-jitsu). Locations: Yarkon Park, or a park near her home in the centre. 60-minute sessions. Payment by Bit, PayBox or cash. Three real testimonials, shown in this order: Victoria, Oksana, Maria (names confirmed by Avi; the photo files are still named review-victoria/maria/neta by position).

## Look
Black and gold luxury with a warm park feel. Hebrew headings: "Assistant Display" (`fonts/assistant-800.woff`); English headings: Bebas Neue; body: Heebo. Gold accents, never gold everywhere.
Two white sections break the dark page: "מכירה את זה?" and "אף פעם לא התאגרפת? מושלם." (class `cream`, now plain white).
Do not change the logo (`brand/`).
Avi likes to choose: for a new visual idea, show several options (a preview switcher on the real page works well), then keep only the one he picks.

## How the site is built
- Static site, no framework, no dependencies. **Edit `src/`, never the generated HTML**, then run `python3 src/build.py`.
  - `src/content.py`: all copy, Hebrew (`HE`) and English (`EN`). Keep both languages in sync.
  - `src/config.json`: WhatsApp number and messages, prices, analytics provider.
  - `src/legal.py`: legal pages and health declaration (drafts; a lawyer still needs to review them).
  - `src/build.py`: templates. Bump `VER` on every CSS/JS change (cache busting).
  - `assets/site.css`, `assets/site.js`: style and behaviour. New CSS usually goes at the end of the file, so check for later rules that override it (several hero rules use `!important`).
- Media: when you replace a photo or video, give it a new file name: `/media/*` is cached in browsers for 30 days, so a reused name keeps showing the old file.
- Media: `media/` (videos converted from iPhone HLG with the ffmpeg tonemap chain `zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`).
- Respect `prefers-reduced-motion`, keep one H1 per page, alt text on every image, visible focus states, RTL for Hebrew and LTR for English.

## Hosting and deploy
- GitHub repo `Aviko22/BoxingRIse`. **Branch `rebuild` is the live site**; `main` is the old site, don't use it.
- Cloudflare Pages project `boxingrise`, production branch `rebuild`, no build command (the built files are committed). Pushing to `rebuild` updates https://boxingrise.com within a minute or two. Any other branch gets a preview at `<branch>.boxingrise.pages.dev`.
- Domain at Namecheap, DNS on Cloudflare.
- English home is `/en/` (with the slash; Cloudflare redirects `/en`).
- Analytics: Google Analytics 4, measurement ID G-5ZWKF4YLCX (account "BoxingRise" under aviko2210@gmail.com). Loads only after cookie consent. Custom events: whatsapp_click, trial_booking_click, hero_cta_click, faq_interaction, language_switch. Enhanced-measurement outbound clicks are off (the wa.me URL carries the message text). Key event: whatsapp_click only (trial_booking_click fires on the same click, so marking both would double-count).
- Before working: `git pull`. Other sessions may have pushed. Work in one session at a time.
- Commit as Avi: `git -c user.name="Avi" -c user.email="aviko2210@gmail.com" commit ...`

## Checking your work
Serve the repo root locally (for example `python3 -m http.server 8770`) and look at it on a phone width (390px) and on desktop, in Hebrew and English. Check: no horizontal scroll, no console errors, WhatsApp links open with the right message, the sticky bar doesn't cover text.

## Local landing pages
- `/yarkon` (Hebrew only, built by `yarkon_page()` in build.py): "אימון אגרוף לנשים בפארק הירקון". Uses only confirmed facts; linked from the Hebrew footer and listed in the sitemap.

## Open items
- Lawyer or insurer review of the health declaration and legal pages.
- New park photo and video shoot.
