import datetime as dt
import importlib.util
import pathlib
import unittest


SCRIPT = pathlib.Path(__file__).parents[1] / "scripts" / "portland_episode_detector.py"
SPEC = importlib.util.spec_from_file_location("portland_episode_detector", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def row(timestamp: str, observed: float, *, qualified: bool = True, index: int = 0):
    return {
        "_timestamp": dt.datetime.fromisoformat(timestamp.replace("Z", "+00:00")),
        "_observed": observed,
        "_source_index": index,
        "predicted_ft_mllw": str(observed - 1),
        "departure_ft": "1",
        "source_quality_code": "v" if qualified else "p",
        "source_quality_flag": "0,0,0,0" if qualified else "0,0,0,1",
        "event_detection_eligible": "true" if qualified else "false",
    }


class DetectorTests(unittest.TestCase):
    def test_threshold_gap_rule_and_duration(self):
        rows = [
            row("2024-01-01T00:00:00Z", 12.1),
            row("2024-01-01T00:06:00Z", 12.2),
            row("2024-01-01T00:18:00Z", 12.3),  # 12-minute hit gap remains one episode
            row("2024-01-01T00:42:00Z", 12.4),  # 24-minute hit gap starts a new episode
        ]
        groups = MODULE.group_threshold_rows(rows, 12, 18 * 60)
        self.assertEqual([len(group) for group in groups], [3, 1])
        episode = MODULE.make_episode(groups[0], 1)
        self.assertEqual(episode["duration_above_12h"], 0.3)
        self.assertEqual(episode["max_inter_hit_gap_minutes"], 12.0)


    def test_qc_and_duplicate_rank(self):
        good = row("2024-01-01T00:00:00Z", 12.0, qualified=True, index=2)
        weaker = row("2024-01-01T00:00:00Z", 11.0, qualified=False, index=1)
        selected = max([good, weaker], key=lambda item: (MODULE.quality_rank(item), -item["_source_index"]))
        self.assertEqual(selected["_observed"], 12.0)
        self.assertEqual(MODULE.quality_rank(selected), 3)


    def test_cluster_72_hour_boundary(self):
        rows = [
            row("2024-01-01T00:00:00Z", 12.1),
            row("2024-01-04T00:06:00Z", 12.2),
            row("2024-01-07T00:12:00Z", 12.3),
        ]
        episodes = [MODULE.make_episode([item], index) for index, item in enumerate(rows, 1)]
        clusters = MODULE.make_clusters(episodes)
        self.assertEqual(len(clusters), 3)  # each next start is more than 72h after prior end


    def test_duration_span_sensitivity(self):
        rows = [row("2024-01-01T00:00:00Z", 12.1), row("2024-01-01T00:06:00Z", 12.2)]
        self.assertEqual(MODULE.duration_hours(rows, 360), 0.2)
        self.assertEqual(MODULE.elapsed_span_hours(rows), 0.1)
