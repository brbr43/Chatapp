# Ride-ON-X — Project Presentation

A modern, dark-themed PowerPoint presentation for the **Ride-ON-X** AI-powered
cycling platform, designed for an academic project defense or a professional
client presentation.

## Deliverable

- **`Ride-ON-X_Presentation.pptx`** — the final 24-slide deck (self-contained;
  all background images are embedded).

## Design

- **Theme:** modern dark theme blending *technology + cycling*.
- **Palette:** black / dark gray, tech **blue** (`#2E9BF0`) and cycling
  **green** (`#2ED18C`) accents.
- **Backgrounds:** a unique, high-quality full-screen background on every slide,
  topic-matched (cycling, AI, GPS, roads, weather, fitness, mobile apps, etc.)
  and blended with baked dark gradient overlays so text stays readable.
- **Visual elements:** a system-architecture diagram, translucent cards,
  chip grids, sensor/category badges, icon-style bullets, and gradient accents.

## Structure (24 slides)

1. Title — Ride-ON-X
2. Project Overview
3. System Architecture (diagram)
4. Mobile Application
5. Laravel Backend
6. Filament Admin Panel
7. Automation Workflows (n8n)
8. AI Layer (Gemini / LLMs)
9. Weather Service (Open-Meteo)
10. Firebase Cloud Messaging (FCM)
11. Rider Features — Ride Management
12. Rider Features — Profile & Group Ride Requests
13. Rider Features — Notifications
14. Rider Features — E-Commerce Store
15. Coach Features
16. Administration — Store & Coupon Management
17. Administration — Order Management & Reviews
18. Administration — Group Requests & Platform Content
19. Automation & AI — Health Tip Workflow
20. Automation & AI — Weather & Clothing Workflow
21. Road Safety — Road Condition Analysis
22. Road Safety — Deep Learning Road Classification
23. Expected Project Outcomes
24. Thank You

## Rebuilding

The deck is generated programmatically.

```bash
pip install python-pptx Pillow
python3 build_presentation.py
```

- `build_presentation.py` — the generator (layouts, theme, diagrams).
- `assets/bg_*.png` — the source AI-generated background images. The script
  cover-crops them to 16:9 and bakes dark gradient overlays into
  `assets/processed/` before embedding them.
