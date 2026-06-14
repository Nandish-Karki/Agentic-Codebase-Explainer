"""
Entry point for the Codebase Explainer crew.

CLI:   python -m codebase_explainer.main <path-to-project>
       python -m codebase_explainer.main .      # explain this repo

API:   from codebase_explainer.main import explain_codebase
       result = explain_codebase("/path/to/project")
"""
import os
import sys
import pathlib
from dotenv import load_dotenv

load_dotenv()


def explain_codebase(target_path: str, save_report: bool = True) -> dict:
    """
    Run the full 6-agent crew on a project folder.

    Returns:
        {
          "explanation":  str  — architecture + file map + risks (Markdown)
          "demo_script":  str  — 5-minute demo script (Markdown)
          "report_path":  str | None — path to saved outputs/generated_report.md
        }
    """
    # Import here so load_dotenv() runs before crew.py module-level code
    from codebase_explainer.crew import CodebaseExplainerCrew
    from codebase_explainer.tools.file_tools import set_project_root

    target = str(pathlib.Path(target_path).resolve())
    # Anchor every relative path the tools receive to the target, not the CWD.
    set_project_root(target)
    inputs = {"target_path": target}

    result = CodebaseExplainerCrew().crew().kickoff(inputs=inputs)

    # task order: scan(0) read(1) api(2) dep(3) explain(4) demo(5)
    explanation = result.tasks_output[4].raw
    demo_script  = result.tasks_output[5].raw

    report_path = None
    if save_report:
        out_dir = pathlib.Path(__file__).parent.parent.parent / "outputs"
        out_dir.mkdir(exist_ok=True)
        out_file = out_dir / "generated_report.md"
        report = (
            f"# Codebase Analysis Report\n\n"
            f"**Target:** `{target}`\n\n"
            f"---\n\n{explanation}\n\n---\n\n"
            f"# Demo Script\n\n{demo_script}\n"
        )
        out_file.write_text(report, encoding="utf-8")
        report_path = str(out_file.resolve())

    return {"explanation": explanation, "demo_script": demo_script, "report_path": report_path}


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    print(f"\n{'='*60}")
    print(f"Codebase Explainer — target: {target}")
    print(f"{'='*60}\n")

    result = explain_codebase(target)

    print(f"\n{'='*60}")
    print("EXPLANATION:\n")
    print(result["explanation"])
    print(f"\n{'='*60}")
    if result["report_path"]:
        print(f"Full report saved to: {result['report_path']}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
