import ipaddress
import json
import re
from pathlib import Path

from .common import BenchError, is_number

CALL = re.compile(r"\b(connect|sendto|sendmsg|sendmmsg)\(")
FAMILY = re.compile(r"sa_family=(AF_\w+)")
ADDRESS = re.compile(r'inet_addr\("([^"]+)"\)|inet_pton\(AF_INET6, "([^"]+)"')
TRACED = re.compile(r"\b(socket|bind|listen|connect)\(")
BENCH_FIELDS = ("threads", "cold_load_s", "peak_rss_gib", "decode_tok_s")


def is_loopback(address):
    ip = ipaddress.ip_address(address)
    return (getattr(ip, "ipv4_mapped", None) or ip).is_loopback


def is_external(line, call):
    families = FAMILY.findall(line)
    if not families:
        return call == "connect"
    if set(families) <= {"AF_UNIX", "AF_NETLINK", "AF_UNSPEC"}:
        return False
    addresses = [a or b for a, b in ADDRESS.findall(line)]
    try:
        return not addresses or not all(is_loopback(a) for a in addresses)
    except ValueError:
        return True


def scan(lines):
    connects, external, traced = 0, [], False
    for line in lines:
        traced = traced or bool(TRACED.search(line))
        call = CALL.search(line)
        if not call:
            continue
        connects += call.group(1) == "connect"
        if is_external(line, call.group(1)):
            external.append(line.strip())
    return connects, external, traced


def score(straces, bench):
    connects, external = 0, []
    for path in straces:
        c, e, traced = scan(Path(path).read_text(encoding="utf-8", errors="replace").splitlines())
        if not traced:
            raise BenchError(f"{path}: no network syscalls found; an empty or wrong trace is not evidence")
        connects += c
        external += e
    rows = json.loads(Path(bench).read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise BenchError("bench: expected a non-empty list")
    for row in rows:
        for field in BENCH_FIELDS:
            if not isinstance(row, dict) or not is_number(row.get(field)) or row[field] <= 0:
                raise BenchError(f"bench: every row needs a positive {field}")
    return {"track": "airgap_g10_v1", "passed": not external, "connect_calls": connects,
            "external_calls": len(external), "external_examples": external[:5],
            "speed": [{f: row[f] for f in BENCH_FIELDS} for row in rows]}
