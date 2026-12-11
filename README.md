# Seedance 2.6 ComfyUI · build a reference shot

**Pre-Release / Partner Teaser Tracker · Pre-Release Watchlist · 11 December 2026.** [Renoise's partner teaser](https://x.com/renoiseai/status/2131021912281338347) describes 45-second takes, 70 reference files and character continuity across styles. ByteDance has yet to confirm a public Seedance 2.6 API ID.

Open the [text-to-video graph](workflows/text-to-video.json) to send a baseline prompt and save its result. Use [first-frame animation](workflows/image-to-video.json) or [multimodal reference](workflows/reference-to-video.json) when the shot depends on a specific character or setting.

## Install and run

1. Clone this repository inside your ComfyUI `custom_nodes` directory and install `requirements.txt` in the same Python environment as ComfyUI.
2. Set `BEATAPI_API_KEY` in the environment before starting ComfyUI. Open one of the workflow JSON files and select `seedance-2.5` or `happywan` in the video node.
3. Choose the duration and resolution. Start both comparisons at five seconds, 720p and 16:9. For a 45-second take, select HappyWan. Queueing the graph submits a billable generation.
4. Keep the returned task ID and video URL alongside the prompt. The saver writes the MP4 to your output directory. For creator reference sets, paste one public URL per line in the image, video and audio fields.

## Verify locally

Run `python3 -m unittest discover -s tests -v` to check node registration, graph references and live model limits. To switch to a future model, enter its confirmed ID in `custom_model_override` after reviewing the published input contract.

## HappyWan vs Seedance 2.6

| Model | Evidence on 11 Dec 2026 | Maximum single generation | Reference inputs | API model ID |
| --- | --- | --- | --- | --- |
| [Seedance 2.5](https://beatapi.io/seedance-2.5-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) | Live on BeatAPI | 30 seconds | 30 images + 10 videos + 10 audio files | `seedance-2.5` |
| [HappyWan](https://beatapi.io/happywan-api?utm_source=github&utm_medium=readme&utm_campaign=seedance-2-6-comfyui) | Live on BeatAPI | 45 seconds | 50 images + 10 videos + 10 audio files | `happywan` |
| [Seedance 2.6](https://x.com/renoiseai/status/2131021912281338347) | Renoise partner teaser | 45 seconds claimed | 70 total claimed. Media split unconfirmed. | Awaiting official ID |

Pick an attributed prompt and its Seedance 2.5 baseline clip in the [comparison gallery](https://github.com/BeatAPI/awesome-seedance-2-6-prompts). The teaser supplies no matched 2.6 output for measuring quality.
