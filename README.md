# Ghost-data-detection

A Python-based deletion audit system that evaluates deletion requests and checks whether a user's data may remain in secondary systems or be recreated by active synchronization, restore, backup, or import processes.

The project uses deletion requests, user identities, audit logs, system activity records, deletion rules, and evidence manifest entries to classify applicable requests as COMPLETE, INCOMPLETE, or NOT_APPLICABLE.

## Features

- Loads deletion requests and supporting datasets
- Resolves user identifiers from identities and audit logs
- Detects deletion-related requests using request text
- Checks system activity for residual write, store, and index events
- Checks for synchronization, restore, backup import, and recreation events
- Produces an audit result for each applicable request
- Writes machine-readable results to output.csv
- Records execution status in log.txt

## Technologies Used

- Python 3
- Python standard libraries: csv, json, and os
- CSV datasets

No third-party Python packages are required.

## Repository Structure

.
├── code/
│   ├── main.py
│   ├── agent.py
│   └── utils.py
├── dataset/
│   ├── deletion_requests.csv
│   ├── deletion_rules.csv
│   ├── evidence_files.csv
│   ├── sample_deletion_requests.csv
│   ├── sample_output.csv
│   ├── system_activity.csv
│   ├── user_audit_log.csv
│   └── user_identities.csv
├── log.txt
├── output.csv
└── README.md

## Requirements

- Python 3
- Git, if cloning the repository

## Running the Project

Open a terminal and move to the repository root.

Windows PowerShell:

cd "C:\Users\<username>\OneDrive\Desktop\Ghost-data-detection"
python ".\code\main.py"

If python is not recognized:

py -3 ".\code\main.py"

Linux or macOS:

cd /path/to/Ghost-data-detection
python3 code/main.py

Run the script from the repository root so output.csv and log.txt are generated in the project root.

## Example Run

An example run processed 518 deletion requests and produced:

- 261 COMPLETE
- 257 NOT_APPLICABLE

Counts can change when the datasets or code are updated.

## Outputs

### output.csv

Contains the audit results.

Column definitions:

case_id
Deletion request identifier.

deletion_status
The result: COMPLETE, INCOMPLETE, or NOT_APPLICABLE.

steps_json
JSON-formatted audit findings, remediation steps, and evidence references.

View the beginning of the file in PowerShell:

Get-Content ".\output.csv" -Head 20

Count results by status:

Import-Csv ".\output.csv" |
  Group-Object deletion_status |
  Select-Object @{Name="Status";Expression={$_.Name}}, Count

### log.txt

Contains execution/start and completion information.

View it in PowerShell:

Get-Content ".\log.txt"

## Status Definitions

COMPLETE:
No residual write, store, or index records or active recreation vectors were detected for the evaluated request identifiers.

INCOMPLETE:
Residual records or active recreation vectors were detected.

NOT_APPLICABLE:
The request text was not classified as a deletion request.

## Dataset

The project loads deletion_requests.csv by default.

If deletion_requests.csv is absent or empty, main.py falls back to sample_deletion_requests.csv.

Dataset paths are resolved relative to code/utils.py, so the datasets can remain under the dataset directory in the repository.

## Privacy and Data Handling

The datasets may contain identifiers, email addresses, and audit information. Review repository visibility and applicable privacy or academic policies before publishing.

If the data represents real people or confidential records:

- Use anonymized or synthetic data.
- Keep the repository private.
- Do not publish credentials or sensitive personal information.
- Obtain appropriate authorization before sharing.

## GitHub Repository Description

Python deletion-audit prototype that evaluates privacy deletion requests, detects residual or recreated personal data across system activity records, and generates CSV audit results.

## Suggested GitHub Topics

python
data-privacy
deletion-audit
csv
ghost-data
compliance

## Notes

This project is a command-line audit prototype. It is not a hosted web application or public service, and deployment is not required unless the assignment or project goal specifically requests an online application or API.
