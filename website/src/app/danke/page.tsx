import type { Metadata } from "next";
import { Section } from "@/components/Blocks";
import { ThankYou } from "./ThankYou";

export const metadata: Metadata = { title: "Vielen Dank", robots: { index: false, follow: false } };

export default function Page() {
  return (
    <Section>
      <ThankYou />
    </Section>
  );
}
