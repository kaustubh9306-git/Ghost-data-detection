import csv
import os

DATASET_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dataset"))

def load_csv(filename):
    filepath = os.path.join(DATASET_DIR, filename)
    if not os.path.exists(filepath):
        print(f"[Warning] File not found: {filepath}")
        return []
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_deletion_requests(sample=False):
    filename = "sample_deletion_requests.csv" if sample else "deletion_requests.csv"
    return load_csv(filename)

def load_user_identities():
    rows = load_csv("user_identities.csv")
    return {row["user_id"]: row for row in rows if "user_id" in row}

def load_user_audit_log():
    return load_csv("user_audit_log.csv")

def load_system_activity():
    return load_csv("system_activity.csv")

def load_deletion_rules():
    return load_csv("deletion_rules.csv")

def load_evidence_manifest():
    return load_csv("evidence_files.csv")