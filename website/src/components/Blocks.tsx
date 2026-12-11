import { TrackedLink } from "./TrackedLink";

export function PageHero({ eyebrow, title, intro, children, art }: { eyebrow?: string; title: string; intro: string; children?: React.ReactNode; art?: React.ReactNode }) {
  return (
    <section className="bg-white">
      <div className={`mx-auto grid max-w-6xl items-center gap-10 px-4 py-12 md:py-16 ${art ? "md:grid-cols-2" : ""}`}>
        <div>
          {eyebrow && <p className="mb-2 font-semibold uppercase tracking-wide text-teal">{eyebrow}</p>}
          <h1 className="text-4xl font-bold leading-tight text-navy md:text-5xl">{title}</h1>
          <p className="mt-4 max-w-2xl text-lg text-slate">{intro}</p>
          {children && <div className="mt-6 flex flex-wrap gap-3">{children}</div>}
        </div>
        {art && <div>{art}</div>}
      </div>
    </section>
  );
}

export function Section({ title, intro, children, tone = "paper", id }: { title?: string; intro?: string; children: React.ReactNode; tone?: "paper" | "white" | "sky"; id?: string }) {
  const bg = { paper: "bg-paper", white: "bg-white", sky: "bg-sky" }[tone];
  return (
    <section id={id} className={bg}>
      <div className="mx-auto max-w-6xl px-4 py-12 md:py-16">
        {title && <h2 className="text-3xl font-bold text-navy">{title}</h2>}
        {intro && <p className="mt-2 max-w-3xl text-slate">{intro}</p>}
        <div className={title || intro ? "mt-8" : ""}>{children}</div>
      </div>
    </section>
  );
}

export function Cards({ items }: { items: { title: string; text: string; icon?: string }[] }) {
  return (
    <ul className="grid gap-5 md:grid-cols-3">
      {items.map((i) => (
        <li key={i.title} className="rounded-2xl border border-sky bg-white p-6">
          {i.icon && <span aria-hidden="true" className="mb-3 inline-flex h-10 w-10 items-center justify-center rounded-lg bg-sky text-xl">{i.icon}</span>}
          <h3 className="text-lg font-semibold text-navy">{i.title}</h3>
          <p className="mt-2 text-slate">{i.text}</p>
        </li>
      ))}
    </ul>
  );
}

export function CtaBand({ title, text, location }: { title: string; text: string; location: string }) {
  return (
    <section className="on-dark bg-navy">
      <div className="mx-auto flex max-w-6xl flex-col items-start justify-between gap-6 px-4 py-12 md:flex-row md:items-center">
        <div>
          <h2 className="text-2xl font-bold text-white md:text-3xl">{title}</h2>
          <p className="mt-2 max-w-2xl text-sky">{text}</p>
        </div>
        <div className="flex flex-wrap gap-3">
          <TrackedLink href="/beratung" location={location} variant="amber">Kostenlose Beratung buchen</TrackedLink>
          <TrackedLink href="/preise#rechner" location={`${location}_calc`} variant="secondary" className="border-sky !text-white hover:!bg-white/10">Ersparnis berechnen</TrackedLink>
        </div>
      </div>
    </section>
  );
}

export function FaqList({ items }: { items: { q: string; a: string }[] }) {
  return (
    <div className="divide-y divide-sky rounded-2xl border border-sky bg-white">
      {items.map((f) => (
        <details key={f.q} className="group p-5">
          <summary className="flex cursor-pointer list-none items-center justify-between gap-4 font-semibold text-navy">
            {f.q}
            <span aria-hidden="true" className="text-teal transition group-open:rotate-45">＋</span>
          </summary>
          <p className="mt-3 text-slate">{f.a}</p>
        </details>
      ))}
    </div>
  );
}

export function JsonLd({ data }: { data: Record<string, unknown> }) {
  return <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(data) }} />;
}
