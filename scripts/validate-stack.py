#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the Argos Docker Compose stack, Prometheus alert rules, shell scripts and shared contracts."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]

COMPOSE_COMBINATIONS = [
    ["compose.yml"],
    ["compose.yml", "compose.identity.yml"],
    ["compose.yml", "compose.identity.yml", "compose.alerts.yml"],
    ["compose.yml", "compose.prometheus.yml"],
    ["compose.yml", "compose.rag.yml"],
    ["compose.yml", "compose.identity.yml", "compose.rag.yml"],
    ["compose.yml", "compose.identity.yml", "compose.alerts.yml", "compose.prometheus.yml", "compose.rag.yml"],
]

DUMMY_ENV = {
    "EXPLORER_MCP_AUTH_TOKEN": "ci-explorer-token",
    "KEX_AGENT_API_KEY": "ci-kex-agent-key",
    "MYARCHITECT_MCP_AUTH_TOKEN": "ci-architect-token",
    "ARGOS_MANIFESTS_TOKEN": "ci-manifests-token",
    "OPENROUTER_API_KEY": "ci-openrouter-key",
    "ANTHROPIC_API_KEY": "",
    "OPENAI_API_KEY": "",
    "GEMINI_API_KEY": "",
    "MISTRAL_API_KEY": "",
    "KEYCLOAK_ADMIN_PASSWORD": "ci-keycloak-admin-password",
    "KEX_OIDC_CLIENT_SECRET": "ci-kex-oidc-secret",
    "ALERTMANAGER_OIDC_CLIENT_SECRET": "ci-am-oidc-secret",
    "KEX_METRICS_API_KEY": "ci-metrics-key",
    "SPECTRA_API_KEY": "ci-spectra-api-key",
}


