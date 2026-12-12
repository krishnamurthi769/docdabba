import Image from "next/image";

const STEPS = [
  ["Dietitian check", "A Registered Dietitian approves every plan before we cook."],
  ["Kitchen", "Cooked fresh at home: no frying, mild spice, ghee only where the plan allows."],
  ["Your home", "At your door twice a day, 8 AM and 7 PM."],
] as const;

export function KitchenStory() {
  return (
    <section aria-labelledby="kitchen-story" className="overflow-hidden py-20 sm:py-28">
      <div className="wrap grid items-center gap-10 lg:grid-cols-[5fr_7fr] lg:gap-12">
        <div>
          <h2 id="kitchen-story" className="text-3xl font-extrabold sm:text-5xl">Home-cooked. Dietitian-checked.</h2>
          <p className="mt-5 text-xl text-mute sm:text-2xl">
            Food that works beside your doctor&rsquo;s advice,{" "}
            <span className="relative inline-block whitespace-nowrap text-ink">
              not instead of it.
              <svg viewBox="0 0 200 12" preserveAspectRatio="none" aria-hidden className="absolute -bottom-2 left-0 h-3 w-full text-terra">
                <path d="M2 9 C 50 2, 120 2, 198 7" fill="none" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" />
              </svg>
            </span>
          </p>
          <ol className="mt-10 space-y-5">
            {STEPS.map(([title, text], i) => (
              <li key={title} className="flex gap-4">
                <span className="flex size-9 shrink-0 items-center justify-center border border-ink bg-terra font-bold text-white">{i + 1}</span>
                <span><span className="block font-bold">{title}</span><span className="text-mute">{text}</span></span>
              </li>
            ))}
          </ol>
        </div>
        <Image
          src="/images/kitchen-scene.svg" width={790} height={560} unoptimized
          alt="A cook stirs a pot in the DocDabba kitchen. Belts carry dabbas to a dietitian who checks the plan, and to a grandfather enjoying his meal at home."
          className="h-auto w-full"
        />
      </div>
    </section>
  );
}
