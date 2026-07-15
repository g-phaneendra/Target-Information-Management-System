import { useFieldArray, useFormContext } from "react-hook-form";
import { SECTION_LIMITS, type AchievementFormValues } from "./schema";

export function FinancialSectionEditor() {
  const { control, register } = useFormContext<AchievementFormValues>();
  const { fields, append, remove } = useFieldArray({ control, name: "financials" });
  const maxRows = SECTION_LIMITS.financials;

  return (
    <section className="mb-8">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-ink/70">
          4. Financial Targets <span className="text-ink/40 font-normal normal-case">(max {maxRows})</span>
        </h3>
        <button
          type="button"
          disabled={fields.length >= maxRows}
          onClick={() =>
            append({
              serial_no: fields.length + 1,
              budget_head: "",
              expenditure_target_lakhs: null,
              achieved_lakhs: null,
              remarks: "",
            })
          }
          className="text-sm px-3 py-1 rounded border border-accent text-accent disabled:opacity-40 disabled:cursor-not-allowed hover:bg-accent/10"
        >
          + Add row
        </button>
      </div>

      {fields.length === 0 && <p className="text-sm text-ink/50 italic">No rows added yet.</p>}

      <div className="space-y-3">
        {fields.map((field, index) => (
          <div key={field.id} className="grid grid-cols-12 gap-2 items-start border border-black/10 rounded p-3 bg-white/60">
            <div className="col-span-1 text-sm pt-2 text-ink/50">{index + 1}.</div>
            <div className="col-span-4">
              <label className="text-xs text-ink/50">Budget head</label>
              <input {...register(`financials.${index}.budget_head`)} className="w-full border rounded px-2 py-1 text-sm" />
            </div>
            <div className="col-span-2">
              <label className="text-xs text-ink/50">Target (Rs. Lakhs)</label>
              <input
                type="number" step="0.01"
                {...register(`financials.${index}.expenditure_target_lakhs`, { valueAsNumber: true })}
                className="w-full border rounded px-2 py-1 text-sm"
              />
            </div>
            <div className="col-span-2">
              <label className="text-xs text-ink/50">Achieved</label>
              <input
                type="number" step="0.01"
                {...register(`financials.${index}.achieved_lakhs`, { valueAsNumber: true })}
                className="w-full border rounded px-2 py-1 text-sm"
              />
            </div>
            <div className="col-span-2">
              <label className="text-xs text-ink/50">Remarks</label>
              <input {...register(`financials.${index}.remarks`)} className="w-full border rounded px-2 py-1 text-sm" />
            </div>
            <div className="col-span-1 pt-5">
              <button type="button" onClick={() => remove(index)} className="text-xs text-warn hover:underline">
                Remove
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
