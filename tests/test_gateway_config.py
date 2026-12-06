"""Guards for infra/litellm/config.yaml, so a bad edit fails CI instead of production."""

from pathlib import Path

import yaml

CONFIG = Path(__file__).resolve().parents[1] / "infra" / "litellm" / "config.yaml"


def load_config() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def test_budget_is_a_positive_number():
    # A string here (for example os.environ/...) makes LiteLLM skip the budget silently.
    settings = load_config()["litellm_settings"]
    budget = settings["max_budget"]
    assert isinstance(budget, int | float) and not isinstance(budget, bool)
    assert budget > 0
    assert settings["budget_duration"]


def test_every_model_has_explicit_costs():
    # Without costs, spend stays at 0 and the budget never triggers.
    for model in load_config()["model_list"]:
        params = model["litellm_params"]
        assert "input_cost_per_token" in params, model["model_name"]
        assert "output_cost_per_token" in params, model["model_name"]


def test_app_aliases_exist_in_gateway():
    from command_center.llm import MODELS

    names = {model["model_name"] for model in load_config()["model_list"]}
    assert set(MODELS) <= names
