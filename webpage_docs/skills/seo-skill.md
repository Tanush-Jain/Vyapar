# Skill: SEO

Load this whenever a task touches page metadata, routing, or content
structure.

## Per-page requirements (every route in sitemap.md)
- Unique `<title>` — pattern: `{Page Name} | Vyapar — Gated AI Revenue Recovery`
- Unique meta description, 140-160 characters, includes the page's
  actual purpose (not a copy-pasted generic line)
- Canonical `<link rel="canonical">` pointing to the production URL
- Open Graph tags: `og:title`, `og:description`, `og:image` (one
  branded OG image per major page — Home, Product, Trust & Security,
  Demo — not one generic image reused everywhere)

## Site-wide
- `sitemap.xml` generated at build time, includes every public route,
  excludes `/thank-you` (not meant to be discovered/indexed directly)
- `robots.txt` — allow all except `/thank-you`
- JSON-LD structured data:
  - `Organization` schema on Home (name, logo, url, sameAs social links)
  - `FAQPage` schema on `/faq`, matching the 5 visible FAQs exactly —
    never include structured-data FAQs that aren't visible on the page
  - `BreadcrumbList` schema everywhere breadcrumbs render

## Performance (affects SEO ranking, not just UX)
- Images: served via Next.js `<Image>`, proper `width`/`height` to
  avoid layout shift, lazy-loaded below the fold
- Fonts: `font-display: swap`, preloaded for the display font only
- No render-blocking scripts before first paint — cookie consent
  banner and analytics load async, non-blocking

## What NOT to do
- Don't keyword-stuff meta descriptions
- Don't create thin/duplicate-content pages just to pad the sitemap
- Don't add structured data for content that isn't actually on the page
