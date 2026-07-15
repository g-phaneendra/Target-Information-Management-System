import { useState } from "react";
import { FormProvider, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { achievementFormSchema, type AchievementFormValues } from "./schema";
import { StatusSectionEditor } from "./StatusSectionEditor";
import { FinancialSectionEditor } from "./FinancialSectionEditor";
import { OtherRemarksEditor } from "./OtherRemarksEditor";

const MONTH_NAMES = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

const now = new Date();

export function AchievementForm() {
  const queryClient = useQueryClient();
  const [files, setFiles] = useState<File[]>([]);
  const [result, setResult] = useState<{ id: string; ack_number: string } | null>(null);
  const [duplicateError, setDuplicateError] = useState<string | null>(null);

  const { data: entities } = useQuery({
    queryKey: ["entities"],
    queryFn: () => api.get("/entities/").then((r) => r.data as { id: string; name: string }[]),
  });

  const methods = useForm<AchievementFormValues>({
    resolver: zodResolver(achievementFormSchema),
    defaultValues: {
      entity: "",
      month: now.getMonth() + 1,
      year: now.getFullYear(),
      deliverables: [],
      rd_activities: [],
      infrastructure: [],
      financials: [],
      procurement: [],
      other_remarks: [],
    },
  });

  const submitMutation = useMutation({
    mutationFn: async (values: AchievementFormValues) => {
      const formData = new FormData();
      formData.append("payload", JSON.stringify(values));
      files.forEach((f) => formData.append("files", f));
      return api.post("/achievements/create/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
    },
    onSuccess: (res) => {
      setDuplicateError(null);
      setResult({ id: res.data.id, ack_number: res.data.ack_number });
      methods.reset();
      setFiles([]);
      queryClient.invalidateQueries({ queryKey: ["achievements"] });
    },
    onError: (error: any) => {
      if (error?.response?.status === 409) {
        setDuplicateError(error.response.data.detail);
      } else {
        setDuplicateError("Submission failed. Check the form for errors and try again.");
      }
    },
  });

  const [submitLock, setSubmitLock] = useState(false); // layer 1 of the duplicate guard

  async function onSubmit(values: AchievementFormValues) {
    if (submitLock) return;
    setSubmitLock(true);
    setDuplicateError(null);
    try {
      await submitMutation.mutateAsync(values);
    } finally {
      setSubmitLock(false);
    }
  }

  if (result) {
    return (
      <div className="max-w-xl mx-auto mt-16 p-6 border border-accent rounded bg-white text-center">
        <h2 className="text-xl font-semibold mb-2">Achievement submitted</h2>
        <p className="text-sm text-ink/70 mb-4">
          Acknowledgement number: <span className="font-mono">{result.ack_number}</span>. The PDF
          acknowledgement is being generated and emailed now, it will appear in the achievements list shortly.
        </p>
        <button
          className="px-4 py-2 rounded bg-accent text-white text-sm"
          onClick={() => setResult(null)}
        >
          Submit another
        </button>
      </div>
    );
  }

  return (
    <FormProvider {...methods}>
      <form onSubmit={methods.handleSubmit(onSubmit)} className="max-w-4xl mx-auto p-6">
        <h1 className="text-2xl font-semibold mb-1">Monthly Achievement Report</h1>
        <p className="text-sm text-ink/60 mb-6">
          Any logged-in user can submit for any entity. Submitting twice for the same entity, month,
          and year is blocked automatically.
        </p>

        {duplicateError && (
          <div className="mb-4 p-3 border border-warn bg-warn/10 rounded text-sm text-warn">
            {duplicateError}
          </div>
        )}

        <div className="grid grid-cols-3 gap-4 mb-8 p-4 border rounded bg-white/60">
          <div>
            <label className="text-xs text-ink/50">Area / Entity</label>
            <select {...methods.register("entity")} className="w-full border rounded px-2 py-1 text-sm">
              <option value="">Select entity...</option>
              {entities?.map((e) => (
                <option key={e.id} value={e.id}>{e.name}</option>
              ))}
            </select>
            {methods.formState.errors.entity && (
              <p className="text-xs text-red-600">{methods.formState.errors.entity.message}</p>
            )}
          </div>
          <div>
            <label className="text-xs text-ink/50">Month</label>
            <select {...methods.register("month", { valueAsNumber: true })} className="w-full border rounded px-2 py-1 text-sm">
              {MONTH_NAMES.map((m, i) => (
                <option key={m} value={i + 1}>{m}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-xs text-ink/50">Year</label>
            <input type="number" {...methods.register("year", { valueAsNumber: true })} className="w-full border rounded px-2 py-1 text-sm" />
          </div>
        </div>

        <StatusSectionEditor name="deliverables" title="1. Major Project Deliverables & Key Milestones" mainField="deliverable" mainLabel="Project deliverable" maxRows={15} />
        <StatusSectionEditor name="rd_activities" title="2. Major R&D Activities" mainField="rd_activity" mainLabel="R&D activity" maxRows={10} />
        <StatusSectionEditor name="infrastructure" title="3. Major Technical Infrastructure" mainField="infrastructure_activity" mainLabel="Infrastructure activity" maxRows={5} />
        <FinancialSectionEditor />
        <StatusSectionEditor name="procurement" title="5. Major Procurement (DoS approval cases)" mainField="procurement_case" mainLabel="Procurement case" maxRows={5} />
        <OtherRemarksEditor />

        <section className="mb-8">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-ink/70 mb-2">Evidence</h3>
          <input
            type="file"
            multiple
            accept=".pdf,.docx,.jpg,.jpeg,.png"
            onChange={(e) => setFiles(Array.from(e.target.files || []))}
            className="text-sm"
          />
          <p className="text-xs text-ink/50 mt-1">PDF, DOCX, JPG, or PNG, up to 10 MB each.</p>
        </section>

        <button
          type="submit"
          disabled={submitLock || submitMutation.isPending}
          className="w-full py-3 rounded bg-accent text-white font-medium disabled:opacity-50"
        >
          {submitMutation.isPending ? "Submitting..." : "Submit achievement report"}
        </button>
      </form>
    </FormProvider>
  );
}
