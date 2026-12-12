"use client";

import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger, useGSAP);

/** Runs only for people who have not asked their device to reduce motion. */
export const MOTION = "(prefers-reduced-motion: no-preference)";
export { gsap, ScrollTrigger, useGSAP };
