
from pathlib import Path
import subprocess
import sys


def main():
    project_root = Path(__file__).resolve().parent.parent
    pipeline_folder = project_root / "pipeline"

    steps = [
        ("DATA INGESTION", pipeline_folder / "ingest.py"),
        ("WAREHOUSE BUILD", pipeline_folder / "build_warehouse.py"),
    ]

    for step_name, script_path in steps:
        print("\n" + "=" * 50)
        print(f"STARTING: {step_name}")
        print("=" * 50)

        subprocess.run(
            [sys.executable, str(script_path)],
            cwd=project_root,
            check=True
        )

        print(f"\nCOMPLETED: {step_name}")

    print("\n" + "=" * 50)
    print("CIVICPULSE PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 50)


if __name__ == "__main__":
    main()
