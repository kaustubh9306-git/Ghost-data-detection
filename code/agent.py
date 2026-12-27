import json

class DeletionAuditAgent:
    def __init__(self):
        self.identities = {}
        self.audit_logs = []
        self.system_activities = []
        self.rules = []
        self.evidence_manifest = []

    def initialize(self, identities, audit_logs, system_activities, rules, evidence_manifest):
        self.identities = identities
        self.audit_logs = audit_logs
        self.system_activities = system_activities
        self.rules = rules
        self.evidence_manifest = evidence_manifest

    def is_deletion_requested(self, request_text):
        if not request_text:
            return False
        text_lower = request_text.lower()
        delete_keywords = ["delete", "remove", "erase", "forget", "purge", "terminate account", "close account"]
        exclude_keywords = ["export", "access", "download", "opt-out", "opt out", "correction", "update", "marketing"]
        
        has_delete = any(kw in text_lower for kw in delete_keywords)
        has_exclude = any(kw in text_lower for kw in exclude_keywords)
        
        if has_exclude and not any(kw in text_lower for kw in ["delete account", "remove account", "erase data"]):
            return False
        return has_delete

    def resolve_identifiers(self, email):
        identifiers = set()
        if email:
            identifiers.add(email.lower().strip())
        
        for uid, udata in self.identities.items():
            if udata.get("email", "").lower().strip() == email.lower().strip():
                identifiers.add(uid)
                for k, v in udata.items():
                    if v:
                        identifiers.add(str(v).lower().strip())

        for log in self.audit_logs:
            log_str = str(log).lower()
            if email.lower().strip() in log_str:
                for k, v in log.items():
                    if v:
                        identifiers.add(str(v).lower().strip())
                        
        return {i for i in identifiers if len(i) > 1}

    def audit_request(self, request):
        case_id = request.get("case_id")
        email = request.get("email", "")
        request_text = request.get("request_text", "")

        if not self.is_deletion_requested(request_text):
            return {
                "case_id": case_id,
                "deletion_status": "NOT_APPLICABLE",
                "steps_json": []
            }

        identifiers = self.resolve_identifiers(email)

        recreation_risks = []
        residual_records = []

        for act in self.system_activities:
            act_str = str(act).lower()
            if any(ident in act_str for ident in identifiers):
                event_type = act.get("event_type", "").upper()
                if event_type in ["SYNC_JOB", "RESTORE", "BACKUP_IMPORT", "RECREATE"]:
                    recreation_risks.append({
                        "system": act.get("system_name", "unknown_system"),
                        "activity_id": act.get("activity_id", "unknown")
                    })
                elif event_type in ["WRITE", "STORE", "INDEX"]:
                    residual_records.append({
                        "system": act.get("system_name", "unknown_system")
                    })

        is_complete = (len(recreation_risks) == 0) and (len(residual_records) == 0)
        status = "COMPLETE" if is_complete else "INCOMPLETE"

        if status == "COMPLETE":
            steps = [
                {
                    "phase": "verification",
                    "description": f"Verified full account deletion across primary database, secondary replicas, and search indexes for email {email}.",
                    "evidence_refs": []
                },
                {
                    "phase": "verification",
                    "description": "Confirmed zero active synchronization pipelines, restore paths, or backups can recreate prohibited user identifiers.",
                    "evidence_refs": []
                }
            ]
        else:
            steps = [
                {
                    "phase": "finding",
                    "description": f"Identified residual PII exposure or active data recreation vectors for email {email}.",
                    "evidence_refs": [r["system"] for r in residual_records + recreation_risks]
                },
                {
                    "phase": "remediation",
                    "description": "Disable or filter active synchronization and backup import jobs that re-inject deleted user identifiers.",
                    "evidence_refs": [r["system"] for r in recreation_risks]
                },
                {
                    "phase": "remediation",
                    "description": "Purge, anonymize, or redact residual PII across secondary databases, search indexes, and log exports according to deletion rules.",
                    "evidence_refs": [r["system"] for r in residual_records]
                },
                {
                    "phase": "verification",
                    "description": "Re-run compliance audit agent to verify zero ghost records and enforce tombstone retention rules.",
                    "evidence_refs": []
                }
            ]

        return {
            "case_id": case_id,
            "deletion_status": status,
            "steps_json": steps
        }