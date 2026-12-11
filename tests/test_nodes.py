import importlib.util
import pathlib
import sys
import types
import unittest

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
    def test_node_registration(self):
        self.assertGreaterEqual(len(mod_nodes.NODE_CLASS_MAPPINGS), 2)
        for name, cls in mod_nodes.NODE_CLASS_MAPPINGS.items():
            inputs = cls.INPUT_TYPES()
            self.assertIn("required", inputs)
            self.assertTrue(inputs["required"])
            self.assertIn(name, mod_nodes.NODE_DISPLAY_NAME_MAPPINGS)

    def test_happywan_reference_limit_and_seedance_duration(self):
        from unittest.mock import patch
        node = mod_nodes.BeatAPISeedance26VideoNode()
        urls = ["https://example.org/%d" % i for i in range(50)]
        with patch.object(mod_nodes, "submit_and_poll", return_value={"id": "fixture", "output": {"url": "https://example.org/out.mp4"}}) as submit:
            node.generate("Tracking shot", "happywan", 45, "720p", "16:9",
                          reference_image_urls="\n".join(urls),
                          reference_video_url="\n".join(urls[:10]),
                          reference_audio_url="\n".join(urls[:10]))
            sent = submit.call_args.args[0]
            self.assertEqual(sum(len(sent[k]) for k in ("reference_images","reference_videos","reference_audios")), 70)
            self.assertEqual(sent["model"], "happywan")
            with self.assertRaises(ValueError):
                node.generate("Tracking shot", "seedance-2.5", 45, "720p", "16:9")
            submit.assert_called_once()

    def test_extract_media_url(self):
        self.assertEqual(
            mod_client.extract_media_url({"id": "t1", "output": {"url": "https://cdn.beatapi.io/out.mp4"}}),
            "https://cdn.beatapi.io/out.mp4",
        )

    def test_workflows_reference_registered_nodes(self):
        import json

        wf_dir = ROOT / "workflows"
        files = sorted(wf_dir.glob("*.json"))
        self.assertGreaterEqual(len(files), 2)
        registered = set(mod_nodes.NODE_CLASS_MAPPINGS.keys())
        for wf_file in files:
            data = json.loads(wf_file.read_text(encoding="utf-8"))
            node_types = {n.get("type") for n in data.get("nodes", [])}
            self.assertTrue(
                node_types & registered,
                f"{wf_file.name} does not reference any registered node from {registered}",
            )


if __name__ == "__main__":
    unittest.main()
