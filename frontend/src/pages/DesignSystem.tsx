import { useState } from "react";
import React from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Textarea } from "@/components/ui/Textarea";
import { Badge } from "@/components/ui/Badge";
import {
  Card,
  CardHeader,
  CardTitle,
  CardBody,
  CardFooter,
} from "@/components/ui/Card";
import { Divider } from "@/components/ui/Divider";
import {
  Upload,
  Search,
  FileText,
  AlertTriangle,
  CheckCircle,
  Info,
  X,
  ArrowRight,
  Download,
  Trash2,
  Edit3,
  Copy,
  ExternalLink,
} from "lucide-react";

// ─── Color palette ────────────────────────────────────────────────────────────

const palette = [
  {
    group: "Surface",
    note: "Off-white scale — page backgrounds, cards, hover states",
    swatches: [
      { name: "paper", hex: "#FAFAF7", label: "Paper", textDark: true },
      { name: "paper.pure", hex: "#FFFFFF", label: "Paper Pure", textDark: true },
      { name: "paper.alt", hex: "#F1F0EC", label: "Paper Alt", textDark: true },
      { name: "paper.sunk", hex: "#E8E6E0", label: "Paper Sunk", textDark: true },
    ],
  },
  {
    group: "Ink",
    note: "Text and borders — the only dark tone in the system",
    swatches: [
      { name: "ink", hex: "#0A0A0A", label: "Ink", textDark: false },
      { name: "ink.2", hex: "#525252", label: "Ink 2", textDark: false },
      { name: "ink.3", hex: "#A3A3A3", label: "Ink 3", textDark: true },
      { name: "line", hex: "#E5E3DD", label: "Line", textDark: true },
    ],
  },
  {
    group: "Slate",
    note: "Muted blue — secondary chrome, section labels",
    swatches: [
      { name: "slate.dark", hex: "#3F4A5E", label: "Slate Dark", textDark: false },
      { name: "slate", hex: "#5C6B85", label: "Slate", textDark: false },
      { name: "slate.light", hex: "#8593AB", label: "Slate Light", textDark: false },
    ],
  },
  {
    group: "Accent",
    note: "Single coral pop — used sparingly for emphasis and danger",
    swatches: [
      { name: "accent.dark", hex: "#C13838", label: "Accent Dark", textDark: false },
      { name: "accent", hex: "#E84A4A", label: "Accent", textDark: false },
      { name: "accent.light", hex: "#FF6262", label: "Accent Light", textDark: false },
    ],
  },
];

// ─── Typography scale ─────────────────────────────────────────────────────────

const typeSamples = [
  {
    tag: "h1",
    label: "Display / H1",
    font: "Space Grotesk · 700",
    cls: "font-display text-6xl font-bold tracking-tight",
    sample: "What is Brutalism",
  },
  {
    tag: "h2",
    label: "Heading / H2",
    font: "Space Grotesk · 700",
    cls: "font-display text-4xl font-bold tracking-tight",
    sample: "Document Archive",
  },
  {
    tag: "h3",
    label: "Heading / H3",
    font: "Space Grotesk · 600",
    cls: "font-display text-2xl font-semibold",
    sample: "Section Header",
  },
  {
    tag: "h4",
    label: "Subheading / H4",
    font: "Space Grotesk · 500",
    cls: "font-display text-lg font-medium",
    sample: "Subsection title",
  },
  {
    tag: "p",
    label: "Body / Default",
    font: "Inter · 400",
    cls: "font-body text-base",
    sample:
      "Brutalism strips ornament away to expose structure. Materials show their weight; type sits on its baseline; lines are lines and edges are edges.",
  },
  {
    tag: "p",
    label: "Body / Small",
    font: "Inter · 400",
    cls: "font-body text-sm text-ink-2",
    sample:
      "Reference DOC-2026-001 · Updated 09 May 2026 · Indexed and searchable across the vault.",
  },
  {
    tag: "p",
    label: "Mono / Label",
    font: "JetBrains Mono · 500",
    cls: "font-mono text-xs",
    sample: "FILE_ID: vault_2026_001 // CHECKSUM: a3f9c2",
  },
  {
    tag: "p",
    label: "Eyebrow",
    font: "JetBrains Mono · 500 / 0.18em",
    cls: "eyebrow",
    sample: "Internal Reference",
  },
];

// ─── Section wrapper ──────────────────────────────────────────────────────────

