"""
The Great Indian Corporate Weekend Protest
Certificate of Protest Participation

100% satire. No real protest, party, or person is depicted.
"""

import io
import json
import os
import random
import string
from datetime import date, datetime
import requests

import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from streamlit_js_eval import copy_to_clipboard


GIST_ID = st.secrets["GITHUB_GIST_ID"]
GITHUB_TOKEN = st.secrets["GITHUB_TOKEN"]

GIST_URL = f"https://api.github.com/gists/{GIST_ID}"

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
}

# ------------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------------

CITIES = [
    "New Delhi",
    "Agartala",
    "Ahmedabad",
    "Aizawl",
    "Bangalore",
    "Bilaspur",
    "Bhopal",
    "Calcutta",
    "Chandigarh",
    "Chennai",
    "Davangere",
    "Dharamshala",
    "Guwahati",
    "Hyderabad",
    "Indore",
    "Itanagar",
    "Jadavpur",
    "Jaipur",
    "Jammu",
    "Jodhpur",
    "Kalaburgi",
    "Kurukshetra",
    "Lucknow",
    "Mumbai",
    "Patna",
    "Pune",
    "Prayagraj",
    "Raipur",
    "Rajahmundry",
    "Rampur",
    "Shillong",
    "Surat",
    "Trivandrum",
    "Unnao",
    "Visakhapatnam",
    "Vizianagaram",
]

RANKS = [
    "Weekend Warrior",
    "Protest Veteran",
    "Corporate Activist",
    "Certified Weekend Revolutionary",
    "Voice of the Cubicles",
    "Defender of Work-Life Balance",
    "Employee of the Protest",
    "March Marshal",
    "People's Representative",
    "Certified Democracy Enthusiast",
    "Public Interest Volunteer",
    "LinkedIn Thought Leader",
]

DEMANDS = [
    "Resignation of Union Education Minister Dharmendra Pradhan.",
    "1 cr compensation for each affected student's family.",
    "Withdrawal of all criminal cases against student protesters.",
]

PAPER = (241, 232, 208)
INK = (43, 38, 32)
MAROON = (124, 31, 52)
MAROON_DEEP = (92, 21, 38)
GOLD = (185, 135, 58)
GREEN = (47, 79, 62)

COUNTER_FILE = "cert_counter.json"
FONT_DIR = "fonts"  # optional: put .ttf files here for nicer typography

PROTEST_MIN_DATE = date(2026, 6, 20)
PROTEST_MAX_DATE = date(2026, 7, 25)

W, H = 1440, 1013  # ~1.42 aspect ratio, print-friendly size


# ------------------------------------------------------------------
# FONT HELPERS (falls back gracefully if no .ttf files are provided)
# ------------------------------------------------------------------

SERIF_BOLD_FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
SERIF_REG_FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
]
SERIF_ITALIC_FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
]
MONO_BOLD_FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
]
MONO_REG_FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]


def load_font(candidates, size, system_fallbacks=None):
    """Try preferred .ttf files in FONT_DIR first, then role-appropriate system
    fonts, then Pillow's built-in default as a last resort."""
    for name in candidates:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    for path in (system_fallbacks or []):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def fonts():
    # Drop matching .ttf files into a "fonts/" folder next to app.py for the
    # full intended look (e.g. Playfair Display, Cormorant Garamond, Courier
    # Prime, Caveat from fonts.google.com). Without them, the app still works
    # using clean system serif/mono fonts as a fallback.
    return {
        "title": load_font(["PlayfairDisplay-Bold.ttf", "CormorantGaramond-Bold.ttf"], 46, SERIF_BOLD_FALLBACKS),
        "org": load_font(["CourierPrime-Bold.ttf"], 20, MONO_BOLD_FALLBACKS),
        "sub": load_font(["CormorantGaramond-Italic.ttf"], 22, SERIF_ITALIC_FALLBACKS),
        "body": load_font(["CormorantGaramond-Regular.ttf"], 24, SERIF_REG_FALLBACKS),
        "name": load_font(["CormorantGaramond-Bold.ttf"], 44, SERIF_BOLD_FALLBACKS),
        "small_mono": load_font(["CourierPrime-Regular.ttf"], 16, MONO_REG_FALLBACKS),
        "tiny_mono": load_font(["CourierPrime-Regular.ttf"], 14, MONO_REG_FALLBACKS),
        "rank": load_font(["CourierPrime-Bold.ttf"], 16, MONO_BOLD_FALLBACKS),
        "sig": load_font(["Caveat-Bold.ttf", "CourierPrime-Bold.ttf"], 28, SERIF_ITALIC_FALLBACKS),
    }


