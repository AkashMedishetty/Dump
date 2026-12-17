/**
 * The simulation for PheWeek-04: the shared ORCA crowd (../../mediums/crowd/sim.ts) run on this film's plan.
 * Deterministic and memoised: computed once per render process, then read per frame.
 */
import { simulate, type SimResult } from "../../mediums/crowd/sim";
import { venueW04, type W04Venue } from "./venue";
import { SIM, SIM_OFFSET, T, TOTAL } from "./timeline";

export type W04Sim = SimResult & { venue: W04Venue };
let cache: W04Sim | null = null;
export function w04Sim(): W04Sim {
  if (!cache) {
    const venue = venueW04();
    cache = simulate(venue, { frames: TOTAL + SIM_OFFSET + 4, ...SIM, entOpen: T.doors + SIM_OFFSET }) as W04Sim;
  }
  return cache;
}
