/**
 * Stand-alone entry for the overlay pack only (same compositions as src/phe/entry.ts registers via PheRoot).
 * Handy when another project in PheRoot is mid-edit and breaks the shared bundle.
 */
import { registerRoot } from "remotion";
import { OverlayCompositions } from "./Root";

registerRoot(OverlayCompositions);
