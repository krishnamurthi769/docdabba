import { words, type Extraction } from "@/lib/types";

const KIND: Record<string, string> = {
  prescription: "Prescription", discharge_summary: "Discharge summary", lab_report: "Lab report", imaging_report: "Scan or X-ray report",
  newborn_record: "Newborn record", other_medical: "Medical document", not_medical: "Not a medical document", unreadable: "Could not be read",
};
const SURE: Record<string, string> = { suspected: "possible, not confirmed", ruled_out: "ruled out", past: "in the past", family_history: "in the family" };
const FLAG: Record<string, string> = { high: "High", low: "Low", positive: "Positive", negative: "Negative", normal: "Normal", unclear: "" };

/** Everything the reader copied from the pages. The same view for the family and the dietitian. */
export function Reading({ x }: { x: Extraction }) {
  const tests = x.tests ?? [];
  const odd = tests.filter((t) => ["high", "low", "positive"].includes(t.flag)).length;
  const rows: [string, React.ReactNode][] = [["Document", KIND[x.document_type] ?? words(x.document_type)]];
  if (x.diagnoses?.length)
    rows.push(["Diagnosis", <ul key="d" className="space-y-1">{x.diagnoses.map((d) => <li key={d.as_written}>{d.as_written}{SURE[d.certainty] && <span className="text-mute"> ({SURE[d.certainty]})</span>}</li>)}</ul>]);
  else rows.push(["Diagnosis", x.diagnosis_as_written ?? (x.primary_condition === "unknown" ? "Not written on these pages" : words(x.primary_condition))]);
  if (x.fever_status !== "unknown") rows.push(["Fever", words(x.fever_status)]);
  if (x.comorbidities.length > 0) rows.push(["Also has", x.comorbidities.map(words).join(", ")]);
  if (x.medications.length > 0)
    rows.push(["Medicines", <ul key="m" className="space-y-1">{x.medications.map((m, i) => <li key={i}>{m.brand_or_generic}{m.clear === false && <span className="text-mute"> (not clear)</span>}</li>)}</ul>]);
  if (x.allergies_written?.length) rows.push(["Allergies", x.allergies_written.join(", ")]);
  if (x.imaging_findings?.length) rows.push(["Scan findings", x.imaging_findings.join("; ")]);
  if (!tests.length && x.lab_flags.length > 0) rows.push(["Lab results", x.lab_flags.join(", ")]);
  if (x.doctor_diet_notes) rows.push(["Doctor\u2019s advice", x.doctor_diet_notes]);
  if (x.uncertainty_notes.length > 0) rows.push(["Not clear", x.uncertainty_notes.join("; ")]);
  if (x.disagreements?.length) rows.push(["Please check", x.disagreements.join(" ")]);
  return (
    <section className="border-t border-line pt-5">
      <h3 className="font-bold">What we read</h3>
      <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-5 gap-y-2">
        {rows.map(([k, v]) => <div key={k} className="contents"><dt className="text-mute">{k}</dt><dd className="min-w-0 break-words">{v}</dd></div>)}
      </dl>
      {tests.length > 0 && (
        <details open={tests.length <= 8 || odd > 0} className="mt-4 border border-line bg-white">
          <summary className="cursor-pointer p-3.5 font-semibold">Test results ({tests.length}{odd ? `, ${odd} outside range or positive` : ""})</summary>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[0.9375rem]">
              <thead className="sr-only"><tr><th>Test</th><th>Result</th><th>Reading</th></tr></thead>
              <tbody>
                {tests.map((t, i) => (
                  <tr key={i} className="border-t border-line align-top">
                    <td className="px-3.5 py-2">{t.name}{t.reference && <span className="block text-sm text-mute">Range {t.reference}</span>}</td>
                    <td className="px-2 py-2 font-semibold">{t.result} {t.unit}{!t.clear && <span className="block text-sm font-normal text-mute">not clear</span>}</td>
                    <td className={`px-3.5 py-2 text-right ${["high", "low", "positive"].includes(t.flag) ? "font-bold text-terra" : "text-mute"}`}>{FLAG[t.flag]}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      )}
      <p className="mt-3 text-sm text-mute">Copied from your pages by a computer. Check it against the paper. It is not a diagnosis.</p>
    </section>
  );
}
