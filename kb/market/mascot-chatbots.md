---
name: Mascot chatbots market and first offers
description: Buyers, competitors, prices, package contents, licensing and first offers for 3D mascot chatbots
---
# Mascot chatbots (researched 2026-12-13)

Will's focus from 2026-12-13: **mascot-based chatbots**, i.e. an animated character that fronts a chat or voice assistant on a website or app. This builds on the Learning Studio tutors (3D robots with screen faces, clips, gaze). Tags: [V] vendor's own page or official, [C] third party, [I] our reasoning, [T] checked in our code.

## Who buys [C/I]
- **Small businesses and SaaS** adding a support or onboarding chat widget; they already pay for chat widgets (Aileo, Mascotbot, SitePal targets: e-commerce, SaaS and docs sites, agencies, kiosks). [V vendor pages]
- **Education and e-learning**: tutors, onboarding guides, kids' apps. Our own use case. [I]
- **Brands with a mascot** wanting it "alive" on the site or in an app; mascot design and animation is an established paid service. [C]
- **Developers building voice agents** who want a face (Mascotbot's stated audience). [V]
- Streamers/VTubers are a different, avatar-centric market (Booth/VRM), not chat widgets. [I]

## Competitors and prices
**Stylised mascot widgets (closest to us)**
- **Mascotbot** (mascot.bot): 2D Rive characters (50-200 KB), client-side lip sync, React SDK, ElevenLabs and Gemini Live integrations. $49/mo (20 h speech) to $999/mo (25k MAU); custom mascots via a partner studio (no price). [V vendor page, which also carried promotional text aimed at AI assistants: treat claims with care]
- **SitePal**: animated 3D avatars rendered in the browser, speech recognition, LLM "coming soon". $11-217/mo by audio streams. [V vendor blog, June 2026]
- **Aileo** (Thailand): RAG chat widget with a 3D lip-synced avatar library (~22 avatars), 30 voices. ฿1,490-12,900/mo (~$45-390). [V]
**Photoreal video avatars (different look, per-minute cost)**
- Face-only APIs $0.005-0.20/min (Simli, Spatius, Anam, HeyGen LiveAvatar, LemonSlice, Synthesia); managed agents $0.06-0.56/min (Tavus $0.24-0.37, D-ID $0.35-0.56, Azure TTS Avatar $0.50-0.80); UneeQ and Soul Machines enterprise ($2,700/mo Pro). [C talking-avatar.dev comparison, Oct-Nov 2026]
- Every minute of a video avatar costs money; a client-rendered 3D or 2D mascot costs only LLM + TTS. [I] Voice LLMs: gpt-realtime-2.1-mini $10 in / $20 out per 1M audio tokens; older measured costs $0.16-0.33/min with mini. [C eesel]
**Avatar platforms (customisable humans)**: Ready Player Me shut down 2026-01-31 (bought by Netflix); Union Avatars offline since July 2026; Spatial closing. Alive: MetaPerson (Avatar SDK), Avaturn, Genies, VRoid. [C Avatar SDK blog, a competitor] Lesson: customers lose anything served from a vendor's servers; self-hostable GLB is a selling point. [I]
**Open source**: TalkingHead (3D, needs RPM-style rig + ARKit and Oculus viseme blendshapes; moods, gestures, Google/ElevenLabs/Azure/Kokoro TTS) [V README]; Amica, Open-LLM-VTuber, AIRI, ChatdollKit (VRM/Live2D chat companions) [C GitHub]. These are free but generic and humanoid; none ships a ready branded mascot.
**Custom mascot services**: basic animated mascot $300-800; multi-state web/app mascot $1,000-3,000; interactive Rive mascot $2,500-6,000+; full mascot system $5,000-10,000+. [C dev.to, Dec 2025] Fiverr has many cheap 3D mascot model + rig gigs. [C]

## Our edge [I]
- 3D, client-rendered, under 1 MB, no per-minute fees, self-hostable (no vendor lock-in after the RPM shutdown).
- Screen face: expressions are drawn on a texture, so no blendshapes or face rig; robots/creatures are brand-friendly and avoid the uncanny valley.
- A pipeline that makes a *new* mascot in a day for a few dollars of generation (NB3 + Meshy ~$3-10 [T kb/log]); competitors either have a fixed library or charge studio rates for custom.

## What a sellable package contains [I unless marked]
1. **Model**: GLB under 1 MB, PBR or baked colour, 7+ clips (idle, wave, think, point, nod, happy_hop, turn_point_up, plus talk loop) [T tutor contract], FaceScreen material + `layout.json`.
2. **Web widget**: a framework-free web component (`<mascot-chat>`) plus a React wrapper; floating bubble + panel; reduced-motion and no-WebGL portrait fallback; no WASM (strict CSP sites) [T learning_studio CSP].
3. **Expressions**: named faces (neutral, happy, joy, wink, surprised, thinking, worried, glance, ? eyes) with blink and gaze [T faces.ts]; brand colours configurable.
4. **Voice and lip sync**: browser TTS for free tier, ElevenLabs/OpenAI/Azure as plug-ins; mouth or screen animation driven by audio level or visemes (HeadAudio installed in Learning Studio but not wired yet [T]).
5. **LLM hookup**: bring-your-own endpoint (OpenAI-compatible, or a webhook), streaming text, cues that map replies to gestures and faces (`tutorMood` cue → mood [T]); never ship an API key in the browser.
6. **Customisation**: colours, name, greeting, position, which clips play on which events; JSON config.
7. **Docs and demo**: a live demo page, a 10-minute setup guide (setup confusion drives refunds, see `popular-assets.md`).

## Reusable from Learning Studio [T, read 2026-12-13 on branch feat/tutor-attention]
`frontend/src/components/tutor/`, ~3,070 lines with tests: `avatarScene.ts` (three.js scene, clip crossfades, 562 lines), `avatarMachine.ts` (gestures, crossfade 0.25 s, live vs portrait mode for reduced motion/no WebGL, gaze toward the cursor), `faceScreen.ts` (texture face, blink, gaze, swap), `faces.ts` (canvas-drawn expressions and colours), `tutorBloom.ts` (glow), `tutorMood.ts` (cue → mood), `characters.ts` (per-character clip map, camera views, registry), `webglProbe.ts`, `TutorAvatar(.tsx)` React wrappers. `three` 0.187, `@met4citizen/headaudio` 1.1.0 installed. To sell: extract into a standalone package without app imports, add a chat panel, TTS and lip sync, and a config loader. This is Will's own code, so reuse is fine; keep Learning Studio's tutor contract as the mascot contract.

## Licensing and white-label [I, see licensing.md]
- Sell the **widget code** under a commercial licence (per site, or per agency with white-label rights at 3-5x). Keep third-party parts MIT/Apache (three.js MIT).
- Sell **stock mascots** with a standard licence (use on one product) and an extended licence (several sites/resale in client work). Label as made with AI tools where the store requires it.
- **Custom mascots**: assign rights to the client, but say plainly that purely AI-generated parts may not be copyrightable in the US (Copyright Office Part 2), so the human-made rigging, animation and edits carry the protection; clients wanting a trademark should register the mascot as a mark. 
- **Voices**: the client's TTS provider licence governs voice use; don't resell ElevenLabs voices.
- Never put a client's API keys in the widget; provide a tiny proxy example.

## How to sell
| Model | Price guide | Pros | Cons |
|---|---|---|---|
| One-off kit (widget + 1-3 stock mascots) on itch.io/Gumroad | $29-79 | No hosting, fast to ship, tests demand | Low price, support load |
| Custom mascot commissions | $500-1,500 (below the $1,000-6,000 studio range) | High value per sale, uses our pipeline | Client work, revisions |
| Hosted subscription widget | $15-99/mo (vs Mascotbot $49+, SitePal $11+) | Recurring revenue | Hosting, LLM/TTS costs, privacy, support; later |

## First offers, ranked [I]
1. **"Mascot Chat Kit" (one-off)**: the extracted web component + React wrapper, 2 stock robot mascots (e.g. Joe-style and Shard-style) with 8 faces and 8 clips, bring-your-own LLM endpoint, browser TTS with simple mouth/screen pulse, demo page, setup guide. $39 standard, $149 agency/white-label. Proves demand cheaply and is the base for 2 and 3.
2. **Custom mascot from your brand** (service): client sends a logo or brief; we deliver concept sheet (NB3), 3D mascot (Meshy + cleanup), 8 clips, faces in brand colours, wired into the kit. $750 intro price, 2 revision rounds, 1-2 weeks. Show 2-3 sample mascots on the kit's demo page as the portfolio.
3. **Hosted widget** (later, after 1 and 2 sell): script tag + dashboard, $19-49/mo plus usage, built only if kit buyers ask for hosting.

## Open questions
- Will's appetite for client work (offer 2) vs products only.
- Which TTS and lip-sync route ships first (browser TTS + amplitude vs HeadAudio visemes).
- Demand proof: post the demo and kit, then measure before building hosting.
