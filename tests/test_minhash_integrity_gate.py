"""Research integrity must detect near cross-split leakage and incomplete scans."""

from cyberlite.data.integrity import verify_dataset


def verify(built, **kwargs):
    return verify_dataset(
        train_file=built["paths"]["train"],
        validation_file=built["paths"]["validation"],
        test_file=built["paths"]["test"],
        manifest_file=built["manifest"],
        expected_version=built["version"],
        expected_split_counts=built["manifest_data"]["split_counts"],
        profile="research",
        require_contamination_screen=False,
        base_dir=built["root"].parent,
        **kwargs,
    )


def test_research_gate_detects_minhash_cross_split(dataset_builder) -> None:
    original = " ".join(f"word{i}" for i in range(100))
    altered = " ".join(f"changed{i}" if i < 5 else f"word{i}" for i in range(100))
    built = dataset_builder(
        splits={
            "train": [
                {
                    "id": "a",
                    "source": "unit",
                    "license": "Synthetic",
                    "prompt": "Question",
                    "response": original,
                }
            ],
            "validation": [],
            "test": [
                {
                    "id": "b",
                    "source": "unit",
                    "license": "Synthetic",
                    "prompt": "Question",
                    "response": altered,
                }
            ],
        }
    )
    report = verify(built)
    assert any(issue.check == "minhash_cross_split_leakage" for issue in report.errors)
    assert report.minhash_cross_split["checked"] is True


def test_research_gate_fails_if_candidate_cap_is_hit(dataset_builder) -> None:
    text = "identical illustrative security content " * 20
    built = dataset_builder(
        splits={
            "train": [
                {
                    "id": "a",
                    "source": "unit",
                    "license": "Synthetic",
                    "prompt": "q",
                    "response": text,
                }
            ],
            "validation": [],
            "test": [
                {
                    "id": "b",
                    "source": "unit",
                    "license": "Synthetic",
                    "prompt": "q",
                    "response": text,
                }
            ],
        }
    )
    report = verify(built, minhash_max_pairs=1)
    assert any(issue.check == "minhash_screen_incomplete" for issue in report.errors)
    assert report.minhash_cross_split["checked"] is False
