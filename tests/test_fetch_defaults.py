from basin_ledger.core.fetch import DEFAULT_DATASET, default_split, gym_filename


def test_default_gym_is_wildchat_not_ultrachat():
    assert DEFAULT_DATASET == "allenai/WildChat-4.8M"
    assert default_split(DEFAULT_DATASET) == "train"
    assert default_split("HuggingFaceH4/ultrachat_200k") == "train_sft"
    assert gym_filename(DEFAULT_DATASET, 200) == "wildchat-4-8m.200.gym.jsonl"
