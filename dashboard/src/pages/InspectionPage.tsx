import { FormEvent, useEffect, useState } from "react";
import { listInspections, reviewInspection, submitInspection } from "../api/client";
import { InspectionResult } from "../components/InspectionResult";
import type { InspectionResult as InspectionResultType } from "../types/api";

export function InspectionPage() {
  const [items, setItems] = useState<InspectionResultType[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    setItems(await listInspections());
  }

  useEffect(() => { void refresh(); }, []);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    try {
      const form = new FormData(event.currentTarget);
      await submitInspection(form);
      event.currentTarget.reset();
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Inspection failed");
    }
  }

  async function review(id: string, decision: "approved" | "dismissed") {
    await reviewInspection(id, decision);
    await refresh();
  }

  return (
    <main>
      <form onSubmit={onSubmit} className="panel">
        <input name="product_id" placeholder="Product ID" required />
        <input name="production_status" placeholder="Status" required />
        <input name="captured_at" type="datetime-local" required />
        <input name="image" type="file" accept="image/*" required />
        <button type="submit">Inspect</button>
      </form>
      {error && <p role="alert">{error}</p>}
      <section>
        {items.map((item) => (
          <InspectionResult key={item.id} result={item} onReview={(decision) => review(item.id, decision)} />
        ))}
      </section>
    </main>
  );
}
