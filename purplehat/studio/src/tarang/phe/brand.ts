/* PhE brand constants shared by every /concepts route.
   Source of truth: /Users/akash/Dump/purplehat/brand/BRIEF.md and guidelines/BASIC-GUIDELINES.md. */

export const PHE = {
  violet: "#2A0D6E", // primary: strokes, structure (~20%)
  blue: "#2563EB", // accent: dots, highlights, CTAs (~10%, "the spark, not the room")
  warm: "#F4F1EB", // neutral ground (~70%)
  ink: "#1A1033", // text
  white: "#FFFFFF",
} as const;

/* Logo geometry, in logo units (master viewBox 0 0 438.99 159.84). Never retrace: draw it through ./phe-logo.js. */
export const PHE_GEOMETRY = { stroke: 24, dotRadius: 12.75, width: 438.99, height: 159.84 } as const;

/* Open question for Akash: the brand kit uses this line; docs/VOICE.md (Sept) used "We compose experiences."
   Every concept reads the tagline from here so the answer is a one-line change. */
export const TAGLINE = "Events for a more connected tomorrow.";

/* Real contact details from src/data/site.ts (confirmed by Akash on 31 Oct 2026). */
export const CONTACT = {
  email: "info@purplehatevents.in",
  phone: "+91 94913 35814",
  phoneHref: "tel:+919491335814",
  city: "Hyderabad",
  instagram: "https://www.instagram.com/purplehatevents",
  linkedin: "https://www.linkedin.com/company/purplehatevents",
} as const;

/* Services, in the brand kit's order. Weddings are dropped from the site (Akash, 31 Oct 2026). */
export const SERVICES = [
  "Event management",
  "Conferences & PCO",
  "MICE",
  "Corporate events",
  "Experiential installations",
  "Branding & design",
  "Websites & apps",
] as const;
