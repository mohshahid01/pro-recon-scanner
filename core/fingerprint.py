import socket

COMMON_PROBES = {
    80: b"HEAD / HTTP/1.0\r\n\r\n",
    443: b"\r\n",  # TLS often won't give plain banner
    22: b"\r\n",
    21: b"\r\n",
}

def grab_banner(target_ip: str, port: int, timeout: float = 2.0) -> str:
    s = socket.socket()
    s.settimeout(timeout)
    try:
        s.connect((target_ip, port))
        probe = COMMON_PROBES.get(port, b"\r\n")
        try:
            s.sendall(probe)
        except Exception:
            pass
        data = s.recv(1024)
        return data.decode(errors="ignore").strip() or "Unknown"
    except Exception:
        return "Unknown"
    finally:
        s.close()

def basic_fingerprint(port: int, banner: str) -> str:
    b = banner.lower()
    if port in (80, 8080) or "http" in b:
        return "HTTP Service"
    if port == 443 or "tls" in b or "ssl" in b:
        return "HTTPS/TLS Service"
    if port == 22 or "ssh" in b:
        return "SSH"
    if port == 21 or "ftp" in b:
        return "FTP"
    if port == 25 or "smtp" in b:
        return "SMTP"
    return "Unknown"