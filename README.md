<p align="center"><a href="https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui"><img src="https://raw.githubusercontent.com/BeatAPI/awesome-seedance-2-6-prompts/main/assets/readme-hero.webp" alt="Seedance 2.6 ComfyUI by BeatAPI" width="100%" /></a></p>

# Seedance 2.6 & 2.6 Flash ComfyUI Custom Nodes

**[Seedance 2.6 API (LIVE · 20% Off)](https://beatapi.io/seedance-2.6-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) · [2.6 API Docs](https://docs.beatapi.io/api-reference/video-api/seedance-2-6) · [2.6 Flash Docs](https://docs.beatapi.io/api-reference/video-api/seedance-2-6-flash) · [Live Pricing](https://beatapi.io/pricing?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) · [Prompt Gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) · [API Starter Kit](https://github.com/BeatAPI/seedance-2-6-api) · [MCP Server](https://github.com/BeatAPI/seedance-2-6-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-seedance-2-6)**

> **LIVE now on BeatAPI:** Generate, edit, and extend videos in ComfyUI using **`seedance-2.6`** (Flagship GA: 4–30s, `720p`/`1080p`/`4K`, up to 50 refs) and **`seedance-2.6-flash`** (Early Sale: 4–30s, `720p`/`1080p`, up to 20 refs) at **20% off official list price** with **100% refund on failed tasks**. Also supports live `seedance-2.5`, `seedance-2.5-flash`, and `happywan`.

[![Seedance 2.6 API Walkthrough](https://i.ytimg.com/vi/Thd2qcbYQK4/maxresdefault.jpg)](https://www.youtube.com/watch?v=Thd2qcbYQK4)

**Watch & Listen (3:24 Walkthrough):** [YouTube (EN)](https://www.youtube.com/watch?v=Thd2qcbYQK4) / [日本語](https://www.youtube.com/watch?v=rcHOnrPj8CI) / [한국어](https://www.youtube.com/watch?v=SFbOhdvuQsA) / [Русский](https://www.youtube.com/watch?v=OBXK47Q3D80) / [VK Video](https://vkvideo.ru/video-243276986_456239037) · [Listen on Spotify (EP06)](https://open.spotify.com/episode/4YN3aCLXKOWS7ooVe0VbcF) · [Apple Podcasts](https://podcasts.apple.com/us/podcast/ai-agent-gateway-brief/id6845423699) · [Seedance 2.6 Guide (GitBook)](https://wmhub.gitbook.io/beatapi/model-guides/seedance-2-6-api-preview-45s-one-take-guide)

## Quick Start · Install & Load a Seedance 2.6 Graph

From your ComfyUI root with its Python environment active:

```sh
git clone https://github.com/BeatAPI/seedance-2-6-comfyui.git custom_nodes/seedance-2-6-comfyui
python -m pip install -r custom_nodes/seedance-2-6-comfyui/requirements.txt
```

1. Set `BEATAPI_API_KEY` from [beatapi.io/dashboard/apikeys](https://beatapi.io/dashboard/apikeys?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) in the environment launching ComfyUI, then restart ComfyUI.
2. Drag [text-to-video.json](workflows/text-to-video.json), [image-to-video.json](workflows/image-to-video.json), or [reference-to-video.json](workflows/reference-to-video.json) onto the canvas.
3. Choose **`seedance-2.6`** (`720p` / `1080p` / `4K`, up to 30 images + 10 videos + 10 audios) or **`seedance-2.6-flash`** (`720p` / `1080p`, up to 10 images + 5 videos + 5 audios). Both support `task_type` = `auto` / `reference` / `edit` / `extend`, `generate_audio`, `seed`, `aspect_ratio`, and `callback_url`.
4. The node posts to `POST https://api.beatapi.io/v1/videos/tasks`, polls `GET https://api.beatapi.io/v1/tasks/{task_id}`, and `BeatAPISeedance26VideoSaver` writes the MP4 to disk.

## Live BeatAPI Launch Pricing (20% Off Official List · 100% Failed-Task Refund)

| Model | Spec (8s Reference) | BeatAPI Price (USD) | Approx. Per-Sec | Reference Video Surcharge / Delta |
| --- | --- | --- | --- | --- |
| `seedance-2.6` | 8s · `720p` | **$1.570248** | `~$0.196/s` | — |
| `seedance-2.6` | 8s · `720p_v2v` (with 8s ref video) | **$1.88496** | — | `±$0.117504 / ref video sec` |
| `seedance-2.6` | 8s · `1080p` | **$3.876984** | `~$0.485/s` | — |
| `seedance-2.6` | 8s · `1080p_v2v` (with 8s ref video) | **$4.61538** | — | `±$0.287712 / ref video sec` |
| `seedance-2.6` | 8s · `4K` | **$6.2532** | `~$0.782/s` | — |
| `seedance-2.6` | 8s · `4K_v2v` (with 8s ref video) | **$7.73388** | — | `±$0.482112 / ref video sec` |
| `seedance-2.6-flash` | 8s · `720p` | **$1.028304** | `~$0.129/s` | — |
| `seedance-2.6-flash` | 8s · `720p_v2v` (with 8s ref video) | **$1.2474** | — | `±$0.07776 / ref video sec` |
| `seedance-2.6-flash` | 8s · `1080p` | **$2.563812** | `~$0.320/s` | — |
| `seedance-2.6-flash` | 8s · `1080p_v2v` (with 8s ref video) | **$3.1185** | — | `±$0.1944 / ref video sec` |

## Model Spec Comparison (All Live on BeatAPI)

| Model | BeatAPI Model ID | Duration & Resolution | Reference Inputs & Features |
| --- | --- | --- | --- |
| [Seedance 2.6 (Flagship GA)](https://docs.beatapi.io/api-reference/video-api/seedance-2-6) | `seedance-2.6` | 4–30s · `720p` / `1080p` / `4K` (no `480p`) | Up to 50 refs (30 img / 10 vid / 10 aud) · `auto`/`reference`/`edit`/`extend` |
| [Seedance 2.6 Flash (Early Sale)](https://docs.beatapi.io/api-reference/video-api/seedance-2-6-flash) | `seedance-2.6-flash` | 4–30s · `720p` / `1080p` (no `480p`, no `4K`) | Up to 20 refs (10 img / 5 vid / 5 aud) · `auto`/`reference`/`edit`/`extend` |
| [Seedance 2.5 / 2.5 Flash](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) | `seedance-2.5`, `seedance-2.5-flash` | 4–30s · `480p` / `720p` / `1080p` / `4K` | 50 refs (30 img / 10 vid / 10 aud) · `480p` drafts & `draft`/`return_last_frame` |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) | `happywan` | **4–45s** · `480p`–`1080p` | **70 refs** (50 img / 10 vid / 10 aud) |

## Verify Locally

Run `python3 -m unittest discover -s tests -v` to verify node registration, live Seedance 2.6 & 2.6 Flash contract validation, and workflow JSON integrity.