# ------------------------------------------------------------------
# COUNTER (simple shared file — fine for a single Streamlit instance;
# note that on some hosts the filesystem resets on redeploy)
# ------------------------------------------------------------------

def bump_counter():

    current = read_counter()

    new_count = current + 1

    updated = json.dumps(
        {"count": new_count},
        indent=2,
    )

    payload = {
        "files": {
            "cert_counter.json": {
                "content": updated
            }
        }
    }

    requests.patch(
        GIST_URL,
        headers=HEADERS,
        json=payload,
        timeout=10,
    )

    return new_count


def read_counter():
    try:
        response = requests.get(GIST_URL, headers=HEADERS, timeout=10)
        response.raise_for_status()

        gist = response.json()

        content = gist["files"]["cert_counter.json"]["content"]

        return json.loads(content)["count"]

    except Exception:
        return 0


def make_cert_id():
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    code = "".join(random.choice(chars) for _ in range(4))
    return f"UCF-{code}-{datetime.now().year}"


# ------------------------------------------------------------------
# DRAWING HELPERS
# ------------------------------------------------------------------

def centered_text(draw, cx, y, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def draw_chakra(img, cx, cy, r):
    """Ashoka Chakra parody: spokes tipped with small 'chai cup' circles."""
    draw = ImageDraw.Draw(img)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=MAROON, width=4)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=MAROON)
    spokes = 12
    for i in range(spokes):
        import math
        angle = math.radians((360 / spokes) * i - 90)
        x2 = cx + r * 0.82 * math.cos(angle)
        y2 = cy + r * 0.82 * math.sin(angle)
        draw.line([cx, cy, x2, y2], fill=MAROON, width=2)
        # tiny "chai cup" as a small circle + handle notch
        cup_r = 5
        draw.ellipse([x2 - cup_r, y2 - cup_r, x2 + cup_r, y2 + cup_r], fill=MAROON_DEEP, outline=GOLD)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        w = draw.textbbox((0, 0), trial, font=font)[2]
        if w <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ------------------------------------------------------------------
# CERTIFICATE RENDERING
# ------------------------------------------------------------------

