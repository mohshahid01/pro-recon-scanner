import socket

def grab_banner(target, port):
    try:
        s = socket.socket()
        s.settimeout(2)
        s.connect((target, port))

        banner = s.recv(1024).decode().strip()
        s.close()
        return banner
    except:
        return "Unknown"