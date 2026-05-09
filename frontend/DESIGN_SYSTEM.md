# DocVault Visual Design System

**Version 0.2 — Minimal Neo-Brutalism**

A live showcase is rendered at `/design-system` in the running app.
Source of truth: `src/pages/DesignSystem.tsx`.

---

## Design direction

DocVault uses a **minimal Neo-Brutalist** visual language:
black ink on off-white paper, hard edges, hard offset shadows, and
a single coral accent. No ornament, no gradients, no soft shadows.

**Do not** use:
- Rounded corners
- Soft / blurred shadows
- Gradients
- Decorative or typewriter fonts
- Warm browns, manila, mustard tones (these were removed in v0.2)

**Do** use:
- 2px solid `#0A0A0A` (ink) borders
- Hard offset shadows with zero blur
- Clean modern sans-serifs
- Generous whitespace
- The coral accent sparingly — at most one or two elements per screen

---

## Color tokens

Four families. Defined in `tailwind.config.js`.

### Surface — `paper.*`

| Token         | Hex       | Use                              |
|---------------|-----------|----------------------------------|
| `paper`       | `#FAFAF7` | Page background                  |
| `paper.pure`  | `#FFFFFF` | Cards, sidebar, inputs           |
| `paper.alt`   | `#F1F0EC` | Subtle hover, footer rows        |
| `paper.sunk`  | `#E8E6E0` | Pressed / inset states           |

### Ink — text and borders

| Token         | Hex       | Use                              |
|---------------|-----------|----------------------------------|
| `ink`         | `#0A0A0A` | All text, all borders            |
| `ink.2`       | `#525252` | Secondary text                   |
| `ink.3`       | `#A3A3A3` | Hints, captions, tertiary        |
| `line`        | `#E5E3DD` | Hairline dividers                |

### Slate — secondary chrome

| Token         | Hex       | Use                              |
|---------------|-----------|----------------------------------|
| `slate.dark`  | `#3F4A5E` |                                  |
| `slate`       | `#5C6B85` | Info chrome, secondary badge     |
| `slate.light` | `#8593AB` | Hover state                      |

### Accent — single coral pop

| Token          | Hex       | Use                              |
|----------------|-----------|----------------------------------|
| `accent.dark`  | `#C13838` |                                  |
| `accent`       | `#E84A4A` | Emphasis, danger, brand mark     |
| `accent.light` | `#FF6262` | Hover state                      |

---

## Typography

All from Google Fonts. Imported in `src/index.css`.

| Role     | Family             | Weights         | Notes                       |
|----------|--------------------|-----------------|-----------------------------|
| Display  | Space Grotesk      | 400/500/600/700 | Tight tracking (`-0.01em` to `-0.03em`) |
| Body     | Inter              | 400/500/600/700 | 16px base                   |
| Mono     | JetBrains Mono     | 400/500/600     | Labels, code, eyebrows      |

### Eyebrow utility

Section labels use `.eyebrow` (defined in `index.css`):

```css
font-family: "JetBrains Mono";
font-size: 0.6875rem;
font-weight: 500;
letter-spacing: 0.18em;
text-transform: uppercase;
```

---

## Brutalism rules

- **Borders**: always `2px solid #0A0A0A`, never softer
- **Shadows**: hard offset, zero blur — `4px 4px 0 0 #0A0A0A`
- **Border radius**: `0` everywhere
- **Press effect** (on interactive elements):
  - `:hover` — `transform: translate(-1px, -1px)`
  - `:active` — `transform: translate(2px, 2px)` + reduced shadow
- **Selection**: inverted (`bg-ink text-paper`)

### Shadow scale

| Token            | Value                       | Use                  |
|------------------|-----------------------------|----------------------|
| `brutal-sm`      | `2px 2px 0 0 #0A0A0A`       | Small buttons        |
| `brutal`         | `4px 4px 0 0 #0A0A0A`       | Default              |
| `brutal-lg`      | `6px 6px 0 0 #0A0A0A`       | Cards / modals       |
| `brutal-xl`      | `8px 8px 0 0 #0A0A0A`       | Hero elements        |
| `brutal-accent`  | `4px 4px 0 0 #E84A4A`       | Coral-shadow accent  |
| `brutal-slate`   | `4px 4px 0 0 #5C6B85`       | Info / secondary     |

---

## Folder tab navigation

The signature element: a left sidebar styled as a row of folder tabs.

- White background (`#FFFFFF`), 2px ink right-border
- Width: `248px`
- Each nav item has a small "ear" rectangle (44px × 8px) at a uniform left
  position (12px from the tab's left edge)
- **Active tab**: filled black, white text, ear filled black,
  small coral square indicator on the right
- **Inactive tab**: paper background, black border, hovers to `#F1F0EC`

Source: `src/components/Navigation.tsx`.

---

## Component library

All components live in `src/components/ui/`.

### Button — 5 variants

| Variant     | Background    | Text          | Use case            |
|-------------|---------------|---------------|---------------------|
| `primary`   | ink (black)   | paper (white) | Primary CTA         |
| `secondary` | paper (white) | ink           | Default action      |
| `accent`    | accent (coral)| paper (white) | Emphasis / danger   |
| `slate`     | slate (blue)  | paper (white) | Tertiary action     |
| `ghost`     | transparent   | ink           | Inline / utility    |

Sizes: `sm`, `md`, `lg`, `icon`.

### Badge — 5 variants

`default` (white/ink), `ink` (black), `accent` (coral), `slate`, `outline`.

Always: uppercase mono, `tracking-ultra` (0.18em), 2px ink border.

### Card — composable

Sub-components: `CardHeader`, `CardTitle`, `CardBody`, `CardFooter`.
- `shadow`: `none | sm | md | lg | xl`
- `accent`: `none | accent | slate | ink` (top-border accent strip)

### Input / Textarea

- 2px ink border, no inset shadow
- Coral focus border
- Eyebrow label, mono hint/error text

### Divider

Plain ruled line, or labeled (`<Divider label="Section Break" />`).

---

## File map

| File                                     | Purpose                                |
|------------------------------------------|----------------------------------------|
| `tailwind.config.js`                     | All design tokens                      |
| `src/index.css`                          | Font imports, base, `.eyebrow`, `.press-effect` |
| `src/lib/utils.ts`                       | `cn()` helper                          |
| `src/components/ui/Button.tsx`           | Button variants                        |
| `src/components/ui/Input.tsx`            | Text input                             |
| `src/components/ui/Textarea.tsx`         | Multi-line input                       |
| `src/components/ui/Card.tsx`             | Card + sub-components                  |
| `src/components/ui/Badge.tsx`            | Badge variants                         |
| `src/components/ui/Divider.tsx`          | Divider                                |
| `src/components/Navigation.tsx`          | Folder tab sidebar                     |
| `src/components/Layout.tsx`              | Sidebar + content layout               |
| `src/pages/DesignSystem.tsx`             | Live showcase at `/design-system`      |

---

## Iteration notes

This guide is the source of truth for visual decisions. When adjusting:

1. Update tokens in `tailwind.config.js` first
2. Restart the Vite dev server when changing the Tailwind config
   (HMR doesn't always pick up theme changes)
3. Verify on `/design-system` before applying to feature pages
4. Update this file when tokens or rules change
