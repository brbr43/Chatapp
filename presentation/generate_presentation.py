#!/usr/bin/env python3
"""Generate Ride-ON-X PowerPoint presentation with dark tech-cycling theme."""

import io
import os
import requests
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ASSETS = Path(__file__).parent / "assets"
OUTPUT = Path(__file__).parent / "Ride-ON-X-Presentation.pptx"

# Professional dark theme palette
COLORS = {
    "bg_dark": RGBColor(0x0A, 0x0E, 0x17),
    "overlay": RGBColor(0x0A, 0x0E, 0x17),
    "accent_blue": RGBColor(0x3B, 0x82, 0xF6),
    "accent_green": RGBColor(0x10, 0xB9, 0x81),
    "accent_cyan": RGBColor(0x06, 0xB6, 0xD4),
    "white": RGBColor(0xFF, 0xFF, 0xFF),
    "light_gray": RGBColor(0xCB, 0xD5, 0xE1),
    "mid_gray": RGBColor(0x94, 0xA3, 0xB8),
    "card_bg": RGBColor(0x1E, 0x29, 0x3B),
}

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Background image URLs (Unsplash - cycling, tech, AI themes)
BG_IMAGES = {
    "title": "https://images.unsplash.com/photo-1544197150-b99a580bb7a8?w=1920&q=80",
    "overview": "https://images.unsplash.com/photo-1541625602330-2277a4c46182?w=1920&q=80",
    "architecture": "https://images.unsplash.com/photo-1511994298241-608e28f14fde?w=1920&q=80",
    "mobile": "https://images.unsplash.com/photo-1511994298241-608e28f14fde?w=1920&q=80",
    "backend": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1920&q=80",
    "admin": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=1920&q=80",
    "automation": "https://images.unsplash.com/photo-1555949963-aa79dcee981c?w=1920&q=80",
    "ai": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=1920&q=80",
    "weather": "https://images.unsplash.com/photo-1504608524841-42fe6f032b4b?w=1920&q=80",
    "fcm": "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=1920&q=80",
    "rider": "https://images.unsplash.com/photo-1571068316344-75bc76f77890?w=1920&q=80",
    "ecommerce": "https://images.unsplash.com/photo-1532298229144-0ec0c57515c7?w=1920&q=80",
    "coach": "https://images.unsplash.com/photo-1571068316344-75bc76f77890?w=1920&q=80",
    "filament": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=1920&q=80",
    "road_safety": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1920&q=80",
    "outcomes": "https://images.unsplash.com/photo-1571333250630-f0230c320b6d?w=1920&q=80",
    "gps": "https://images.unsplash.com/photo-1524661135-423995f22d0b?w=1920&q=80",
    "fitness": "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?w=1920&q=80",
}


def download_images():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, url in BG_IMAGES.items():
        path = ASSETS / f"{name}.jpg"
        if path.exists():
            continue
        try:
            r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            path.write_bytes(r.content)
            print(f"Downloaded {name}")
        except Exception as e:
            print(f"Fallback for {name}: {e}")
            create_gradient_fallback(path, name)


def create_gradient_fallback(path, name):
    """Create a subtle gradient fallback if download fails."""
    img = Image.new("RGB", (1920, 1080), (10, 14, 23))
    draw = ImageDraw.Draw(img)
    accents = {
        "title": (59, 130, 246),
        "ai": (16, 185, 129),
        "weather": (6, 182, 212),
    }
    accent = accents.get(name, (59, 130, 246))
    for y in range(1080):
        ratio = y / 1080
        r = int(10 + accent[0] * ratio * 0.15)
        g = int(14 + accent[1] * ratio * 0.15)
        b = int(23 + accent[2] * ratio * 0.15)
        draw.line([(0, y), (1920, y)], fill=(r, g, b))
    img.save(path, "JPEG", quality=90)


def prepare_background(image_path, darken=0.55):
    """Darken and blur background for readability."""
    img = Image.open(image_path).convert("RGB")
    img = img.resize((1920, 1080), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(radius=2))
    enhancer = ImageEnhance.Brightness(img)
    img = enhancer.enhance(1 - darken)
    overlay = Image.new("RGBA", img.size, (10, 14, 23, 140))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    buf.seek(0)
    return buf


