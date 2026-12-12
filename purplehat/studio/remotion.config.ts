/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { Config } from "@remotion/cli/config";
import { enableTailwind } from "@remotion/tailwind-v4";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.overrideWebpackConfig(enableTailwind);

/**
 * The light-leak overlays used on the act breaks are WebGL2 shaders, and
 * headless Chrome falls back to a software path that renders them black unless
 * ANGLE is selected explicitly.
 */
Config.setChromiumOpenGlRenderer("angle");

/**
 * Quality settings. The plates are already generation-two h264 (client uploads
 * re-encoded once by the extraction script), so the final pass is given enough
 * bitrate headroom not to add a third round of macroblocking on the night
 * shots, which are the most fragile material in the film.
 */
Config.setCrf(17);
