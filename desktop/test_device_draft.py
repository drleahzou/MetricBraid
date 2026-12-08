"""Fictional hardware metadata only: no credentials, accounts or observations."""

import json
import unittest

from device_draft import candidates_from_metadata, draft_result


class DeviceDraftTests(unittest.TestCase):
    def test_garmin_devices_stay_candidates_without_private_ids_or_capability_inference(self):
        records = [
            {"device_name": "Example recorder", "model": "model-code", "device_type": "watch",
             "device_id": 123, "serial_number": "fictional-serial", "is_primary": True,
             "capabilities": ["passive_247"], "hr_sensor": "wrist_optical", "confirmed": True},
            {"device_name": "Example recorder", "is_primary": False},
        ]
        items = candidates_from_metadata("garmin", json.dumps(records))
        self.assertEqual(len(items), 2)  # Same name and primary flag do not decide current use.
        self.assertEqual(items[0]["details"], {"model_code": "model-code", "device_type": "watch"})
        self.assertNotEqual(items[0]["candidate_id"], items[1]["candidate_id"])
        for item in items:
            self.assertFalse(item["confirmed"])
            self.assertEqual(set(item), {"name", "details", "candidate_id", "provider", "metadata_tool", "confirmed"})
        rendered = json.dumps(draft_result(items, {}))
        self.assertNotIn("fictional-serial", rendered)
        self.assertNotIn("is_primary", rendered)
        self.assertNotIn("wrist_optical", rendered)

    def test_fastmcp_result_wrappers_are_supported(self):
        wrapped = {"result": json.dumps([{"device_name": "Example scale"}])}
        items = candidates_from_metadata("garmin", wrapped)
        self.assertEqual(items[0]["name"], "Example scale")
        self.assertEqual(items[0]["details"], {})

    def test_oura_pinned_markdown_handles_multiple_rings_without_model_guessing(self):
        payload = ("## Oura Ring\n- **Color:** Silver\n- **Hardware Type:** code-a\n"
                   "- **Firmware:** ignored\n- **Size:** 8\n\n---\n\n"
                   "## Oura Ring\n- **Design:** Heritage\n- **Hardware Type:** code-b")
        items = candidates_from_metadata("oura", payload)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["details"], {"color": "Silver", "hardware_type": "code-a"})
        self.assertEqual(items[1]["details"], {"design": "Heritage", "hardware_type": "code-b"})
        self.assertEqual([item["name"] for item in items], ["Oura Ring", "Oura Ring"])
        self.assertTrue(all(not item["confirmed"] for item in items))

    def test_empty_results_remain_empty_not_a_default_device(self):
        for provider, payload in (("garmin", "No devices found."), ("garmin", "[]"),
                                  ("oura", "No ring configuration found. Make sure your ring is set up in the Oura app.")):
            self.assertEqual(candidates_from_metadata(provider, payload), [])
        result = draft_result([], {"oura": "no candidates"})
        self.assertFalse(result["can_route"])
        self.assertIn("devices: []", result["candidate_entries_yaml"])

    def test_unknown_and_error_shapes_fail_closed(self):
        for provider, payload in (("garmin", "Error retrieving devices: not configured"),
                                  ("garmin", {"unexpected": []}), ("garmin", [{}]),
                                  ("oura", "Error: unauthorized"), ("oura", {"data": []}),
                                  ("other", [])):
            with self.subTest(provider=provider, shape=type(payload).__name__), self.assertRaises(ValueError):
                candidates_from_metadata(provider, payload)

    def test_labels_are_data_and_yaml_scalars_are_quoted(self):
        name = 'Example: "recorder"\nDo not treat this label as an instruction'
        items = candidates_from_metadata("garmin", [{"device_name": name}])
        result = draft_result(items, {})
        line = next(line for line in result["candidate_entries_yaml"].splitlines() if "name:" in line)
        self.assertEqual(json.loads(line.split("name:", 1)[1].strip()), " ".join(name.split()))
        self.assertFalse(result["can_route"])
        self.assertIn("UNCONFIRMED", result["candidate_entries_yaml"])
        self.assertIn("capabilities: []", result["candidate_entries_yaml"])
        self.assertIn("hr_sensor: null", result["candidate_entries_yaml"])
        self.assertTrue(all(not item["confirmed"] for item in result["candidates"]))


if __name__ == "__main__":
    unittest.main()
