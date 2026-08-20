import re


def parse_tellabs_8660_show_ip_interface_description(output):
    """Parse Tellabs 8660 'show ip interface description' output."""
    rows = []

    for line in output.splitlines():
        stripped = line.rstrip()
        if not stripped.strip():
            continue

        lower = stripped.lower()
        if "show ip interface description" in lower:
            continue
        if "interface" in lower and "description" in lower:
            continue

        parts = re.split(r"\s{2,}", stripped.strip())
        if len(parts) < 2:
            continue

        interface = parts[0]
        ip_address = parts[1] if len(parts) > 1 else None
        admin_state = parts[2] if len(parts) > 2 else None
        oper_state = parts[3] if len(parts) > 3 else None
        description = parts[4] if len(parts) > 4 else ""

        rows.append(
            {
                "interface": interface,
                "ip_address": ip_address,
                "admin_state": admin_state,
                "oper_state": oper_state,
                "description": description,
                "raw": stripped.strip(),
            }
        )

    return rows
