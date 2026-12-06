# VendraFlow - Visual Design System

**Aesthetic Direction:** Minimalist Enterprise Precision — high-contrast slate/zinc neutrals with a deep teal-indigo primary accent, razor-sharp borders, tabular financial typography, and zero emojis.

---

## 1. Color Tokens (Light Theme Default)

| Token | Hex | Usage |
|---|---|---|
| `--bg-canvas` | `#F8FAFC` | Main app background (`slate-50`) |
| `--bg-surface` | `#FFFFFF` | Cards, tables, modals, topbar |
| `--bg-subtle` | `#F1F5F9` | Table headers, secondary panels, code/citation blocks (`slate-100`) |
| `--border-default` | `#E2E8F0` | 1px card/table/input borders (`slate-200`) |
| `--border-strong` | `#CBD5E1` | Hover borders, dividers (`slate-300`) |
| `--text-primary` | `#0F172A` | Headings, primary data values (`slate-900`) |
| `--text-secondary` | `#475569` | Labels, secondary descriptions (`slate-600`) |
| `--text-muted` | `#64748B` | Timestamps, helper text (`slate-500`) |
| `--accent-primary` | `#0F766E` | Primary CTA buttons, active nav, workflow active step (`teal-700`) |
| `--accent-primary-hover` | `#115E59` | Hover state for primary buttons (`teal-800`) |
| `--accent-soft` | `#CCFBF1` | Active badge tint (`teal-100`) |
| `--brand-indigo` | `#3730A3` | Secondary analytical accent / AI badge (`indigo-800`) |
| `--status-success` | `#15803D` / `#DCFCE7` | Approved, Completed, Compliant |
| `--status-warning` | `#B45309` / `#FEF3C7` | Pending HITL, Medium Risk, Warning |
| `--status-danger` | `#B91C1C` / `#FEE2E2` | Rejected, Failed Stage, Prompt Injection Flag |
| `--status-info` | `#1D4ED8` / `#DBEAFE` | Submitted, AI Processing, Info |

---

## 2. Typography Scale

- **Primary Sans:** `Inter`, system-ui, sans-serif.
- **Monospace / Financial Numbers:** `JetBrains Mono` or `ui-monospace` with `font-variant-numeric: tabular-nums` on all prices, quantities, scores, token counts, costs, and latencies.
- **Scale:**
  - Page Title (`H1`): `24px` (`1.5rem`), `font-semibold`, `tracking-tight`
  - Section Title (`H2`): `18px` (`1.125rem`), `font-semibold`
  - Card Title (`H3`): `14px` (`0.875rem`), `font-semibold`
  - Body: `14px` (`0.875rem`), `leading-6`
  - Table Header / Micro Label: `12px` (`0.75rem`), `font-medium`, `uppercase`, `tracking-wider`

---

## 3. Layout Architecture & Navigation

- **AppShell:**
  - Fixed Left Sidebar (`240px` desktop, collapsible drawer on mobile):
    - Brand Header: `VendraFlow` wordmark + geometric SVG mark (original, zero copied branding).
    - Primary Nav Links (Lucide icons only):
      1. `Dashboard` (`/dashboard`)
      2. `Purchase Requests` (`/purchase-requests`)
      3. `Suppliers` (`/suppliers`)
      4. `Knowledge Base` (`/knowledge-base`)
      5. `AI Workflows` (`/workflows`)
      6. `Purchase Orders` (`/purchase-orders`)
      7. `AI Observability` (`/observability`)
      8. `Team & Orgs` (`/settings/team`) — visible to `org_admin` / `super_admin`
  - Topbar (`56px` height):
    - Current Organization pill (Super Admin gets tenant selector dropdown; other roles see locked org badge).
    - Current User pill (name + role badge).
    - Quick "Demo Role Switcher" trigger button for fast evaluation walkthroughs.
    - Logout button.

---

## 4. Core Component Specifications

1. **KPI Metric Card:** Compact white card (`1px solid #E2E8F0`, `rounded-lg`, `p-4`), micro uppercase label, `24px` tabular metric, subtle delta/subtext, Lucide icon in muted slate.
2. **Status Badge:** `inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium` using semantic status tokens above. Zero emojis.
3. **Data Table:** Sticky header (`#F1F5F9`), `44px` row height, hover highlight (`#F8FAFC`), right-aligned numeric columns with `tabular-nums`, inline pagination bar.
4. **Workflow Stage Pipeline Viewer:** Horizontal/vertical stepper displaying each stage (`Document Extraction`, `Supplier Comparison`, `Policy Verification`, `Deterministic Scoring & Draft PO`, `HITL Approval`), status badge, attempt counter, latency, expandable JSON input/output inspector, error banner, and conditional `Resume from Failed Stage` button.
5. **Supplier Comparison Matrix & Weight Sliders:** Interactive side-by-side table showing extracted line items, deterministic subtotal/tax/grand total/budget variance, 5 configurable weight sliders (`Cost`, `Delivery`, `Availability`, `Payment Terms`, `Performance` normalized to 100%), live deterministic re-ranking, and expandable AI rationale with clickable Policy RAG citation pills.
6. **Prompt Injection Security Banner:** High-contrast danger alert (`#FEE2E2` bg, `#B91C1C` text, `ShieldAlert` Lucide icon) displayed on any quotation where `injection_detected=true`, explicitly showing the quarantined phrase and confirming that deterministic scoring ignored it.
7. **Empty & Error States:** Centered bordered container with Lucide icon, concise explanation, and single primary action button (e.g., "Retry" or "Upload First Quotation").

---

## 5. Responsive Breakpoints & Spacing

- Spacing scale: `4px` base unit (`p-4`, `p-6`, `gap-4`, `gap-6`).
- Breakpoints: `sm: 640px`, `md: 768px`, `lg: 1024px`, `xl: 1280px`.
- Grid: 12-column responsive grid (`grid-cols-1 md:grid-cols-2 xl:grid-cols-4` for KPI cards).
