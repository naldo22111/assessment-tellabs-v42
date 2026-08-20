def parse_tellabs_8660_show_ip_interface_brief(output):
    """Parse Tellabs 8660 'show ip interface brief' output."""
    rows = []

    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()
        if "interface" in lower and "address" in lower:
            continue

        if "show ip interface brief" in lower:
            continue

        parts = stripped.split()
        if len(parts) < 3:
            continue

        interface = parts[0]
        ip_address = parts[1]
        state = parts[-2] if len(parts) >= 4 else None
        protocol = parts[-1] if len(parts) >= 4 else None

        rows.append(
            {
                "interface": interface,
                "ip_address": ip_address,
                "state": state,
                "protocol": protocol,
                "raw": stripped,
            }
        )

    return rows
