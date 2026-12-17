"""
ComfyUI-APIMODELS — Unified Zero-VRAM ComfyUI Custom Node Suite for APIMODELS (https://apimodels.app).

One API key (and shared OAuth credentials at ~/.apimodels/credentials.json from `npx -y apimodels-mcp login`)
connects local or cloud ComfyUI canvases to 195+ commercial video & image endpoints with $0.00 failed-task billing:

  1. APIMODELSUnifiedVideoNode     — Switch across Kling 4.5 ($0.04165/s 480p promo), PixVerse V7 (3–60s 2K),
                                     HappyWan (2–45s), Seedance 2.5 / Flash, MiniMax H3 Lite ($0.01/s), and
                                     Wan 3.0 Spicy with optional automatic CONTENT_MODERATION fallback!
  2. APIMODELSKling45DraftUpgrade  — Promote any winning 14-day Kling 4.5 480p draft taskId to frame-locked 1080p.
  3. APIMODELSPixVerseV7MultiRef   — 3–60s native 2K PixVerse V7 with 0.1s [0.0s] timestamps & up to 4 IMAGE tensors / 9 URLs.
  4. APIMODELSKeyframeImageNode    — Generate 1K–8K keyframes via Nano Banana 3 (native RGBA) or Seedream 5.0 Pro Spicy
                                     and return a ready-to-wire ComfyUI IMAGE tensor + hosted HTTPS URL.

Docs: https://apimodels.app/docs
Free $0.20 Signup Credit: https://apimodels.app/access/kling-4-5-free
"""

from __future__ import annotations

import base64
import io
import json
import os
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

VIDEO_ENDPOINT = "https://api.apimodels.app/v1/video/generations"
IMAGE_ENDPOINT = "https://api.apimodels.app/v1/images/generations"

VIDEO_MODELS = [
    "kling-4.5",
    "kling-4.5-preview",
    "pixverse-v7",
    "happywan",
    "happywan-prime",
    "seedance-2.5",
    "seedance-2.5-flash",
    "wan-3.0-spicy",
    "wan-2.2-i2v-spicy",
    "minimax-h3-lite",
    "veo-3.1-lite",
]

IMAGE_MODELS = [
    "nano-banana-3",
    "seedream-5.0-pro-spicy",
    "seedream-5.5",
    "kling-image-4.0",
    "gpt-image-2.6-flare",
    "z-image-spicy",
]

VIDEO_RESOLUTIONS = ["480p", "720p", "768p", "1080p", "2k"]
ASPECT_RATIOS = ["16:9", "9:16", "21:9", "4:3", "1:1", "3:4", "adaptive"]


def resolve_api_key(api_key: str = "") -> str:
    key = (api_key or "").strip() or os.environ.get("APIMODELS_API_KEY", "").strip()
    if not key:
        cred_path = Path.home() / ".apimodels" / "credentials.json"
        if cred_path.is_file():
            try:
                data = json.loads(cred_path.read_text(encoding="utf-8"))
                key = str(data.get("apiKey") or data.get("api_key") or "").strip()
            except Exception:
                pass
    if not key:
        raise ValueError(
            "Missing APIMODELS API key. Set APIMODELS_API_KEY, run `npx -y apimodels-mcp login`, "
            "or claim $0.20 free credit at https://apimodels.app/access/kling-4-5-free"
        )
    return key


def _output_dir() -> Path:
    try:
        import folder_paths  # type: ignore

        return Path(folder_paths.get_output_directory())
    except Exception:
        out = Path(tempfile.gettempdir()) / "comfyui_apimodels_outputs"
        out.mkdir(parents=True, exist_ok=True)
        return out


def _tensor_to_data_uri(image_tensor: Any) -> str:
    import numpy as np
    from PIL import Image

    if image_tensor is None:
        return ""
    arr = image_tensor.detach().cpu().numpy() if hasattr(image_tensor, "detach") else image_tensor
    if arr.ndim == 4:
        arr = arr[0]
    frame = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    pil = Image.fromarray(frame)
    buf = io.BytesIO()
    pil.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _bytes_to_tensor(raw_bytes: bytes) -> Any:
    import numpy as np
    import torch
    from PIL import Image

    pil = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    arr = np.asarray(pil, dtype=np.float32) / 255.0
    return torch.from_numpy(arr)[None, ...]


