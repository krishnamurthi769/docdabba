// The one place the DocDabba logo lives. Replace these paths to change it everywhere on the site.
const HANDLE_AND_TIERS =
  "M0 188V84A84 84 0 0 1 168 84V188H154V84A70 70 0 0 0 14 84V188ZM24 94H144V120A16 16 0 0 1 128 136H40A16 16 0 0 1 24 120ZM24 146H144V172A16 16 0 0 1 128 188H40A16 16 0 0 1 24 172ZM0 198H168V208A44 44 0 0 1 124 252H44A44 44 0 0 1 0 208Z";
const LID = "M24 84A60 60 0 0 1 144 84Z";
const WORDMARK =
  "M0 -150H40A75.0 75.0 0 0 1 40 0H0ZM21 -129V-21H40A54.0 54.0 0 0 0 40 -129ZM124 -50A51 51 0 1 0 226 -50A51 51 0 1 0 124 -50ZM145 -50A30 30 0 1 0 205 -50A30 30 0 1 0 145 -50ZM323.900 -84.126A51 51 0 1 0 323.900 -15.874L308.294 -29.926A30 30 0 1 1 308.294 -70.074ZM340.9 -150H380.9A75.0 75.0 0 0 1 380.9 0H340.9ZM361.9 -129V-21H380.9A54.0 54.0 0 0 0 380.9 -129ZM566.9 0V-100H545.9V-91.243A51 51 0 1 0 545.9 -8.757V0ZM485.9 -50A30 30 0 1 0 545.9 -50A30 30 0 1 0 485.9 -50ZM587.9 -150H608.9V-91.243A51 51 0 1 1 608.9 -8.757V0H587.9ZM608.9 -50A30 30 0 1 0 668.9 -50A30 30 0 1 0 608.9 -50ZM704.9 -150H725.9V-91.243A51 51 0 1 1 725.9 -8.757V0H704.9ZM725.9 -50A30 30 0 1 0 785.9 -50A30 30 0 1 0 725.9 -50ZM917.9 0V-100H896.9V-91.243A51 51 0 1 0 896.9 -8.757V0ZM836.9 -50A30 30 0 1 0 896.9 -50A30 30 0 1 0 836.9 -50Z";

export function Logo({ reversed = false, className = "h-9 w-auto" }: { reversed?: boolean; className?: string }) {
  const ink = reversed ? "#F6F2E8" : "#0E4B45";
  return (
    <svg viewBox="0 0 1194.97 252" role="img" aria-label="DocDabba" className={className}>
      <path fill={ink} d={HANDLE_AND_TIERS} />
      <path fill="#F2AE1C" d={LID} />
      <path fill={ink} fillRule="evenodd" transform="translate(222 198) scale(1.06)" d={WORDMARK} />
    </svg>
  );
}

export function Mark({ className = "h-12 w-auto" }: { className?: string }) {
  return (
    <svg viewBox="0 0 168 252" aria-hidden="true" className={className}>
      <path fill="#0E4B45" d={HANDLE_AND_TIERS} />
      <path fill="#F2AE1C" d={LID} />
    </svg>
  );
}
