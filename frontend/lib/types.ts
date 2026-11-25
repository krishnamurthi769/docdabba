export type PlanCode = "auto" | "typhoid" | "digestive" | "post_surgery" | "maternity" | "long_term" | "personal";
export type Stage = "stage_1" | "stage_2" | "stage_3" | "steady";
export type Status = "PENDING_DIETITIAN_APPROVAL" | "MANUAL_REVIEW_REQUIRED" | "APPROVED";

export interface Extraction {
  document_type: string;
  primary_condition: string;
  diagnosis_as_written: string | null;
  age_band: string;
  fever_status: string;
  medications: { brand_or_generic: string; drug_class_guess: string; clear?: boolean }[];
  comorbidities: string[];
  lab_flags: string[];
  doctor_diet_notes: string | null;
  legibility_score: number;
  uncertainty_notes: string[];
  // Missing on orders saved before these existed.
  diagnoses?: { as_written: string; certainty: string }[];
  also_conditions?: string[];
  suggested_condition?: string | null;
  suggestion_reason?: string;
  family_condition?: string | null;
  tests?: { name: string; result: string; unit: string; reference: string; flag: string; clear: boolean }[];
  imaging_findings?: string[];
  allergies_written?: string[];
  photo_problems?: string[];
  newborn?: boolean;
  disagreements?: string[];
  critical_results?: string[];
}

export interface DayPlan {
  day: number;
  stage: Stage;
  stage_label: string;
  morning: string[];
  evening: string[];
  purpose: string;
}

export interface Draft {
  status: Status;
  protocol_code: string | null;
  starting_stage: Stage | null;
  plan: DayPlan[];
  clinical_alerts: string[];
  sticker_alerts: string[];
  kitchen_modifiers: string[];
  manual_review_reasons: string[];
  danger_signs: string[];
}

export interface ScanResult {
  order_id: string;
  reference: string;
  confirm_token: string;
  plan_code: PlanCode;
  extraction: Extraction;
  draft: Draft;
}

export interface ConfirmResult {
  order_id: string;
  reference: string;
  status: Status;
  whatsapp_url: string | null;
}

export interface Order {
  id: string;
  reference: string;
  status: Status;
  created_at: string;
  confirmed_at: string | null;
  approved_at: string | null;
  approved_by: string | null;
  patient_name: string;
  phone: string;
  address: string;
  allergies: string;
  plan_code: PlanCode;
  extraction: Extraction;
  draft: Draft;
  approved_plan: DayPlan[] | null;
  dietitian_notes: string;
  start_date: string | null;
}

export interface PrepSheet {
  date: string;
  patients: number;
  morning: { dish: string; portions: number }[];
  evening: { dish: string; portions: number }[];
  modifiers: { label: string; count: number }[];
  modifier_summary: string;
  labels: {
    reference: string;
    patient_name: string;
    day: number;
    stage: Stage;
    stage_label: string;
    modifiers: string[];
    sticker_alerts: string[];
    allergies: string;
    dietitian_notes: string;
    morning: string[];
    evening: string[];
  }[];
}

export interface TastingBox {
  id: number;
  clinic_name: string;
  contact_name: string;
  phone: string;
  city: string;
  message: string;
  created_at: string;
}

const LABELS: Record<Stage, string> = {
  stage_1: "Semi-Liquid", stage_2: "Soft & Bland", stage_3: "Strength Building", steady: "Steady week",
};
export const stageShort = (s: Stage) => (s === "steady" ? "Steady" : `Stage ${s.at(-1)}`);
export const stageName = (s: Stage, label = "") => (s === "steady" ? LABELS.steady : `${stageShort(s)}: ${label || LABELS[s]}`);

export const words = (s: string) => s.replace(/_/g, " ");
