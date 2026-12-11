<p align="center"><a href="https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui"><img src="https://raw.githubusercontent.com/BeatAPI/awesome-seedance-2-6-prompts/main/assets/readme-hero.webp" alt="Seedance 2.6 by BeatAPI" width="100%" /></a></p>

# Seedance 2.6 ComfyUI · build a reference shot

**[Prompt Gallery (60 Clips)](https://github.com/BeatAPI/awesome-seedance-2-6-prompts) · [API Starter Kit](https://github.com/BeatAPI/seedance-2-6-api) · [MCP Server](https://github.com/BeatAPI/seedance-2-6-mcp) · [n8n Node](https://github.com/BeatAPI/n8n-nodes-seedance-2-6) · [ComfyUI Nodes](https://github.com/BeatAPI/seedance-2-6-comfyui) · [Live HF MCP Explorer](https://huggingface.co/spaces/karmen-beatapi/seedance-2-6-mcp?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) · [BeatAPI HappyWan 45s](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) & [Seedance 2.5 API](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui)**

## Quick Start · load a text-to-video graph

From your ComfyUI root, with its Python environment active, install the nodes.

```sh
git clone https://github.com/BeatAPI/seedance-2-6-comfyui.git custom_nodes/seedance-2-6-comfyui
python -m pip install -r custom_nodes/seedance-2-6-comfyui/requirements.txt
```

1. Set `BEATAPI_API_KEY` in the environment that launches ComfyUI, then restart it. Drag [text-to-video.json](workflows/text-to-video.json) from the cloned workflows folder onto the canvas.
2. Select `seedance-2.5`, five seconds, 720p and 16:9. Queue the graph to submit a billable generation. The saver writes the MP4 to your output directory.
3. For a 45-second take, select `happywan`. For a shot with references, open [first-frame animation](workflows/image-to-video.json) or [multimodal reference](workflows/reference-to-video.json) and enter one public URL per line for each media type.

**Pre-Release / Partner Teaser Tracker · Pre-Release Watchlist · 11 December 2026.** [Renoise's partner teaser](https://x.com/renoiseai/status/2131021912281338347) describes 45-second takes, 70 reference files and character continuity across styles. ByteDance has yet to confirm a public Seedance 2.6 API ID.

## Verify locally

Run `python3 -m unittest discover -s tests -v` to check node registration, graph references and live model limits. To switch to a future model, enter its confirmed ID in `custom_model_override` after reviewing the published input contract.

## HappyWan vs Seedance 2.6

| Model | Evidence on 11 Dec 2026 | Maximum single generation | Reference inputs | API model ID |
| --- | --- | --- | --- | --- |
| [Seedance 2.5](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) | Live on BeatAPI | 30 seconds | 30 images + 10 videos + 10 audio files | `seedance-2.5` |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) | Live on BeatAPI | 45 seconds | 50 images + 10 videos + 10 audio files | `happywan` |
| [Seedance 2.6](https://x.com/renoiseai/status/2131021912281338347) | Renoise partner teaser | 45 seconds claimed | 70 total claimed. Media split unconfirmed. | Awaiting official ID |

Pick an attributed prompt and its Seedance 2.5 baseline clip in the [comparison gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts). The teaser supplies no matched 2.6 output for measuring quality.
