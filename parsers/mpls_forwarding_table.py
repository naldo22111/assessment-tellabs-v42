import re


def parse_tellabs_8660_show_mpls_forwarding_table(output):
    """Parse Tellabs 8660 'show mpls forwarding-table' output."""
    rows = []

    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()
        if "show mpls forwarding-table" in lower:
            continue
        if "local" in lower and "outgoing" in lower and "prefix" in lower:
            continue

        parts = re.split(r"\s{2,}|\t+", stripped)
        if len(parts) < 2:
            continue

        # Keep generic fields because column names can vary by release.
        rows.append(
            {
                "local_label": parts[0],
                "outgoing_label": parts[1] if len(parts) > 1 else None,
                "prefix": parts[2] if len(parts) > 2 else None,
                "next_hop": parts[3] if len(parts) > 3 else None,
                "out_interface": parts[4] if len(parts) > 4 else None,
                "raw": stripped,
            }
        )

    return rows
