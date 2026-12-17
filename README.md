# ComfyUI-APIMODELS — All-in-One Zero-VRAM Video, Spicy Fallback & 8K Keyframe Nodes

**Languages:** **English** · [简体中文](./README.zh-CN.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md)  
**Try Free ($0.20 Trial Credit):** [apimodels.app/access/kling-4-5-free](https://apimodels.app/access/kling-4-5-free) · **Pricing vs fal.ai:** [apimodels.app/access/fal-ai-alternative](https://apimodels.app/access/fal-ai-alternative) · **Hosted MCP:** [apimodels.app/mcp](https://apimodels.app/mcp)

Zero-dependency **ComfyUI custom nodes** connecting any local or cloud ComfyUI canvas (`0 GB` local GPU VRAM overhead, Python stdlib `urllib.request` only) to **Kling 4.5 Preview**, **PixVerse V7 (60s 2K)**, **Alibaba HappyWan (Wan 4.0 45s)**, **ByteDance Seedance 2.5 / Flash**, **Wan 3.0 Spicy (relaxed-moderation automatic fallback)**, **MiniMax H3 Lite (`$0.01/s`)**, and **Nano Banana 3 / Seedream 5.0 Pro Spicy** through one unified [APIMODELS (`apimodels.app`)](https://apimodels.app) API key.

- **New accounts receive `$0.20` free trial credit** (no credit card, no subscription) — enough to run a complete **3-second 480p watermark-free Kling 4.5 video with stereo audio (`$0.125` promo)** or a **3-second PixVerse V7 clip (`$0.129`)** plus **3 Nano Banana 3 images (`$0.02` each)**.
- **Automatic `CONTENT_MODERATION` Recovery**: Toggle `auto_fallback_to_wan_spicy = True` on `APIMODELS Video Generator` — if a strict commercial safety filter blocks an action, thriller, or mature drama shot (`$0.00` charged on the refused call!), the node automatically retries on **`wan-3.0-spicy`** without breaking your ComfyUI queue.

---

## Included ComfyUI Nodes

| Node Display Name | Category | Highlights |
| :--- | :--- | :--- |
| **`APIMODELS Video Generator (Kling 4.5 / PixVerse V7 / HappyWan / Wan Spicy Fallback)`** | `APIMODELS (Video & Spicy)` | Switch across 11 flagship video endpoints from one dropdown, wire ComfyUI `IMAGE` tensors as `first_frame` / `last_frame`, and auto-fallback to `wan-3.0-spicy` on `CONTENT_MODERATION` (`$0` wasted). |
| **`APIMODELS Kling 4.5 Draft -> 1080p Upgrade (draft_task_id)`** | `APIMODELS (Video & Spicy)` | Wire `task_id` from a 480p Kling 4.5 draft (`$0.04165/s` promo through Dec 21) and promote only winning takes to frame-locked 1080p (`$0.16745/s` promo) within 14 days — saving **41.8%–65.1%** on multi-take batches. |
| **`APIMODELS PixVerse V7 60s 2K & @image Multi-Ref`** | `APIMODELS (Video & Spicy)` | 3–60s single-pass clips up to Native 2K (`$0.043–$0.32/s`), `0.1s` `[0.0s]` timestamp cuts, and up to 9 `@image1..@image9` references + synced audio at **`$0.00` surcharge**. |
| **`APIMODELS Keyframe Generator (Nano Banana 3 / Seedream Spicy)`** | `APIMODELS (Image & Keyframes)` | Generate 1K–4K character sheets or relaxed-moderation keyframes (`nano-banana-3` from `$0.02/img` or `seedream-5.0-pro-spicy` from `$0.05/img`) and output a native ComfyUI `IMAGE` tensor directly into any video node. |

Ready-to-import workflow JSON: [`./workflows/apimodels_keyframe_to_video_with_spicy_fallback.json`](./workflows/apimodels_keyframe_to_video_with_spicy_fallback.json).

---

## Verified Per-Second & Per-Image Pricing (`$0.00` on Failed / Refused Jobs)

| Model ID | Capabilities & Duration | Live Rate on APIMODELS (Dec 2026) | Documentation & Guides |
| :--- | :--- | :--- | :--- |
| **`kling-4.5`** (`kling-4.5-preview`) | 3–45s + 44.1 kHz stereo audio + `draft_task_id` 1080p upgrade | **$0.04165/s** (480p) · **$0.16745/s** (1080p) *through Dec 21 (`15%` below official; reg. `$0.065`/`$0.25`)* | [API Docs](https://apimodels.app/docs/kling-4-5) · [Pricing vs fal](https://apimodels.app/access/kling-4-5-api-pricing) · [Free Trial Guide](https://apimodels.app/access/kling-4-5-free) |
| **`pixverse-v7`** (`pixverse-7`) | 3–60s + Native 2K + `0.1s` `[0.0s]` cuts + 1–9 `@image` refs | **$0.043/s** (480p) · **$0.085/s** (720p) · **$0.17/s** (1080p) · **$0.32/s** (2K) *(`$0` audio/ref fee)* | [API Docs](https://apimodels.app/docs/pixverse-v7) · [60s 2K Cost Table](https://apimodels.app/access/pixverse-v7-api-pricing) |
| **`happywan`** / **`happywan-prime`** | 2–45s + 70 multimodal refs + 1080P video edit/extend | **$0.05/s** (480P) · **$0.10/s** (720P) · **$0.20/s** (1080P) *(58–70% below Seedance 2.5)* | [API Docs](https://apimodels.app/docs/happywan) · [45s Prompt Guide](https://apimodels.app/happywan-guide) |
| **`seedance-2.5`** / **`seedance-2.5-flash`** | 4–30s + 50 refs + `asset://` character reuse (1:1 ready for 2.6) | Flash **$0.091/s** (480p) / **$0.195/s** (720p) · 2.5 **$0.120–$0.669/s** | [API Docs](https://apimodels.app/docs/seedance-2-5) · [Seedance 2.6 4K Brief](https://apimodels.app/access/seedance-2-6-api) |
| **`wan-3.0-spicy`** / **`wan-2.2-i2v-spicy`** | Relaxed-moderation 2–30s synced-audio video + 20 refs | `wan-3.0-spicy` **$0.06 / $0.12 / $0.24 per s** · `wan-2.2-i2v-spicy` from **$0.03/s** | [API Docs](https://apimodels.app/docs/wan-3-0-spicy) · [Relaxed-Moderation Matrix](https://apimodels.app/access/relaxed-moderation-video-api) |
| **`minimax-h3-lite`** | 1–15s synced-audio + 9 free ref images + 3 free audio clips | **$0.01/s** (480P) · **$0.02/s** (768P) *(50–60% below official)* | [API Docs](https://apimodels.app/docs/minimax-h3-lite) |
| **`nano-banana-3`** / **`seedream-5.0-pro-spicy`** | 0.5K–8K RGBA, 3–6 layers, SVG / relaxed-moderation 2K–4K stills | `nano-banana-3` **$0.02–$0.10/img** · `seedream-5.0-pro-spicy` **$0.05 (2K) / $0.10 (4K)** | [Nano Banana 3 Pricing](https://apimodels.app/access/nano-banana-3-api-pricing) |

---

## Installation (Zero Extra `pip` Packages)

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/ComfyUI-APIMODELS.git
# Restart ComfyUI
```

### Authentication (3 Options)

1. **One-click browser OAuth** (shared with Claude Code, Cursor & ChatGPT MCP):
   ```bash
   npx -y apimodels-mcp login
   ```
   Writes `~/.apimodels/credentials.json`, automatically detected by every node.
2. **Environment variable**: `export APIMODELS_API_KEY="sk_..."`
3. **Node widget**: paste your `sk_...` key from [apimodels.app/console/api-keys](https://apimodels.app/console/api-keys).

---

## Multilingual API Reference Pages

- **English**: [Kling 4.5](https://apimodels.app/docs/kling-4-5) · [PixVerse V7](https://apimodels.app/docs/pixverse-v7) · [HappyWan](https://apimodels.app/docs/happywan) · [Seedance 2.5](https://apimodels.app/docs/seedance-2-5) · [Wan 3.0 Spicy](https://apimodels.app/docs/wan-3-0-spicy)
- **Русский**: [Kling 4.5](https://apimodels.app/ru/docs/kling-4-5) · [PixVerse V7](https://apimodels.app/ru/docs/pixverse-v7) · [HappyWan](https://apimodels.app/ru/docs/happywan) · [Seedance 2.5](https://apimodels.app/ru/docs/seedance-2-5) · [Wan 3.0 Spicy](https://apimodels.app/ru/docs/wan-3-0-spicy)
- **日本語**: [Kling 4.5](https://apimodels.app/ja/docs/kling-4-5) · [PixVerse V7](https://apimodels.app/ja/docs/pixverse-v7) · [HappyWan](https://apimodels.app/ja/docs/happywan) · [Seedance 2.5](https://apimodels.app/ja/docs/seedance-2-5) · [Wan 3.0 Spicy](https://apimodels.app/ja/docs/wan-3-0-spicy)
- **한국어**: [Kling 4.5](https://apimodels.app/ko/docs/kling-4-5) · [PixVerse V7](https://apimodels.app/ko/docs/pixverse-v7) · [HappyWan](https://apimodels.app/ko/docs/happywan) · [Seedance 2.5](https://apimodels.app/ko/docs/seedance-2-5) · [Wan 3.0 Spicy](https://apimodels.app/ko/docs/wan-3-0-spicy)
- **Español / Português**: [Kling 4.5 ES](https://apimodels.app/es/docs/kling-4-5) · [Kling 4.5 PT](https://apimodels.app/pt/docs/kling-4-5) · [PixVerse V7 ES](https://apimodels.app/es/docs/pixverse-v7) · [Wan 3.0 Spicy ES](https://apimodels.app/es/docs/wan-3-0-spicy)
