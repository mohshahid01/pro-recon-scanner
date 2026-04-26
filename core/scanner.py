import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
from core.rate_limiter import RateLimiter

def _scan_one(target_ip: str, port: int, timeout: float, limiter: RateLimiter):
    limiter.wait()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        if s.connect_ex((target_ip, port)) == 0:
            return port
    finally:
        s.close()
    return None

def scan_ports(target_ip: str, ports: List[int], threads: int, timeout: float, rate: int) -> List[int]:
    limiter = RateLimiter(rate)
    open_ports = []
    with ThreadPoolExecutor(max_workers=threads) as ex:
        futures = [ex.submit(_scan_one, target_ip, p, timeout, limiter) for p in ports]
        for f in as_completed(futures):
            res = f.result()
            if res:
                open_ports.append(res)
    return sorted(open_ports)