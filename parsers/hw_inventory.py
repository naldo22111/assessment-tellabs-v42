import re


def parse_tellabs_8660_show_hw_inventory(output):
    """Parse Tellabs 8660 'show hw-inventory' output."""
    node = None
    platform = None
    subrack_address = None
    active_control_unit = None

    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        if "show hw-inventory" in stripped.lower():
            continue

        m_node = re.search(
            r"This is node\s+(\d+)\s+of type\s+([^\s]+)\s+and subrack address\s+(\d+)",
            stripped,
        )
        if m_node:
            node = int(m_node.group(1))
            platform = m_node.group(2)
            subrack_address = int(m_node.group(3))
            continue

        m_ctrl = re.search(r"Control unit\s+(\d+)\s+is active", stripped)
        if m_ctrl:
            active_control_unit = int(m_ctrl.group(1))

    return {
        "node": node,
        "platform": platform,
        "subrack_address": subrack_address,
        "active_control_unit": active_control_unit,
    }
