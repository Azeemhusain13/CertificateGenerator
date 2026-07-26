# The Great Indian Chai Break Uprising — Streamlit edition

A satirical "Certificate of Heroic Weekend Sacrifice" generator. 100% fictional
movement, fictional org, fictional demands — no real event or person is depicted.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this folder to a public (or private) GitHub repo.
2. Go to https://share.streamlit.io → "New app" → point it at `app.py`.
3. Done — you'll get a shareable `*.streamlit.app` URL.

## Optional: nicer fonts
By default the app falls back to clean system serif/mono fonts so it works
anywhere out of the box. For the exact intended look, download these free
fonts from fonts.google.com and drop the `.ttf` files into a `fonts/` folder
next to `app.py`:
- Playfair Display (Bold)
- Cormorant Garamond (Regular, Italic, Bold)
- Courier Prime (Regular, Bold)
- Caveat (Bold) — for the "signature" line

## Notes
- The certificate counter is stored in a local `cert_counter.json` file.
  This works fine for a single running instance, but note that on some
  hosts (like Streamlit Community Cloud) the filesystem can reset when the
  app redeploys or sleeps. For a counter that survives redeploys, swap
  `bump_counter()`/`read_counter()` to use a small hosted DB (e.g. Supabase,
  a Google Sheet, or Streamlit's `st.connection`) instead of the JSON file.
