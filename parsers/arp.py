# parsers/arp.py

class ArpEntry:
    def __init__(self, interface, ip, mac):
        self.interface = interface
        self.ip = ip
        self.mac = mac


def parse_tellabs_8660_show_arp(output):
    """Parse Tellabs 8660 'show arp' output.

    Returns a list of ArpEntry(interface, ip, mac), ignoring incomplete rows.
    """
    entries = []

    for raw_line in output.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        lower_line = line.lower()
        if "incomplete" in lower_line:
            continue

        parts = line.split()
        if len(parts) < 3:
            continue

        # Ignore common headers/separators.
        if any(token in lower_line for token in ("interface", "address", "mac", "------")):
            continue

        ip = None
        ip_index = -1
        mac = None
        mac_index = -1

        for idx, token in enumerate(parts):
            if ip is None and _is_ipv4(token):
                ip = token
                ip_index = idx
                continue

            if mac is None and _is_mac(token):
                mac = token.lower().replace("-", ":")
                mac_index = idx

        if not ip or not mac:
            continue

        interface = None

        # Most outputs place interface before IP.
        if ip_index > 0:
            candidate = parts[ip_index - 1]
            if not _is_ipv4(candidate) and not _is_mac(candidate):
                interface = candidate

        # Fallback for formats where interface appears after MAC.
        if interface is None and mac_index + 1 < len(parts):
            candidate = parts[mac_index + 1]
            if not _is_ipv4(candidate) and not _is_mac(candidate):
                interface = candidate

        if interface is None:
            continue

        entries.append(ArpEntry(interface=interface, ip=ip, mac=mac))

    return entries


def _is_ipv4(value):
    octets = value.split(".")
    if len(octets) != 4:
        return False

    for octet in octets:
        if not octet.isdigit():
            return False
        num = int(octet)
        if num < 0 or num > 255:
            return False

    return True


def _is_mac(value):
    normalized = value.replace("-", ":")
    groups = normalized.split(":")
    if len(groups) != 6:
        return False

    for group in groups:
        if len(group) != 2:
            return False
        if not all(ch in "0123456789abcdefABCDEF" for ch in group):
            return False

    return True