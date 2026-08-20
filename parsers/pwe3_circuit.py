def parse_tellabs_8660_show_pwe3_circuit(output):
    """Parse Tellabs 8660 'show pwe3 circuit' output."""
    circuits = []

    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()
        if "show pwe3 circuit" in lower:
            continue

        if stripped.startswith("pwe3 circuit "):
            parts = stripped.split()
            circuits.append(
                {
                    "name": parts[2] if len(parts) > 2 else None,
                    "vc_id": parts[3] if len(parts) > 3 else None,
                    "encapsulation": parts[4] if len(parts) > 4 else None,
                    "signaling": parts[5] if len(parts) > 5 else None,
                    "raw": stripped,
                }
            )
            continue

        # Fallback for tabular circuit rows.
        parts = stripped.split()
        if len(parts) >= 3 and parts[0].isdigit():
            circuits.append(
                {
                    "name": None,
                    "vc_id": parts[0],
                    "encapsulation": parts[1] if len(parts) > 1 else None,
                    "signaling": parts[2] if len(parts) > 2 else None,
                    "raw": stripped,
                }
            )

    return circuits
