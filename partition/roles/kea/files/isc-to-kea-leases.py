#!/usr/bin/env python3
"""Converts the active leases of an isc-dhcp-server to a kea-dhcp-server lease file."""
import argparse
import calendar
import ipaddress
import json
import os
import re
import sys
import tempfile
import time

HEADER = "address,hwaddr,client_id,valid_lifetime,expire,subnet_id,fqdn_fwd,fqdn_rev,hostname,state,user_context"

MAC = re.compile(r"^[0-9a-f]{2}(:[0-9a-f]{2}){5}$")
DATE = re.compile(r"^\d \d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}$")
HEX_ID = re.compile(r"^[0-9a-fA-F]{1,2}(:[0-9a-fA-F]{1,2})*$")
ESCAPE = re.compile(r"\\([0-7]{3}|.)", re.DOTALL)


def parse_uid(value):
    if value.startswith('"') and value.endswith('"') and len(value) > 1:
        unescaped = ESCAPE.sub(lambda m: chr(int(m[1], 8)) if len(m[1]) == 3 else m[1], value[1:-1])
        return unescaped.encode("latin-1")
    if HEX_ID.match(value):
        return bytes(int(octet, 16) for octet in value.split(":"))
    raise ValueError(f"unsupported uid: {value}")


def parse_date(value):
    if not DATE.match(value):
        raise ValueError(f"unsupported date: {value}")
    return calendar.timegm(time.strptime(value[2:], "%Y/%m/%d %H:%M:%S"))


def parse(text):
    """Returns the last entry of every address, the lease file is written append-only."""
    leases, ip, lease = {}, None, None
    # not splitlines, which also splits at other control characters
    for number, line in enumerate(text.split("\n"), start=1):
        if line.startswith("lease "):
            if lease is not None:
                raise ValueError(f"line {number}: previous lease was not closed")
            ip, lease = str(ipaddress.IPv4Address(line.split()[1])), {}
        elif line.startswith("}") and lease is not None:
            # moves the address to the end, so the order is the one of the last entries
            leases.pop(ip, None)
            leases[ip] = lease
            lease = None
        elif lease is not None:
            statement = line.strip()
            if not statement.endswith(";"):
                continue
            for key in ("starts", "ends", "binding state", "hardware ethernet", "uid"):
                if statement.startswith(key + " "):
                    lease[key] = statement[len(key) + 1:-1].strip()
    if lease is not None:
        raise ValueError("last lease was not closed")
    return leases


def select(leases, now):
    selected, skipped = [], {"inactive": [], "expired": [], "without mac": []}
    for ip, lease in leases.items():
        if lease.get("binding state") != "active":
            skipped["inactive"].append(ip)
            continue
        starts, ends = (parse_date(lease.get(key, "")) for key in ("starts", "ends"))
        if ends <= now:
            skipped["expired"].append(ip)
            continue
        mac = lease.get("hardware ethernet", "").lower()
        if not MAC.match(mac):
            skipped["without mac"].append(ip)
            continue
        selected.append({
            "ip": ip, "mac": mac, "starts": starts, "ends": ends,
            "uid": parse_uid(lease["uid"]) if "uid" in lease else b"",
        })
    return selected, skipped


def convert(text, now):
    leases, skipped = select(parse(text), now)
    rows = [HEADER]
    for lease in leases:
        lifetime = lease["ends"] - lease["starts"]
        # kea corrects the subnet id when it loads the leases, see sanity-checks in the kea config
        rows.append(f"{lease['ip']},{lease['mac']},{lease['uid'].hex(':')},{lifetime},{lease['ends']},1,0,0,,0,")
    return "\n".join(rows) + "\n", {"converted": [lease["ip"] for lease in leases], "skipped": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()

    with open(args.input, encoding="latin-1", newline="\n") as f:
        text = f.read()
    try:
        content, summary = convert(text, time.time())
    except ValueError as e:
        sys.exit(f"unable to convert {args.input}: {e}")

    # never leave a partial lease file behind
    fd, temporary = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(args.output)))
    with os.fdopen(fd, "w", encoding="ascii") as f:
        f.write(content)
    os.chmod(temporary, 0o644)
    os.replace(temporary, args.output)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
