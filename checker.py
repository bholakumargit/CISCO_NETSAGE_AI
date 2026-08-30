"""
NetSage AI - deterministic network troubleshooting checks.
This checker does not replace AI. It validates common configuration clues.
"""

import ipaddress
import re

def check_case(case):
    evidence = (case.get("evidence") or "").lower()
    symptom = (case.get("symptom") or "").lower()
    findings = []

    if "administratively down" in evidence or "shutdown" in evidence:
        findings.append("Interface appears administratively down.")
    if ("missing" in evidence and "route" in evidence) or "no route" in evidence or "route" in evidence and "not in table" in evidence:
        findings.append("A routing entry appears to be missing.")
    if "gateway" in evidence and ("different subnet" in evidence or "mismatch" in evidence or "wrong" in evidence):
        findings.append("Default gateway does not match the host subnet/design.")
    if "255.255.255.128" in evidence or "wrong subnet mask" in evidence or "incorrect mask" in evidence:
        findings.append("Subnet mask may not match the network design.")
    if "administratively down" in evidence or "interface is down" in evidence:
        findings.append("Interface is down and should be verified before further diagnosis.")
    if "vlan" in evidence and "absent" in evidence:
        findings.append("Required VLAN appears to be missing.")
    if "native vlan mismatch" in evidence or ("native vlan" in evidence and "mismatch" in evidence):
        findings.append("Native VLAN mismatch detected.")
    if "allowed" in evidence and "absent" in evidence and "trunk" in evidence:
        findings.append("A required VLAN may be missing from the trunk allowed list.")
    if "no ip helper-address" in evidence:
        findings.append("DHCP relay/helper address is missing.")
    if "pool exhausted" in evidence:
        findings.append("DHCP address pool is exhausted.")
    if "duplicate" in evidence or "changing mac" in evidence:
        findings.append("Possible duplicate IP address.")
    if "deny tcp" in evidence or "deny ip" in evidence:
        findings.append("ACL contains a deny rule relevant to the case.")
    if "wrong outside interface" in evidence or "wrong global" in evidence:
        findings.append("NAT configuration contains a likely interface/address mismatch.")
    if "wrong dns" in evidence or "dns server" in evidence and "wrong" in evidence:
        findings.append("DNS server setting may be incorrect.")
    if "wrong network" in evidence:
        findings.append("DHCP pool network does not match the intended subnet.")
    if "wrong vlan" in evidence or "assigned to the wrong vlan" in evidence:
        findings.append("Switch port/VLAN assignment is inconsistent with the design.")
    if "speed/duplex" in evidence:
        findings.append("Speed/duplex mismatch is indicated.")

    return findings

if __name__ == "__main__":
    sample = {
        "symptom": "PC cannot connect",
        "evidence": "show interfaces Gi0/3: administratively down"
    }
    print("Sample checker result:")
    for item in check_case(sample):
        print("-", item)
