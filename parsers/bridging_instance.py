def parse_tellabs_8660_show_bridging_instance(output):
    """Parse Tellabs 8660 'show bridging-instance' output."""
    instances = []
    current = None

    for line in output.splitlines():
        raw = line.rstrip("\n")
        stripped = raw.strip()
        if not stripped:
            continue

        lower = stripped.lower()
        if "show bridging-instance" in lower:
            continue

        if lower.startswith("bridging-instance "):
            if current:
                instances.append(current)
            name = stripped.split(None, 1)[1]
            current = {"name": name, "lines": []}
            continue

        if current is None:
            parts = stripped.split()
            if len(parts) >= 2 and parts[0].isdigit():
                instances.append(
                    {
                        "name": parts[0],
                        "state": parts[1],
                        "raw": stripped,
                    }
                )
            continue

        current["lines"].append(stripped)

    if current:
        instances.append(current)

    return instances
