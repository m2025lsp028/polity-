#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate a Hindi explainer video about Indian Polity / the Constitution
and its important Articles.

Pipeline:
  1. Render each scene to a 1920x1080 PNG using Playwright (Chromium) so
     Devanagari (Hindi) text renders correctly with a web font.
  2. Generate clear Hindi female narration for each scene with gTTS.
  3. Stitch image + audio per scene with ffmpeg, then concatenate into one MP4.

Output: ../polity_explainer_hindi.mp4
"""

import os
import re
import subprocess
import sys
import html

import imageio_ffmpeg
from gtts import gTTS
from playwright.sync_api import sync_playwright

# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
OUT = os.path.join(os.path.dirname(HERE), "polity_explainer_hindi.mp4")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1920, 1080
TAIL_SILENCE = 0.7  # seconds of pause added after each narration

os.makedirs(BUILD, exist_ok=True)

# ---------------------------------------------------------------------------
# The script. Each scene has:
#   bg       : CSS background for the slide
#   badge    : small kicker label (Hindi)
#   title    : big heading (Hindi)
#   bullets  : optional list of points (Hindi)
#   footer   : optional footer line (Hindi)
#   narration: the Hindi voice-over text
# ---------------------------------------------------------------------------
SCENES = [
    {
        "bg": "radial-gradient(120% 120% at 20% 10%, #1e3a8a 0%, #0f172a 60%, #020617 100%)",
        "badge": "भारतीय राजव्यवस्था",
        "title": "भारतीय संविधान और उसके अनुच्छेद",
        "footer": "सरल हिंदी में एक परिचय",
        "narration": "नमस्ते! आइए, बहुत ही सरल हिंदी में भारतीय संविधान और उसके महत्वपूर्ण अनुच्छेदों को समझते हैं।",
    },
    {
        "bg": "linear-gradient(135deg, #1d4ed8, #0ea5e9)",
        "badge": "संविधान क्या है?",
        "title": "देश का सर्वोच्च कानून",
        "bullets": [
            "संविधान वह सर्वोच्च कानून है जिसके अनुसार भारत का शासन चलता है।",
            "इसे 26 नवंबर 1949 को अपनाया गया।",
            "यह 26 जनवरी 1950 को लागू हुआ — इसीलिए हम गणतंत्र दिवस मनाते हैं।",
        ],
        "narration": "संविधान वह सर्वोच्च कानून है जिसके अनुसार भारत का शासन चलता है। इसे छब्बीस नवंबर उन्नीस सौ उनचास को अपनाया गया, और छब्बीस जनवरी उन्नीस सौ पचास को यह लागू हुआ। इसीलिए हम गणतंत्र दिवस मनाते हैं।",
    },
    {
        "bg": "linear-gradient(135deg, #6d28d9, #db2777)",
        "badge": "संविधान की संरचना",
        "title": "अनुच्छेद, भाग और अनुसूचियाँ",
        "bullets": [
            "अनुच्छेद (Articles):  395  ➜  लगभग 448",
            "भाग (Parts):  22  ➜  25",
            "अनुसूचियाँ (Schedules):  8  ➜  12",
        ],
        "footer": "समय के साथ संशोधनों से संख्या बढ़ती गई",
        "narration": "मूल संविधान में तीन सौ पचानवे अनुच्छेद, बाईस भाग और आठ अनुसूचियाँ थीं। कई संशोधनों के बाद आज इसमें लगभग चार सौ अड़तालीस अनुच्छेद, पच्चीस भाग और बारह अनुसूचियाँ हैं।",
    },
    {
        "bg": "linear-gradient(135deg, #0d9488, #0891b2)",
        "badge": "अनुच्छेद और भाग",
        "title": "संविधान कैसे बँटा है?",
        "bullets": [
            "अनुच्छेद यानी Article — संविधान का हर एक प्रावधान।",
            "भाग 1 — संघ और उसका क्षेत्र (अनुच्छेद 1–4)",
            "भाग 2 — नागरिकता (अनुच्छेद 5–11)",
            "भाग 3 — मौलिक अधिकार (अनुच्छेद 12–35)",
            "भाग 4 — नीति-निदेशक तत्व (अनुच्छेद 36–51)",
        ],
        "narration": "संविधान के हर प्रावधान को अनुच्छेद यानी आर्टिकल कहते हैं, और ये विषय के अनुसार अलग-अलग भागों में बँटे हैं। जैसे भाग एक में संघ और उसका क्षेत्र, भाग दो में नागरिकता, भाग तीन में मौलिक अधिकार, और भाग चार में नीति-निदेशक तत्व आते हैं।",
    },
    {
        "bg": "linear-gradient(135deg, #b91c1c, #ea580c)",
        "badge": "भाग 3 · अनुच्छेद 12–35",
        "title": "मौलिक अधिकार",
        "bullets": [
            "समानता का अधिकार (अनुच्छेद 14–18)",
            "स्वतंत्रता का अधिकार (अनुच्छेद 19–22)",
            "शोषण के विरुद्ध अधिकार (अनुच्छेद 23–24)",
            "धार्मिक स्वतंत्रता का अधिकार (अनुच्छेद 25–28)",
            "संस्कृति व शिक्षा संबंधी अधिकार (अनुच्छेद 29–30)",
            "संवैधानिक उपचारों का अधिकार (अनुच्छेद 32)",
        ],
        "narration": "भाग तीन में मौलिक अधिकार हैं, जो अनुच्छेद बारह से पैंतीस तक फैले हैं। इनमें समानता का अधिकार, स्वतंत्रता का अधिकार, शोषण के विरुद्ध अधिकार, धार्मिक स्वतंत्रता, संस्कृति और शिक्षा संबंधी अधिकार, तथा संवैधानिक उपचारों का अधिकार शामिल हैं।",
    },
    {
        "bg": "linear-gradient(135deg, #4f46e5, #7c3aed)",
        "badge": "सबसे महत्वपूर्ण अनुच्छेद",
        "title": "याद रखने योग्य अनुच्छेद",
        "bullets": [
            "अनुच्छेद 14 — कानून के समक्ष समानता",
            "अनुच्छेद 19 — छह स्वतंत्रताएँ (जैसे बोलने की आज़ादी)",
            "अनुच्छेद 21 — जीवन और व्यक्तिगत स्वतंत्रता का अधिकार",
            "अनुच्छेद 21A — शिक्षा का अधिकार",
        ],
        "narration": "कुछ अनुच्छेद बहुत महत्वपूर्ण हैं। अनुच्छेद चौदह कानून के समक्ष समानता देता है। अनुच्छेद उन्नीस छह स्वतंत्रताएँ देता है, जैसे बोलने और विचार रखने की आज़ादी। अनुच्छेद इक्कीस जीवन और व्यक्तिगत स्वतंत्रता की रक्षा करता है। और अनुच्छेद इक्कीस-ए हर बच्चे को शिक्षा का अधिकार देता है।",
    },
    {
        "bg": "linear-gradient(135deg, #312e81, #4338ca)",
        "badge": "अनुच्छेद 32",
        "title": "संवैधानिक उपचारों का अधिकार",
        "bullets": [
            "अधिकारों के हनन पर नागरिक सीधे सर्वोच्च न्यायालय जा सकते हैं।",
            "डॉ. भीमराव अंबेडकर ने इसे संविधान की 'आत्मा' कहा था।",
        ],
        "narration": "अनुच्छेद बत्तीस नागरिकों को अपने मौलिक अधिकारों की रक्षा के लिए सीधे सर्वोच्च न्यायालय जाने का अधिकार देता है। डॉक्टर भीमराव अंबेडकर ने इसे संविधान की आत्मा कहा था।",
    },
    {
        "bg": "linear-gradient(135deg, #15803d, #65a30d)",
        "badge": "भाग 4 और भाग 4A",
        "title": "निदेशक तत्व और मौलिक कर्तव्य",
        "bullets": [
            "नीति-निदेशक तत्व (अनुच्छेद 36–51) — शासन के लिए मार्गदर्शक।",
            "अनुच्छेद 44 — समान नागरिक संहिता का लक्ष्य।",
            "अनुच्छेद 51A — मौलिक कर्तव्य (42वें संशोधन, 1976 में जोड़े गए)।",
        ],
        "narration": "भाग चार में नीति-निदेशक तत्व हैं, जो अनुच्छेद छत्तीस से इक्यावन तक हैं और सरकार को अच्छा शासन देने का मार्ग दिखाते हैं। अनुच्छेद चवालीस समान नागरिक संहिता की बात करता है। और अनुच्छेद इक्यावन-ए में मौलिक कर्तव्य हैं, जो बयालीसवें संशोधन में जोड़े गए थे।",
    },
    {
        "bg": "linear-gradient(135deg, #0f766e, #334155)",
        "badge": "अन्य चर्चित अनुच्छेद",
        "title": "और भी जानने योग्य",
        "bullets": [
            "अनुच्छेद 368 — संविधान में संशोधन की शक्ति।",
            "अनुच्छेद 370 — जम्मू-कश्मीर को विशेष दर्जा (5 अगस्त 2019 को समाप्त)।",
        ],
        "narration": "दो और चर्चित अनुच्छेद याद रखें। अनुच्छेद तीन सौ अड़सठ संसद को संविधान में संशोधन की शक्ति देता है। और अनुच्छेद तीन सौ सत्तर जम्मू-कश्मीर को विशेष दर्जा देता था, जिसे पाँच अगस्त दो हज़ार उन्नीस को समाप्त कर दिया गया।",
    },
    {
        "bg": "radial-gradient(120% 120% at 80% 10%, #1e3a8a 0%, #0f172a 60%, #020617 100%)",
        "badge": "सारांश",
        "title": "संक्षेप में",
        "bullets": [
            "संविधान भारत का सर्वोच्च कानून है।",
            "अनुच्छेद इसके प्रावधान हैं, जो भागों में बँटे हैं।",
            "भाग 3 हमें मौलिक अधिकार देता है।",
            "अनुच्छेद 32 उन अधिकारों की रक्षा करता है।",
        ],
        "footer": "देखने के लिए धन्यवाद! 🙏",
        "narration": "तो संक्षेप में — संविधान भारत का सर्वोच्च कानून है, अनुच्छेद इसके प्रावधान हैं, भाग तीन हमें मौलिक अधिकार देता है, और अनुच्छेद बत्तीस उनकी रक्षा करता है। देखने के लिए धन्यवाद!",
    },
]

# ---------------------------------------------------------------------------
SLIDE_TEMPLATE = """<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;800&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:{W}px; height:{H}px; overflow:hidden; }}
  body {{
    background: {bg};
    color:#fff;
    font-family:'Noto Sans Devanagari','Poppins',sans-serif;
    display:flex; flex-direction:column; justify-content:center;
    padding:110px 130px;
  }}
  .badge {{
    display:inline-block; align-self:flex-start;
    font-weight:700; letter-spacing:.06em; font-size:32px;
    padding:12px 28px; border-radius:999px;
    background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.55);
    margin-bottom:34px;
  }}
  h1 {{ font-weight:800; font-size:{title_size}px; line-height:1.12; margin-bottom:40px; }}
  .accent-bar {{ width:150px; height:10px; border-radius:6px; background:#f59e0b; margin-bottom:44px; }}
  ul {{ list-style:none; display:flex; flex-direction:column; gap:24px; }}
  li {{
    font-size:44px; line-height:1.35; font-weight:400;
    background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.28);
    border-radius:18px; padding:22px 32px; position:relative; padding-left:78px;
  }}
  li::before {{
    content:'●'; color:#f59e0b; position:absolute; left:32px; top:22px; font-size:34px;
  }}
  .footer {{ margin-top:46px; font-size:40px; font-weight:600; opacity:.95; }}
  .center {{ text-align:center; align-items:center; }}
  .center h1 {{ font-size:{title_size}px; }}
</style>
</head>
<body class="{body_class}">
  {badge_html}
  <h1>{title}</h1>
  <div class="accent-bar"></div>
  {bullets_html}
  {footer_html}
</body>
</html>"""


def build_slide_html(scene):
    is_center = "bullets" not in scene
    badge_html = f'<div class="badge">{html.escape(scene["badge"])}</div>' if scene.get("badge") else ""
    if "bullets" in scene:
        items = "".join(f"<li>{html.escape(b)}</li>" for b in scene["bullets"])
        bullets_html = f"<ul>{items}</ul>"
    else:
        bullets_html = ""
    footer_html = f'<div class="footer">{html.escape(scene["footer"])}</div>' if scene.get("footer") else ""
    title_size = 78 if is_center else 70
    return SLIDE_TEMPLATE.format(
        W=W, H=H, bg=scene["bg"], title=html.escape(scene["title"]),
        badge_html=badge_html, bullets_html=bullets_html, footer_html=footer_html,
        body_class="center" if is_center else "", title_size=title_size,
    )


def render_slides():
    print("Rendering slides with Playwright/Chromium ...")
    paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": W, "height": H})
        for i, scene in enumerate(SCENES):
            html_path = os.path.join(BUILD, f"slide_{i:02d}.html")
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(build_slide_html(scene))
            page.goto("file://" + html_path)
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(900)  # let webfont paint
            png = os.path.join(BUILD, f"slide_{i:02d}.png")
            page.screenshot(path=png)
            paths.append(png)
            print(f"  slide {i} -> {os.path.basename(png)}")
        browser.close()
    return paths


def synth_audio():
    print("Generating Hindi narration with gTTS ...")
    paths = []
    for i, scene in enumerate(SCENES):
        mp3 = os.path.join(BUILD, f"audio_{i:02d}.mp3")
        gTTS(text=scene["narration"], lang="hi", slow=False).save(mp3)
        paths.append(mp3)
        print(f"  audio {i} -> {os.path.basename(mp3)}")
    return paths


def ffprobe_duration(path):
    """Parse duration (seconds) from ffmpeg stderr."""
    out = subprocess.run([FFMPEG, "-i", path], stderr=subprocess.PIPE).stderr.decode("utf-8", "ignore")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", out)
    if not m:
        return 4.0
    h, mm, ss = m.groups()
    return int(h) * 3600 + int(mm) * 60 + float(ss)


def make_segments(imgs, auds):
    print("Building per-scene video segments ...")
    segs = []
    for i, (img, aud) in enumerate(zip(imgs, auds)):
        dur = ffprobe_duration(aud) + TAIL_SILENCE
        seg = os.path.join(BUILD, f"seg_{i:02d}.mp4")
        cmd = [
            FFMPEG, "-y",
            "-loop", "1", "-i", img,
            "-i", aud,
            "-af", "apad",           # pad audio with silence...
            "-t", f"{dur:.3f}",       # ...up to this length
            "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
            "-r", "25",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
            "-vf", f"scale={W}:{H}",
            seg,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        segs.append(seg)
        print(f"  segment {i} ({dur:.1f}s) -> {os.path.basename(seg)}")
    return segs


def concat(segs):
    print("Concatenating into final MP4 ...")
    listfile = os.path.join(BUILD, "concat.txt")
    with open(listfile, "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    cmd = [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", listfile,
           "-c", "copy", OUT]
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode != 0:
        # fallback: re-encode during concat
        print("  copy concat failed, re-encoding ...")
        cmd = [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", listfile,
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Done -> {OUT}")


def main():
    imgs = render_slides()
    auds = synth_audio()
    segs = make_segments(imgs, auds)
    concat(segs)


if __name__ == "__main__":
    main()
