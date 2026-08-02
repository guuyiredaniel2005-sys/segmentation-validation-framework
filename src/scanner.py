"""
scanner.py
----------
Performs the actual network tests between hosts:
  - ICMP reachability (ping) — is the host even up / reachable
  - TCP port connect test — is a specific port open/reachable

We use simple TCP "connect scans" (socket.connect_ex) rather than raw
packets. This is intentional for a class assignment:
  - No special privileges (no root/admin) required
  - No extra libraries (like scapy) required
  - It directly answers the segmentation question: "can host A actually
    open a connection to host B on port P?"

IMPORTANT: Only ever point this at hosts/networks you own or are
explicitly authorized to test (your lab VMs, or a network your
instructor/employer has approved). Scanning networks without
authorization is illegal in most jurisdictions.
"""

import socket
import subprocess
import platform
import time


def tcp_check(host: str, port: int, timeout: float = 1.5) -> bool:
    """
    Attempt a TCP connection to host:port.
    Returns True if the connection succeeds (port reachable/open),
    False if it's refused, filtered, or times out.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            return result == 0
    except (socket.gaierror, OSError):
        return False


def ping_check(host: str, timeout: int = 1) -> bool:
    """
    Cross-platform ping check (1 packet). Returns True if host responds.
    Useful as a general "is this host alive at all" check before
    testing specific ports.
    """
    is_windows = platform.system().lower() == "windows"
    count_flag = "-n" if is_windows else "-c"
    timeout_flag = "-w" if is_windows else "-W"
    # Windows -w wants milliseconds; Linux/Mac -W wants seconds
    timeout_value = str(timeout * 1000) if is_windows else str(timeout)

    cmd = ["ping", count_flag, "1", timeout_flag, timeout_value, host]
    try:
        result = subprocess.run(
            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        return result.returncode == 0
    except Exception:
        return False


def run_test(source_label: str, dest_host: str, port, timeout: float = 1.5) -> dict:
    """
    Runs a single test entry and returns a structured result dict.
    'port' can be an int, or the string "any" (in which case we just
    do a ping/reachability check instead of a specific port test).
    """
    started = time.time()

    if port == "any":
        reachable = ping_check(dest_host)
        tested_port = None
    else:
        reachable = tcp_check(dest_host, int(port), timeout=timeout)
        tested_port = int(port)

    return {
        "source_label": source_label,
        "dest_host": dest_host,
        "port": tested_port,
        "reachable": reachable,
        "duration_sec": round(time.time() - started, 3),
    }
