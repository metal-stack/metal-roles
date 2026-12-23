#!/usr/bin/env python3
"""Converts the active leases of an isc-dhcp-server to a kea-dhcp-server lease file."""
import argparse
import calendar
import ipaddress
import json
import os
import string
import sys
import tempfile
import time

HEADER = "address,hwaddr,client_id,valid_lifetime,expire,subnet_id,fqdn_fwd,fqdn_rev,hostname,state,user_context"


def parse_octets(value):
    """Parses octets like ac:1f:6b:35:ac:62, returns None if the value has another format."""
    octets = value.split(":")
    if not all(len(octet) in (1, 2) and all(c in string.hexdigits for c in octet) for octet in octets):
        return None
    return bytes(int(octet, 16) for octet in octets)


def unescape(value):
    """Resolves the escapes of the isc-dhcp-server, which are three octal digits or a single character."""
    result, i = "", 0
    while i < len(value):
        octal = value[i + 1:i + 4]
        if value[i] != "\\" or i + 1 == len(value):
            result += value[i]
            i += 1
        elif len(octal) == 3 and all(c in string.octdigits for c in octal):
            result += chr(int(octal, 8))
            i += 4
        else:
            result += value[i + 1]
            i += 2
    return result


def parse_uid(value):
    if value.startswith('"') and value.endswith('"') and len(value) > 1:
        return unescape(value[1:-1]).encode("latin-1")
    uid = parse_octets(value)
    if uid is None:
        raise ValueError(f"unsupported uid: {value}")
    return uid


def parse_date(value):
    # <weekday> <date> <time>
    tokens = value.split()
    if len(tokens) != 3:
        raise ValueError(f"unsupported date: {value}")
    return calendar.timegm(time.strptime(" ".join(tokens[1:]), "%Y/%m/%d %H:%M:%S"))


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
        mac = parse_octets(lease.get("hardware ethernet", ""))
        if mac is None or len(mac) != 6:
            skipped["without mac"].append(ip)
            continue
        selected.append({
            "ip": ip, "mac": mac.hex(":"), "starts": starts, "ends": ends,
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
