"""
GemmaDev-Sentinel Submission Validator and Packager.
Verifies compliance with Google DeepMind's swegemma and adk-submission contract,
then packages a clean submission.zip ready for Kaggle.
"""

import os
import re
import zipfile
from pathlib import Path
import yaml

# Root directory of the repository (parent of scripts/)
ROOT_DIR = Path(__file__).resolve().parent.parent
SUBMISSION_ZIP = ROOT_DIR / "submission.zip"

ALLOWED_MODELS = {
    "gemma-4-31b-it-qat-w4a16-ct",
    "gemma-4-12b-it-qat-w4a16-ct",
    "gemma-4-e4b-it-qat-w4a16-ct",
    "gemma-4-e2b-it-qat-w4a16-ct",
}

ALLOWED_EXTENSIONS = {
    ".yaml", ".yml", ".md", ".txt", ".py", ".json", ".safetensors"
}

# Custom YAML Loader to safely check !include directives
class IncludeCheckLoader(yaml.SafeLoader):
    pass

def include_constructor(loader, node):
    val = loader.construct_scalar(node)
    return {"__include__": val}

IncludeCheckLoader.add_constructor("!include", include_constructor)


def check_yaml_file(filepath: Path, base_dir: Path):
    """Checks YAML syntax and resolves all !include paths."""
    print(f"  [CHECK] Checking YAML: {filepath.relative_to(base_dir)}")
    content = filepath.read_text(encoding="utf-8")
    parsed = yaml.load(content, Loader=IncludeCheckLoader)

    # Check includes recursively
    def verify_includes(obj):
        if isinstance(obj, dict):
            if "__include__" in obj:
                inc_target = (filepath.parent / obj["__include__"]).resolve()
                if not inc_target.exists():
                    raise FileNotFoundError(
                        f"Broken !include in {filepath.name}: '{obj['__include__']}' not found at {inc_target}"
                    )
                print(f"    -> Resolved !include: {inc_target.relative_to(base_dir)}")
            for v in obj.values():
                verify_includes(v)
        elif isinstance(obj, list):
            for item in obj:
                verify_includes(item)

    verify_includes(parsed)
    return parsed


def validate_agent():
    print("=" * 60)
    print("GemmaDev-Sentinel Pre-Flight Submission Verification")
    print("=" * 60)

    agent_yaml = ROOT_DIR / "agent.yaml"
    if not agent_yaml.exists():
        raise FileNotFoundError(f"Missing required root 'agent.yaml' at {agent_yaml}!")

    # Verify root agent config
    agent_data = check_yaml_file(agent_yaml, ROOT_DIR)
    
    # Verify declared model
    model_name = agent_data.get("model", "")
    # Strip any provider prefixes
    clean_model = model_name.split("/")[-1]
    if clean_model not in ALLOWED_MODELS:
        raise ValueError(
            f"Invalid model '{model_name}'. Must be one of: {ALLOWED_MODELS}"
        )
    print(f"  [OK] Model '{clean_model}' is permitted by Kaggle rules.")

    # Verify sub-agents if referenced
    sub_agents_dir = ROOT_DIR / "sub_agents"
    if sub_agents_dir.exists():
        for sa in sub_agents_dir.glob("*.yaml"):
            sa_data = check_yaml_file(sa, ROOT_DIR)
            sa_model = sa_data.get("model", "").split("/")[-1]
            if sa_model and sa_model != clean_model:
                raise ValueError(
                    f"Single-Model Rule Violation: Sub-agent {sa.name} uses '{sa_model}', "
                    f"but root agent uses '{clean_model}'. All agents must share the same base model!"
                )

    print("  [OK] All YAML configs and !include dependencies verified successfully!")


def package_submission():
    print("\n" + "=" * 60)
    print("Packaging submission.zip")
    print("=" * 60)

    # Files and folders to package
    package_manifest = [
        "agent.yaml",
        "eval_config.yaml",
        "configs",
        "prompts",
        "sub_agents",
        "adapters",
        "skills",
    ]

    total_size = 0
    file_count = 0

    with zipfile.ZipFile(SUBMISSION_ZIP, "w", zipfile.ZIP_DEFLATED) as zipf:
        for item_name in package_manifest:
            item_path = ROOT_DIR / item_name
            if not item_path.exists():
                continue

            if item_path.is_file():
                ext = item_path.suffix.lower()
                if ext not in ALLOWED_EXTENSIONS:
                    print(f"  [SKIP] Disallowed extension: {item_name}")
                    continue
                zipf.write(item_path, arcname=item_name)
                total_size += item_path.stat().st_size
                file_count += 1
                print(f"  [ADD] {item_name}")

            elif item_path.is_dir():
                for root, _, files in os.walk(item_path):
                    for file in files:
                        fp = Path(root) / file
                        rel_path = fp.relative_to(ROOT_DIR)
                        ext = fp.suffix.lower()
                        if ext not in ALLOWED_EXTENSIONS:
                            print(f"  [SKIP] Disallowed file: {rel_path}")
                            continue
                        zipf.write(fp, arcname=str(rel_path).replace("\\", "/"))
                        total_size += fp.stat().st_size
                        file_count += 1
                        print(f"  [ADD] {rel_path}")

    # Check 3 GiB limit
    max_size = 3 * 1024 * 1024 * 1024
    print("\n" + "-" * 60)
    print(f"Total Uncompressed Size: {total_size / (1024*1024):.2f} MB / 3072 MB")
    print(f"Total Files Packaged:    {file_count}")
    print(f"Created Archive:         {SUBMISSION_ZIP}")
    print("-" * 60)

    if total_size > max_size:
        raise ValueError(f"Submission exceeds 3 GiB limit ({total_size} bytes)!")

    print("[SUCCESS] submission.zip is fully compliant and ready for Kaggle upload")


if __name__ == "__main__":
    validate_agent()
    package_submission()
