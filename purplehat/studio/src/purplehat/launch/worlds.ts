import type { WorldDef } from "./World";
import { W01 } from "./W01";
import { W02 } from "./W02";
import { W03 } from "./W03";
import { W04 } from "./W04";
import { W05 } from "./W05";
import { W06 } from "./W06";
import { W07 } from "./W07";
import { W08 } from "./W08";
import { W09 } from "./W09";
import { W10 } from "./W10";

// The ten worlds, in running order. Each opens out of wherever the previous one left the dot.
export const WORLDS: WorldDef[] = [W01, W02, W03, W04, W05, W06, W07, W08, W09, W10];