def generate_certificate(name, city, rank, cert_id, protest_date, issued_now):
    F = fonts()
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # outer + inner border frame
    draw.rectangle([10, 10, W - 10, H - 10], outline=MAROON, width=6)
    draw.rectangle([34, 34, W - 34, H - 34], outline=GOLD, width=2)

    date_str = protest_date.strftime("%d %B %Y")
    issued_date_str = issued_now.strftime("%d %B %Y")
    issued_time_str = issued_now.strftime("%I:%M %p")

    # top row: cert id / date
    draw.text((60, 50), f"CERT ID: {cert_id}", font=F["tiny_mono"], fill=MAROON)
    id_w = draw.textbbox((0, 0), date_str, font=F["tiny_mono"])[2]
    draw.text((W - 60 - id_w, 50), date_str, font=F["tiny_mono"], fill=MAROON)

    cx = W // 2
    draw_chakra(img, cx, 130, 58)
    draw = ImageDraw.Draw(img)  # refresh after chakra drawing

    y = 205
    y += centered_text(draw, cx, y, "ALL INDIA CORPORATE PROTEST ASSOCIATION · EST. DURING A TEA BREAK",
                        F["org"], GREEN) + 14
    y += centered_text(draw, cx, y, "Certificate of Protest Participation", F["title"], INK) + 8
    y += centered_text(draw, cx, y, "This certifies that the following employee voluntarily sacrificed their weekend for a greater cause.",
                        F["sub"], (90, 81, 66)) + 26

    # name
    name_w = draw.textbbox((0, 0), name, font=F["name"])[2]
    draw.text((cx - name_w / 2, y), name, font=F["name"], fill=MAROON_DEEP)
    y += 60
    draw.line([cx - name_w / 2 - 10, y, cx + name_w / 2 + 10, y], fill=GOLD, width=3)
    y += 20

    # First line with highlighted city and date
    date_text = protest_date.strftime("%d %B %Y")
    normal_font = F["body"]
    bold_font = F["name"]

    intro_text = "participated in the protest held at "
    date_prefix = " on "
    end_text = "."

    intro_w = draw.textbbox((0,0), intro_text, font=normal_font)[2]
    city_w = draw.textbbox((0,0), city, font=bold_font)[2]
    dp_w = draw.textbbox((0,0), date_prefix, font=normal_font)[2]
    date_w = draw.textbbox((0,0), date_text, font=bold_font)[2]
    end_w = draw.textbbox((0,0), end_text, font=normal_font)[2]

    total = intro_w + city_w + dp_w + date_w + end_w
    x = cx - total/2

    draw.text((x,y), intro_text, font=normal_font, fill=INK)
    x += intro_w

    draw.text((x,y), city, font=bold_font, fill=MAROON_DEEP)
    draw.line((x, y+48, x+city_w, y+48), fill=GOLD, width=2)
    x += city_w

    draw.text((x,y), date_prefix, font=normal_font, fill=INK)
    x += dp_w

    draw.text((x,y), date_text, font=bold_font, fill=MAROON_DEEP)
    draw.line((x, y+48, x+date_w, y+48), fill=GOLD, width=2)
    x += date_w

    draw.text((x,y), end_text, font=normal_font, fill=INK)
    y += 65

    body = ("The participant joined fellow employees and students in peacefully "
            "expressing support for accountability, justice, and a better future. "
            "This certificate is a light-hearted keepsake commemorating their "
            "participation and is perfect for sharing on LinkedIn.")

    for line in wrap_text(draw, body, F["body"], 980):
        y += centered_text(draw, cx, y, line, F["body"], INK) + 6

    y += 14
    # rank badge
    rank_text = f"RANK: {rank.upper()}"
    rw = draw.textbbox((0, 0), rank_text, font=F["rank"])[2]
    pad = 16
    draw.rounded_rectangle([cx - rw / 2 - pad, y, cx + rw / 2 + pad, y + 34], radius=17, fill=GREEN)
    draw.text((cx - rw / 2, y + 8), rank_text, font=F["rank"], fill=PAPER)
    y += 60

    # demands block
    dx = 90
    for d in DEMANDS:
        draw.text((dx, y), f"- {d}", font=F["body"], fill=(74, 68, 54))
        y += 28

    # footer: signature / seal / meta
    footer_y = H - 150
    draw.multiline_text(
        (80, footer_y),
        "Organising Committee\nCorporate Employees' Solidarity Forum",
        font=F["sig"],
        fill=MAROON_DEEP,
        spacing=12,
    )
    draw.line([80, footer_y + 88, 420, footer_y + 88], fill=INK, width=1)
    draw.text(
        (80, footer_y + 98),
        "DIGITALLY SELF-CERTIFIED BY THE PARTICIPANT",
        font=F["tiny_mono"],
        fill=(107,98,80),
    )

    # seal
    seal_cx, seal_cy, seal_r = cx, footer_y + 20, 55
    draw.ellipse([seal_cx - seal_r, seal_cy - seal_r, seal_cx + seal_r, seal_cy + seal_r],
                 outline=MAROON, width=3)
    draw.ellipse([seal_cx - seal_r + 8, seal_cy - seal_r + 8, seal_cx + seal_r - 8, seal_cy + seal_r - 8],
                 outline=MAROON)
    for i, line in enumerate(["PROTEST", "2026", "VERIFIED*"]):
        centered_text(draw, seal_cx, seal_cy - 24 + i * 18, line, F["tiny_mono"], MAROON)

    meta1 = "*LinkedIn endorsement counts as verification"
    meta2 = f"Issued {issued_date_str}, {issued_time_str}"
    m1w = draw.textbbox((0, 0), meta1, font=F["tiny_mono"])[2]
    m2w = draw.textbbox((0, 0), meta2, font=F["tiny_mono"])[2]
    draw.text((W - 80 - m1w, footer_y + 40), meta1, font=F["tiny_mono"], fill=(139, 130, 103))
    draw.text((W - 80 - m2w, footer_y + 62), meta2, font=F["tiny_mono"], fill=(139, 130, 103))

    return img


# ------------------------------------------------------------------
# STREAMLIT UI
# ------------------------------------------------------------------

