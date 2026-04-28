# MediCare Pro — Design System
**Codename:** Clinical Clarity  
**Version:** 1.0.0  
**Last Updated:** 2026-04-25

---

## Brand & Mission
MediCare Pro is a remote patient monitoring platform built on the principles of **reliability, precision, and patient-centric care**. It serves two primary user types — medical professionals who need rapid data synthesis, and patients seeking clarity and reassurance in their health journey.

The visual style is **Corporate Modern with a Minimalist lean**, prioritizing high legibility and functional whitespace to reduce cognitive load in high-stakes medical contexts.

---

## Colors

### Primary Palette
| Token                        | Hex       | Usage |
|-----------------------------|-----------|-------|
| `primary`                   | `#005BB0` | Main CTA buttons, links, active states |
| `primary-container`         | `#1974D7` | Hover states, filled accents |
| `on-primary`                | `#FFFFFF` | Text/icons on primary bg |
| `secondary`                 | `#006A61` | Teal accent — wellness, positive trends |
| `secondary-container`       | `#86F2E4` | Teal-tinted backgrounds |
| `on-secondary`              | `#FFFFFF` | Text/icons on secondary bg |

### Surface Palette
| Token                        | Hex       | Usage |
|-----------------------------|-----------|-------|
| `background`                | `#F8F9FF` | Base canvas |
| `surface`                   | `#F8F9FF` | Default surface |
| `surface-container-lowest`  | `#FFFFFF` | Card surfaces |
| `surface-container-low`     | `#EFF4FF` | Subtle section backgrounds |
| `surface-container`         | `#E5EEFF` | Active row backgrounds, zebra stripes |
| `surface-container-high`    | `#DCE9FF` | Hover states |
| `surface-dim`               | `#CBDBF5` | Disabled states |

### Text & Borders
| Token                | Hex       | Usage |
|---------------------|-----------|-------|
| `on-surface`        | `#0B1C30` | Primary text |
| `on-surface-variant`| `#414753` | Secondary text, labels |
| `outline`           | `#717784` | Input borders, dividers |
| `outline-variant`   | `#C1C6D5` | Card borders, subtle separators |

### Status Colors
| State    | Token              | Hex       |
|----------|--------------------|-----------|
| Error    | `error`            | `#BA1A1A` |
| Warning  | *(use amber)*      | `#D97706` |
| Healthy  | `secondary`        | `#006A61` |
| Neutral  | `on-surface-variant` | `#414753` |

---

## Typography

| Style        | Font    | Size | Weight | Line Height | Letter Spacing |
|--------------|---------|------|--------|-------------|----------------|
| display-lg   | Manrope | 48px | 700    | 56px        | -0.02em        |
| headline-md  | Manrope | 32px | 600    | 40px        | -0.01em        |
| headline-sm  | Manrope | 24px | 600    | 32px        | —              |
| body-lg      | Inter   | 18px | 400    | 28px        | —              |
| body-md      | Inter   | 16px | 400    | 24px        | —              |
| body-sm      | Inter   | 14px | 400    | 20px        | —              |
| label-md     | Inter   | 14px | 600    | 16px        | 0.01em         |
| label-sm     | Inter   | 12px | 500    | 14px        | 0.02em         |

**Rule:** Manrope = headings and display text. Inter = all body, labels, data.  
**Numeric data** (vitals, charts) should use tabular lining figures for vertical alignment.

---

## Spacing

Based on an **8px base grid**.

| Token            | Value  | Usage |
|-----------------|--------|-------|
| `xs`            | 4px    | Icon gaps, tight spacing |
| `sm`            | 12px   | Inline padding, chip padding |
| `base`          | 8px    | Grid unit |
| `md`            | 24px   | Card internal padding, form gaps |
| `lg`            | 40px   | Section spacing |
| `xl`            | 64px   | Major section transitions |
| `gutter`        | 24px   | Column gutters |
| `margin-desktop`| 48px   | Page horizontal margins (desktop) |
| `margin-mobile` | 16px   | Page horizontal margins (mobile) |

---

## Border Radius

| Token   | Value    | Usage |
|---------|----------|-------|
| `sm`    | 0.25rem  | Small tags, badges |
| default | 0.5rem   | Input fields, small buttons |
| `md`    | 0.75rem  | Standard buttons |
| `lg`    | 1rem     | Cards, modals, health modules |
| `xl`    | 1.5rem   | Hero containers |
| `full`  | 9999px   | Status pills, primary action buttons |

