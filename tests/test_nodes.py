import importlib.util
import json
import pathlib
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
pkg = types.ModuleType("beatapi_pkg")
pkg.__path__ = [str(ROOT)]
sys.modules["beatapi_pkg"] = pkg

spec_client = importlib.util.spec_from_file_location("beatapi_pkg.beatapi_client", ROOT / "beatapi_client.py")
mod_client = importlib.util.module_from_spec(spec_client)
sys.modules["beatapi_pkg.beatapi_client"] = mod_client
spec_client.loader.exec_module(mod_client)

spec_nodes = importlib.util.spec_from_file_location("beatapi_pkg.nodes", ROOT / "nodes.py")
mod_nodes = importlib.util.module_from_spec(spec_nodes)
sys.modules["beatapi_pkg.nodes"] = mod_nodes
spec_nodes.loader.exec_module(mod_nodes)


class TestNodes(unittest.TestCase):
    def test_node_registration_and_live_defaults(self):
        self.assertGreaterEqual(len(mod_nodes.NODE_CLASS_MAPPINGS), 2)
        self.assertEqual(mod_client.DEFAULT_MODEL, "seedance-2.6")
        self.assertIn("seedance-2.6", mod_nodes.MODELS)
        self.assertIn("seedance-2.6-flash", mod_nodes.MODELS)
        for name, cls in mod_nodes.NODE_CLASS_MAPPINGS.items():
            inputs = cls.INPUT_TYPES()
            self.assertIn("required", inputs)
            self.assertTrue(inputs["required"])
            self.assertIn(name, mod_nodes.NODE_DISPLAY_NAME_MAPPINGS)

    def test_seedance_26_and_flash_live_payloads_and_guards(self):
        node = mod_nodes.BeatAPISeedance26VideoNode()
        with patch.object(
            mod_nodes,
            "submit_and_poll",
            return_value={"id": "task_26_live", "output": {"url": "https://cdn.beatapi.io/out26.mp4"}},
        ) as submit:
            # 1. Seedance 2.6 Flagship 4K with 50 refs
            imgs = [f"https://example.org/img/{i}.png" for i in range(30)]
            vids = [f"https://example.org/vid/{i}.mp4" for i in range(10)]
            auds = [f"https://example.org/aud/{i}.mp3" for i in range(10)]
            url, tid = node.generate(
                "Neon alley fight",
                "seedance-2.6",
                8,
                "4K",
                "16:9",
                reference_image_urls="\n".join(imgs),
                reference_video_url="\n".join(vids),
                reference_audio_url="\n".join(auds),
                task_type="reference",
                seed=123,
            )
            self.assertEqual(url, "https://cdn.beatapi.io/out26.mp4")
            self.assertEqual(tid, "task_26_live")
            sent = submit.call_args.args[0]
            self.assertEqual(sent["model"], "seedance-2.6")
            self.assertEqual(sent["resolution"], "4K")
            self.assertEqual(sent["task_type"], "reference")
            self.assertEqual(len(sent["reference_images"]), 30)

            # 2. Seedance 2.6 Flash edit omits duration and forces adaptive aspect_ratio
            node.generate(
                "Swap umbrella color",
                "seedance-2.6-flash",
                8,
                "1080p",
                "16:9",
                reference_video_url="https://example.org/in.mp4",
                task_type="edit",
            )
            sent_edit = submit.call_args.args[0]
            self.assertEqual(sent_edit["model"], "seedance-2.6-flash")
            self.assertEqual(sent_edit["task_type"], "edit")
            self.assertEqual(sent_edit["aspect_ratio"], "adaptive")
            self.assertNotIn("duration", sent_edit)

            # 3. Reject 480p on 2.6 and 2.6-flash
            for m in ("seedance-2.6", "seedance-2.6-flash"):
                with self.assertRaises(ValueError):
                    node.generate("Test", m, 5, "480p", "16:9")

            # 4. Reject 4K and >10 ref images on 2.6-flash
            with self.assertRaises(ValueError):
                node.generate("Test", "seedance-2.6-flash", 5, "4K", "16:9")
            with self.assertRaises(ValueError):
                node.generate(
                    "Test",
                    "seedance-2.6-flash",
                    5,
                    "720p",
                    "16:9",
                    reference_image_urls="\n".join(f"https://example.org/{i}.png" for i in range(11)),
                )

    def test_happywan_reference_limit_and_seedance_duration(self):
        node = mod_nodes.BeatAPISeedance26VideoNode()
        urls = [f"https://example.org/{i}" for i in range(50)]
        with patch.object(
            mod_nodes,
            "submit_and_poll",
            return_value={"id": "fixture", "output": {"url": "https://example.org/out.mp4"}},
        ) as submit:
            node.generate(
                "Tracking shot",
                "happywan",
                45,
                "720p",
                "16:9",
                reference_image_urls="\n".join(urls),
                reference_video_url="\n".join(urls[:10]),
                reference_audio_url="\n".join(urls[:10]),
            )
            sent = submit.call_args.args[0]
            self.assertEqual(sum(len(sent[k]) for k in ("reference_images", "reference_videos", "reference_audios")), 70)
            self.assertEqual(sent["model"], "happywan")
            with self.assertRaises(ValueError):
                node.generate("Tracking shot", "seedance-2.5", 45, "720p", "16:9")
            submit.assert_called_once()

    def test_submit_and_poll_endpoints(self):
        def _resp(obj):
            m = MagicMock()
            m.__enter__.return_value.read.return_value = json.dumps(obj).encode("utf-8")
            return m

        with patch.object(
            mod_client.urllib.request,
            "urlopen",
            side_effect=[
                _resp({"data": {"id": "task_999", "status": "queued", "poll_after_seconds": 4}}),
                _resp({"data": {"id": "task_999", "status": "succeeded", "output": {"url": "https://cdn.beatapi.io/999.mp4"}}}),
            ],
        ) as mocked_open, patch.object(mod_client.time, "sleep"):
            result = mod_client.submit_and_poll({"model": "seedance-2.6", "prompt": "hi"}, api_key="sk-test")
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(mocked_open.call_args_list[0].args[0].full_url, "https://api.beatapi.io/v1/videos/tasks")
        self.assertEqual(mocked_open.call_args_list[1].args[0].full_url, "https://api.beatapi.io/v1/tasks/task_999")

    def test_extract_media_url(self):
        self.assertEqual(
            mod_client.extract_media_url({"id": "t1", "output": {"url": "https://cdn.beatapi.io/out.mp4"}}),
            "https://cdn.beatapi.io/out.mp4",
        )

    def test_workflows_reference_registered_nodes_and_live_26(self):
        wf_dir = ROOT / "workflows"
        files = sorted(wf_dir.glob("*.json"))
        self.assertGreaterEqual(len(files), 3)
        registered = set(mod_nodes.NODE_CLASS_MAPPINGS.keys())
        for wf_file in files:
            data = json.loads(wf_file.read_text(encoding="utf-8"))
            node_types = {n.get("type") for n in data.get("nodes", [])}
            self.assertTrue(
                node_types & registered,
                f"{wf_file.name} does not reference any registered node from {registered}",
            )
            self.assertEqual(data.get("extra", {}).get("model"), "seedance-2.6")


if __name__ == "__main__":
    unittest.main()
