# TG ASICON 2026 — Facebook & Instagram Page Setup

**For:** Claude in Chrome, driving the browser to set up the Pages
**Operator:** the user, logged into the Facebook/Instagram account that will administer these Pages
**Purpose:** create and configure the official Facebook Page and Instagram professional account for the conference, ready for the user (or PurpleHat/Magic Box) to start posting

---

## 0. Read this first — what Claude may do without asking, and what it must not

Per the standing safety rules, this session distinguishes three tiers of action. Follow them exactly; do not treat this brief as blanket authorization to skip a confirmation.

**Do without asking, once the user has said "go":**
- Fill in Page name, category, bio, About sections, contact info, website link
- Upload the profile photo and cover photo from the files named in §4
- Navigate Meta's Page-creation and Instagram professional-account flows
- Draft (but not publish) sample posts

**Ask in chat first, every time, even if it feels obvious:**
- Publishing any post, story, or reel
- Clicking "Publish", "Confirm", "Save" on anything that goes live publicly
- Connecting the Instagram account to the Facebook Page
- Enabling any messaging/auto-reply feature
- Inviting anyone as an admin/editor
- Anything that creates a persistent public artifact (the Page itself going live, a vanity URL being claimed — vanity URLs often cannot be changed once set)

**Never do, under any circumstances — tell the user to do it themselves:**
- Enter a password, OTP, or 2FA code on the user's behalf
- Create a *new* Facebook or Instagram login/account — these Pages must be created under an account the user already owns and is logged into; do not sign up for a new email or new personal profile
- Add or enter any payment method (for Meta ad accounts, boosted posts, verification badges)
- Complete Meta Business Verification (it requests legal/government documents)
- Link a WhatsApp Business number
- Accept Meta's terms of service on the user's behalf — surface the terms and let the user click accept

If a step in Meta's flow asks for a phone number, ID document, or card, **stop and hand it back to the user.**

---

## 1. Identity — use exactly this, do not paraphrase

| Field | Value |
|---|---|
| Full name | TG ASICON 2026 |
| Formal name | 12th Annual Conference, Telangana Association of Surgeons of India |
| Short name | TG ASICON |
| Parent body | Association of Surgeons of India |
| Chapter | Telangana State Chapter |
| In association with | Medak Surgeons |
| Theme | Precision Surgery: Roots in Tradition, Reach for Tomorrow |
| Dates | September 11–13, 2026 |
| Venue | Centenary Convention Centre, Engineering Staff College of India (ESCI), Gachibowli, Hyderabad |
| City | Hyderabad — "The City of Pearls", "India's Healthcare Capital" |
| Website | tgasicon2026.com |
| Email | contact@tgasicon2026.com |
| Abstracts email | abstracts@tgasicon2026.com |
| Phone | +91 90147 72432 |

**Scale, if a stat is requested:** 800+ delegates · 3 days · 16 session formats · 12th edition · 150+ faculty.

Source of truth for all of the above is [`src/tgasicon/conference.ts`](src/tgasicon/conference.ts) in this repo. If a fact on screen ever conflicts with this table, the file wins — re-check it, don't guess.

---

## 2. Facebook Page setup