def validate_contracts() -> None:
    contracts = ROOT / "contracts"
    for schema_path in sorted(contracts.glob("*.schema.json")):
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)

    manifest_schema = json.loads((contracts / "supervision-manifest.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(manifest_schema)
    example = json.loads((ROOT / "examples/supervision-manifest.json").read_text(encoding="utf-8"))
    validator.validate(example)

    vectors_doc = json.loads((contracts / "manifest-hash-vectors.json").read_text(encoding="utf-8"))
    assert vectors_doc.get("vectors"), "manifest-hash-vectors.json must contain vectors"
    for vector in vectors_doc["vectors"]:
        assert vector["expected_content_hash"].startswith("sha256:"), vector["id"]
        assert len(vector["expected_content_hash"]) == 7 + 64, vector["id"]

    vocab = json.loads((contracts / "prometheus-vocabulary.json").read_text(encoding="utf-8"))
    assert len(vocab) >= 10, "prometheus-vocabulary.json must declare the 10 canonical metrics"

    rag_schema = json.loads((contracts / "argos-rag-doc-v1.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(rag_schema).validate(
        {
            "argos_schema": "argos-rag-doc/v1",
            "argos_component_id": "order-service",
            "argos_doc_type": "DEX",
            "argos_commit_sha": "3f2a9c1",
        }
    )

    feedback_schema = json.loads((contracts / "rejection-feedback-v1.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(feedback_schema).validate(
        {
            "schema": "argos-rejection-feedback/v1",
            "totalRejections": 2,
            "byCategory": {"THRESHOLD_MISCALIBRATED": 1, "FALSE_POSITIVE": 1},
            "byCapability": {"RESTART_CONSUMER": 2},
            "recalibrationCandidates": [
                {
                    "processId": "orders-pipeline",
                    "capability": "RESTART_CONSUMER",
                    "count": 1,
                    "lastReason": "Seuil de lag trop bas pendant la fenêtre batch",
                    "lastAt": "2026-12-27T21:00:00Z",
                }
            ],
        }
    )
    print("OK: contracts validated")


def validate_prometheus_rules() -> None:
    rules_path = ROOT / "stack/prometheus/argos-alerts.yml"
    data = yaml.safe_load(rules_path.read_text(encoding="utf-8"))
    groups = data.get("groups", [])
    assert groups, "argos-alerts.yml must define at least one group"
    alerts = [rule["alert"] for group in groups for rule in group.get("rules", []) if "alert" in rule]
    assert len(alerts) >= 7, f"expected >= 7 alerts, got {len(alerts)}"
    for group in groups:
        for rule in group.get("rules", []):
            assert rule.get("alert") and rule.get("expr"), f"invalid alert rule: {rule}"
    print(f"OK: {len(alerts)} Prometheus alert rules validated")


def validate_shell_scripts() -> None:
    scripts = list((ROOT / "stack").rglob("*.sh"))
    assert scripts, "expected shell scripts under stack/"
    for script in sorted(scripts):
        res = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"bash -n failed for {script}:\n{res.stderr}")
    print(f"OK: {len(scripts)} shell scripts syntax-checked")


def validate_rag_source_scripts() -> None:
    """--sync must reach the source that is already registered, whatever its position in the list."""
    sources = json.dumps([
        {"id": "architect-id", "name": "A", "config": {"rootPath": "/audit-output/rag"}, "lastRun": {"id": "run-1"}},
        {"id": "feedback-id", "name": "F", "config": {"rootPath": "/rag-feedback"}, "lastRun": {"id": "run-2"}},
    ], separators=(",", ":"))
    with tempfile.TemporaryDirectory() as tmp:
        calls = Path(tmp) / "calls"
        curl = Path(tmp) / "curl"
        curl.write_text('#!/bin/sh\necho "$*" >> "$CALLS"\ncase "$*" in *POST*) ;; *) printf %s "$SOURCES" ;; esac\n',
                        encoding="utf-8")
        curl.chmod(0o755)
        env = {**os.environ, "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}", "CALLS": str(calls),
               "SOURCES": sources, "SPECTRA_API_KEY": "ci-spectra-api-key"}
        for name, source_id in (("architect", "architect-id"), ("feedback", "feedback-id")):
            script = ROOT / f"stack/rag/register-{name}-source.sh"
            res = subprocess.run(["sh", str(script), "--sync"], capture_output=True, text=True, env=env)
            if res.returncode or f"/api/sources/{source_id}/sync" not in calls.read_text(encoding="utf-8"):
                raise SystemExit(f"{script.name} --sync did not reach the existing source:\n{res.stdout}{res.stderr}")
    print("OK: RAG source scripts resync an existing source")


def validate_compose() -> None:
    if not shutil.which("docker"):
        print("SKIP: docker not installed")
        return
    env = {**os.environ, **DUMMY_ENV}
    for combo in COMPOSE_COMBINATIONS:
        cmd = ["docker", "compose"]
        for file_name in combo:
            cmd.extend(["-f", str(ROOT / file_name)])
        cmd.extend(["config", "--quiet"])
        res = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"docker compose config failed for {combo}:\n{res.stderr}")

    # Verify identity + rag keeps both OIDC entries and the SpectraLLM X-API-Key entry intact.
    res = subprocess.run(
        [
            "docker",
            "compose",
            "-f",
            str(ROOT / "compose.yml"),
            "-f",
            str(ROOT / "compose.identity.yml"),
            "-f",
            str(ROOT / "compose.rag.yml"),
            "config",
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    rendered = yaml.safe_load(res.stdout)
    kex_env = rendered["services"]["kex"]["environment"]
    explorer_env = rendered["services"]["explorer"]["environment"]
    assert kex_env.get("KEX_MCP_TOKENS_EXPLORER_URLPREFIX") == "http://explorer:8080"
    assert kex_env.get("KEX_MCP_TOKENS_MYARCHITEC_URLPREFIX") == "http://myarchitect:8090"
    assert kex_env.get("KEX_MCP_TOKENS_SPECTRALLM_HEADER") == "X-API-Key"
    assert kex_env.get("KEX_MCP_TOKENS_SPECTRALLM_TOKEN") == "ci-spectra-api-key"
    # Argos Architect refuses the relay's static token under OIDC: the overlay must drop the link.
    assert kex_env.get("KEX_UI_A2UI_AUDIT_REPORTS_UPSTREAM_URL") == ""
    for key in ("OPENROUTER_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "MISTRAL_API_KEY"):
        assert key in kex_env, f"missing {key} in kex environment"
        assert key in explorer_env, f"missing {key} in explorer environment"
    print(f"OK: {len(COMPOSE_COMBINATIONS)} Docker Compose overlay combinations validated")


def main() -> int:
    validate_contracts()
    validate_prometheus_rules()
    validate_shell_scripts()
    validate_rag_source_scripts()
    validate_compose()
    return 0


if __name__ == "__main__":
    sys.exit(main())
