import re


def parse_tellabs_8660_show_running_config(output):
    """Parse Tellabs 8660 'show running-config' output."""
    config_text = _extract_running_config_text(output)

    hostname = None
    router_id = None
    interfaces = []
    usernames = []

    for line in config_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("hostname "):
            hostname = stripped.split(None, 1)[1]
        elif stripped.startswith("router-id "):
            router_id = stripped.split(None, 1)[1]
        elif stripped.startswith("interface "):
            interfaces.append(stripped.split(None, 1)[1])
        elif stripped.startswith("username "):
            usernames.append(stripped)

    return {
        "hostname": hostname,
        "router_id": router_id,
        "interfaces": interfaces,
        "usernames": usernames,
        "raw_config": config_text,
    }


def _extract_running_config_text(output):
    start = output.find("show running-config")
    if start == -1:
        return output

    text = output[start:]
    lines = text.splitlines()
    if not lines:
        return ""

    body = []
    prompt_seen = False

    for line in lines[1:]:
        if not prompt_seen and "Generating running configuration" in line:
            prompt_seen = True
            continue

        if prompt_seen and re.search(r"^[A-Za-z0-9._-]+#", line.strip()):
            break

        if prompt_seen:
            body.append(line)

    if not body:
        return "\n".join(lines[1:]).strip("\n")

    return "\n".join(body).strip("\n")
