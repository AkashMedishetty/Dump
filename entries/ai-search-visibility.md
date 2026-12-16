---
id: ai-search-visibility
title: See what ChatGPT actually searched — DevTools "fan-out query" check for AI search visibility
kind: technique
url: https://www.instagram.com/reel/DSQnlsPDChs/
demo: https://llmrefs.com/tools/chatgpt-fan-out-query-extractor
author: Edward Sturm (SEO creator, compactkeywords.com); generic browser technique
license: n/a
license_notes: Technique only. It reads your own browser's network traffic for your own conversation; the response fields are undocumented and can change any time.
pin:
category: [social-media-marketing]
tags: [seo, aeo, geo, ai-search, chatgpt, devtools, keyword-research, content-strategy, brand-visibility]
stack: [Chrome DevTools, ChatGPT web]
runs_in: [browser]
fit: [social-ops, client-pitches]
aliases: [ChatGPT fan-out queries, ChatGPT search queries, AEO, GEO, generative engine optimization, LLM SEO, AI search visibility, search_model_queries]
hook: Open DevTools on a ChatGPT answer and you can read the exact web-search queries it fanned out to — then write pages and H2s that answer those queries so PurpleHat (and clients) get cited.
source: edward.builds (Instagram)
source_ref: https://www.instagram.com/reel/DSQnlsPDChs/
image:
thumb:
added: 2026-12-16
status: inbox
related: [social-media-agent, google-ads-mcp]
---

## What it is

When ChatGPT browses the web to answer a prompt, it rewrites the prompt into several short search queries ("query fan-out") and sends them to a search backend (reported as Bing, sometimes Google). Those queries are visible in the conversation's network response in your own browser. Knowing them tells you the exact phrasing an AI assistant uses when someone asks "best immersive event agency in Bangalore" — and therefore which pages and headings to write so you are among the sources it reads and cites.

## How it works

Steps from the reel (Edward Sturm), cross-checked with SEO write-ups:

1. In ChatGPT (web), run a prompt that needs fresh info, e.g. "who are the best interactive installation companies for corporate events in Bangalore?" Check it actually searched (sources appear).
2. Right-click → Inspect → **Network** tab.
3. Copy the conversation id from the URL (the part after `/c/`) and paste it into the Network filter box.
4. Reload the page. Click the request whose name is that id (the conversation fetch) → **Response**.
5. Ctrl+F in the response for `queries` (field names seen in write-ups include `search_model_queries` / `search_query`; the name varies — searching `quer` or `search` finds it).
6. Copy the list. Those are the actual web searches ChatGPT ran.

Using the result:
- Put the exact phrases into page titles and **H2 sections** of existing pages, or build a dedicated page per high-intent query (Sturm's "compact keywords" approach: short, buyer-intent landing pages rather than long blog posts).
- Repeat for 10–20 prompts a buyer would type; group the queries into clusters and map each cluster to one page.
- Not every prompt triggers search (coding, translation, general knowledge return without any search), so use local/commercial/"best X" prompts.

Shortcuts that automate the same thing: several Chrome extensions ("ChatGPT Search Query Extractor", "ChatGPT Search Inspector", "AI Search Inspector") overlay the queries; llmrefs.com has a free fan-out query extractor. Verify any extension's permissions before installing — they read your ChatGPT session.

## Ideas for us

- **PurpleHat AEO audit (social-ops):** once a quarter, run 15 buyer prompts ("experiential agency for product launch Bangalore", "interactive photo booth alternatives for corporate events", "LED floor installation rental India") in ChatGPT, extract queries, and log them in a sheet with: query, whether our site is cited, who is cited. Write or rename pages to match the gaps (e.g. a page titled exactly "Interactive installations for corporate events in Bangalore").
- **Installation pages:** give each installation (Living Floor, Rhythm Battle, Avatar Arcade, Memory Mosaic…) its own page whose H2s mirror fan-out phrasing ("How does an interactive LED floor work", "Cost of interactive floor rental").
- **Client pitches:** offer the same audit as a value-add slide for brand clients: "here is how ChatGPT searches for your category, and where you are missing".
- Pair with the `searchfit-seo:ai-visibility` / `seo-aeo-best-practices` skills available in our Claude setup for the content side.

## Notes

- Status `inbox`: searched 2026-12-16. The method is confirmed by several independent posts (Search Engine Journal network-traffic analysis, LinkedIn/startup-community posts, the llmrefs tool, multiple Chrome Web Store extensions), but none of those pages could be opened here (hosts blocked) and we have not run it ourselves. Field names differ between sources — check the raw JSON.
- Edward Sturm: SEO consultant/podcaster ("The Edward Show"), sells the Compact Keywords course (compactkeywords.com); course claims are self-promotional.
- Queries differ per run, per user location and per model; treat them as a sample, not a ranking signal. Results apply to ChatGPT only — Perplexity, Gemini and Google AI Overviews fan out differently.
