#!/usr/bin/env python3
"""One-command render workflow for semantic-html-visualizer.

The wrapper resolves or recommends a visual profile, renders HTML, optionally
creates profile previews, runs profile validation, content-preservation audit,
HTML validation, QA, optional asset inlining, and optional deployment.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import traceback
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
PROFILE_INDEX = SKILL_ROOT / "references" / "profile-index.json"
sys.path.insert(0, str(SCRIPT_DIR))

import audit_content_preservation  # noqa: E402
import generate_profile_previews  # noqa: E402
import inline_assets  # noqa: E402
import qa_html  # noqa: E402
import recommend_profiles  # noqa: E402
import scaffold_html  # noqa: E402
import validate_html  # noqa: E402
import validate_profile_index  # noqa: E402


def read_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"invalid JSON in {path}: {exc}") from exc


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def profile_identifier(profile: dict[str, Any], fallback: str = "") -> str:
    return str(profile.get("id") or profile.get("slug") or fallback)


def choose_profile(manifest: dict[str, Any], requested: str | None, top: int) -> tuple[str, dict[str, Any], str]:
    index = read_json(PROFILE_INDEX)
    recommendation = recommend_profiles.recommend(manifest, index, top=max(top, 1))
    if requested and requested != "auto":
        resolved = scaffold_html.resolve_profile(requested, manifest)
        return profile_identifier(resolved, requested), recommendation, "cli"
    if manifest.get("profile"):
        resolved = scaffold_html.resolve_profile(str(manifest["profile"]), manifest)
        return profile_identifier(resolved, str(manifest["profile"])), recommendation, "manifest"
    candidates = recommendation.get("candidates", [])
    if candidates:
        profile = str(candidates[0].get("profile") or candidates[0].get("id") or candidates[0].get("slug"))
        return profile, recommendation, "recommendation"
    return "editorial-warm", recommendation, "fallback"


def make_previews(manifest_path: Path, preview_dir: Path, top: int, max_sections: int, max_blocks: int) -> dict[str, Any]:
    return generate_profile_previews.generate(
        manifest_path,
        preview_dir,
        PROFILE_INDEX,
        top=top,
        max_sections=max_sections,
        max_blocks=max_blocks,
    )


def collect_messages(*reports: dict[str, Any] | None, fail_on_warnings: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for report in reports:
        if not report:
            continue
        for item in report.get("errors", []) or []:
            errors.append(str(item))
        for item in report.get("warnings", []) or []:
            warnings.append(str(item))
        basic = report.get("basic") if isinstance(report.get("basic"), dict) else None
        if basic:
            for item in basic.get("errors", []) or []:
                errors.append(str(item))
            for item in basic.get("warnings", []) or []:
                warnings.append(str(item))
    if fail_on_warnings and warnings:
        errors.extend(["warning treated as error: " + w for w in warnings])
    return errors, warnings


def render(args: argparse.Namespace) -> dict[str, Any]:
    manifest = read_json(args.manifest)
    profile_validation: dict[str, Any] | None = None
    if not args.skip_profile_validation:
        profile_validation = validate_profile_index.validate(PROFILE_INDEX)
        if args.strict_profile_index and not profile_validation.get("ok", False):
            raise SystemExit("profile index validation failed")

    selected_profile, recommendation, profile_source = choose_profile(manifest, args.profile, args.top)
    profile = scaffold_html.resolve_profile(selected_profile, manifest)
    selected_profile = profile_identifier(profile, selected_profile)
    html = scaffold_html.build(manifest, profile, editable=args.editable)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")

    generated_files: dict[str, str] = {"html": str(args.output)}

    preview_report: dict[str, Any] | None = None
    preview_dir = args.previews_dir or args.preview_dir
    if args.previews or preview_dir:
        preview_dir = preview_dir or args.output.with_name(args.output.stem + "-profile-previews")
        preview_report = make_previews(args.manifest, preview_dir, args.top, args.max_preview_sections, args.max_preview_blocks)
        generated_files["preview_dir"] = str(preview_dir)
        generated_files["preview_index"] = str(preview_dir / "preview-index.json")
        generated_files["preview_gallery"] = str(preview_dir / "index.html")

    standalone_path: Path | None = None
    if args.inline_assets:
        standalone_path = args.inline_output or args.output.with_name(args.output.stem + ".standalone.html")
        inline_assets.inline_html_assets(args.output, standalone_path)
        generated_files["standalone_html"] = str(standalone_path)

    audit_report: dict[str, Any] | None = None
    validation_report: dict[str, Any] | None = None
    qa_report: dict[str, Any] | None = None
    target_html = standalone_path if standalone_path and args.validate_standalone else args.output

    if not args.no_audit:
        audit_report = audit_content_preservation.audit(args.manifest, args.output)
    if not args.no_validate:
        validation_report = validate_html.validate(target_html)
        qa_report = qa_html.qa(target_html)

    errors, warnings = collect_messages(profile_validation, audit_report, validation_report, qa_report, fail_on_warnings=args.fail_on_warnings)
    ok = not errors
    for report in (profile_validation, audit_report, validation_report, qa_report):
        if report and not report.get("ok", False):
            ok = False

    deploy_report = None
    if args.deploy and args.deploy.lower() != "none":
        if args.deploy.lower() != "cloudflare":
            raise SystemExit(f"unsupported deploy target: {args.deploy}")
        deploy_script = Path(__file__).resolve().with_name("deploy_cloudflare.sh")
        cmd = ["bash", str(deploy_script), str(args.output)]
        if args.project_name:
            cmd.append(args.project_name)
        proc = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        deploy_report = {"target": "cloudflare", "returncode": proc.returncode, "output": proc.stdout}
        if proc.returncode != 0:
            ok = False
            errors.append("cloudflare deploy failed")

    report = {
        "ok": ok,
        "manifest": str(args.manifest),
        "chosen_profile": selected_profile,
        "selected_profile": selected_profile,
        "profile_source": profile_source,
        "generated_files": generated_files,
        "features": {
            "editable": bool(args.editable or (manifest.get("features") or {}).get("editable")),
            "deploy": args.deploy,
            "inline_assets": bool(args.inline_assets),
        },
        "recommendation": recommendation,
        "profile_validation": profile_validation,
        "content_audit": audit_report,
        "previews": preview_report,
        "validation": validation_report,
        "qa": qa_report,
        "deploy": deploy_report,
        "errors": errors,
        "warnings": warnings,
    }
    report_path = args.report or args.output.with_suffix(".report.json")
    write_json(report_path, report)
    generated_files["report"] = str(report_path)
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Render semantic HTML with automatic profile recommendation, previews, audit, validation, and QA.")
    ap.add_argument("manifest", type=Path, help="Semantic manifest JSON.")
    ap.add_argument("output", type=Path, help="Output HTML path.")
    ap.add_argument("--profile", default="auto", help="Profile id, alias, or 'auto'. Default: auto.")
    ap.add_argument("--top", type=int, default=3, help="Number of profiles to recommend/preview.")
    ap.add_argument("--previews", action="store_true", help="Generate real-content previews for top recommended profiles.")
    ap.add_argument("--preview-dir", type=Path, help="Preview output directory. Default: <output-stem>-profile-previews.")
    ap.add_argument("--previews-dir", type=Path, help="Alias for --preview-dir; also enables preview generation.")
    ap.add_argument("--max-preview-sections", type=int, default=2)
    ap.add_argument("--max-preview-blocks", type=int, default=5)
    ap.add_argument("--inline-assets", action="store_true", help="Also create a single-file copy with local image/video assets inlined as data URIs.")
    ap.add_argument("--inline-output", type=Path, help="Path for standalone HTML when --inline-assets is used.")
    ap.add_argument("--validate-standalone", action="store_true", help="Validate the inlined standalone copy instead of the primary HTML when --inline-assets is used.")
    ap.add_argument("--editable", action="store_true", help="Opt-in browser editing toolbar with localStorage autosave and edited HTML export.")
    ap.add_argument("--deploy", choices=["none", "cloudflare"], default="none", help="Optional deployment target. Default: none.")
    ap.add_argument("--project-name", help="Project name for --deploy cloudflare.")
    ap.add_argument("--no-validate", action="store_true", help="Skip validate_html and qa_html.")
    ap.add_argument("--no-audit", action="store_true", help="Skip content-preservation audit.")
    ap.add_argument("--skip-profile-validation", action="store_true", help="Skip profile-index validation.")
    ap.add_argument("--strict-profile-index", action="store_true", help="Fail immediately when profile-index validation reports errors.")
    ap.add_argument("--fail-on-warnings", action="store_true", help="Treat warnings as blocking errors.")
    ap.add_argument("--report", type=Path, help="JSON report path. Default: output.report.json.")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    if getattr(args, "previews_dir", None):
        args.preview_dir = args.previews_dir
        args.previews = True

    try:
        report = render(args)
    except Exception as exc:
        report = {"ok": False, "errors": [str(exc)], "traceback": traceback.format_exc()}
        report_path = args.report or args.output.with_suffix(".report.json")
        write_json(report_path, report)

    if not args.quiet:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report.get("ok") else 1)


if __name__ == "__main__":
    main()
