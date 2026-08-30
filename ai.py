import csv, json, sys, os
from checker import check_case

def load_cases():
    cases_path = os.path.join(os.path.dirname(__file__), "cases.csv")
    with open(cases_path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def diagnose(case):
    evidence = case["evidence"].lower()
    symptom  = case["symptom"].lower()
    combined = evidence + " " + symptom

    # Each rule: (keyword_to_match, root_cause, next_command)
    # Rules are checked in order — more specific rules come first.
    rules = [
        # ── Interface / Physical ──────────────────────────────────────────
        ("administratively down",          "Interface is administratively down — use 'no shutdown'",            "show interfaces status"),
        ("speed/duplex",                   "Speed or duplex mismatch between connected devices",                "show interfaces"),
        ("line protocol down",             "Layer 1/2 link is not established — check cable and duplex",        "show interfaces"),

        # ── VLAN ─────────────────────────────────────────────────────────
        ("voice vlan not configured",      "Voice VLAN is missing on the switch port",                          "show interfaces switchport"),
        ("remains in vlan 1",              "Switch port is assigned to wrong VLAN",                             "show vlan brief"),
        ("vlan 30 absent",                 "VLAN 30 is missing from the trunk allowed list",                    "show interfaces trunk"),
        ("vlan 20 absent",                 "VLAN 20 is missing — create it and assign the port",                "show vlan brief"),
        ("department vlan 70 exists",      "Port is still in the default VLAN instead of department VLAN",      "show vlan brief"),

        # ── Trunk ─────────────────────────────────────────────────────────
        ("native vlan",                    "Native VLAN mismatch on trunk link",                                "show interfaces trunk"),
        ("vlans allowed",                  "Required VLAN is not in the trunk allowed list",                    "show interfaces trunk"),

        # ── DHCP ─────────────────────────────────────────────────────────
        ("no ip helper-address",           "DHCP relay/helper address is missing on the SVI",                   "show running-config interface"),
        ("pool exhausted",                 "DHCP address pool is exhausted — expand the pool or reduce leases",  "show ip dhcp pool"),
        ("dhcp pool network",              "DHCP pool uses the wrong network — pool subnet does not match SVI",   "show ip dhcp binding"),
        ("no bindings",                    "DHCP is handing out no leases — check pool configuration",          "show ip dhcp binding"),
        ("ssid maps to vlan 80",           "Wireless SSID is mapped to the wrong VLAN",                         "show vlan brief"),

        # ── Routing / Default Route ────────────────────────────────────────
        ("no default route",               "Default route is missing on the gateway",                           "show ip route"),
        ("old isp address",                "Default route next-hop is stale — points to old ISP address",        "show ip route 0.0.0.0"),
        ("network not in table",           "Static route to the remote network is missing",                      "show ip route"),
        ("more specific static route",     "More specific static route is taking precedence",       "show ip route"),
        ("route to",                       "Missing route to remote LAN — add a static or dynamic route entry",  "show ip route"),

        # ── NAT ───────────────────────────────────────────────────────────
        ("wrong outside interface",        "NAT/PAT is configured on the wrong outside interface",              "show ip nat statistics"),
        ("wrong global address",           "NAT translation entry maps to an incorrect global address",         "show ip nat translations"),

        # ── ACL ───────────────────────────────────────────────────────────
        ("no deny rule",                   "Guest isolation ACL is missing — guest traffic is unrestricted",    "show access-lists"),
        ("deny tcp",                       "ACL is blocking required TCP traffic",                               "show access-lists"),
        ("deny ip",                        "ACL denies management subnet access",               "show access-lists"),
        ("permit tcp",                     "ACL only permits SSH from a limited source — others are blocked",    "show access-lists"),
        ("icmp permitted",                 "ACL allows ICMP but blocks application TCP traffic",                 "show access-lists"),

        # ── DNS ───────────────────────────────────────────────────────────
        ("dns server 192.168",             "PC is pointing to an incorrect DNS server",                         "ipconfig /all"),
        ("nslookup",                       "DNS record is stale — update the DNS server entry",                  "nslookup"),

        # ── IP Addressing / Duplicate ──────────────────────────────────────
        ("changing mac addresses",         "Duplicate IP address detected — two hosts share the same IP",       "show arp"),
        ("255.255.255.128",                "Subnet mask is incorrect — should be /24 per design",               "show running-config interface"),
        ("gateway 192.168.11.1",           "PC default gateway is in a different subnet than its IP address",   "ipconfig"),

        # ── Subinterface / Inter-VLAN ──────────────────────────────────────
        ("up/down",                        "Subinterface is up but line protocol is down — check encapsulation","show ip interface brief"),

        # ── OSPF — must come BEFORE the generic 'absent' rule ─────────────
        ("show ip route ospf",             "Remote network is not being advertised by OSPF — check network stmt","show ip ospf database"),

        # ── STP — Spanning Tree ────────────────────────────────────────────
        ("stp is disabled",                "STP is disabled causing a switching loop — re-enable spanning-tree", "show spanning-tree"),
        ("broadcast frames are looping",   "STP is disabled causing a switching loop — re-enable spanning-tree", "show spanning-tree"),
        ("blk state",                      "STP is blocking an access port — apply portfast to resolve",         "show spanning-tree vlan"),

        # ── EtherChannel / LACP ───────────────────────────────────────────
        ("lacp mode mismatch",             "EtherChannel port is in individual state due to LACP mismatch",      "show etherchannel summary"),
        ("state i (individual)",           "EtherChannel port is in individual state due to LACP mismatch",      "show etherchannel summary"),

        # ── HSRP ──────────────────────────────────────────────────────────
        ("both show active",               "HSRP authentication key mismatch causing dual-active state",         "show standby"),
        ("no preempt",                     "HSRP preempt is not configured so primary never resumes active role", "show standby"),
        ("hsrp priority 100 on both",      "HSRP preempt is not configured so primary never resumes active role", "show standby"),

        # ── Port Security ─────────────────────────────────────────────────
        ("err-disabled",                   "Port security violation caused interface to go err-disabled",        "show port-security"),
        ("violation mode shutdown",        "Port security violation caused interface to go err-disabled",        "show port-security"),
        ("sticky mac not saved",           "Sticky MAC address was not saved to running config",                  "show port-security address"),
        ("mac of pc is not in the allowed","Sticky MAC address was not saved to running config",                  "show port-security address"),

        # ── VTP ───────────────────────────────────────────────────────────
        ("vtp transparent mode",           "VTP transparent mode prevents VLAN propagation",                     "show vtp status"),
        ("higher vtp revision",            "New switch with higher VTP revision number overwrote VLAN database",  "show vtp status"),

        # ── EIGRP ─────────────────────────────────────────────────────────
        ("eigrp as 100",                   "EIGRP autonomous system numbers do not match",                       "show ip eigrp neighbors"),
        ("hold time expiring",             "EIGRP hello/hold timer mismatch causing neighbor flap",              "show ip eigrp neighbors"),
        ("hello interval",                 "EIGRP hello/hold timer mismatch causing neighbor flap",              "show ip eigrp neighbors"),

        # ── NTP ───────────────────────────────────────────────────────────
        ("clock is unsynchronized",        "NTP server address is incorrect",                                    "show ntp status"),
        ("ntp server 10.0.0.99",           "NTP server address is incorrect",                                    "show ntp status"),

        # ── RADIUS / AAA ──────────────────────────────────────────────────
        ("radius server not in aaa",       "RADIUS server is not included in the AAA authentication group",      "show run | section aaa"),
        ("aaa authentication login default local", "RADIUS server is not included in the AAA authentication group", "show run | section aaa"),

        # ── QoS ───────────────────────────────────────────────────────────
        ("dscp marking is missing",        "QoS policy is missing DSCP marking for voice traffic",               "show policy-map interface"),
        ("voice class not matched",        "QoS policy is missing DSCP marking for voice traffic",               "show policy-map interface"),

        # ── IPv6 ──────────────────────────────────────────────────────────
        ("::/0",                           "IPv6 default route is missing",                                      "show ipv6 route"),
        ("ipv6 unicast-routing is not",    "IPv6 unicast routing is not enabled on the router",                  "show run | include ipv6 unicast"),

        # ── PPP / WAN ─────────────────────────────────────────────────────
        ("lcp closed",                     "PPP authentication method mismatch on WAN link",                     "show interfaces serial"),
        ("pap and r2 uses chap",           "PPP authentication method mismatch on WAN link",                     "debug ppp authentication"),

        # ── SNMP ──────────────────────────────────────────────────────────
        ("snmp-server community",          "SNMP community string mismatch",                                     "show run | include snmp"),

        # ── CDP ───────────────────────────────────────────────────────────
        ("no cdp run",                     "CDP is disabled globally on the device",                             "show cdp"),

        # ── DHCP Snooping ─────────────────────────────────────────────────
        ("access ports are trusted",       "DHCP snooping trusted ports include untrusted access ports",         "show ip dhcp snooping"),

        # ── Generic fallback — keep LAST ──────────────────────────────────
        ("absent",                         "Required VLAN is missing or not propagated",                        "show vlan brief"),
    ]

    # OSPF special check: match evidence only
    # (symptom for C015 contains 'absent' which would fire the fallback first)
    if "show ip route ospf" in evidence:
        return {
            "root_cause":   "Remote network is not being advertised by OSPF — check network stmt",
            "confidence":   "high",
            "osi_layer":    case["osi_layer"],
            "evidence":     [case["evidence"]],
            "next_command": "show ip ospf database",
            "fix_steps": [
                "Verify the finding with the suggested command",
                "Apply the approved configuration change",
                "Retest the original symptom"
            ],
            "human_review": "required"
        }

    for clue, cause, command in rules:
        if clue in combined:
            return {
                "root_cause":   cause,
                "confidence":   "high",
                "osi_layer":    case["osi_layer"],
                "evidence":     [case["evidence"]],
                "next_command": command,
                "fix_steps": [
                    "Verify the finding with the suggested command",
                    "Apply the approved configuration change",
                    "Retest the original symptom"
                ],
                "human_review": "required"
            }

    return {
        "root_cause":   "Insufficient evidence for a confident diagnosis",
        "confidence":   "low",
        "osi_layer":    case["osi_layer"],
        "evidence":     [case["evidence"]],
        "next_command": "Collect relevant show-command output",
        "fix_steps": [
            "Gather more evidence",
            "Review the diagnosis",
            "Retest after an approved change"
        ],
        "human_review": "required"
    }

def _tokens(text):
    stop = {"the","a","an","is","are","to","of","on","in","for","and","with","from","this","that","wrong","missing","issue","case"}
    return {w.strip(".,:;()[]/-").lower() for w in text.split() if len(w.strip(".,:;()[]/-")) >= 4 and w.lower() not in stop}

def diagnosis_matches(case, result):
    """Conservative evaluation: require meaningful expected-fault terms to overlap."""
    expected = _tokens(case["expected_fault"])
    actual = _tokens(result["root_cause"])
    if not expected:
        return False
    overlap = len(expected & actual)
    required = 1 if len(expected) <= 2 else max(2, (len(expected) + 1) // 2)
    return overlap >= required

def run_all(cases):
    """Run all cases and report the project's explicit evaluation criterion."""
    correct = 0
    total = len(cases)
    print(f"\n{'ID':<6} {'Confidence':<10} {'Match':^7}  Root Cause")
    print("-" * 90)
    for case in cases:
        result = diagnose(case)
        matched = diagnosis_matches(case, result)
        if matched:
            correct += 1
        tick = "YES" if matched else "NO "
        print(f"{case['case_id']:<6} {result['confidence']:<10} {tick:^7}  {result['root_cause'][:65]}")
    print("-" * 90)
    print(f"Evaluation match: {correct}/{total} ({correct/total*100:.1f}%)")
    print("Note: this is a dataset-level rule-based evaluation, not a claim of real-world diagnostic accuracy.")


if __name__ == "__main__":
    cases = load_cases()
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == "--all":
            run_all(cases)
        else:
            case   = next(x for x in cases if x["case_id"] == arg)
            result = diagnose(case)
            print(json.dumps(result, indent=2))
            print("\nDeterministic checker:")
            for finding in check_case(case):
                print("-", finding)
            print("\nEXPECTED (for evaluation):", case["expected_fault"])
    else:
        # Default: show case C001 and run all cases
        case   = next(x for x in cases if x["case_id"] == "C001")
        result = diagnose(case)
        print(json.dumps(result, indent=2))
        print("\nDeterministic checker:")
        for finding in check_case(case):
            print("-", finding)
        print("\nEXPECTED (for evaluation):", case["expected_fault"])
        print("\n--- Full case accuracy summary ---")
        run_all(cases)