def set_slide_background(slide, image_key):
  path = ASSETS / f"{image_key}.jpg"
  if not path.exists():
    create_gradient_fallback(path, image_key)
  buf = prepare_background(path)
  slide.shapes.add_picture(buf, 0, 0, SLIDE_W, SLIDE_H)


def add_overlay(slide, opacity=0.72):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = COLORS["overlay"]
    shape.line.fill.background()
    # Simulate transparency via fill brightness
    from pptx.oxml.ns import qn
    from lxml import etree
    spPr = shape._element.spPr
    for solidFill in spPr.findall(qn("a:solidFill")):
        srgb = solidFill.find(qn("a:srgbClr"))
        if srgb is not None:
            alpha = etree.SubElement(srgb, qn("a:alpha"))
            alpha.set("val", str(int(opacity * 100000)))


def add_accent_bar(slide, top=Inches(0.35), color=None):
    color = color or COLORS["accent_green"]
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), top, Inches(0.08), Inches(0.55)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()


def add_footer(slide, text="Ride-ON-X | Academic Project Defense"):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12), Inches(0.35))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(9)
    p.font.color.rgb = COLORS["mid_gray"]
    p.alignment = PP_ALIGN.LEFT


def add_title(slide, title, subtitle=None, accent=None):
    add_accent_bar(slide, color=accent or COLORS["accent_green"])
    title_box = slide.shapes.add_textbox(Inches(0.85), Inches(0.3), Inches(11.8), Inches(0.9))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLORS["white"]

    top = Inches(1.15)
    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.85), Inches(0.95), Inches(11.8), Inches(0.45))
        stf = sub_box.text_frame
        sp = stf.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(16)
        sp.font.color.rgb = COLORS["accent_cyan"]
        top = Inches(1.35)
    return top


