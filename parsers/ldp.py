import re


def parse_tellabs_8660_show_ldp(output):
    """Parse Tellabs 8660 'show ldp' output."""
    peers = []

    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()
        if "show ldp" in lower:
            continue

        # Generic match for lines that contain at least one IPv4, usually peer/session rows.
        ips = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", stripped)
        if not ips:
            continue

        peers.append(
            {
                "peer": ips[0],
                "transport_address": ips[1] if len(ips) > 1 else None,
                "state": _extract_ldp_state(stripped),
                "raw": stripped,
            }
        )

    return peers


def _extract_ldp_state(line):
    for token in line.split():
        upper = token.upper()
        if upper in {"OPERATIONAL", "UP", "DOWN", "INITIALIZED", "NONOPERATIONAL"}:
            return upper
    return None