def run_app():
    st.set_page_config(page_title="The Great Indian Corporate Weekend Protest", page_icon="🫖", layout="centered")

    st.markdown(
        """
        <div style='text-align:center; font-family:Georgia, serif;'>
            <div style='letter-spacing:0.2em; font-size:12px; color:#7c1f34; font-weight:bold;'>
                MINISTRY OF CORPORATE WELL-BEING · DEPARTMENT OF WEEKEND
            </div>
            <h1 style='margin:8px 0 4px;'>The Great Indian Corporate Weekend Protest</h1>
            <p style='font-style:italic; color:#5a5142;'>
                Generate your unofficial protest participation certificate and proudly showcase your weekend activism because if you attended, you deserve recognition (and maybe a promotion).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        f"**{read_counter():,}** Certificates issued to brave corporate professionals nationwide.",
        icon="🎉",
    )

    with st.form("cert_form"):
        name = st.text_input("Full name", placeholder="e.g. Priya Sharma", max_chars=40)
        city = st.selectbox("Protest Location", CITIES)
        protest_date = st.date_input(
            "Date Attended",
            value=PROTEST_MIN_DATE,
            min_value=PROTEST_MIN_DATE,
            max_value=PROTEST_MAX_DATE,
        )
        st.caption("Across 35+ cities where corporate employees allegedly reclaimed their weekend.")
        submitted = st.form_submit_button("Generate My Certificate", use_container_width=True)

    st.caption(
        "💡 **100% satire.** No real protest, party, or person is depicted. This certificate is not proof "
        "of attendance at any real event — please don't try to get HR to believe it."
    )

    if submitted:
        if not name.strip():
            st.warning("Enter a name first — even a fictional hero needs one.")
        else:
            rank = random.choice(RANKS)
            cert_id = make_cert_id()
            issued_now = datetime.now()
            img = generate_certificate(name.strip(), city, rank, cert_id, protest_date, issued_now)
            new_count = bump_counter()

            st.session_state["cert_img"] = img
            st.session_state["cert_count"] = new_count

            st.session_state["cert_id"] = cert_id
            st.session_state["rank"] = rank
            st.session_state["city"] = city
            st.session_state["protest_date"] = protest_date

    if "cert_img" in st.session_state:
        cert_id = st.session_state["cert_id"]
        rank = st.session_state["rank"]
        city = st.session_state["city"]
        protest_date = st.session_state["protest_date"]
        st.image(st.session_state["cert_img"], use_container_width=True)

        png_buf = io.BytesIO()
        st.session_state["cert_img"].save(png_buf, format="PNG")

        pdf_buf = io.BytesIO()
        st.session_state["cert_img"].convert("RGB").save(pdf_buf, format="PDF")

        col1, col2 = st.columns(2)
        with col1:
            st.download_button("Download JPG", data=png_buf.getvalue(),
                                file_name="Protest_Certificate.png", mime="image/png",
                                use_container_width=True)
        with col2:
            st.download_button("Download PDF", data=pdf_buf.getvalue(),
                                file_name="Protest_Certificate.pdf", mime="application/pdf",
                                use_container_width=True)


        st.success(f"""
🎉 Certificate generated successfully!

📜 Certificate ID: {st.session_state["cert_id"]}

🏅 Rank: {st.session_state["rank"]}

📍 Protest Location: {st.session_state["city"]}

📅 Date: {st.session_state["protest_date"].strftime("%d %B %Y")}
""")

        st.divider()

        linkedin_post = f"""🎓 Proud to share that I participated in *The Great Indian Corporate Weekend Protest* held at **{city}** on **{protest_date.strftime("%d %B %Y")}** and was recognised as a **{rank}**. 😄

Sometimes the best way to appreciate work-life balance is with a little satire.

📜 Certificate ID: {st.session_state["cert_id"]}

Generate yours:
https://cjpcert.streamlit.app/

#CorporateLife #LinkedIn #Satire #WeekendWarrior #WorkLifeBalance #CJP #StudentProtest
"""

        st.subheader("📢 Share on LinkedIn")

        st.text_area(
            "Ready-to-copy LinkedIn post",
            linkedin_post,
            height=220,
            key="linkedin_post"
        )


        import urllib.parse

        st.link_button(
            "🔗 Open LinkedIn",
            "https://www.linkedin.com/feed/",
            use_container_width=True,
        )

        st.caption("Copy the LinkedIn post, click 'Open LinkedIn', upload the certificate image and paste the text.")


if __name__ == "__main__":
    run_app()
