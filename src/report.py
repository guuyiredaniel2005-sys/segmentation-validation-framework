"""
report.py
---------
Turns validation results into:
  1. A console summary (quick glance while testing)
  2. An HTML report file (clean output to show your professor)
"""

import datetime


def print_console_summary(results: list):
    total = len(results)
    violations = [r for r in results if r["verdict"] == "VIOLATION"]
    passed = total - len(violations)

    print("\n" + "=" * 70)
    print("NETWORK SEGMENTATION VALIDATION - SUMMARY")
    print("=" * 70)
    print(f"Total tests run : {total}")
    print(f"Passed          : {passed}")
    print(f"Violations      : {len(violations)}")
    print("=" * 70)

    if violations:
        print("\nVIOLATIONS FOUND:\n")
        for v in violations:
            expected = "ALLOW" if v["expected_allow"] else "DENY"
            actual = "REACHABLE" if v["reachable"] else "BLOCKED"
            port_str = f"port {v['port']}" if v["port"] else "(reachability check)"
            print(f"  [{v['from_zone']} -> {v['to_zone']}] "
                  f"{v['source_host']} -> {v['dest_host']} {port_str}")
            print(f"      Expected: {expected}   Actual: {actual}")
            print(f"      Reason: {v['reason']}\n")
    else:
        print("\nNo violations found — segmentation policy is being enforced correctly.\n")


def generate_html_report(results: list, output_path: str):
    total = len(results)
    violations = [r for r in results if r["verdict"] == "VIOLATION"]
    passed_count = total - len(violations)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def row(r):
        expected = "ALLOW" if r["expected_allow"] else "DENY"
        actual = "REACHABLE" if r["reachable"] else "BLOCKED"
        port_str = str(r["port"]) if r["port"] else "n/a (ping)"
        css_class = "violation" if r["verdict"] == "VIOLATION" else "pass"
        return f"""
        <tr class="{css_class}">
          <td>{r['from_zone']}</td>
          <td>{r['source_host']}</td>
          <td>{r['to_zone']}</td>
          <td>{r['dest_host']}</td>
          <td>{port_str}</td>
          <td>{expected}</td>
          <td>{actual}</td>
          <td>{r['verdict']}</td>
          <td>{r['reason']}</td>
        </tr>"""

    rows_html = "\n".join(row(r) for r in results)

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Network Segmentation Validation Report</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 40px; color: #222; }}
  h1 {{ color: #1a1a2e; }}
  .summary {{ display: flex; gap: 20px; margin-bottom: 30px; }}
  .card {{ padding: 16px 24px; border-radius: 8px; color: white; min-width: 140px; }}
  .card.total {{ background: #34495e; }}
  .card.pass {{ background: #27ae60; }}
  .card.violation {{ background: #c0392b; }}
  .card h2 {{ margin: 0; font-size: 28px; }}
  .card p {{ margin: 4px 0 0; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
  th, td {{ border: 1px solid #ddd; padding: 8px 10px; font-size: 14px; text-align: left; }}
  th {{ background: #1a1a2e; color: white; }}
  tr.violation {{ background: #fdecea; }}
  tr.pass {{ background: #eafaf1; }}
  .meta {{ color: #666; font-size: 13px; margin-bottom: 20px; }}
</style>
</head>
<body>
  <h1>Network Segmentation Validation Report</h1>
  <div class="meta">Generated: {timestamp}</div>

  <div class="summary">
    <div class="card total"><h2>{total}</h2><p>Total Tests</p></div>
    <div class="card pass"><h2>{passed_count}</h2><p>Passed</p></div>
    <div class="card violation"><h2>{len(violations)}</h2><p>Violations</p></div>
  </div>

  <table>
    <tr>
      <th>From Zone</th><th>Source Host</th><th>To Zone</th><th>Dest Host</th>
      <th>Port</th><th>Expected</th><th>Actual</th><th>Verdict</th><th>Reason</th>
    </tr>
    {rows_html}
  </table>
</body>
</html>"""

    with open(output_path, "w") as f:
        f.write(html)
