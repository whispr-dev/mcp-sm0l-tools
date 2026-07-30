#!/usr/bin/env python3
"""
scheduler.py — in-process interval scheduler that reads plan.yml.
"""
import argparse, time, yaml, subprocess, sys, datetime

def ts():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def run_task(task, args_dict):
    if task == "build_digest":
        return subprocess.call([sys.executable, "scripts/digest_builder.py",
                                "--sources", args_dict.get("sources","config/sources.yml"),
                                "--out", args_dict.get("out","out/digest.html")])
    if task == "scrape_save":
        return subprocess.call([sys.executable, "scripts/scrape_save.py",
                                "--url", args_dict["url"],
                                "--select", args_dict["select"],
                                "--out", args_dict["out"]])
    print(f"[{ts()}] Unknown task: {task}")
    return 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    args = ap.parse_args()
    with open(args.plan, "r") as f:
        plan = yaml.safe_load(f) or {}
    jobs = plan.get("jobs", [])
    if not jobs:
        print(f"[{ts()}] No jobs in plan."); return
    last = {j.get("name", j.get("task")): 0 for j in jobs}
    while True:
        now = time.time()
        for j in jobs:
            name = j.get("name", j.get("task"))
            interval = j.get("every_minutes", 60) * 60
            if now - last[name] >= interval:
                print(f"[{ts()}] Running {name}")
                rc = run_task(j["task"], j.get("args", {}))
                print(f"[{ts()}] {name} exit {rc}")
                last[name] = now
        time.sleep(5)

if __name__ == "__main__":
    main()
