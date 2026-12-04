#!/usr/bin/env python3
"""
Simple multithreaded TCP port scanner with banner grabbing (educational).

Only scan machines you own or have permission to test.
Safe practice target: scanme.nmap.org (allowed by the Nmap project).

Usage examples:
    python port_scanner.py scanme.nmap.org
    python port_scanner.py 127.0.0.1 -s 1 -e 1024
    python port_scanner.py 192.168.1.1 -s 1 -e 65535 -t 200 --timeout 0.5
"""

import argparse
import socket
import time
from concurrent.futures import ThreadPoolExecutor


def scan_port(host: str, port: int, timeout: float):
    """Try a full TCP connection. Returns (port, True/False)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            # connect_ex returns 0 on success instead of raising an exception
            return port, s.connect_ex((host, port)) == 0
    except OSError:
        return port, False


def get_service(port: int) -> str:
    """Look up the common service name for a port (e.g. 80 -> http)."""
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"


def grab_banner(host: str, port: int, timeout: float) -> str:
    """Connect to an open port and read the service's greeting, if any."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((host, port))
            if port in (80, 8000, 8080):
                # Web servers stay silent until asked, so send a request
                s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
            text = s.recv(1024).decode(errors="ignore").strip()
            for line in text.splitlines():
                if line.lower().startswith("server:"):
                    return line
            return text.splitlines()[0] if text else ""
    except OSError:
        return ""


def main():
    parser = argparse.ArgumentParser(description="Simple TCP port scanner")
    parser.add_argument("target", help="IP address or hostname")
    parser.add_argument("-s", "--start", type=int, default=1, help="first port")
    parser.add_argument("-e", "--end", type=int, default=1024, help="last port")
    parser.add_argument("-t", "--threads", type=int, default=100, help="worker threads")
    parser.add_argument("--timeout", type=float, default=1.0, help="seconds per port")
    args = parser.parse_args()

    if not (1 <= args.start <= args.end <= 65535):
        parser.error("ports must satisfy 1 <= start <= end <= 65535")

    try:
        ip = socket.gethostbyname(args.target)  # resolve hostname -> IP
    except socket.gaierror:
        print(f"Could not resolve host: {args.target}")
        return

    print(f"Scanning {args.target} ({ip}) ports {args.start}-{args.end}")
    began = time.time()
    open_ports = []

    with ThreadPoolExecutor(max_workers=args.threads) as pool:
        futures = pool.map(
            lambda p: scan_port(ip, p, args.timeout),
            range(args.start, args.end + 1),
        )
        for port, is_open in futures:
            if is_open:
                open_ports.append(port)
                banner = grab_banner(ip, port, args.timeout)
                print(f"  [OPEN] {port:<6} {get_service(port):<15} {banner}")

    print(f"\nDone. {len(open_ports)} open port(s) found in {time.time() - began:.1f}s")


if __name__ == "__main__":
    main()
