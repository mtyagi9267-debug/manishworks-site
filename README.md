# manishworks.com

- `public_html/` — the built site. Upload its contents to Hostinger `public_html` (the `/blog` WordPress folder is separate and untouched).
- `generator/` — Python source. Edit `content_services.py` / `content_core.py`, run `python3 build.py`, and the output lands in `generator/dist`.
