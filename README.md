# Network Segmentation Validation and Testing Framework

**Course:** CY376 \u2014 Network Monitoring, Security and Auditing
**Team:** Blue Team
**Name:** [INSERT YOUR FULL NAME]
**Index Number:** [INSERT YOUR INDEX NUMBER]

## Summary

A lightweight Python framework that automatically tests whether a network's
segmentation policy (firewall rules between zones) is actually enforced in
practice, rather than assumed from documentation. The framework reads a
machine-readable policy (`config/policy.yaml`), attempts the real network
connections implied by that policy, and classifies each result as PASS or
VIOLATION, producing an HTML report and a JSON audit log.

Full methodology, lab setup, and results are documented in the written
report at [`docs/report/Network_Segmentation_Report.pdf`](docs/report/Network_Segmentation_Report.pdf).

## Tools Used

- Oracle VirtualBox (lab environment: 3x Ubuntu Server VMs)
- ufw (Uncomplicated Firewall) \u2014 segmentation enforcement
- Python 3 + PyYAML
- netcat \u2014 manual verification
- OpenSSH / scp \u2014 managing and copying files between lab VMs

## Repository Structure

```
.
├── src/                  Python source code
│   ├── main.py           CLI entry point
│   ├── scanner.py        TCP/ICMP connectivity tests
│   ├── validator.py      Policy loading, test planning, classification
│   └── report.py         Console + HTML report generation
├── config/
│   └── policy.yaml       Segmentation policy under test
├── docs/report/          Final written report (PDF + DOCX)
├── evidence/             Key screenshots referenced in the report
└── README.md
```

## How to Run

1. Install dependencies:
   ```
   pip3 install pyyaml --break-system-packages
   ```
2. Edit `config/policy.yaml` to match your own lab's zones, hosts, and rules.
3. Run from a host that is genuinely inside the zone you want to test
   (see the report's Section 5.2 for why this matters):
   ```
   cd src
   python3 main.py --policy ../config/policy.yaml --output ../report.html --log ../results.json
   ```
4. Open the generated `report.html` in a browser, or inspect `results.json`
   for the machine-readable audit log.

## Evidence

Key screenshots from the lab build and test runs are in [`evidence/`](evidence/),
including the network topology diagram, firewall configuration, and clean
test runs from both `dmz-host` and `internal-host`. All IP addresses shown
are private addresses (192.168.47.0/24) on an isolated VirtualBox internal
network with no route to any production or public system.

## Report

The full written report (methodology, literature review, results, analysis,
and appendices) is at `docs/report/Network_Segmentation_Report.pdf`.
