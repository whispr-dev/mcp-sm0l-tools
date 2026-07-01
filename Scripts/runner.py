#!/usr/bin/env python3
"""
runner.py — YAML-defined job runner.
"""
import argparse, sys, time, os, yaml, datetime, subprocess, json
from pathlib import Path

def timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def log(msg):
    print(f"[{timestamp()}] {msg}", flush=True)

def run_task(task_name, args_dict):
    # Register simple tasks here. Call other scripts for flexibility.
    if task_name == "build_digest":
        cmd = [
            sys.executable, "scripts/digest_builder.py",
            "--sources", args_dict.get("sources", "config/sources.yml"),
            "--out", args_dict.get("out", "out/digest.html"),
        ]
        return subprocess.call(cmd)
    if task_name == "scrape_save":
        cmd = [
            sys.executable, "scripts/scrape_save.py",
            "--url", args_dict["url"],
            "--select", args_dict["select"],
            "--out", args_dict["out"],
        ]
        return subprocess.call(cmd)
    log(f"Unknown task: {task_name}")
    return 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True, help="Path to YAML plan file")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    if not plan_path.exists():
        log(f"Plan not found: {plan_path}")
        sys.exit(1)

    with open(plan_path, "r") as f:
        plan = yaml.safe_load(f) or {}

    jobs = plan.get("jobs", [])
    if not jobs:
        log("No jobs defined.")
        sys.exit(0)

    log(f"Loaded {len(jobs)} jobs.")
    for job in jobs:
        name = job.get("name", "unnamed")
        task = job.get("task")
        args_dict = job.get("args", {})
        log(f"Running job: {name} -> {task}")
        rc = run_task(task, args_dict)
        log(f"Job {name} exit code: {rc}")

if __name__ == "__main__":
    main()
