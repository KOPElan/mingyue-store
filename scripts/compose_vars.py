"""Check references in Compose values without loading any host environment."""
import re

import yaml

BUILTIN_VARS = {"PUID", "PGID", "TZ", "UMASK", "APP_ID", "AppID"}
NAME = r"[A-Za-z_][A-Za-z0-9_]*"
# Consume escaped pairs first. Leave operator operands for nested references.
TOKEN = re.compile(rf"\$\$|\$({NAME})|\$\{{({NAME})(?=\}}|:?[?+-])")


def compose_vars(text):
    names = set()
    seen = set()
    # Walk nodes, not constructed Python objects. Keep duplicate keys, anchors
    # and tagged values, but never interpret comments or mapping keys as data.
    pending = list(yaml.compose_all(text, Loader=yaml.SafeLoader))
    while pending:
        node = pending.pop()
        if node is None or node in seen:
            continue
        seen.add(node)
        if isinstance(node, yaml.MappingNode):
            pending.extend(value for _, value in node.value)
        elif isinstance(node, yaml.SequenceNode):
            pending.extend(node.value)
        else:
            for match in TOKEN.finditer(node.value):
                if name := match[1] or match[2]:
                    names.add(name)
    return names


def undeclared_vars(text, fields):
    declared = {f["key"] for f in fields if isinstance(f, dict) and f.get("key")}
    return sorted(compose_vars(text) - BUILTIN_VARS - declared)
