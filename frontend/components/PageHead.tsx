import { Reveal } from "./home/Reveal";

/** The top of every inner page: one big line, one small line, on the warm glow, tucked under the floating menu bar. */
export function PageHead({ title, accent, sub, children }: { title: string; accent?: string; sub?: string; children?: React.ReactNode }) {
  return (
    <section className="glow grain relative -mt-[4.75rem] overflow-hidden pt-32 pb-10 sm:pt-40 sm:pb-14">
      <Reveal className="wrap relative">
        <h1 data-reveal className="text-4xl leading-[1.05] font-extrabold tracking-tight sm:text-6xl">
          {title} {accent && <span className="serif-i text-terra">{accent}</span>}
        </h1>
        {sub && <p data-reveal className="mt-4 max-w-xl text-lg text-mute sm:text-xl">{sub}</p>}
        {children && <div data-reveal className="mt-8">{children}</div>}
      </Reveal>
    </section>
  );
}
