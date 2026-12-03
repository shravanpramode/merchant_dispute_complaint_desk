import { Suspense } from "react";
import DeskNav, { DeskNavFallback } from "@/components/DeskNav";
import { Footer } from "@/components/ui";

export default function DeskLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Suspense fallback={<DeskNavFallback />}>
        <DeskNav />
      </Suspense>
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6">{children}</main>
      <Footer />
    </>
  );
}