def _http_json(method: str, url: str, key: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": "ComfyUI-APIMODELS/1.0 (+https://github.com/apimodels/ComfyUI-APIMODELS)",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"APIMODELS HTTP {exc.code}: {detail}") from exc


def _poll_task(
    endpoint: str,
    task_id: str,
    key: str,
    poll_interval_sec: int = 5,
    timeout_sec: int = 900,
) -> Dict[str, Any]:
    deadline = time.time() + timeout_sec
    poll_url = f"{endpoint}?task_id={task_id}"
    while time.time() < deadline:
        res = _http_json("GET", poll_url, key)
        info = res.get("data") or res
        state = str(info.get("state") or info.get("status") or "").lower()
        if state in ("completed", "succeeded", "success"):
            return info
        if state in ("failed", "error", "cancelled"):
            return info
        time.sleep(max(2, poll_interval_sec))
    raise TimeoutError(f"Task {task_id} did not finish within {timeout_sec}s.")


def _download_media(url: str, prefix: str, ext: str) -> str:
    out_path = _output_dir() / f"{prefix}_{int(time.time())}.{ext}"
    req = urllib.request.Request(url, headers={"User-Agent": "ComfyUI-APIMODELS/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        out_path.write_bytes(resp.read())
    return str(out_path)


class APIMODELSUnifiedVideoNode:
    """
    All-in-one video generator across Kling 4.5, PixVerse V7, HappyWan, Seedance 2.5,
    MiniMax H3 Lite, and Wan 3.0 Spicy, with optional automatic fallback to `wan-3.0-spicy`
    whenever a strict commercial model refuses a prompt with CONTENT_MODERATION ($0.00 billed).
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (VIDEO_MODELS, {"default": "kling-4.5"}),
                "prompt": ("STRING", {"multiline": True, "default": "2D Japanese anime sakuga: neon rain rooftop, silver-haired swordsman drawing a katana with crisp metallic ring and thunder in stereo."}),
                "resolution": (VIDEO_RESOLUTIONS, {"default": "480p"}),
                "duration": ("INT", {"default": 5, "min": 2, "max": 60, "step": 1}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "16:9"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "auto_fallback_to_wan_spicy": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "first_frame_url": ("STRING", {"default": ""}),
                "last_frame_url": ("STRING", {"default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("mp4_path", "video_url", "task_id", "settled_model")
    FUNCTION = "generate"
    CATEGORY = "APIMODELS (Video & Spicy)"

    def generate(
        self,
        model: str,
        prompt: str,
        resolution: str,
        duration: int,
        aspect_ratio: str,
        generate_audio: bool,
        auto_fallback_to_wan_spicy: bool,
        first_frame: Any = None,
        last_frame: Any = None,
        first_frame_url: str = "",
        last_frame_url: str = "",
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str, str]:
        key = resolve_api_key(api_key)
        ff = first_frame_url.strip() or (_tensor_to_data_uri(first_frame) if first_frame is not None else "")
        lf = last_frame_url.strip() or (_tensor_to_data_uri(last_frame) if last_frame is not None else "")

        def _build_body(target_model: str) -> Dict[str, Any]:
            target_res = resolution
            target_dur = duration
            if target_model in ("kling-4.5", "kling-4.5-preview"):
                if target_res not in ("480p", "1080p"):
                    target_res = "480p"
                target_dur = max(3, min(45, target_dur))
            elif target_model == "wan-3.0-spicy":
                if target_res not in ("480p", "720p", "1080p"):
                    target_res = "480p"
                target_dur = max(2, min(30, target_dur))
            body: Dict[str, Any] = {
                "model": target_model,
                "prompt": prompt.strip(),
                "resolution": target_res,
                "duration": target_dur,
                "aspect_ratio": aspect_ratio,
            }
            if target_model not in ("kling-4.5", "kling-4.5-preview"):
                body["generate_audio"] = bool(generate_audio)
            if ff:
                body["first_frame_url"] = ff
            if lf and target_model != "pixverse-v7":
                body["last_frame_url"] = lf
            return body

        used_model = model
        created = _http_json("POST", VIDEO_ENDPOINT, key, _build_body(used_model))
        task_id = str((created.get("data") or created)["taskId"])
        info = _poll_task(VIDEO_ENDPOINT, task_id, key)

        if str(info.get("state")).lower() == "failed":
            fail_code = str(info.get("failCode") or "")
            if auto_fallback_to_wan_spicy and fail_code == "CONTENT_MODERATION" and used_model != "wan-3.0-spicy":
                used_model = "wan-3.0-spicy"
                retry = _http_json("POST", VIDEO_ENDPOINT, key, _build_body(used_model))
                task_id = str((retry.get("data") or retry)["taskId"])
                info = _poll_task(VIDEO_ENDPOINT, task_id, key)

        if str(info.get("state")).lower() != "completed":
            raise RuntimeError(
                f"APIMODELS task {task_id} ({used_model}) failed ($0.00 charged): "
                f"{info.get('failCode') or ''} {info.get('failMsg') or info}"
            )

        urls: List[str] = info.get("resultUrls") or []
        if not urls:
            raise RuntimeError(f"Task {task_id} completed without resultUrls: {info}")
        video_url = urls[0]
        local_path = _download_media(video_url, used_model.replace(".", "_"), "mp4") if download_mp4 else ""
        return (local_path, video_url, task_id, used_model)


class APIMODELSKling45DraftUpgrade:
    """Promote any completed 14-day Kling 4.5 480p draft task_id to frame-locked 1080p."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "draft_task_id": ("STRING", {"default": ""}),
                "enable_upgrade": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("mp4_1080p_path", "video_1080p_url", "upgrade_task_id")
    FUNCTION = "upgrade"
    CATEGORY = "APIMODELS (Video & Spicy)"

    def upgrade(
        self,
        draft_task_id: str,
        enable_upgrade: bool,
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str]:
        if not enable_upgrade or not draft_task_id.strip():
            return ("", "", "")
        key = resolve_api_key(api_key)
        created = _http_json(
            "POST",
            VIDEO_ENDPOINT,
            key,
            {"model": "kling-4.5", "draft_task_id": draft_task_id.strip()},
        )
        task_id = str((created.get("data") or created)["taskId"])
        info = _poll_task(VIDEO_ENDPOINT, task_id, key)
        if str(info.get("state")).lower() != "completed":
            raise RuntimeError(f"Kling 4.5 1080p upgrade {task_id} failed ($0.00 charged): {info.get('failMsg')}")
        video_url = (info.get("resultUrls") or [""])[0]
        local_path = _download_media(video_url, "kling45_1080p", "mp4") if (download_mp4 and video_url) else ""
        return (local_path, video_url, task_id)


class APIMODELSPixVerseV7MultiRef:
    """PixVerse V7 3–60s up to Native 2K with 0.1s [0.0s] cuts and 1–9 @image character/prop references ($0 ref surcharge)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "[0.0s] Wide tracking shot of @image1 walking into a rain-lit ramen bar. [3.2s] Close-up as @image1 lifts @image2 with warm steam and ambient jazz."}),
                "resolution": (["480p", "720p", "1080p", "2k"], {"default": "720p"}),
                "duration": ("INT", {"default": 6, "min": 3, "max": 60, "step": 1}),
                "aspect_ratio": (["16:9", "9:16", "21:9", "4:3", "1:1", "3:4"], {"default": "16:9"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "image1": ("IMAGE",),
                "image2": ("IMAGE",),
                "extra_reference_urls_newline": ("STRING", {"multiline": True, "default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("mp4_path", "video_url", "task_id")
    FUNCTION = "generate_v7"
    CATEGORY = "APIMODELS (Video & Spicy)"

    def generate_v7(
        self,
        prompt: str,
        resolution: str,
        duration: int,
        aspect_ratio: str,
        generate_audio: bool,
        image1: Any = None,
        image2: Any = None,
        extra_reference_urls_newline: str = "",
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str]:
        key = resolve_api_key(api_key)
        refs: List[str] = []
        if image1 is not None:
            refs.append(_tensor_to_data_uri(image1))
        if image2 is not None:
            refs.append(_tensor_to_data_uri(image2))
        for line in (extra_reference_urls_newline or "").splitlines():
            u = line.strip()
            if u:
                refs.append(u)
        if len(refs) > 9:
            raise ValueError("PixVerse V7 accepts at most 9 reference images (@image1..@image9).")

        body: Dict[str, Any] = {
            "model": "pixverse-v7",
            "prompt": prompt.strip(),
            "resolution": resolution,
            "duration": int(duration),
            "aspect_ratio": aspect_ratio,
            "generate_audio": bool(generate_audio),
        }
        if refs:
            body["reference_image_urls"] = refs

        created = _http_json("POST", VIDEO_ENDPOINT, key, body)
        task_id = str((created.get("data") or created)["taskId"])
        info = _poll_task(VIDEO_ENDPOINT, task_id, key)
        if str(info.get("state")).lower() != "completed":
            raise RuntimeError(f"PixVerse V7 task {task_id} failed ($0.00 charged): {info.get('failMsg')}")
        video_url = (info.get("resultUrls") or [""])[0]
        local_path = _download_media(video_url, "pixverse_v7", "mp4") if (download_mp4 and video_url) else ""
        return (local_path, video_url, task_id)


class APIMODELSKeyframeImageNode:
    """Generate 1K–8K keyframes via Nano Banana 3 or Seedream 5.0 Pro Spicy and feed directly into video nodes."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (IMAGE_MODELS, {"default": "nano-banana-3"}),
                "prompt": ("STRING", {"multiline": True, "default": "2D anime character design sheet, silver-haired samurai in dark crimson coat, dramatic rim light, clean linework."}),
                "resolution": (["1K", "2K", "4K"], {"default": "2K"}),
                "aspect_ratio": (["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"], {"default": "16:9"}),
            },
            "optional": {
                "reference_image": ("IMAGE",),
                "api_key": ("STRING", {"default": ""}),
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("image", "image_url", "task_id")
    FUNCTION = "generate_image"
    CATEGORY = "APIMODELS (Image & Keyframes)"

    def generate_image(
        self,
        model: str,
        prompt: str,
        resolution: str,
        aspect_ratio: str,
        reference_image: Any = None,
        api_key: str = "",
    ) -> Tuple[Any, str, str]:
        key = resolve_api_key(api_key)
        body: Dict[str, Any] = {
            "model": model,
            "prompt": prompt.strip(),
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
        }
        if reference_image is not None:
            body["images"] = [_tensor_to_data_uri(reference_image)]

        created = _http_json("POST", IMAGE_ENDPOINT, key, body)
        payload = created.get("data") or created
        if isinstance(payload, dict) and payload.get("taskId"):
            task_id = str(payload["taskId"])
            info = _poll_task(IMAGE_ENDPOINT, task_id, key)
            if str(info.get("state")).lower() != "completed":
                raise RuntimeError(f"Image task {task_id} failed ($0.00 charged): {info.get('failMsg')}")
            image_url = (info.get("resultUrls") or [""])[0]
        else:
            task_id = "sync"
            items = created.get("data") or []
            image_url = items[0].get("url", "") if items else ""

        if not image_url:
            raise RuntimeError(f"Image generation returned no URL: {created}")
        req = urllib.request.Request(image_url, headers={"User-Agent": "ComfyUI-APIMODELS/1.0"})
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read()
        return (_bytes_to_tensor(raw), image_url, task_id)


NODE_CLASS_MAPPINGS = {
    "APIMODELSUnifiedVideoNode": APIMODELSUnifiedVideoNode,
    "APIMODELSKling45DraftUpgrade": APIMODELSKling45DraftUpgrade,
    "APIMODELSPixVerseV7MultiRef": APIMODELSPixVerseV7MultiRef,
    "APIMODELSKeyframeImageNode": APIMODELSKeyframeImageNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "APIMODELSUnifiedVideoNode": "APIMODELS Video Generator (Kling 4.5 / PixVerse V7 / HappyWan / Wan Spicy Fallback)",
    "APIMODELSKling45DraftUpgrade": "APIMODELS Kling 4.5 Draft -> 1080p Upgrade (draft_task_id)",
    "APIMODELSPixVerseV7MultiRef": "APIMODELS PixVerse V7 60s 2K & @image Multi-Ref",
    "APIMODELSKeyframeImageNode": "APIMODELS Keyframe Generator (Nano Banana 3 / Seedream Spicy)",
}