def add_bullets(slide, items, top=Inches(1.4), left=Inches(0.85), width=Inches(11.8), font_size=14):
    box = slide.shapes.add_textbox(left, top, width, SLIDE_H - top - Inches(0.5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(item, tuple):
            text, level = item
            p.text = text
            p.level = level
            p.font.size = Pt(font_size - level * 1)
        else:
            p.text = f"• {item}"
            p.level = 0
            p.font.size = Pt(font_size)
        p.font.color.rgb = COLORS["light_gray"]
        p.space_after = Pt(6)
        p.line_spacing = 1.15


def add_section_header(slide, text, top):
    box = slide.shapes.add_textbox(Inches(0.85), top, Inches(11.8), Inches(0.4))
    p = box.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLORS["accent_blue"]
    return top + Inches(0.45)


def new_content_slide(prs, bg_key, title, subtitle=None, accent=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, bg_key)
    add_overlay(slide, 0.78)
    add_title(slide, title, subtitle, accent)
    add_footer(slide)
    return slide


def build_presentation():
    download_images()
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # --- Slide 1: Title ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, "title")
    add_overlay(slide, 0.65)
    # Accent line top
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(0.06))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = COLORS["accent_green"]
    top_bar.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.2))
    p = title_box.text_frame.paragraphs[0]
    p.text = "Ride-ON-X Project"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = COLORS["white"]

    sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(3.35), Inches(11.5), Inches(0.6))
    sp = sub_box.text_frame.paragraphs[0]
    sp.text = "Complete System Description"
    sp.font.size = Pt(24)
    sp.font.color.rgb = COLORS["accent_cyan"]

    tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(4.2), Inches(11.5), Inches(0.5))
    tp = tag_box.text_frame.paragraphs[0]
    tp.text = "Cycling Platform  •  AI-Powered Services  •  Mobile & Cloud Architecture"
    tp.font.size = Pt(14)
    tp.font.color.rgb = COLORS["mid_gray"]

    add_footer(slide, "Ride-ON-X | Technology × Cycling")

    # --- Slide 2: Overview ---
    slide = new_content_slide(prs, "overview", "Overview", "Ride-ON-X Platform")
    add_bullets(slide, [
        "Ride-ON-X is a comprehensive cycling platform consisting of a mobile application, Laravel backend, Filament admin panel, n8n automation workflows, and AI-powered services.",
        "The platform is designed to enhance the cycling experience by managing rides and events, tracking rider performance, improving safety, providing an integrated e-commerce store, and delivering intelligent pre-ride notifications.",
    ], top=Inches(1.5), font_size=16)

    # --- Slide 3: System Architecture ---
    slide = new_content_slide(prs, "architecture", "1. System Architecture", "Complete Platform Stack", COLORS["accent_blue"])
    items = [
        ("Mobile Application (Rider & Coach)", 0),
        ("The mobile application allows users to browse and join rides, manage ride requests, receive notifications, monitor performance, and access the integrated online store.", 1),
        ("Laravel Backend (API & Business Logic)", 0),
        ("The backend is responsible for:", 1),
        ("User authentication and authorization", 2),
        ("Ride and user management", 2),
        ("Join/cancel ride business rules", 2),
        ("Shopping cart, wishlist, and order management", 2),
        ("Notification storage", 2),
        ("Sending push notifications through Firebase Cloud Messaging (FCM)", 2),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=13)

    # --- Slide 4: System Architecture (continued) ---
    slide = new_content_slide(prs, "admin", "1. System Architecture (continued)", "Admin, Automation & Services", COLORS["accent_blue"])
    items = [
        ("Filament Admin Panel", 0),
        ("The administration dashboard enables administrators to manage the entire platform, including:", 1),
        ("Products, categories, and brands", 2),
        ("Coupons and promotions", 2),
        ("Orders, payments, and delivery status", 2),
        ("Product reviews", 2),
        ("Group ride requests", 2),
        ("Other platform content and resources", 2),
        ("Automation Workflows (n8n)", 0),
        ("Automated workflows execute scheduled tasks before upcoming rides by:", 1),
        ("Retrieving ride participants", 2),
        ("Calling AI services", 2),
        ("Sending generated results to the backend for storage", 2),
        ("Triggering notifications to users", 2),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 5: AI, Weather, FCM ---
    slide = new_content_slide(prs, "ai", "1. System Architecture (continued)", "AI, Weather & Notifications", COLORS["accent_blue"])
    items = [
        ("AI Layer (Gemini / Large Language Models)", 0),
        ("AI generates personalized Arabic recommendations before each ride, including:", 1),
        ("Health advice", 2),
        ("Weather-based clothing recommendations", 2),
        ("Safety guidance", 2),
        ("The generated recommendations are based on rider information, ride details, and environmental conditions.", 1),
        ("Weather Service (e.g., Open-Meteo)", 0),
        ("The weather service retrieves forecasts using the ride's starting coordinates and scheduled time, enabling personalized clothing and safety recommendations.", 1),
        ("Firebase Cloud Messaging (FCM)", 0),
        ("FCM delivers push notifications to registered devices while keeping the complete notification history available inside the application (In-App Notifications).", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 6: Rider Features - Ride Management ---
    slide = new_content_slide(prs, "rider", "2. Rider Features", "Ride Management & Profile", COLORS["accent_green"])
    items = [
        ("Ride Management", 0),
        ("Browse available rides", 1),
        ("View ride details", 1),
        ("Join rides", 1),
        ("Cancel participation within the allowed timeframe", 1),
        ("View ride history and results", 1),
        ("Receive ride-related notifications", 1),
        ("User Profile", 0),
        ("View and update account information", 1),
        ("Manage health and fitness information (when applicable)", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=13)

    # --- Slide 7: Rider Features - Group Rides & Notifications ---
    slide = new_content_slide(prs, "gps", "2. Rider Features (continued)", "Group Rides & Notifications", COLORS["accent_green"])
    items = [
        ("Group Ride Requests", 0),
        ("Users can:", 1),
        ("Create private/group ride requests", 2),
        ("Track request status (Pending, Approved, Rejected)", 2),
        ("Edit requests while they remain pending", 2),
        ("Notifications", 0),
        ("Receive push notifications", 1),
        ("View notification list", 1),
        ("Read notification details inside the application", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=14)

    # --- Slide 8: E-Commerce Store ---
    slide = new_content_slide(prs, "ecommerce", "2. Rider Features (continued)", "E-Commerce Store", COLORS["accent_green"])
    items = [
        ("The store includes:", 0),
        ("Product catalog browsing", 1),
        ("Categories and brands", 1),
        ("Product details", 1),
        ("Customer reviews", 1),
        ("Shopping cart management", 1),
        ("Quantity updates", 1),
        ("Stock validation", 1),
        ("Wishlist management", 1),
        ("Coupon application during checkout", 1),
        ("Order creation", 1),
        ("Order tracking", 1),
        ("Order cancellation (according to business rules)", 1),
        ("Product review submission", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 9: Coach Features ---
    slide = new_content_slide(prs, "coach", "3. Coach Features (If Enabled)", "Coach Dashboard & Monitoring", COLORS["accent_cyan"])
    add_bullets(slide, [
        ("Coaches can:", 0),
        ("Sign in securely", 1),
        ("View assigned rides", 1),
        ("Monitor rider GPS locations", 1),
        ("Track attendance", 1),
        ("Handle ride exceptions", 1),
        ("Receive ride notifications", 1),
    ], top=Inches(1.5), font_size=15)

    # --- Slide 10: Administration - Store & Coupons ---
    slide = new_content_slide(prs, "filament", "4. Administration Features (Filament)", "Store & Coupon Management", COLORS["accent_blue"])
    items = [
        ("Store Management", 0),
        ("Administrators can manage:", 1),
        ("Products", 2),
        ("Categories", 2),
        ("Brands", 2),
        ("Product activation/deactivation", 2),
        ("Product editing", 2),
        ("Product deletion", 2),
        ("Coupon Management", 0),
        ("Support includes:", 1),
        ("Percentage discounts", 2),
        ("Fixed amount discounts", 2),
        ("Validity periods", 2),
        ("Usage limits", 2),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 11: Administration - Orders & Reviews ---
    slide = new_content_slide(prs, "admin", "4. Administration Features (continued)", "Orders & Product Reviews", COLORS["accent_blue"])
    items = [
        ("Order Management", 0),
        ("Administrators can update:", 1),
        ("Order status", 2),
        ("Payment status", 2),
        ("Delivery status", 2),
        ("Delivery dates", 2),
        ("Internal administrative notes", 2),
        ("Order items and totals remain read-only.", 1),
        ("Product Reviews", 0),
        ("Administrators can:", 1),
        ("Approve reviews", 2),
        ("Hide reviews", 2),
        ("Delete reviews", 2),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=13)

    # --- Slide 12: Administration - Group Rides & Content ---
    slide = new_content_slide(prs, "filament", "4. Administration Features (continued)", "Group Rides & Platform Content", COLORS["accent_blue"])
    items = [
        ("Group Ride Requests", 0),
        ("Administrators can:", 1),
        ("View submitted requests", 2),
        ("Review request details", 2),
        ("Approve or reject requests", 2),
        ("Add administrative notes", 2),
        ("Prevent duplicate processing of completed requests", 2),
        ("Platform Content Management", 0),
        ("Additional resources managed through Filament include:", 1),
        ("Rides", 2),
        ("Participants", 2),
        ("Events", 2),
        ("Coaches", 2),
        ("Memories", 2),
        ("Fitness records", 2),
        ("Other platform resources", 2),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 13: Automation & AI intro ---
    slide = new_content_slide(prs, "automation", "5. Automation & Artificial Intelligence", "Pre-Ride Intelligent Workflows", COLORS["accent_green"])
    add_bullets(slide, [
        "Before each scheduled ride, n8n automatically executes predefined workflows.",
    ], top=Inches(1.5), font_size=16)

    # --- Slide 14: Health Tip Workflow ---
    slide = new_content_slide(prs, "fitness", "5. Automation & AI (continued)", "Health Tip Workflow", COLORS["accent_green"])
    items = [
        ("The workflow:", 0),
        ("Retrieves participants of upcoming rides", 1),
        ("Reads ride information", 1),
        ("Retrieves rider fitness profiles (if available)", 1),
        ("Generates personalized health advice in Arabic using AI", 1),
        ("Sends the generated recommendation to the backend", 1),
        ("Stores it as a pre_ride_health_tip notification", 1),
        ("Sends push notifications through FCM (if enabled)", 1),
        ("Prevents duplicate notifications within a configured time window", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=13)

    # --- Slide 15: Weather & Clothing Workflow ---
    slide = new_content_slide(prs, "weather", "5. Automation & AI (continued)", "Weather & Clothing Workflow", COLORS["accent_green"])
    items = [
        ("The workflow:", 0),
        ("Retrieves ride information and participants", 1),
        ("Obtains ride coordinates and start time", 1),
        ("Requests weather forecasts", 1),
        ("Generates an AI summary including:", 1),
        ("Weather conditions", 2),
        ("Recommended clothing", 2),
        ("Safety precautions", 2),
        ("Sends the generated advice to the backend", 1),
        ("Stores it as a pre_ride_weather notification", 1),
        ("Optionally sends a push notification through FCM", 1),
        ("Even when push notifications are disabled, all generated notifications remain accessible inside the application.", 0),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 16: Road Safety ---
    slide = new_content_slide(prs, "road_safety", "6. Road Safety & Road Condition Analysis (If Included)", "Intelligent Road Monitoring", COLORS["accent_cyan"])
    items = [
        "The platform supports intelligent road monitoring through smartphone sensors.",
        ("Road Tracking Mode", 0),
        ("The mobile application collects:", 1),
        ("GPS location", 2),
        ("Accelerometer data", 2),
        ("Gyroscope data", 2),
        ("The collected information is transmitted to the backend.", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=13)

    # --- Slide 17: Deep Learning Road Classification ---
    slide = new_content_slide(prs, "road_safety", "6. Road Safety (continued)", "Deep Learning Road Classification", COLORS["accent_cyan"])
    items = [
        ("Deep Learning Road Classification", 0),
        ("An LSTM deep learning model classifies road conditions into categories such as:", 1),
        ("Normal road", 2),
        ("Pothole", 2),
        ("Speed bump", 2),
        ("When an obstacle is detected:", 1),
        ("Its location is stored in the database.", 2),
        ("It may be displayed on the map.", 2),
        ("It can be used for future safety alerts.", 2),
        ("If a rider approaches an obstacle within a configurable distance (e.g., 5 meters), the application can issue a warning notification.", 1),
    ]
    add_bullets(slide, items, top=Inches(1.45), font_size=12)

    # --- Slide 18: Expected Outcomes ---
    slide = new_content_slide(prs, "outcomes", "7. Expected Project Outcomes", "Platform Deliverables", COLORS["accent_green"])
    add_bullets(slide, [
        "Ride-ON-X delivers:",
        ("A fully organized cycling experience with rides, events, groups, and performance tracking.", 1),
        ("A complete e-commerce experience from browsing products to placing orders and submitting reviews.", 1),
        ("Intelligent pre-ride communication powered by AI, including health, weather, clothing, and safety recommendations.", 1),
        ("Reliable notifications through both in-app storage and Firebase Cloud Messaging.", 1),
        ("Efficient platform management through the Filament Admin Panel, including products, orders, reviews, coupons, group ride requests, and platform content management.", 1),
    ], top=Inches(1.5), font_size=14)

    # --- Slide 19: Architecture Diagram ---
    slide = new_content_slide(prs, "architecture", "System Architecture Diagram", "Ride-ON-X Component Overview", COLORS["accent_blue"])
    components = [
        ("Mobile App", Inches(0.9), Inches(2.0), COLORS["accent_green"]),
        ("Laravel API", Inches(3.5), Inches(2.0), COLORS["accent_blue"]),
        ("Filament Admin", Inches(6.1), Inches(2.0), COLORS["accent_cyan"]),
        ("n8n Workflows", Inches(8.7), Inches(2.0), COLORS["accent_green"]),
        ("AI (Gemini)", Inches(3.5), Inches(4.2), COLORS["accent_blue"]),
        ("Weather API", Inches(6.1), Inches(4.2), COLORS["accent_cyan"]),
        ("FCM", Inches(8.7), Inches(4.2), COLORS["accent_green"]),
        ("MySQL DB", Inches(5.3), Inches(5.8), COLORS["mid_gray"]),
    ]
    for label, left, top, color in components:
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(2.2), Inches(0.75))
        shape.fill.solid()
        shape.fill.fore_color.rgb = COLORS["card_bg"]
        shape.line.color.rgb = color
        shape.line.width = Pt(2)
        tf = shape.text_frame
        tf.paragraphs[0].text = label
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = COLORS["white"]
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    # Connection labels
    conn_box = slide.shapes.add_textbox(Inches(0.9), Inches(6.5), Inches(11.5), Inches(0.4))
    cp = conn_box.text_frame.paragraphs[0]
    cp.text = "Data flows: Mobile ↔ Laravel API ↔ Database  |  n8n → AI + Weather → Notifications → FCM → Mobile"
    cp.font.size = Pt(11)
    cp.font.color.rgb = COLORS["mid_gray"]
    cp.alignment = PP_ALIGN.CENTER

    prs.save(OUTPUT)
    print(f"Presentation saved to {OUTPUT}")
    print(f"Total slides: {len(prs.slides)}")


if __name__ == "__main__":
    build_presentation()
