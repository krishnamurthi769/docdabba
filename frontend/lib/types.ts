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
  referred_by: string;
  state: OrderState;
  listed_price: number | null;
  billing: Billing | null;
  cancellation: { from_date: string; by: string; reason: string; at: string } | null;
  days: ServiceDay[];
  warnings: string[];
  customer_whatsapp_url: string;
  swaps_allowed: boolean;
  choices: { day: number; box: "morning" | "evening"; original: string; chosen: string; by: string }[];
  extras: ExtraItem[];
  erase_blocked: string | null;
}

export type OrderState = "REVIEW" | "PAY" | "CHECKING" | "SCHEDULED" | "ACTIVE" | "DONE" | "CANCELLED";
export type BoxState = "DELIVERED" | "MISSED" | null;

export interface ServiceDay {
  date: string;
  day: number | null;
  skipped: boolean;
  locked: boolean;
  stage: Stage | null;
  stage_label: string;
  morning: string[];
  evening: string[];
  morning_state: BoxState;
  evening_state: BoxState;
}

export interface Billing {
  amount: number;
  state: "DUE" | "CLAIMED" | "PAID";
  utr: string;
  utr_used_on: string[];
  method: string;
  claimed_at: string | null;
  confirmed_by: string | null;
  confirmed_at: string | null;
  note: string;
  refund_due: number;
  refund_amount: number | null;
  refund_ref: string;
  refunded_by: string | null;
}

export interface MenuDish { name: string; contains: string[] | null; original: string | null; options: string[]; removable: boolean; removed: boolean; restorable: boolean }
export interface ExtraItem { day: number; box: "morning" | "evening"; kind: string; item: string; price: number }
export interface MenuDay {
  day: number; date: string | null; locked: boolean; stage: Stage; stage_label: string; morning: MenuDish[]; evening: MenuDish[];
  extras: ExtraItem[]; extra_offers: { kind: string; label: string; price: number }[]; address: string | null;
}

export interface TasteStatus {
  reference: string; first_name: string; date: string; slot: "morning" | "evening";
  state: "NEW" | "CONFIRMED" | "DELIVERED" | "MISSED" | "CANCELLED"; price: number | null; menu: { name: string; contains: string[] | null }[]; can_cancel: boolean;
}

export interface TrackOrder {
  reference: string;
  first_name: string;
  plan_name: string;
  state: OrderState;
  amount: number | null;
  paid: boolean;
  upi: { link: string; qr: string; upi_id: string; name: string } | null;
  payment_note: string;
  days: ServiceDay[];
  skips_left: number;
  can_cancel: boolean;
  cancelled_from: string | null;
  refund_if_cancelled: number;
  refund_due: number;
  refunded: number | null;
  stickers: string[];
  danger_signs: string[];
  approved_by: string | null;
  menu: MenuDay[];
  can_choose: boolean;
  erase_blocked: string | null;
  open_requests: string[];
}

export interface DeliveryStop {
  order_id: string;
  reference: string;
  patient_name: string;
  phone: string;
  address: string;
  day: number;
  morning_state: BoxState;
  evening_state: BoxState;
  morning_note: string;
  evening_note: string;
  collect: number;
  extras: string[];
  address_changed: boolean;
}

export interface DeliverySheet { date: string; stops: DeliveryStop[]; taste: import("@/components/admin/TasteDesk").TasteOrder[] }

export interface PrepSheet {
  date: string;
  patients: number;
  morning: { dish: string; portions: number }[];
  evening: { dish: string; portions: number }[];
  modifiers: { label: string; count: number }[];
  modifier_summary: string;
  awaiting_payment: number;
  taste_boxes: number;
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
