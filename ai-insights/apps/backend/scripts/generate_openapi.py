import json
import yaml
from pathlib import Path

# Add the app directory to the path to allow imports
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.main import app

def generate_openapi_schema():
    """
    Generates the OpenAPI schema and saves it to the shared packages directory.
    """
    schema = app.openapi()

    # The target directory is two levels up from `apps/backend/scripts`
    output_path = Path(__file__).resolve().parents[3] / "packages" / "shared" / "schemas" / "openapi.yaml"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as f:
        # Dump as YAML for better readability
        yaml.dump(schema, f, sort_keys=False)

    print(f"✅ OpenAPI schema generated at {output_path}")

if __name__ == "__main__":
    generate_openapi_schema()
