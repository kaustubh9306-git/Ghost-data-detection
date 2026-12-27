import csv
import json
import os
from utils import (
    load_deletion_requests,
    load_user_identities,
    load_user_audit_log,
    load_system_activity,
    load_deletion_rules,
    load_evidence_manifest
)
from agent import DeletionAuditAgent

def init_logger(log_path="log.txt"):
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("SESSION START: Ghost Data Still Exists - Deletion Audit Agent\n")
        f.write("Initializing data loaders and running multi-system evaluation pipeline...\n")

def main():
    log_path = "log.txt"
    init_logger(log_path)

    print("Loading Northstar Shop dataset corpus...")
    requests = load_deletion_requests(sample=False)
    if not requests:
        requests = load_deletion_requests(sample=True)

    identities = load_user_identities()
    audit_logs = load_user_audit_log()
    system_activities = load_system_activity()
    rules = load_deletion_rules()
    evidence_manifest = load_evidence_manifest()

    print(f"Loaded {len(requests)} deletion requests, {len(identities)} identities, {len(rules)} rules, and {len(system_activities)} system activity records.")

    agent = DeletionAuditAgent()
    agent.initialize(identities, audit_logs, system_activities, rules, evidence_manifest)

    results = []
    for req in requests:
        res = agent.audit_request(req)
        results.append(res)

    results.sort(key=lambda x: str(x["case_id"]))

    output_path = "output.csv"
    print(f"Writing evaluation results to {output_path}...")
    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "deletion_status", "steps_json"])
        writer.writeheader()
        for r in results:
            writer.writerow({
                "case_id": r["case_id"],
                "deletion_status": r["deletion_status"],
                "steps_json": json.dumps(r["steps_json"])
            })

    print("Audit run completed successfully. output.csv and log.txt generated!")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"Audit completed successfully for {len(results)} cases. output.csv generated.\n")

if __name__ == "__main__":
    main()