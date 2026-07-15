import { useFieldArray, useFormContext, type FieldPath } from "react-hook-form";
import { STATUS_OPTIONS } from "./schema";
import type { AchievementFormValues } from "./schema";

type ArrayFieldName = "deliverables" | "rd_activities" | "infrastructure" | "procurement";

export function StatusSectionEditor({
  name,
  title,
  mainField,
  mainLabel,
  maxRows,
}: {
  name: ArrayFieldName;
  title: string;
  mainField: string;
  mainLabel: string;
  maxRows: number;
}) {
  const { control, register, formState: { errors } } = useFormContext<AchievementFormValues>();
  const { fields, append, remove } = useFieldArray({ control, name });

  const sectionErrors = (errors as any)[name] as any[] | undefined;

  return (
    <section className="mb-8">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-ink/70">
          {title} <span className="text-ink/40 font-normal normal-case">(max {maxRows})</span>
        </h3>
        <button
          type="button"
          disabled={fields.length >= maxRows}
          onClick={() =>
            append({
              serial_no: fields.length + 1,
              [mainField]: "",
              monthly_target: "",
              status: "Completed",
              remarks: "",
            } as any)
          }
          className="text-sm px-3 py-1 rounded border border-accent text-accent disabled:opacity-40 disabled:cursor-not-allowed hover:bg-accent/10"
        >
          + Add row
        </button>
      </div>

      {fields.length === 0 && (
        <p className="text-sm text-ink/50 italic">No rows added yet.</p>
      )}

      <div className="space-y-3">
        {fields.map((field, index) => (
          <div key={field.id} className="grid grid-cols-12 gap-2 items-start border border-black/10 rounded p-3 bg-white/60">
            <div className="col-span-1 text-sm pt-2 text-ink/50">{index + 1}.</div>
            <div className="col-span-4">
              <label className="text-xs text-ink/50">{mainLabel}</label>
              <textarea
                rows={2}
                {...register(`${name}.${index}.${mainField}` as FieldPath<AchievementFormValues>)}
                className="w-full border rounded px-2 py-1 text-sm"
              />
            </div>
            <div className="col-span-3">
              <label className="text-xs text-ink/50">Target for the month</label>
              <textarea
                rows={2}
                {...register(`${name}.${index}.monthly_target` as FieldPath<AchievementFormValues>)}
                className="w-full border rounded px-2 py-1 text-sm"
              />
            </div>
            <div className="col-span-2">
              <label className="text-xs text-ink/50">Status</label>
              <select
                {...register(`${name}.${index}.status` as FieldPath<AchievementFormValues>)}
                className="w-full border rounded px-2 py-1 text-sm"
              >
                {STATUS_OPTIONS.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            <div className="col-span-1">
              <label className="text-xs text-ink/50">Remarks</label>
              <textarea
                rows={2}
                {...register(`${name}.${index}.remarks` as FieldPath<AchievementFormValues>)}
                className="w-full border rounded px-2 py-1 text-sm"
              />
            </div>
            <div className="col-span-1 pt-5">
              <button type="button" onClick={() => remove(index)} className="text-xs text-warn hover:underline">
                Remove
              </button>
            </div>
            {sectionErrors?.[index]?.[mainField] && (
              <p className="col-span-12 text-xs text-red-600">{sectionErrors[index][mainField]?.message}</p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
