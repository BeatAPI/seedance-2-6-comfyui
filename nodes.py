"""ComfyUI custom nodes for Seedance 2.6 via BeatAPI (seedance-2.5)."""
from __future__ import annotations

from typing import Any, Dict, Tuple

from .beatapi_client import (
    DEFAULT_MODEL,
    extract_media_url,
    resolve_model,
    submit_and_poll,
    tensor_to_png_bytes,
    upload_png_bytes,
)

MODELS = ["seedance-2.5", "happywan"]
# 480p is for live seedance-2.5 / happywan drafts; Seedance 2.6 starts at 720p (720p/1080p/4K).
RESOLUTIONS = ["480p","720p","1080p","4K"]
ASPECT_RATIOS = ["adaptive","21:9","16:9","4:3","1:1","3:4","9:16"]


class BeatAPISeedance26VideoNode:
    """Generate baseline video on BeatAPI (text, first/last frame, or multimodal references)."""

    CATEGORY = "BeatAPI/Seedance 2.6"
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("video_url", "task_id")
    FUNCTION = "generate"

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "model": (MODELS, {"default": DEFAULT_MODEL}),
                "duration": ("INT", {"default": 5, "min": 4, "max": 45, "step": 1}),
                "resolution": (RESOLUTIONS, {"default": "720p"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "16:9"}),
            },
            "optional": {
                "custom_model_override": ("STRING", {"default": ""}),
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "reference_image_urls": ("STRING", {"default": "", "multiline": True}),
                "reference_video_url": ("STRING", {"default": "", "multiline": True}),
                "reference_audio_url": ("STRING", {"default": "", "multiline": True}),
                "task_type": (["auto", "reference", "edit", "extend"], {"default": "auto"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "seed": ("INT", {"default": -1, "min": -1, "max": 2147483647}),
                "poll_timeout": ("INT", {"default": 600, "min": 30, "max": 1800}),
            },
        }

    def generate(
        self,
        prompt: str,
        model: str,
        duration: int,
        resolution: str,
        aspect_ratio: str,
        api_key: str = "",
        custom_model_override: str = "",
        first_frame: Any = None,
        last_frame: Any = None,
        reference_image_urls: str = "",
        reference_video_url: str = "",
        reference_audio_url: str = "",
        task_type: str = "auto",
        generate_audio: bool = True,
        seed: int = -1,
        poll_timeout: int = 600,
    ) -> Tuple[str, str]:
        chosen_model = resolve_model(custom_model_override or model)
        if chosen_model == "seedance-2.5" and duration > 30:
            raise ValueError("Seedance 2.5 supports up to 30 seconds")
        if chosen_model == "happywan" and resolution == "4K":
            raise ValueError("HappyWan supports up to 1080p")
        payload: Dict[str, Any] = {
            "model": chosen_model,
            "prompt": prompt,
            "duration": int(duration),
            "resolution": resolution,
        }
        payload["generate_audio"] = bool(generate_audio)
        if seed >= 0:
            payload["seed"] = int(seed)

        images = reference_image_urls.split()
        videos = reference_video_url.split()
        audios = reference_audio_url.split()
        if any(not url.startswith("https://") for url in images + videos + audios):
            raise ValueError("References must be public HTTPS URLs")
        if images or videos or audios or task_type == "reference":
            if last_frame is not None:
                raise ValueError("Use the last frame only in keyframe mode")
            image_limit = 30 if chosen_model == "seedance-2.5" else 50
            if len(images) + int(first_frame is not None) > image_limit or len(videos) > 10 or len(audios) > 10:
                raise ValueError("Reference count exceeds the live model limit")
            if chosen_model == "happywan" and audios and not (images or videos or first_frame is not None):
                raise ValueError("HappyWan audio references need an image or video")
            if first_frame is not None:
                images.insert(0, upload_png_bytes(tensor_to_png_bytes(first_frame), api_key))
            if not (images or videos or audios):
                raise ValueError("Provide at least one reference")
            for field, urls in (("reference_images", images), ("reference_videos", videos), ("reference_audios", audios)):
                if urls:
                    payload[field] = urls
            if task_type != "auto":
                payload["task_type"] = task_type
            payload["aspect_ratio"] = aspect_ratio
        elif first_frame is not None:
            imgs = [upload_png_bytes(tensor_to_png_bytes(first_frame), api_key)]
            if last_frame is not None:
                imgs.append(upload_png_bytes(tensor_to_png_bytes(last_frame), api_key))
            payload["images"] = imgs
            payload["aspect_ratio"] = aspect_ratio
        else:
            payload["aspect_ratio"] = aspect_ratio

        if task_type in ("edit", "extend"):
            if not reference_video_url.strip():
                raise ValueError("A source video URL is required for edit or extend")
            payload["aspect_ratio"] = "adaptive"
            if task_type == "edit":
                payload.pop("duration", None)
        task = submit_and_poll(payload, api_key=api_key, poll_timeout=poll_timeout)
        return (extract_media_url(task), str(task["id"]))


class BeatAPISeedance26VideoSaver:
    """Download a BeatAPI generated video_url to disk (zero extra dependencies)."""

    CATEGORY = "BeatAPI/Seedance 2.6"
    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("file_path", "bytes_written")
    FUNCTION = "save_video"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "video_url": ("STRING", {"forceInput": True}),
                "filename_prefix": ("STRING", {"default": "beatapi_seedance_26"}),
                "output_dir": ("STRING", {"default": "output"}),
            },
            "optional": {
                "timeout_seconds": ("INT", {"default": 120, "min": 15, "max": 600}),
            },
        }

    def save_video(
        self,
        video_url: str,
        filename_prefix: str = "beatapi_seedance_26",
        output_dir: str = "output",
        timeout_seconds: int = 120,
    ) -> Tuple[str, int]:
        import pathlib
        import time
        import urllib.request

        safe_prefix = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in filename_prefix).strip("_") or "beatapi_video"
        dest_dir = pathlib.Path(output_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{safe_prefix}_{int(time.time())}.mp4"
        req = urllib.request.Request(video_url, headers={"User-Agent": "beatapi-comfyui/1.1.0"})
        with urllib.request.urlopen(req, timeout=int(timeout_seconds)) as resp:
            data = resp.read()
        dest.write_bytes(data)
        return (str(dest.resolve()), len(data))


NODE_CLASS_MAPPINGS = {
    "BeatAPISeedance26VideoNode": BeatAPISeedance26VideoNode,
    "BeatAPISeedance26VideoSaver": BeatAPISeedance26VideoSaver,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "BeatAPISeedance26VideoNode": "BeatAPI Seedance 2.6 Video (live baselines)",
    "BeatAPISeedance26VideoSaver": "BeatAPI Seedance 2.6 Save Video (MP4)",
}
