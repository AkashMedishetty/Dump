import "./index.css";
import React from "react";
import { Composition } from "remotion";
import { PURPLEHAT_PIXEL_REEL_FRAMES } from "./purplehat/PixelReel";
import { TwcInspiredReel } from "./purplehat/TwcInspiredReel";
import { MarioWorldReel, MARIO_WORLD_REEL_FRAMES } from "./purplehat/MarioWorldReel";
import { PurpleHatShowreel15, PURPLEHAT_SHOWREEL_FRAMES } from "./purplehat/showreel/Showreel";
import { PurpleHatShowreel30, PURPLEHAT_SHOWREEL30_FRAMES } from "./purplehat/showreel/Showreel30";
import { PurpleHatLaunch30, PURPLEHAT_LAUNCH_FRAMES } from "./purplehat/launch/Launch";
import { PurpleHatFinal, PURPLEHAT_FINAL_FRAMES } from "./purplehat/film/Film";
import { PurpleHatT8, PURPLEHAT_T8_FRAMES } from "./purplehat/t8/T8";
import { SiteWall } from "./purplehat/reel/SiteWall";
import { PhotoGrid } from "./purplehat/reel/PhotoGrid";
import { ContentCuts } from "./purplehat/reel/ContentCuts";
import { Words } from "./purplehat/reel/Words";
import { OnGround } from "./purplehat/reel/OnGround";
import { MotionRange } from "./purplehat/reel/MotionRange";
import { Outro } from "./purplehat/reel/Outro";
import { Reel, REEL_FRAMES } from "./purplehat/reel/Reel";
import { Proof01 } from "./purplehat/r32/Proof01";
import { Film, FILM_FRAMES } from "./purplehat/r32/Film";
import { RunOfShow, ROS_FRAMES } from "./purplehat/series/riso/RunOfShow";
import { Crowd, CROWD_FRAMES } from "./purplehat/series/crowd/Crowd";
import { Brand, BRAND_FRAMES } from "./purplehat/series/brand/Brand";
import { Collage, COLLAGE_FRAMES } from "./purplehat/series/collage/Collage";
import { CrowdV2, CROWD2_FRAMES } from "./purplehat/series/crowd/CrowdV2";
import { Paint, PAINT_FRAMES } from "./purplehat/series/paint/Paint";
import { Venue, VENUE_FRAMES } from "./purplehat/series/venue/Venue";
import { Badge, BADGE_FRAMES } from "./purplehat/series/badge/Badge";
import { Scroll, SCROLL_FRAMES } from "./purplehat/series/scroll/Scroll";
import { Rig, RIG_FRAMES } from "./purplehat/series/rig/Rig";
import { Split, SPLIT_FRAMES } from "./purplehat/series/split/Split";
import { Wall, WALL_FRAMES } from "./purplehat/series/wall/Wall";
import { Material, MATERIAL_FRAMES } from "./purplehat/series/material/Material";
import { Dot, DOT_FRAMES } from "./purplehat/series/dot/Dot";
import { PurpleHatBookLab } from "./purplehat/film/book/BookLab";
import { PheCompositions } from "./phe/PheRoot";
import { PheReel2027W12Compositions } from "./purplehat/reels2027/w12/Root";
import { PheStingCompositions } from "./purplehat/films/sting/StingRoot";
import { PheReel2027W10Compositions } from "./purplehat/reels2027/w10/Root";
import { PheReel2027W01Composition } from "./purplehat/reels2027/w01/Root";
import { PheShowreelCompositions } from "./purplehat/films/showreel/ShowreelRoot";
import { PheReel2027W02Compositions } from "./purplehat/reels2027/w02/Root";
import { PheHeroCompositions } from "./purplehat/films/hero/HeroRoot";
import { PheReel2027W03Composition } from "./purplehat/reels2027/w03/Root";
import { PheReel2027W13Compositions } from "./purplehat/reels2027/w13/Root";

/**
 * PurpleHat Events studio: every PurpleHat reel, showreel, film and social
 * series registered for Remotion. Portrait (1080x1920) is the Instagram cut;
 * the `L` variants are landscape (1920x1080) for site, YouTube and screens.
 *
 * Tarang and Audios7 work lives in `src/tarang` and `src/audios7`, with its own
 * roots. The TGASICON campaign and the personal films were split out of this
 * project in December 2026 and are archived on the PHE drive under
 * `Reels & Showreels/Video studio (tgasicon2026-video)`.
 */

