def save_results(target, open_ports, banners):
    with open("output/results.txt", "w") as f:
        f.write(f"Scan Results for {target}\n\n")

        for port in open_ports:
            banner = banners.get(port, "Unknown")
            f.write(f"Port {port} OPEN | Service: {banner}\n")