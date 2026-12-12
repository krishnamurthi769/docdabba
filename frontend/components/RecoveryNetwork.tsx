import { BadgeCheck, Baby, Bandage, FileText, HeartPulse, ListChecks, Soup, Thermometer, type LucideIcon } from "lucide-react";
import { Logo } from "./Logo";

// Drawn on a 1200 x 520 grid; the HTML labels sit on the same grid in percent.
const W = 1200, H = 520;
const CARD = { left: 480, right: 720, y: 260 };
const IN_X = 372, OUT_X = 828;

const INPUTS: { y: number; label: string; Icon: LucideIcon }[] = [
  { y: 110, label: "Your prescription", Icon: FileText },
  { y: 260, label: "Rules for your condition", Icon: ListChecks },
  { y: 410, label: "Registered Dietitian", Icon: BadgeCheck },
];
const OUTPUTS: { y: number; label: string; Icon: LucideIcon; color: string }[] = [
  { y: 60, label: "Fever and infection", Icon: Thermometer, color: "#e07a55" },
  { y: 160, label: "Stomach and liver", Icon: Soup, color: "#f2ae1c" },
  { y: 260, label: "Surgery and injury", Icon: Bandage, color: "#3d6b59" },
  { y: 360, label: "Mother", Icon: Baby, color: "#c9867a" },
  { y: 460, label: "Long-term care", Icon: HeartPulse, color: "#2f7a72" },
];

const inRoad = (y: number) => `M ${IN_X} ${y} C ${IN_X + 70} ${y}, ${CARD.left - 70} ${CARD.y}, ${CARD.left} ${CARD.y}`;
const outRoad = (y: number) => `M ${CARD.right} ${CARD.y} C ${CARD.right + 70} ${CARD.y}, ${OUT_X - 70} ${y}, ${OUT_X} ${y}`;
const pct = (v: number, of: number) => `${(v / of) * 100}%`;

function Bubble({ Icon, color = "#b84a27" }: { Icon: LucideIcon; color?: string }) {
  return (
    <span className="flex size-16 shrink-0 items-center justify-center rounded-full border border-line bg-white shadow-sm xl:size-20">
      <Icon size={30} strokeWidth={1.8} style={{ color }} aria-hidden />
    </span>
  );
}

function Pill({ children, tint }: { children: React.ReactNode; tint: string }) {
  return <span className="block w-52 rounded-md px-3.5 py-2 text-center text-[0.9375rem] font-bold whitespace-nowrap text-ink xl:w-56" style={{ background: tint }}>{children}</span>;
}

function Center() {
  return (
    <div className="border border-terra/25 bg-cream/70 p-2.5">
      <div className="flex flex-col items-center border border-terra/30 bg-white px-8 py-6 shadow-sm">
        <Logo className="h-10 w-auto" />
        <span className="mt-2 text-xs font-bold tracking-[0.2em] text-mute">RECOVERY KITCHEN</span>
      </div>
    </div>
  );
}

export function RecoveryNetwork() {
  return (
    <section aria-labelledby="network" className="border-t border-line bg-[#fbf1eb] py-20 sm:py-24">
      <div className="wrap">
        <h2 id="network" className="text-center">
          <span className="block text-3xl font-extrabold text-terra sm:text-5xl">Every dabba starts with</span>
          <span className="mt-3 flex items-center justify-center gap-4 text-2xl font-bold sm:text-4xl">
            <span aria-hidden className="h-0.5 w-8 bg-ink sm:w-10" /> your doctor&rsquo;s advice <span aria-hidden className="h-0.5 w-8 bg-ink sm:w-10" />
          </span>
        </h2>

        {/* Wide screens: the map */}
        <div className="relative mx-auto mt-14 hidden max-w-[75rem] lg:block" style={{ aspectRatio: `${W} / ${H}` }}>
          <svg viewBox={`0 0 ${W} ${H}`} className="absolute inset-0 size-full" aria-hidden>
            {INPUTS.map((n) => (
              <path key={n.label} d={inRoad(n.y)} fill="none" stroke="#e07a55" strokeOpacity=".55" strokeWidth="3" strokeDasharray="9 9" className="road" />
            ))}
            {OUTPUTS.map((n) => (
              <g key={n.label}>
                <path d={outRoad(n.y)} fill="none" stroke={n.color} strokeOpacity=".4" strokeWidth="16" strokeLinecap="round" />
                <path d={outRoad(n.y)} fill="none" stroke="#fff" strokeWidth="2.5" strokeDasharray="10 8" className="road" />
              </g>
            ))}
          </svg>
          {INPUTS.map(({ y, label, Icon }) => (
            <div key={label} className="absolute flex -translate-y-1/2 items-center gap-5" style={{ top: pct(y, H), right: pct(W - IN_X, W) }}>
              <Bubble Icon={Icon} />
              <span aria-hidden className="h-0.5 w-6 border-t-2 border-dashed border-terra/40" />
              <Pill tint="#f6dccf">{label}</Pill>
            </div>
          ))}
          <div className="absolute -translate-x-1/2 -translate-y-1/2" style={{ top: pct(CARD.y, H), left: pct((CARD.left + CARD.right) / 2, W) }}>
            <Center />
          </div>
          <ul>
            {OUTPUTS.map(({ y, label, Icon, color }) => (
              <li key={label} className="absolute flex -translate-y-1/2 items-center gap-5" style={{ top: pct(y, H), left: pct(OUT_X, W) }}>
                <a href="#protocol" className="hover:underline"><Pill tint={`${color}33`}>{label}</Pill></a>
                <span aria-hidden className="h-0.5 w-6 border-t-2 border-dashed" style={{ borderColor: `${color}66` }} />
                <Bubble Icon={Icon} color={color} />
              </li>
            ))}
          </ul>
        </div>

        {/* Phones and tablets: the same flow, top to bottom */}
        <div className="mt-12 flex flex-col items-center gap-6 lg:hidden">
          <ul className="flex flex-wrap justify-center gap-2.5">
            {INPUTS.map(({ label, Icon }) => (
              <li key={label} className="flex items-center gap-2 rounded-md bg-[#f6dccf] px-3 py-2 font-bold"><Icon size={18} className="text-terra" aria-hidden /> {label}</li>
            ))}
          </ul>
          <svg viewBox="0 0 20 48" className="h-12 w-5" aria-hidden><path d="M10 0 V 46" stroke="#e07a55" strokeWidth="3" strokeDasharray="6 6" className="road" /></svg>
          <Center />
          <svg viewBox="0 0 20 48" className="h-12 w-5" aria-hidden><path d="M10 0 V 46" stroke="#e07a55" strokeWidth="3" strokeDasharray="6 6" className="road" /></svg>
          <ul className="grid w-full max-w-md gap-2.5 sm:grid-cols-2">
            {OUTPUTS.map(({ label, Icon, color }) => (
              <li key={label}>
                <a href="#protocol" className="flex min-h-12 items-center gap-3 rounded-md px-3.5 py-2 font-bold" style={{ background: `${color}2e` }}>
                  <Icon size={20} style={{ color }} aria-hidden /> {label}
                </a>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
