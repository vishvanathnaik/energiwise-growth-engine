import Link from "next/link";

export default function NotFound() {
  return (
    <section className="mx-auto max-w-2xl px-4 py-20 text-center">
      <h1 className="text-4xl font-bold text-navy">Seite nicht gefunden</h1>
      <p className="mt-3 text-slate">Diese Seite gibt es nicht (mehr).</p>
      <Link href="/" className="mt-6 inline-block rounded-lg bg-teal px-5 py-3 font-semibold text-white">Zur Startseite</Link>
    </section>
  );
}