function Section({
  title,
  number,
  subtitle,
  children,
}: {
  title: string;
  number: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  return (
    <section className="mb-20">
      <div className="mb-8">
        <div className="flex items-baseline gap-4 mb-2">
          <span className="eyebrow text-ink-3">{number}</span>
          <div className="flex-1 border-t border-ink-3" />
        </div>
        <h2 className="font-display text-3xl font-bold text-ink tracking-tight">
          {title}
        </h2>
        {subtitle && (
          <p className="font-body text-base text-ink-2 mt-2 max-w-2xl">
            {subtitle}
          </p>
        )}
      </div>
      {children}
    </section>
  );
}

// ─── Main page ────────────────────────────────────────────────────────────────

export default function DesignSystem() {
  const [inputVal, setInputVal] = useState("");
  const [textareaVal, setTextareaVal] = useState("");
  const [toastVisible, setToastVisible] = useState(false);

  return (
    <div>
      {/* Page header */}
      <div className="mb-20">
        <div className="eyebrow text-ink-2 mb-6">DocVault · Design System v0.2</div>
        <h1
          className="font-display font-bold text-ink mb-6"
          style={{
            fontSize: "clamp(3rem, 8vw, 6rem)",
            lineHeight: "0.95",
            letterSpacing: "-0.03em",
          }}
        >
          Visual<br />
          <span style={{ position: "relative" }}>
            Style Guide
            <span
              style={{
                position: "absolute",
                right: "-0.3em",
                top: "0.15em",
                width: "0.4em",
                height: "0.4em",
                backgroundColor: "#E84A4A",
                border: "2px solid #0A0A0A",
              }}
            />
          </span>
        </h1>
        <p className="font-body text-lg text-ink-2 max-w-xl leading-relaxed">
          A minimal Neo-Brutalist system: black ink, off-white paper, hard edges, and
          one coral accent. No ornament, no gradients, no soft shadows.
        </p>
        <div className="flex items-center gap-3 mt-8">
          <Badge variant="ink">Brutalism</Badge>
          <Badge variant="default">Minimal</Badge>
          <Badge variant="accent">DocVault</Badge>
        </div>
      </div>

      {/* ── 01. Color Palette ── */}
      <Section
        number="01"
        title="Color"
        subtitle="Four token families. Stay disciplined — accent should appear at most once or twice per screen."
      >
        <div className="flex flex-col gap-10">
          {palette.map((group) => (
            <div key={group.group}>
              <div className="flex items-baseline justify-between mb-4">
                <h3 className="font-display text-xl font-semibold text-ink">
                  {group.group}
                </h3>
                <p className="font-mono text-xs text-ink-2">{group.note}</p>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {group.swatches.map((s) => (
                  <div key={s.name} className="flex flex-col">
                    <div
                      style={{
                        backgroundColor: s.hex,
                        border: "2px solid #0A0A0A",
                        height: "108px",
                        display: "flex",
                        alignItems: "flex-end",
                        padding: "10px 12px",
                      }}
                    >
                      <span
                        style={{
                          fontFamily: '"JetBrains Mono", monospace',
                          fontSize: "0.6875rem",
                          fontWeight: 500,
                          color: s.textDark ? "#0A0A0A" : "#FFFFFF",
                          letterSpacing: "0.05em",
                        }}
                      >
                        {s.hex}
                      </span>
                    </div>
                    <div className="mt-2 flex items-baseline justify-between">
                      <p className="font-display text-sm font-semibold text-ink">
                        {s.label}
                      </p>
                      <p className="font-mono text-2xs text-ink-3">{s.name}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </Section>

      {/* ── 02. Typography ── */}
      <Section
        number="02"
        title="Typography"
        subtitle="Space Grotesk for display, Inter for body, JetBrains Mono for labels and code. Clean modern sans-serifs only — no decorative or typewriter faces."
      >
        <div className="flex flex-col">
          {typeSamples.map((t, i) => (
            <div
              key={i}
              className="flex gap-8 py-6 items-baseline"
              style={{
                borderTop: i === 0 ? "2px solid #0A0A0A" : "1px solid #E5E3DD",
                ...(i === typeSamples.length - 1
                  ? { borderBottom: "2px solid #0A0A0A" }
                  : {}),
              }}
            >
              <div className="flex-none" style={{ width: "180px" }}>
                <p className="eyebrow text-ink">{t.label}</p>
                <p className="font-mono text-2xs text-ink-3 mt-1">{t.font}</p>
              </div>
              <div className="flex-1 min-w-0">
                {React.createElement(
                  t.tag as any,
                  { className: t.cls + " text-ink" },
                  t.sample
                )}
              </div>
            </div>
          ))}
        </div>
      </Section>

      {/* ── 03. Buttons ── */}
      <Section
        number="03"
        title="Buttons"
        subtitle="Five variants — kept deliberately small. Filled black is primary; coral is reserved for accent CTAs."
      >
        <div className="flex flex-col gap-8">
          <div>
            <p className="eyebrow text-ink-2 mb-4">Variants</p>
            <div className="flex flex-wrap gap-4 items-center">
              <Button variant="primary">Primary Action</Button>
              <Button variant="secondary">Secondary</Button>
              <Button variant="accent">Accent</Button>
              <Button variant="slate">Slate</Button>
              <Button variant="ghost">Ghost</Button>
            </div>
          </div>

          <div>
            <p className="eyebrow text-ink-2 mb-4">Sizes</p>
            <div className="flex flex-wrap gap-4 items-end">
              <Button size="lg">Large</Button>
              <Button size="md">Medium</Button>
              <Button size="sm">Small</Button>
              <Button size="icon" variant="secondary" aria-label="Search">
                <Search size={16} />
              </Button>
            </div>
          </div>

          <div>
            <p className="eyebrow text-ink-2 mb-4">With icons</p>
            <div className="flex flex-wrap gap-4">
              <Button variant="primary">
                <Upload size={15} /> Upload File
              </Button>
              <Button variant="secondary">
                <Download size={15} /> Export
              </Button>
              <Button variant="accent">
                <Trash2 size={15} /> Delete
              </Button>
              <Button variant="primary">
                Continue <ArrowRight size={15} />
              </Button>
            </div>
          </div>

          <div>
            <p className="eyebrow text-ink-2 mb-4">Disabled</p>
            <div className="flex flex-wrap gap-4">
              <Button variant="primary" disabled>
                Unavailable
              </Button>
              <Button variant="secondary" disabled>
                Locked
              </Button>
            </div>
          </div>
        </div>
      </Section>

      {/* ── 04. Form Inputs ── */}
      <Section
        number="04"
        title="Form Inputs"
        subtitle="Thick black border, no inset shadow, coral focus state."
      >
        <div className="grid grid-cols-1 gap-5 max-w-xl">
          <Input
            label="Document Title"
            placeholder="Enter document title..."
            value={inputVal}
            onChange={(e) => setInputVal(e.target.value)}
            hint="Maximum 120 characters"
          />
          <Input
            label="Reference Code"
            placeholder="DOC-YYYY-NNN"
            error="This reference already exists in the vault"
          />
          <Input
            label="Search"
            placeholder="Full-text search across documents..."
            type="search"
          />
          <Textarea
            label="Notes"
            placeholder="Add annotations or remarks..."
            rows={4}
            value={textareaVal}
            onChange={(e) => setTextareaVal(e.target.value)}
            hint="Supports plain text only"
          />
          <Textarea
            label="Description"
            placeholder="Describe the document..."
            rows={3}
            error="Description cannot be empty"
          />
        </div>
      </Section>

      {/* ── 05. Badges ── */}
      <Section
        number="05"
        title="Badges"
        subtitle="Inline metadata labels — uppercase mono, ultra-tracked."
      >
        <div className="flex flex-col gap-4">
          <div className="flex flex-wrap gap-3 items-center">
            <Badge>Default</Badge>
            <Badge variant="ink">Ink</Badge>
            <Badge variant="accent">Accent</Badge>
            <Badge variant="slate">Slate</Badge>
            <Badge variant="outline">Outline</Badge>
          </div>
          <div className="flex flex-wrap gap-3 items-center">
            <Badge variant="ink">
              <FileText size={10} /> Document
            </Badge>
            <Badge variant="accent">
              <AlertTriangle size={10} /> Flagged
            </Badge>
            <Badge variant="slate">
              <CheckCircle size={10} /> Verified
            </Badge>
          </div>
        </div>
      </Section>

      {/* ── 06. Cards ── */}
      <Section
        number="06"
        title="Cards"
        subtitle="The primary content container."
      >
        <div className="grid grid-cols-1 gap-6 max-w-2xl">
          <Card>
            <CardHeader>
              <CardTitle>Standard Document Card</CardTitle>
            </CardHeader>
            <CardBody>
              <p className="font-body text-base text-ink-2 leading-relaxed">
                A versatile container for displaying document metadata, file previews,
                or any structured content. The hard border and offset shadow give it
                weight and presence on the page.
              </p>
            </CardBody>
            <CardFooter>
              <Button size="sm" variant="secondary">
                <ExternalLink size={13} /> View
              </Button>
              <Button size="sm" variant="ghost">
                <Edit3 size={13} /> Edit
              </Button>
            </CardFooter>
          </Card>

          <div className="grid grid-cols-3 gap-4">
            <Card accent="accent" shadow="md">
              <CardBody>
                <Badge variant="accent" className="mb-3">
                  Accent
                </Badge>
                <p className="font-display text-base font-semibold">Coral top</p>
                <p className="font-body text-sm text-ink-2 mt-1">
                  Top border accent
                </p>
              </CardBody>
            </Card>
            <Card accent="slate" shadow="md">
              <CardBody>
                <Badge variant="slate" className="mb-3">
                  Slate
                </Badge>
                <p className="font-display text-base font-semibold">Slate top</p>
                <p className="font-body text-sm text-ink-2 mt-1">
                  Top border accent
                </p>
              </CardBody>
            </Card>
            <Card accent="ink" shadow="md">
              <CardBody>
                <Badge variant="ink" className="mb-3">
                  Ink
                </Badge>
                <p className="font-display text-base font-semibold">Ink top</p>
                <p className="font-body text-sm text-ink-2 mt-1">
                  Top border accent
                </p>
              </CardBody>
            </Card>
          </div>

          <div>
            <p className="eyebrow text-ink-2 mb-4">Shadow depths</p>
            <div className="flex gap-6 flex-wrap items-start">
              {(["sm", "md", "lg", "xl"] as const).map((s) => (
                <Card key={s} shadow={s} className="px-5 py-4 flex-none">
                  <p className="font-mono text-xs font-semibold text-ink">
                    shadow-{s}
                  </p>
                  <p className="font-body text-sm text-ink-2 mt-0.5">
                    brutal offset
                  </p>
                </Card>
              ))}
            </div>
          </div>
        </div>
      </Section>

      {/* ── 07. Dividers ── */}
      <Section
        number="07"
        title="Dividers"
        subtitle="Hard ink lines for visual structure."
      >
        <div className="max-w-xl flex flex-col gap-8">
          <Divider />
          <Divider label="Section Break" />
          <Divider label="Confidential" />
        </div>
      </Section>

      {/* ── 08. Notification Banners ── */}
      <Section
        number="08"
        title="Notifications"
        subtitle="Alert states — brutally clear messaging."
      >
        <div className="flex flex-col gap-4 max-w-2xl">
          <div
            style={{
              display: "flex",
              gap: "14px",
              alignItems: "flex-start",
              padding: "16px 20px",
              backgroundColor: "#FFFFFF",
              border: "2px solid #0A0A0A",
              borderLeft: "5px solid #5C6B85",
              boxShadow: "4px 4px 0 0 #5C6B85",
            }}
          >
            <Info
              size={18}
              style={{ color: "#5C6B85", flexShrink: 0, marginTop: 1 }}
            />
            <div>
              <p className="font-display text-sm font-semibold text-ink">
                Document indexed successfully
              </p>
              <p className="font-body text-sm text-ink-2 mt-0.5">
                The file has been processed and is now searchable across the vault.
              </p>
            </div>
          </div>

          <div
            style={{
              display: "flex",
              gap: "14px",
              alignItems: "flex-start",
              padding: "16px 20px",
              backgroundColor: "#FFFFFF",
              border: "2px solid #0A0A0A",
              borderLeft: "5px solid #0A0A0A",
              boxShadow: "4px 4px 0 0 #0A0A0A",
            }}
          >
            <CheckCircle
              size={18}
              style={{ color: "#0A0A0A", flexShrink: 0, marginTop: 1 }}
            />
            <div>
              <p className="font-display text-sm font-semibold text-ink">
                Upload complete
              </p>
              <p className="font-body text-sm text-ink-2 mt-0.5">
                vault_report_q1_2026.pdf · 2.4 MB · Stored securely
              </p>
            </div>
          </div>

          <div
            style={{
              display: "flex",
              gap: "14px",
              alignItems: "flex-start",
              padding: "16px 20px",
              backgroundColor: "#FFFFFF",
              border: "2px solid #0A0A0A",
              borderLeft: "5px solid #E84A4A",
              boxShadow: "4px 4px 0 0 #E84A4A",
            }}
          >
            <AlertTriangle
              size={18}
              style={{ color: "#E84A4A", flexShrink: 0, marginTop: 1 }}
            />
            <div className="flex-1">
              <p className="font-display text-sm font-semibold text-ink">
                Document exceeds size limit
              </p>
              <p className="font-body text-sm text-ink-2 mt-0.5">
                Maximum allowed file size is 10 MB. This file is 14.7 MB.
              </p>
            </div>
            <button
              onClick={() => {}}
              style={{
                color: "#525252",
                cursor: "pointer",
                background: "none",
                border: "none",
              }}
            >
              <X size={16} />
            </button>
          </div>
        </div>
      </Section>

      {/* ── 09. Upload Zone ── */}
      <Section
        number="09"
        title="Upload Zone"
        subtitle="Drag-and-drop target."
      >
        <div className="max-w-xl">
          <div
            style={{
              border: "2px dashed #0A0A0A",
              backgroundColor: "#FFFFFF",
              padding: "56px 32px",
              textAlign: "center",
              cursor: "pointer",
              transition: "background-color 80ms ease",
            }}
            onMouseEnter={(e) =>
              (e.currentTarget.style.backgroundColor = "#F1F0EC")
            }
            onMouseLeave={(e) =>
              (e.currentTarget.style.backgroundColor = "#FFFFFF")
            }
          >
            <div
              style={{
                display: "inline-flex",
                padding: "16px",
                backgroundColor: "#0A0A0A",
                color: "#FFFFFF",
                border: "2px solid #0A0A0A",
                marginBottom: "20px",
              }}
            >
              <Upload size={28} />
            </div>
            <p className="font-display text-2xl font-semibold text-ink mb-1">
              Drop files into the vault
            </p>
            <p className="font-body text-base text-ink-2 mb-5">
              or click to browse · PDF, DOCX, TXT up to 10 MB
            </p>
            <Button variant="secondary" size="sm">
              Browse Files
            </Button>
          </div>
        </div>
      </Section>

      {/* ── 10. Document List ── */}
      <Section
        number="10"
        title="Document List"
        subtitle="The core browsing component."
      >
        <div className="max-w-3xl flex flex-col">
          {[
            {
              title: "Q1 2026 Financial Report",
              ref: "DOC-2026-001",
              date: "09 May 2026",
              size: "2.4 MB",
              status: "Indexed",
              statusVariant: "ink" as const,
            },
            {
              title: "Employee Handbook — Revision 4",
              ref: "DOC-2025-089",
              date: "12 Jan 2025",
              size: "890 KB",
              status: "Active",
              statusVariant: "accent" as const,
            },
            {
              title: "Vendor Contract — Meridian Supplies",
              ref: "DOC-2024-201",
              date: "03 Aug 2024",
              size: "1.1 MB",
              status: "Archived",
              statusVariant: "slate" as const,
            },
          ].map((doc, i) => (
            <div
              key={i}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "16px",
                padding: "16px 20px",
                backgroundColor: "#FFFFFF",
                borderBottom: "2px solid #0A0A0A",
                borderLeft: "2px solid #0A0A0A",
                borderRight: "2px solid #0A0A0A",
                ...(i === 0 ? { borderTop: "2px solid #0A0A0A" } : {}),
                cursor: "pointer",
                transition: "background-color 80ms ease",
              }}
              onMouseEnter={(e) =>
                (e.currentTarget.style.backgroundColor = "#F1F0EC")
              }
              onMouseLeave={(e) =>
                (e.currentTarget.style.backgroundColor = "#FFFFFF")
              }
            >
              <div
                style={{
                  flexShrink: 0,
                  width: "36px",
                  height: "36px",
                  backgroundColor: "#0A0A0A",
                  color: "#FFFFFF",
                  border: "2px solid #0A0A0A",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <FileText size={16} />
              </div>

              <div className="flex-1 min-w-0">
                <p className="font-display text-sm font-semibold text-ink truncate">
                  {doc.title}
                </p>
                <p className="font-mono text-2xs text-ink-2 mt-0.5">
                  {doc.ref} · {doc.date} · {doc.size}
                </p>
              </div>

              <Badge variant={doc.statusVariant}>{doc.status}</Badge>

              <div className="flex gap-1">
                <button
                  style={{
                    padding: "4px",
                    border: "none",
                    background: "none",
                    cursor: "pointer",
                    color: "#525252",
                  }}
                >
                  <Copy size={14} />
                </button>
                <button
                  style={{
                    padding: "4px",
                    border: "none",
                    background: "none",
                    cursor: "pointer",
                    color: "#525252",
                  }}
                >
                  <ExternalLink size={14} />
                </button>
              </div>
            </div>
          ))}
        </div>
      </Section>

      {/* ── 11. Shadow System ── */}
      <Section
        number="11"
        title="Shadows"
        subtitle="Hard offset only — no blur, pure ink displacement."
      >
        <div className="flex flex-wrap gap-10 items-start">
          {[
            { name: "brutal-sm", shadow: "2px 2px 0px 0px #0A0A0A", label: "2px / sm" },
            { name: "brutal", shadow: "4px 4px 0px 0px #0A0A0A", label: "4px / default" },
            { name: "brutal-lg", shadow: "6px 6px 0px 0px #0A0A0A", label: "6px / lg" },
            { name: "brutal-xl", shadow: "8px 8px 0px 0px #0A0A0A", label: "8px / xl" },
            { name: "brutal-accent", shadow: "4px 4px 0px 0px #E84A4A", label: "4px / accent" },
            { name: "brutal-slate", shadow: "4px 4px 0px 0px #5C6B85", label: "4px / slate" },
          ].map((s) => (
            <div key={s.name} className="flex flex-col items-center gap-3">
              <div
                style={{
                  width: "72px",
                  height: "72px",
                  backgroundColor: "#FFFFFF",
                  border: "2px solid #0A0A0A",
                  boxShadow: s.shadow,
                }}
              />
              <div className="text-center">
                <p className="font-mono text-xs font-semibold text-ink">{s.label}</p>
                <p className="font-mono text-2xs text-ink-3">{s.name}</p>
              </div>
            </div>
          ))}
        </div>
      </Section>

      {/* ── 12. Interactive Demo ── */}
      <Section
        number="12"
        title="Composed Pattern"
        subtitle="Real components in a real layout."
      >
        <div className="max-w-lg">
          <Card shadow="lg" accent="accent">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Add to Vault</CardTitle>
                <Badge variant="accent">New</Badge>
              </div>
            </CardHeader>
            <CardBody className="flex flex-col gap-4">
              <Input
                label="Document Title"
                placeholder="e.g. Q2 Budget Proposal"
                value={inputVal}
                onChange={(e) => setInputVal(e.target.value)}
              />
              <div className="grid grid-cols-2 gap-4">
                <Input label="Reference" placeholder="DOC-2026-XXX" />
                <Input label="Author" placeholder="Full name" />
              </div>
              <Textarea
                label="Summary"
                placeholder="Brief description of the document..."
                rows={3}
                value={textareaVal}
                onChange={(e) => setTextareaVal(e.target.value)}
              />
            </CardBody>
            <CardFooter>
              <Button variant="primary" onClick={() => setToastVisible(true)}>
                <Upload size={15} /> Save Document
              </Button>
              <Button variant="ghost" size="md">
                Cancel
              </Button>
            </CardFooter>
          </Card>
        </div>

        {toastVisible && (
          <div
            style={{
              position: "fixed",
              bottom: "32px",
              right: "32px",
              display: "flex",
              alignItems: "center",
              gap: "12px",
              padding: "14px 20px",
              backgroundColor: "#0A0A0A",
              color: "#FFFFFF",
              border: "2px solid #0A0A0A",
              boxShadow: "6px 6px 0 0 #E84A4A",
              zIndex: 100,
              minWidth: "280px",
            }}
          >
            <CheckCircle
              size={18}
              style={{ color: "#E84A4A", flexShrink: 0 }}
            />
            <div className="flex-1">
              <p className="font-display text-sm font-semibold">Document saved</p>
              <p className="font-mono text-2xs" style={{ color: "#A3A3A3" }}>
                Indexed and ready to search
              </p>
            </div>
            <button
              onClick={() => setToastVisible(false)}
              style={{
                background: "none",
                border: "none",
                cursor: "pointer",
                color: "#A3A3A3",
                padding: "2px",
              }}
            >
              <X size={16} />
            </button>
          </div>
        )}
      </Section>

      {/* Footer */}
      <Divider label="End" />
      <div className="mt-8 flex items-center justify-between">
        <p className="eyebrow text-ink-3">
          DocVault Design System · Ref DS-002
        </p>
        <Badge variant="outline">v0.2.0</Badge>
      </div>
    </div>
  );
}
