from __future__ import annotations

from pathlib import Path
from typing import Any

import requests
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_PARAGRAPH_ALIGNMENT
from pptx.util import Inches, Pt


OUTPUT_FILE = Path("/workspace/Ride-ON-X-Project-Presentation.pptx")
ASSETS_DIR = Path("/workspace/.ppt_assets")
ASSETS_DIR.mkdir(exist_ok=True)


def download_image(url: str, name: str) -> Path | None:
    target = ASSETS_DIR / name
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        target.write_bytes(response.content)
        return target
    except Exception:
        return None


def add_background(slide: Any, image_path: Path | None, prs: Presentation) -> None:
    if image_path and image_path.exists():
        slide.shapes.add_picture(
            str(image_path), 0, 0, width=prs.slide_width, height=prs.slide_height
        )
    else:
        bg = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = RGBColor(12, 16, 26)
        bg.line.fill.background()

    overlay = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    overlay.fill.solid()
    overlay.fill.fore_color.rgb = RGBColor(5, 10, 18)
    overlay.fill.transparency = 0.28
    overlay.line.fill.background()

    gradient_band = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, int(prs.slide_height * 0.7), prs.slide_width, int(prs.slide_height * 0.3)
    )
    gradient_band.fill.solid()
    gradient_band.fill.fore_color.rgb = RGBColor(5, 28, 35)
    gradient_band.fill.transparency = 0.22
    gradient_band.line.fill.background()


def add_header(slide: Any, title: str, subtitle: str | None = None) -> None:
    header = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(1.2))
    tf = header.text_frame
    tf.clear()

    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = RGBColor(233, 244, 255)

    if subtitle:
        s = tf.add_paragraph()
        s.text = subtitle
        s.font.size = Pt(16)
        s.font.bold = True
        s.font.color.rgb = RGBColor(118, 213, 176)

    accent = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.6), Inches(1.62), Inches(2.4), Inches(0.06)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor(54, 141, 247)
    accent.line.fill.background()


