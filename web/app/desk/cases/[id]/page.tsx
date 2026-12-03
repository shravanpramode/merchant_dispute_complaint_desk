import { Suspense } from "react";
import CaseView from "./CaseView";

// The case id comes from the URL, which is only known at request time, so the view sits inside Suspense.
export default function CasePage() {
  return (
    <Suspense fallback={<p className="text-muted">Loading the case…</p>}>
      <CaseView />
    </Suspense>
  );
}