---

## Elevation & Depth

Depth is achieved through **tonal layering + soft ambient shadows** (not heavy drop shadows).

| Level | Background           | Border / Shadow |
|-------|----------------------|-----------------|
| 0     | `#F8F9FF` (canvas)  | None |
| 1     | `#FFFFFF` (cards)   | 1px `#C1C6D5` border |
| 2     | `#FFFFFF` (active)  | `0px 4px 20px rgba(0, 91, 176, 0.08)` |

---

## Components

### Cards
- Background: `surface-container-lowest` (`#FFFFFF`)
- Border: 1px `outline-variant` (`#C1C6D5`)
- Radius: 16px (`lg`)
- Padding: `md` (24px)
- Header sections: subtle bottom border `outline-variant`

### Buttons
| Type      | Background        | Text       | Height | Radius |
|-----------|-------------------|------------|--------|--------|
| Primary   | `#005BB0`         | `#FFFFFF`  | 48px   | `lg`   |
| Secondary | teal outline      | `#006A61`  | 48px   | `lg`   |
| Pill CTA  | `#005BB0`         | `#FFFFFF`  | 48px   | `full` |

### Input Fields
- Default fill: `#F1F5F9` (light gray)
- Focus: white fill + 2px `primary` border + ring
- Labels: always visible **above** the field (never placeholder-only)
- Height: 48px for touch-friendliness

### Vitals Chips
- Shape: pill (`full` radius)
- Healthy: `secondary` at 10% opacity background, `secondary` text
- Warning: amber at 10% opacity, amber text
- Critical: `error-container` background, `error` text

### Status Indicators
- Pattern: pulsing dot + label
- Pulsing dot = active real-time monitoring
- Static dot = last known state

### Charts
- Stroke: 3px, `primary` or `secondary` color
- Area fill: low-opacity gradient (5–15% opacity)
- Grid lines: `outline-variant` at 50% opacity
- Numbers: tabular lining figures

### Lists (High-Density)
- Zebra stripe: alternating `surface-container-lowest` and `surface-container`
- Row height: 56px minimum
- Hover: `surface-container-high`

---

## Layout

- **Grid:** 12-column fluid grid
- **Max width:** 1440px (centered)
- **Sidebar width (desktop):** 240px fixed
- **Main content:** fluid, fills remaining space
- **Breakpoints:** mobile < 768px, tablet 768–1024px, desktop > 1024px

---

## Pages & Features

Each feature is a separate Python backend file. Pages are listed here as they are added.

| Page / Feature           | Frontend File        | Backend File                  | Status     |
|--------------------------|----------------------|-------------------------------|------------|
| Sign Up / Login          | `index.html`         | `auth.py`                     | 🔲 Planned |
| Patient Dashboard        | `dashboard.html`     | `dashboard.py`                | 🔲 Planned |
| Health Vitals Tracker    | `vitals.html`        | `vitals.py`                   | 🔲 Planned |
| Mood & Wellbeing Check-in| *(TBD)*              | `mood.py`                     | 🔲 Planned |
| Medication Reminders     | *(TBD)*              | `medications.py`              | 🔲 Planned |

*Add new rows here as features are built.*

---

## File Structure

```
medicare_pro/
├── DESIGN.md                  ← This file (single source of design truth)
├── frontend/
│   ├── index.html             ← Sign up / Login page
│   ├── styles.css             ← Global CSS (variables, resets, shared classes)
│   └── app.js                 ← Global JS (API calls, routing, shared utils)
├── backend/
│   ├── main.py                ← Flask app entry point — registers all feature blueprints
│   ├── config.py              ← App config (paths, constants, settings)
│   ├── db.py                  ← Excel database read/write helpers (shared utility)
│   ├── auth.py                ← Feature: Sign up, login, sessions
│   ├── dashboard.py           ← Feature: Patient overview dashboard
│   ├── vitals.py              ← Feature: Health vitals tracking
│   └── [feature_name].py      ← Each new feature gets its own file
└── data/
    ├── users.xlsx             ← Users (patients + doctors)
    ├── vitals.xlsx            ← Vitals readings
    └── [feature].xlsx         ← Each feature gets its own Excel sheet(s)
```