def add_content(slide: Any, sections: list[dict[str, Any]]) -> None:
    box = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.9), Inches(12.1), Inches(5.0)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(7, 17, 30)
    box.fill.transparency = 0.24
    box.line.color.rgb = RGBColor(91, 122, 165)
    box.line.width = Pt(1.3)

    text_box = slide.shapes.add_textbox(Inches(0.82), Inches(2.1), Inches(11.7), Inches(4.6))
    tf = text_box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    first = True
    for section in sections:
        heading = section.get("heading")
        if heading:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = heading
            p.font.bold = True
            p.font.size = Pt(18)
            p.font.color.rgb = RGBColor(122, 199, 255)
            p.space_before = Pt(8)
            p.space_after = Pt(2)
            p.level = 0

        for paragraph in section.get("paragraphs", []):
            p = tf.add_paragraph()
            p.text = paragraph
            p.font.size = Pt(14)
            p.font.color.rgb = RGBColor(228, 235, 246)
            p.space_before = Pt(1)
            p.space_after = Pt(1)
            p.level = 0

        for bullet in section.get("bullets", []):
            p = tf.add_paragraph()
            p.text = bullet
            p.font.size = Pt(13)
            p.font.color.rgb = RGBColor(228, 235, 246)
            p.level = 1
            p.space_before = Pt(0)
            p.space_after = Pt(0)

    footer = slide.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(12.1), Inches(0.35))
    ft = footer.text_frame
    ft.clear()
    p = ft.paragraphs[0]
    p.text = "Ride-ON-X · Modern Dark Theme (Technology + Cycling)"
    p.font.size = Pt(10)
    p.font.color.rgb = RGBColor(152, 170, 197)
    p.alignment = PP_PARAGRAPH_ALIGNMENT.RIGHT


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    slides: list[dict[str, Any]] = [
        {
            "title": "Ride-ON-X Project",
            "subtitle": "Complete System Description",
            "image": "https://images.unsplash.com/photo-1532298229144-0ec0c57515c7?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Overview",
                    "paragraphs": [
                        "Ride-ON-X is a comprehensive cycling platform consisting of a mobile application, Laravel backend, Filament admin panel, n8n automation workflows, and AI-powered services.",
                        "The platform is designed to enhance the cycling experience by managing rides and events, tracking rider performance, improving safety, providing an integrated e-commerce store, and delivering intelligent pre-ride notifications.",
                    ],
                }
            ],
        },
        {
            "title": "1. System Architecture",
            "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Mobile Application (Rider & Coach)",
                    "paragraphs": [
                        "The mobile application allows users to browse and join rides, manage ride requests, receive notifications, monitor performance, and access the integrated online store."
                    ],
                },
                {
                    "heading": "Laravel Backend (API & Business Logic)",
                    "paragraphs": ["The backend is responsible for:"],
                    "bullets": [
                        "User authentication and authorization",
                        "Ride and user management",
                        "Join/cancel ride business rules",
                        "Shopping cart, wishlist, and order management",
                        "Notification storage",
                        "Sending push notifications through Firebase Cloud Messaging (FCM)",
                    ],
                },
                {
                    "heading": "Filament Admin Panel",
                    "paragraphs": [
                        "The administration dashboard enables administrators to manage the entire platform, including:"
                    ],
                    "bullets": [
                        "Products, categories, and brands",
                        "Coupons and promotions",
                        "Orders, payments, and delivery status",
                        "Product reviews",
                        "Group ride requests",
                        "Other platform content and resources",
                    ],
                },
                {
                    "heading": "Automation Workflows (n8n)",
                    "paragraphs": ["Automated workflows execute scheduled tasks before upcoming rides by:"],
                    "bullets": [
                        "Retrieving ride participants",
                        "Calling AI services",
                        "Sending generated results to the backend for storage",
                        "Triggering notifications to users",
                    ],
                },
                {
                    "heading": "AI Layer (Gemini / Large Language Models)",
                    "paragraphs": [
                        "AI generates personalized Arabic recommendations before each ride, including:",
                    ],
                    "bullets": [
                        "Health advice",
                        "Weather-based clothing recommendations",
                        "Safety guidance",
                    ],
                },
                {
                    "heading": "AI Recommendation Basis",
                    "paragraphs": [
                        "The generated recommendations are based on rider information, ride details, and environmental conditions."
                    ],
                },
                {
                    "heading": "Weather Service (e.g., Open-Meteo)",
                    "paragraphs": [
                        "The weather service retrieves forecasts using the ride's starting coordinates and scheduled time, enabling personalized clothing and safety recommendations."
                    ],
                },
                {
                    "heading": "Firebase Cloud Messaging (FCM)",
                    "paragraphs": [
                        "FCM delivers push notifications to registered devices while keeping the complete notification history available inside the application (In-App Notifications)."
                    ],
                },
            ],
        },
        {
            "title": "2. Rider Features",
            "image": "https://images.unsplash.com/photo-1473448912268-2022ce9509d8?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Ride Management",
                    "bullets": [
                        "Browse available rides",
                        "View ride details",
                        "Join rides",
                        "Cancel participation within the allowed timeframe",
                        "View ride history and results",
                        "Receive ride-related notifications",
                    ],
                },
                {
                    "heading": "User Profile",
                    "bullets": [
                        "View and update account information",
                        "Manage health and fitness information (when applicable)",
                    ],
                },
                {
                    "heading": "Group Ride Requests",
                    "paragraphs": ["Users can:"],
                    "bullets": [
                        "Create private/group ride requests",
                        "Track request status (Pending, Approved, Rejected)",
                        "Edit requests while they remain pending",
                    ],
                },
                {
                    "heading": "Notifications",
                    "bullets": [
                        "Receive push notifications",
                        "View notification list",
                        "Read notification details inside the application",
                    ],
                },
                {
                    "heading": "E-Commerce Store",
                    "paragraphs": ["The store includes:"],
                    "bullets": [
                        "Product catalog browsing",
                        "Categories and brands",
                        "Product details",
                        "Customer reviews",
                        "Shopping cart management",
                        "Quantity updates",
                        "Stock validation",
                        "Wishlist management",
                        "Coupon application during checkout",
                        "Order creation",
                        "Order tracking",
                        "Order cancellation (according to business rules)",
                        "Product review submission",
                    ],
                },
            ],
        },
        {
            "title": "3. Coach Features (If Enabled)",
            "image": "https://images.unsplash.com/photo-1517940310602-26535839fe84?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Coaches can:",
                    "bullets": [
                        "Sign in securely",
                        "View assigned rides",
                        "Monitor rider GPS locations",
                        "Track attendance",
                        "Handle ride exceptions",
                        "Receive ride notifications",
                    ],
                }
            ],
        },
        {
            "title": "4. Administration Features (Filament)",
            "image": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Store Management",
                    "paragraphs": ["Administrators can manage:"],
                    "bullets": [
                        "Products",
                        "Categories",
                        "Brands",
                        "Product activation/deactivation",
                        "Product editing",
                        "Product deletion",
                    ],
                },
                {
                    "heading": "Coupon Management",
                    "paragraphs": ["Support includes:"],
                    "bullets": [
                        "Percentage discounts",
                        "Fixed amount discounts",
                        "Validity periods",
                        "Usage limits",
                    ],
                },
                {
                    "heading": "Order Management",
                    "paragraphs": ["Administrators can update:"],
                    "bullets": [
                        "Order status",
                        "Payment status",
                        "Delivery status",
                        "Delivery dates",
                        "Internal administrative notes",
                    ],
                },
                {
                    "heading": "Order Rule",
                    "paragraphs": ["Order items and totals remain read-only."],
                },
                {
                    "heading": "Product Reviews",
                    "paragraphs": ["Administrators can:"],
                    "bullets": ["Approve reviews", "Hide reviews", "Delete reviews"],
                },
                {
                    "heading": "Group Ride Requests",
                    "paragraphs": ["Administrators can:"],
                    "bullets": [
                        "View submitted requests",
                        "Review request details",
                        "Approve or reject requests",
                        "Add administrative notes",
                        "Prevent duplicate processing of completed requests",
                    ],
                },
                {
                    "heading": "Platform Content Management",
                    "paragraphs": ["Additional resources managed through Filament include:"],
                    "bullets": [
                        "Rides",
                        "Participants",
                        "Events",
                        "Coaches",
                        "Memories",
                        "Fitness records",
                        "Other platform resources",
                    ],
                },
            ],
        },
        {
            "title": "5. Automation & Artificial Intelligence",
            "image": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Workflow Trigger",
                    "paragraphs": [
                        "Before each scheduled ride, n8n automatically executes predefined workflows."
                    ],
                },
                {
                    "heading": "Health Tip Workflow",
                    "paragraphs": ["The workflow:"],
                    "bullets": [
                        "Retrieves participants of upcoming rides",
                        "Reads ride information",
                        "Retrieves rider fitness profiles (if available)",
                        "Generates personalized health advice in Arabic using AI",
                        "Sends the generated recommendation to the backend",
                        "Stores it as a pre_ride_health_tip notification",
                        "Sends push notifications through FCM (if enabled)",
                        "Prevents duplicate notifications within a configured time window",
                    ],
                },
                {
                    "heading": "Weather & Clothing Workflow",
                    "paragraphs": ["The workflow:"],
                    "bullets": [
                        "Retrieves ride information and participants",
                        "Obtains ride coordinates and start time",
                        "Requests weather forecasts",
                        "Generates an AI summary including:",
                        "Weather conditions",
                        "Recommended clothing",
                        "Safety precautions",
                        "Sends the generated advice to the backend",
                        "Stores it as a pre_ride_weather notification",
                        "Optionally sends a push notification through FCM",
                    ],
                },
                {
                    "heading": "Notification Persistence",
                    "paragraphs": [
                        "Even when push notifications are disabled, all generated notifications remain accessible inside the application."
                    ],
                },
            ],
        },
        {
            "title": "6. Road Safety & Road Condition Analysis (If Included)",
            "image": "https://images.unsplash.com/photo-1473621038790-b778b4750efe?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Road Tracking Mode",
                    "paragraphs": ["The mobile application collects:"],
                    "bullets": [
                        "GPS location",
                        "Accelerometer data",
                        "Gyroscope data",
                    ],
                },
                {
                    "heading": "Data Transfer",
                    "paragraphs": ["The collected information is transmitted to the backend."],
                },
                {
                    "heading": "Deep Learning Road Classification",
                    "paragraphs": [
                        "An LSTM deep learning model classifies road conditions into categories such as:"
                    ],
                    "bullets": [
                        "Normal road",
                        "Pothole",
                        "Speed bump",
                    ],
                },
                {
                    "heading": "Obstacle Detection",
                    "paragraphs": ["When an obstacle is detected:"],
                    "bullets": [
                        "Its location is stored in the database.",
                        "It may be displayed on the map.",
                        "It can be used for future safety alerts.",
                    ],
                },
                {
                    "heading": "Proximity Warning",
                    "paragraphs": [
                        "If a rider approaches an obstacle within a configurable distance (e.g., 5 meters), the application can issue a warning notification."
                    ],
                },
            ],
        },
        {
            "title": "7. Expected Project Outcomes",
            "image": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?auto=format&fit=crop&w=2400&q=80",
            "sections": [
                {
                    "heading": "Ride-ON-X delivers:",
                    "bullets": [
                        "A fully organized cycling experience with rides, events, groups, and performance tracking.",
                        "A complete e-commerce experience from browsing products to placing orders and submitting reviews.",
                        "Intelligent pre-ride communication powered by AI, including health, weather, clothing, and safety recommendations.",
                        "Reliable notifications through both in-app storage and Firebase Cloud Messaging.",
                        "Efficient platform management through the Filament Admin Panel, including products, orders, reviews, coupons, group ride requests, and platform content management.",
                    ],
                }
            ],
        },
    ]

    for idx, spec in enumerate(slides):
        slide = prs.slides.add_slide(blank)
        image_path = download_image(spec["image"], f"slide_{idx+1}.jpg")
        add_background(slide, image_path, prs)
        add_header(slide, spec["title"], spec.get("subtitle"))
        add_content(slide, spec["sections"])

    prs.save(str(OUTPUT_FILE))
    print(f"Created: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
