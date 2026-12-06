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


def test_claude_models_use_bedrock_inference_profiles():
    # Bedrock rejects a bare model ID with a 400; it needs a global./us./eu. prefix.
    for model in load_config()["model_list"]:
        if not model["model_name"].startswith("claude-"):
            continue
        params = model["litellm_params"]
        provider, _, model_id = params["model"].partition("/")
        assert provider == "bedrock", model["model_name"]
        assert model_id.split(".")[0] in {"global", "us", "eu", "jp", "au"}, model["model_name"]
        assert params["api_key"] == "os.environ/AWS_BEARER_TOKEN_BEDROCK"


def test_default_model_is_cheapest_claude():
    from command_center.llm import DEFAULT_MODEL

    def price(model):
        params = model["litellm_params"]
        return params["input_cost_per_token"] + params["output_cost_per_token"]

    claude = [m for m in load_config()["model_list"] if m["model_name"].startswith("claude-")]
    assert DEFAULT_MODEL == min(claude, key=price)["model_name"]
