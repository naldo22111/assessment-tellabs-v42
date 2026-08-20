import re


def parse_tellabs_8660_show_ip_route(output):
    """Parse Tellabs 8660 'show ip route' output."""
    routes = []

    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()
        if "show ip route" in lower:
            continue
        if "codes:" in lower or "gateway of last resort" in lower:
            continue

        protocol = None
        prefix = None
        next_hop = None
        interface = None

        # Typical format: "C 10.0.0.0/24 is directly connected, ge0/0"
        m_direct = re.match(r"^([A-Z*]+)\s+([0-9./]+)\s+is directly connected,\s+(.+)$", stripped)
        if m_direct:
            protocol = m_direct.group(1)
            prefix = m_direct.group(2)
            interface = m_direct.group(3).strip()
        else:
            # Typical format: "O 10.0.1.0/24 [110/2] via 10.0.0.1, ge0/1"
            m_via = re.match(r"^([A-Z*]+)\s+([0-9./]+).*\svia\s+([0-9.]+),\s+(.+)$", stripped)
            if m_via:
                protocol = m_via.group(1)
                prefix = m_via.group(2)
                next_hop = m_via.group(3)
                interface = m_via.group(4).strip()

        if not prefix:
            continue

        routes.append(
            {
                "protocol": protocol,
                "prefix": prefix,
                "next_hop": next_hop,
                "interface": interface,
                "raw": stripped,
            }
        )

    return routes
