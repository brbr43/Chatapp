# Scholar Chat — Presentation

A PowerPoint deck styled after the **Scholar Chat** Flutter app.

## Files

- `Scholar_Chat.pptx` — the generated 7-slide deck (16:9).
- `build_scholar_chat_pptx.py` — the generator script (edit this, then regenerate).

## Style

The deck mirrors the app's design system, taken directly from the source:

| Token | Value | Used for |
| --- | --- | --- |
| Primary indigo | `#37358A` (`Color.fromARGB(255, 55, 53, 138)`) | backgrounds, received bubbles |
| Accent blue | `#2196F3` (`Colors.blue`) | buttons, sent bubbles, highlights |
| Mint | `#DFF3EF` | logo badge, light cards |
| Teal | `#7FD1C0` | subtitles, accents |
| Title font | `Pacifico` | headings / branding |
| Body font | `Segoe UI` | body copy |

It also reuses the app's `assets/images/scholar.png` graduation-cap logo and the
rounded chat-bubble motif (20px radius) from the messaging UI.

## Slides

1. Title
2. Overview / About
3. Features (chat-bubble grid)
4. Screens (Login / Register / Chat mockups)
5. Tech stack
6. How it works (flow)
7. Thank you

## Regenerate

```bash
pip install python-pptx
python3 presentation/build_scholar_chat_pptx.py
```

> Titles render in **Pacifico** if that font is installed on the machine opening
> the deck (the app ships it at `assets/fonts/Pacifico-Regular.ttf`); otherwise
> PowerPoint falls back to a default font.
