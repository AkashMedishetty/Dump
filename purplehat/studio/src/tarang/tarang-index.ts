import { registerRoot } from "remotion";
import { TarangRoot } from "./TarangRoot";

// The Tarang 2026 reel has its own entry so it bundles without the conference,
// birthday, PurpleHat, dad and stage projects that share this repo. Four
// compositions, one edit: TarangReel / TarangReelL silent, and the same two with
// the Windburn bed under them.
registerRoot(TarangRoot);
