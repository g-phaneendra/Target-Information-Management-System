import { useFieldArray, useFormContext } from "react-hook-form";
import { SECTION_LIMITS, type AchievementFormValues } from "./schema";

export function OtherRemarksEditor() {
  const { control, register } = useFormContext<AchievementFormValues>();
  const { fields, append, remove } = useFieldArray({ control, name: "other_remarks" });
  const maxRows = SECTION_LIMITS.other_remarks;

  return (
    <section className="mb-8">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-ink/70">
          6. Any Other Remarks <span className="text-ink/40 font-normal normal-case">(max {maxRows}, e.g. inter-centre support, ISRO HQ intervention)</span>
        </h3>
        <button
          type="button"
          disabled={fields.length >= maxRows}
          onClick={() => append({ serial_no: fields.length + 1, remark: "" })}
          className="text-sm px-3 py-1 rounded border border-accent text-accent disabled:opacity-40 disabled:cursor-not-allowed hover:bg-accent/10"
        >
          + Add point
        </button>
      </div>

      {fields.length === 0 && <p className="text-sm text-ink/50 italic">No remarks added yet.</p>}

      <div className="space-y-2">
        {fields.map((field, index) => (
          <div key={field.id} className="flex items-start gap-2">
            <span className="text-sm pt-2 text-ink/50">{index + 1}.</span>
            <textarea rows={1} {...register(`other_remarks.${index}.remark`)} className="flex-1 border rounded px-2 py-1 text-sm" />
            <button type="button" onClick={() => remove(index)} className="text-xs text-warn hover:underline pt-2">
              Remove
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}
