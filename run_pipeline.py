
from pathlib import Path
import subprocess
import sys


def main():
    project_root = Path(__file__).resolve().parent
    pipeline_folder = project_root / "pipeline"

    print("\n========== CIVICPULSE PIPELINE ==========\n")

    steps = [
        ("DATA INGESTION", pipeline_folder / "ingest.py"),
        ("WAREHOUSE BUILD", pipeline_folder / "build_warehouse.py"),
    ]

    for step_name, script_path in steps:
        print(f"\n========== {step_name} ==========\n")

        subprocess.run(
            [sys.executable, str(script_path)],
            cwd=project_root,
            check=True
        )

    print("\n========== PIPELINE COMPLETED SUCCESSFULLY ==========\n")


if __name__ == "__main__":
    main()
