// protocols.json is written by backend/export_protocols.py. Do not edit it by hand: a backend test compares the two.
import data from "./protocols.json";
import type { PlanCode, Stage } from "./types";

export interface Menu { morning: string[]; evening: string[] }
export interface StageInfo { code: Stage; label: string; purpose: string; days: number[]; menus: Menu[] }
export interface ProtocolInfo {
  code: string;
  name: string;
  package: PlanCode;
  summary: string;
  from_playbook: boolean;
  stages: StageInfo[];
  avoid: { title: string; why: string }[];
  danger: string[];
}

export const protocols = data.protocols as ProtocolInfo[];
export const personal = data.personal;
export const packages = data.packages as { code: PlanCode; name: string; price: number | null }[];
export const packageName = (code: PlanCode) => packages.find((p) => p.code === code)?.name ?? "Match from my document";

export interface RecipeInfo { id: string; name: string; minutes: number; ingredients: string[]; steps: string[]; serve: string; contains: string[] | null; conditions: string[] }
export const recipes = data.recipes as RecipeInfo[];
/** The recipe for a dish on our menus, by its name. Dishes a dietitian wrote by hand have none. */
export const recipeId = (dish: string) => recipes.find((r) => r.name === dish)?.id;

const CONTAINS = data.contains as Record<string, string[]>;
/** Allergens in a dish from our own menus. */
export const contains = (dish: string): string[] => CONTAINS[dish] ?? [];

export interface WeekDay { day: number; stage: Stage; label: string; morning: string[]; evening: string[] }
/** The seven days a patient would get when starting at this stage. Same calendar as the kitchen's rules. */
export function weekOf(p: ProtocolInfo, from: Stage | string): WeekDay[] {
  const calendar = (data.calendars as Record<string, Record<string, string[]>>)[p.code]?.[from] ?? [];
  const used: Record<string, number> = {};
  return calendar.map((code, i) => {
    const s = p.stages.find((x) => x.code === code)!;
    const n = used[code] ?? 0;
    used[code] = n + 1;
    const m = s.menus[n % s.menus.length]!;
    return { day: i + 1, stage: s.code, label: s.label, morning: m.morning, evening: m.evening };
  });
}

export const GROUPS: { code: PlanCode; title: string }[] = [
  { code: "typhoid", title: "Fever and infection" },
  { code: "digestive", title: "Stomach and liver" },
  { code: "post_surgery", title: "Surgery and injury" },
  { code: "maternity", title: "Mother" },
  { code: "long_term", title: "Long-term care" },
];

const IMG = {
  soup: { src: "/images/stage-1-soup.jpg", alt: "A spoon lifting smooth carrot soup from a white bowl" },
  idli: { src: "/images/stage-2-idli.jpg", alt: "Two steamed idlis on a yellow ceramic plate" },
  milk: { src: "/images/stage-3-buttermilk.jpg", alt: "Glasses of milk and buttermilk on a wooden table" },
  curd: { src: "/images/plan-curd-rice.jpg", alt: "Soft curd rice in a steel bowl" },
  pumpkin: { src: "/images/plan-soup.jpg", alt: "A bowl of smooth pumpkin soup" },
  turmeric: { src: "/images/plan-turmeric.jpg", alt: "Turmeric powder on a wooden spoon" },
  coconut: { src: "/images/food-coconut.jpg", alt: "A heap of green tender coconuts" },
  papaya: { src: "/images/food-papaya.jpg", alt: "Cut papaya in a steel bowl" },
  ragi: { src: "/images/food-ragi.jpg", alt: "Three ragi mudde in a bowl" },
  palak: { src: "/images/food-palak-dal.jpg", alt: "Dal with spinach, surrounded by spinach leaves" },
};

const PICTURES: Record<string, (typeof IMG)["soup"][]> = {
  typhoid: [IMG.soup, IMG.idli, IMG.milk],
  dengue: [IMG.coconut, IMG.idli, IMG.papaya],
  viral_fever: [IMG.pumpkin, IMG.idli, IMG.papaya],
  malaria: [IMG.coconut, IMG.idli, IMG.palak],
  chikungunya: [IMG.coconut, IMG.idli, IMG.ragi],
  respiratory_infection: [IMG.soup, IMG.idli, IMG.papaya],
  urinary_infection: [IMG.coconut, IMG.idli, IMG.milk],
  gastroenteritis: [IMG.soup, IMG.curd, IMG.idli],
  gastritis: [IMG.pumpkin, IMG.idli, IMG.papaya],
  jaundice: [IMG.coconut, IMG.idli, IMG.papaya],
  piles_fissure: [IMG.papaya, IMG.papaya, IMG.palak],
  post_surgery: [IMG.pumpkin, IMG.idli, IMG.papaya],
  fracture: [IMG.soup, IMG.ragi, IMG.palak],
  maternity: [IMG.turmeric, IMG.papaya, IMG.palak],
  diabetes: [IMG.ragi],
  hypertension: [IMG.papaya],
  anaemia: [IMG.palak],
  tuberculosis: [IMG.palak],
  thyroid: [IMG.papaya],
  senior_care: [IMG.idli],
};
export const picture = (code: string, index: number) => {
  const list = PICTURES[code] ?? [IMG.soup];
  return list[index % list.length] ?? IMG.soup;
};

export const PACKAGE_PICTURE: Record<string, (typeof IMG)["soup"]> = {
  typhoid: IMG.curd, post_surgery: IMG.pumpkin, maternity: IMG.turmeric, digestive: IMG.papaya, long_term: IMG.ragi, personal: IMG.palak,
};
