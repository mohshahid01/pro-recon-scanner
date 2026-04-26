import argparse
import json
from datetime import datetime

from core.resolver import resolve_target
from core.scanner import scan_ports
from core.fingerprint import grab_banner, basic_fingerprint

TOP_PORTS = [
    21,22,23,25,53,80,110,139,143,443,445,3389,8080
]

def parse_ports(expr: str):
    if expr == "top":
        return TOP_PORTS
    if "-" in expr:
        s, e = map(int, expr.split("-"))
        return list(range(s, e+1))
    return [int(p) for p in expr.split(",")]

def main():
    ap = argparse.ArgumentParser(description="Pro Recon Scanner")
    ap.add_argument("target", help="Target domain or IP")
    ap.add_argument("-p", "--ports", default="top", help="Ports: 'top', '1-1024', or '22,80,443'")
    ap.add_argument("-t", "--threads", type=int, default=100)
    ap.add_argument("--timeout", type=float, default=1.0)
    ap.add_argument("--rate", type=int, default=200, help="Max connection attempts per second")
    ap.add_argument("--json", action="store_true", help="Output JSON")

    args = ap.parse_args()

    target_ip = resolve_target(args.target)
    ports = parse_ports(args.ports)

    print(f"\nTarget: {args.target} ({target_ip})")
    print(f"Ports: {args.ports} | Threads: {args.threads} | Rate: {args.rate}\n")

    open_ports = scan_ports(target_ip, ports, args.threads, args.timeout, args.rate)

    results = []
    for p in open_ports:
        banner = grab_banner(target_ip, p, timeout=2.0)
        fp = basic_fingerprint(p, banner)
        entry = {
            "port": p,
            "service": fp,
            "banner": banner
        }
        results.append(entry)
        print(f"[+] {p}/tcp OPEN | {fp} | {banner}")

    out = {
        "target": args.target,
        "ip": target_ip,
        "timestamp": datetime.utcnow().isoformat(),
        "results": results
    }

    # Save
    with open("output/results.json", "w") as jf:
        json.dump(out, jf, indent=2)

    with open("output/results.txt", "w") as tf:
        for r in results:
            tf.write(f"{r['port']}/tcp OPEN | {r['service']} | {r['banner']}\n")

    print("\nSaved: output/results.json & output/results.txt")

if __name__ == "__main__":
    main()