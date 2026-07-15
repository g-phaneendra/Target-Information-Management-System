import { z } from "zod";

export const STATUS_OPTIONS = ["Completed", "Not Completed"] as const;

export const SECTION_LIMITS = {
  deliverables: 15,
  rd_activities: 10,
  infrastructure: 5,
  financials: 10,
  procurement: 5,
  other_remarks: 5,
} as const;

const statusRow = z.object({
  serial_no: z.number().int().positive(),
  monthly_target: z.string(),
  status: z.enum(STATUS_OPTIONS),
  remarks: z.string(),
});

export const deliverableRow = statusRow.extend({
  deliverable: z.string().min(1, "Required"),
});
export const rdRow = statusRow.extend({
  rd_activity: z.string().min(1, "Required"),
});
export const infrastructureRow = statusRow.extend({
  infrastructure_activity: z.string().min(1, "Required"),
});
export const procurementRow = statusRow.extend({
  procurement_case: z.string().min(1, "Required"),
});
export const financialRow = z.object({
  serial_no: z.number().int().positive(),
  budget_head: z.string().min(1, "Required"),
  expenditure_target_lakhs: z.number().nullable(),
  achieved_lakhs: z.number().nullable(),
  remarks: z.string(),
});
export const otherRemarkRow = z.object({
  serial_no: z.number().int().positive(),
  remark: z.string().min(1, "Required"),
});

export const achievementFormSchema = z.object({
  entity: z.string().uuid("Select an entity"),
  month: z.number().int().min(1).max(12),
  year: z.number().int().min(2020).max(2100),
  deliverables: z.array(deliverableRow).max(SECTION_LIMITS.deliverables),
  rd_activities: z.array(rdRow).max(SECTION_LIMITS.rd_activities),
  infrastructure: z.array(infrastructureRow).max(SECTION_LIMITS.infrastructure),
  financials: z.array(financialRow).max(SECTION_LIMITS.financials),
  procurement: z.array(procurementRow).max(SECTION_LIMITS.procurement),
  other_remarks: z.array(otherRemarkRow).max(SECTION_LIMITS.other_remarks),
});

export type AchievementFormValues = z.infer<typeof achievementFormSchema>;