const FPS = 30;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PurpleHat-Events-Pixel-Reel"
        component={TwcInspiredReel}
        durationInFrames={PURPLEHAT_PIXEL_REEL_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="PurpleHatShowreel15"
        component={PurpleHatShowreel15}
        durationInFrames={PURPLEHAT_SHOWREEL_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="PurpleHatShowreel30"
        component={PurpleHatShowreel30}
        durationInFrames={PURPLEHAT_SHOWREEL30_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
        defaultProps={{ muted: false }}
      />
      <Composition id="ReelContent" component={ContentCuts} durationInFrames={240} fps={60} width={1080} height={1920} />
      <Composition id="ReelContentL" component={ContentCuts} durationInFrames={240} fps={60} width={1920} height={1080} />
      <Composition id="ReelPhotoGrid" component={PhotoGrid} durationInFrames={240} fps={60} width={1080} height={1920} />
      <Composition id="ReelSiteWall" component={SiteWall} durationInFrames={360} fps={60} width={1080} height={1920} />
      <Composition id="ReelSiteWallL" component={SiteWall} durationInFrames={360} fps={60} width={1920} height={1080} />
      <Composition id="ReelPhotoGridL" component={PhotoGrid} durationInFrames={240} fps={60} width={1920} height={1080} />
      <Composition id="ReelWords" component={Words} durationInFrames={120} fps={60} width={1080} height={1920} />
      <Composition id="ReelWordsL" component={Words} durationInFrames={120} fps={60} width={1920} height={1080} />
      <Composition id="ReelOnGround" component={OnGround} durationInFrames={360} fps={60} width={1080} height={1920} />
      <Composition id="ReelOnGroundL" component={OnGround} durationInFrames={360} fps={60} width={1920} height={1080} />
      <Composition id="ReelMotion" component={MotionRange} durationInFrames={720} fps={60} width={1080} height={1920} />
      <Composition id="ReelMotionL" component={MotionRange} durationInFrames={720} fps={60} width={1920} height={1080} />
      <Composition id="ReelOutro" component={Outro} durationInFrames={240} fps={60} width={1080} height={1920} />
      <Composition id="ReelOutroL" component={Outro} durationInFrames={240} fps={60} width={1920} height={1080} />
      <Composition id="PurpleHatReel" component={Reel} durationInFrames={REEL_FRAMES} fps={60} width={1080} height={1920} />
      <Composition id="PurpleHatReelL" component={Reel} durationInFrames={REEL_FRAMES} fps={60} width={1920} height={1080} />
      <Composition id="R32Proof01" component={Proof01} durationInFrames={360} fps={60} width={1080} height={1920} />
      <Composition id="R32Proof01L" component={Proof01} durationInFrames={360} fps={60} width={1920} height={1080} />
      <Composition id="PurpleHatFilm" component={Film} durationInFrames={FILM_FRAMES} fps={60} width={1080} height={1920} />
      <Composition id="PurpleHatFilmL" component={Film} durationInFrames={FILM_FRAMES} fps={60} width={1920} height={1080} />
      <Composition id="S2RunOfShow" component={RunOfShow} durationInFrames={ROS_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S2RunOfShowL" component={RunOfShow} durationInFrames={ROS_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S4Crowd" component={Crowd} durationInFrames={CROWD_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S4CrowdL" component={Crowd} durationInFrames={CROWD_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S8Brand" component={Brand} durationInFrames={BRAND_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S8BrandL" component={Brand} durationInFrames={BRAND_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S9Collage" component={Collage} durationInFrames={COLLAGE_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S9CollageL" component={Collage} durationInFrames={COLLAGE_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S4Crowd2" component={CrowdV2} durationInFrames={CROWD2_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S4Crowd2L" component={CrowdV2} durationInFrames={CROWD2_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S5Paint" component={Paint} durationInFrames={PAINT_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S5PaintL" component={Paint} durationInFrames={PAINT_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S3Venue" component={Venue} durationInFrames={VENUE_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S3VenueL" component={Venue} durationInFrames={VENUE_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S7Badge" component={Badge} durationInFrames={BADGE_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S7BadgeL" component={Badge} durationInFrames={BADGE_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S6Scroll" component={Scroll} durationInFrames={SCROLL_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S6ScrollL" component={Scroll} durationInFrames={SCROLL_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S1Rig" component={Rig} durationInFrames={RIG_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S1RigL" component={Rig} durationInFrames={RIG_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S5Split" component={Split} durationInFrames={SPLIT_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S5SplitL" component={Split} durationInFrames={SPLIT_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S10Wall" component={Wall} durationInFrames={WALL_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S10WallL" component={Wall} durationInFrames={WALL_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S11Material" component={Material} durationInFrames={MATERIAL_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S11MaterialL" component={Material} durationInFrames={MATERIAL_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition id="S12Dot" component={Dot} durationInFrames={DOT_FRAMES} fps={60} width={1080} height={1920} defaultProps={{ muted: true }} />
      <Composition id="S12DotL" component={Dot} durationInFrames={DOT_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ muted: true }} />
      <Composition
        id="PurpleHatT8"
        component={PurpleHatT8}
        durationInFrames={PURPLEHAT_T8_FRAMES}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{ muted: false }}
      />
      <Composition
        id="PurpleHatFinal"
        component={PurpleHatFinal}
        durationInFrames={PURPLEHAT_FINAL_FRAMES}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{ muted: false }}
      />
      <Composition
        id="PurpleHatFinalL"
        component={PurpleHatFinal}
        durationInFrames={PURPLEHAT_FINAL_FRAMES}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{ muted: false }}
      />
      <Composition
        id="PurpleHatBookLab"
        component={PurpleHatBookLab}
        durationInFrames={PURPLEHAT_FINAL_FRAMES}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="PurpleHatLaunch30"
        component={PurpleHatLaunch30}
        durationInFrames={PURPLEHAT_LAUNCH_FRAMES}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{ muted: false }}
      />
      <Composition
        id="PurpleHat-Mario-World-16Bit-Portrait"
        component={MarioWorldReel}
        durationInFrames={MARIO_WORLD_REEL_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="PurpleHat-Mario-World-16Bit-Landscape"
        component={MarioWorldReel}
        durationInFrames={MARIO_WORLD_REEL_FRAMES}
        fps={FPS}
        width={1920}
        height={1080}
      />
      {/* PhE motion kit (src/phe): kit test piece, 9:16. Render via src/phe/entry.ts (offline). */}
      <PheCompositions />
      {/* PhE 2027 reel calendar, week 12 (Holi). Render via src/purplehat/reels2027/w12/entry.ts (offline). */}
      <PheReel2027W12Compositions />
      {/* PhE logo sting, 16:9 + 9:16 (PheSting16x9, PheSting9x16). Render via src/purplehat/films/sting/entry.ts (offline). */}
      <PheStingCompositions />
      {/* PhE reels 2027 week 10 "Ramzan nights" (PheReel2027W10). Render via src/purplehat/reels2027/w10/entry.ts (offline). */}
      <PheReel2027W10Compositions />
      {/* PhE reels 2027 week 1 "2027. Standby... GO." (PheReel2027W01). Render via src/purplehat/reels2027/w01/entry.ts (offline). */}
      <PheReel2027W01Composition />
      {/* PhE brand showreel "Standby… GO", 16:9 + 9:16 (PheShowreel16x9, PheShowreel9x16). Render via src/purplehat/films/showreel/entry.ts (offline). */}
      <PheShowreelCompositions />
      {/* PhE reels 2027 week 2 "Conferences & PCO" (PheReel2027W02). Render via src/purplehat/reels2027/w02/entry.ts (offline). */}
      <PheReel2027W02Compositions />
      {/* PhE hero logo film, 16:9 + 9:16 (PheHero16x9, PheHero9x16). Render via src/purplehat/films/hero/entry.ts (offline). */}
      <PheHeroCompositions />
      {/* PhE reels 2027 week 3 "Sankranti: everyone looks up" (PheReel2027W03). Render via src/purplehat/reels2027/w03/entry.ts (offline). */}
      <PheReel2027W03Composition />
      {/* PhE reels 2027 week 13 "Corporate Events" (Anatomy · Fig. 03, PheReel2027W13). Render via src/purplehat/reels2027/w13/entry.ts (offline). */}
      <PheReel2027W13Compositions />
    </>
  );
};
