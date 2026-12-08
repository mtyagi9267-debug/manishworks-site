# manishworks.com

- `public_html/` — the live static site, synced from Hostinger on 8 Dec 2026. **This is the source of truth.** Edit these files directly and upload them to Hostinger `public_html` (the `/blog` WordPress folder is separate and not in this repo).
- `generator/` — older Python generator (Nov 2026). It is out of date: the live site has changes it does not produce (logos, service.css, SEO titles, "Related guides" sections). Do not rebuild from it and upload, or those changes will be lost.
- `blog-posts/` — source HTML and featured images for blog posts published to /blog.
- `seo-fixes-titles-and-links.py` — the title and blog-link map applied to the live pages on 8 Dec 2026.
