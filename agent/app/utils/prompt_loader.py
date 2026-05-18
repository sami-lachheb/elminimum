import yaml
from pathlib import Path

def load_prompts():
    """Load prompts from YAML file."""
    prompts_path = Path(__file__).parent.parent / "core" / "prompts.yaml"
    with open(prompts_path, "r") as f:
        return yaml.safe_load(f)
