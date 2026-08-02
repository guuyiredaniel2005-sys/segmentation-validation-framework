"""
validator.py
------------
Loads the policy.yaml file, generates the set of tests that need to run
(based on zone-to-zone rules), executes them using scanner.py, and then
classifies each result as PASS or VIOLATION.

Classification logic:
  - Rule says allow: true  + connection succeeded  -> PASS (expected access works)
  - Rule says allow: true  + connection failed      -> VIOLATION (over-restrictive /
                                                        broken legitimate access)
  - Rule says allow: false + connection failed      -> PASS (segmentation working)
  - Rule says allow: false + connection succeeded   -> VIOLATION (segmentation
                                                        FAILURE - this is the
                                                        dangerous one: a zone that
                                                        should be isolated can
                                                        reach something it shouldn't)
"""

import yaml
from scanner import run_test


def load_policy(path: str) -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def build_test_plan(policy: dict) -> list:
    """
    Expands each zone-to-zone rule into individual host-level tests.
    e.g. rule DMZ->SERVERS covers every host in DMZ tested against
    every host in SERVERS.
    """
    zones = policy["zones"]
    plan = []

    for rule in policy["rules"]:
        from_zone = rule["from"]
        to_zone = rule["to"]
        ports = rule["ports"]

        source_hosts = zones[from_zone]["hosts"]
        dest_hosts = zones[to_zone]["hosts"]

        for src in source_hosts:
            for dst in dest_hosts:
                for port in ports:
                    plan.append({
                        "from_zone": from_zone,
                        "to_zone": to_zone,
                        "source_host": src,
                        "dest_host": dst,
                        "port": port,
                        "expected_allow": rule["allow"],
                        "reason": rule.get("reason", ""),
                    })
    return plan


def classify(expected_allow: bool, reachable: bool) -> str:
    if expected_allow and reachable:
        return "PASS"
    if expected_allow and not reachable:
        return "VIOLATION"          # expected access is broken
    if (not expected_allow) and not reachable:
        return "PASS"
    return "VIOLATION"               # segmentation failure — should be blocked but isn't


def run_validation(policy_path: str) -> list:
    """
    Full pipeline: load policy -> build plan -> execute tests -> classify.
    NOTE: source_host in the plan is recorded for reporting purposes only.
    The actual TCP/ping test runs FROM the machine executing this script
    TO the destination host (see README for why, and how to test true
    host-to-host segmentation using agents on each host).
    """
    policy = load_policy(policy_path)
    plan = build_test_plan(policy)
    results = []

    for test in plan:
        outcome = run_test(
            source_label=f"{test['from_zone']}:{test['source_host']}",
            dest_host=test["dest_host"],
            port=test["port"],
        )
        verdict = classify(test["expected_allow"], outcome["reachable"])

        results.append({
            **test,
            "reachable": outcome["reachable"],
            "duration_sec": outcome["duration_sec"],
            "verdict": verdict,
        })

    return results