**Page type:** Business/Organization → Category: **Medical & Health / Event** (Meta's exact category list changes; pick the closest of "Event", "Non-Profit Organization", "Medical & Health", or "Community Organization" — in that preference order).

**Page name:** `TG ASICON 2026`

**Username/vanity URL:** try `tgasicon2026`, then `tgasicon.2026`, then `tgasicon2026conference` if taken. **Confirm with the user before locking one in** — Meta restricts how often this can change.

**Short description** (appears under the name, ~255 chars):
> 12th Annual Conference of the Telangana Association of Surgeons of India · Sept 11–13, 2026 · ESCI, Gachibowli, Hyderabad · "Precision Surgery: Roots in Tradition, Reach for Tomorrow"

**About / long description:**
> TG ASICON 2026 is the 12th Annual Conference of the Telangana Association of Surgeons of India (Telangana State Chapter, Association of Surgeons of India), in association with Medak Surgeons.
>
> Themed "Precision Surgery: Roots in Tradition, Reach for Tomorrow," the conference brings together 800+ delegates for three days of lectures, hands-on skill labs, live operative surgery, panel debates, paper and video presentations, and the PG quiz — at the Centenary Convention Centre, Engineering Staff College of India, Gachibowli, Hyderabad.
>
> September 11–13, 2026.
>
> Website: tgasicon2026.com
> Abstracts: abstracts@tgasicon2026.com

**Contact info fields:**
- Email: contact@tgasicon2026.com
- Phone: +91 90147 72432
- Website: https://tgasicon2026.com
- Address: Engineering Staff College of India, Gachibowli, Hyderabad *(confirm the organisers want the venue listed as the Page address — some conference pages prefer to omit a street address)*

**Call-to-action button:** "Learn More" → https://tgasicon2026.com. **Not** "Book Now" or "Sign Up" — the film campaign's editorial rule is no fees/deadlines/urgency messaging (§3), and a CTA implying a transaction contradicts that tone. Same rule applies to any button copy anywhere on the Page.

---

## 3. Instagram setup

Create as a **Professional account → Business** (not Creator — this is an organization, and Business unlocks the same contact/CTA fields as the Facebook Page). Link it to the Facebook Page created above **only after asking the user to confirm** (see §0).

**Username:** try `tgasicon2026`, then `tg.asicon2026`, then `tgasicon2026conference`.

**Name field (the searchable one, separate from username):** `TG ASICON 2026 | 12th Annual Conference`

**Bio** (150 char hard limit — this is tighter than Facebook, trim accordingly):
> 12th Annual Conf · TG Association of Surgeons of India
> Sept 11–13, 2026 · Hyderabad
> "Precision Surgery: Roots in Tradition, Reach for Tomorrow"

**Link in bio:** tgasicon2026.com (single link is fine; do not set up Linktree/similar without asking — that's a third-party account).

**Category:** Medical & Health, or Event Planner — whichever Instagram's picker offers closest to "Conference".

**Contact button:** Email → contact@tgasicon2026.com.

---

## 4. Visual assets — use these files, do not source anything else

All paths relative to this repo (`tgasicon2026-video/`). Do not pull placeholder art, stock photos, or anything AI-generated for the actual public-facing profile — every asset below is the approved brand.

| Slot | File | Notes |
|---|---|---|
| Profile photo (both platforms) | `public/brand/logo-mark.png` | Square-crop for the circular frame; keep the building centred, don't crop the domes. |
| Cover photo (Facebook, 820×312 effective) | *Not yet built* — flag to the user. The closest existing asset is a still from `out/stage/` (Inversion or Idle backdrop) at 1920×1080, which needs a crop pass to Facebook's cover ratio. Do not stretch a 16:9 still to fit; crop, don't scale. |
| Instagram grid / highlight covers | `out/music-normalised/*.mp4` — 15 films × portrait, already 1080×1920, ready to post as Reels once thumbnails are pulled. | Do not post these without the user's explicit go-ahead per post (§0). |
| Logo variants for any other slot the platform asks for | `public/brand/logo-wordmark.png`, `logo-wordmark-white.png` | Never use `logo-mark-white.png` — flattens the Secretariat illustration to an unreadable blob, see the design notes in `PRODUCTION-BRIEF.md` §3.2. |

If a required image size has no matching asset in the repo, **stop and ask** rather than generating or downloading a substitute.

---

## 5. Editorial rules — apply to every field, caption, and reply on both platforms

From the confirmed production brief (`PRODUCTION-BRIEF.md` §2), non-negotiable:

- **No fees, no deadlines, no urgency language.** Never write "register before," "limited seats," "hurry," "last date," or a countdown. Only the conference dates (Sept 11–13, 2026) appear as a time reference.
- **Tone:** confident and warm, never breathless. This is a scientific conference for practising surgeons, not a product launch. Do not explain surgery to the audience.
- **The theme is a diptych.** "Roots in Tradition" and "Reach for Tomorrow" are two halves of one sentence — if both appear in a caption, pair them, don't split them across unrelated lines.
- **Patient privacy.** No surgical/clinical content posted anywhere shows an identifiable patient. If Magic Box or PurpleHat supplies footage for a post, check it wasn't flagged otherwise in the shoot notes before it goes up.

---

## 6. Handoff after setup

Once both Pages exist and are configured, the user or PurpleHat will supply/select content in one of two ways:
1. The user uploads media directly, **or**
2. Magic Box (the video production vendor briefed in `PRODUCTION-BRIEF.md`) supplies content against that brief, which this session or a future one can post from with per-post approval.

This document does not authorize posting a content calendar — that's a separate conversation once the Pages exist. Its job is only to get both Pages created, correctly named, correctly branded, and correctly worded, ready for someone to start filling.

---

## 7. Open questions for the user, before or during setup

- Which Meta account (whose login) administers these Pages — a personal account, or does PurpleHat/the conference already have a Business Manager?
- Vanity URL choice if `tgasicon2026` is taken on either platform (§2, §3)
- Should the venue's street address appear on the Facebook Page, or just the city?
- Who else should be added as a Page admin, and at what role (this is itself an "explicit permission" action per §0 — don't add anyone without being told exactly who)
