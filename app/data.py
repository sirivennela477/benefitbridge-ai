"""Fictional data. No actual members, PHI, or employer information."""
POLICIES = {
    "oak": [
        {"id": "OAK-101", "title": "Preventive visits", "text": "Under the fictional Oak plan, routine preventive visits are covered at 100% in-network with no copay. Confirm the provider is in-network.", "tags": ["preventive", "routine", "annual", "checkup", "wellness", "visit"]},
        {"id": "OAK-102", "title": "Specialist copay", "text": "The fictional Oak plan has a $40 in-network specialist office visit copay. Out-of-network coverage must be confirmed separately.", "tags": ["specialist", "copay", "office", "referral"]},
        {"id": "OAK-103", "title": "Claims review", "text": "Oak members may request review of a claim decision within 180 days of the explanation of benefits. Review requests are handled by the benefits office.", "tags": ["claim", "review", "appeal", "denial", "denied"]},
    ],
    "cedar": [
        {"id": "CED-201", "title": "Preventive visits", "text": "The fictional Cedar plan covers routine preventive visits at 100% in-network. Non-preventive services during the same visit may be billed separately.", "tags": ["preventive", "routine", "annual", "checkup", "wellness", "visit"]},
        {"id": "CED-202", "title": "Specialist copay", "text": "The fictional Cedar plan has a $25 in-network specialist office visit copay. Check whether a referral is required before the appointment.", "tags": ["specialist", "copay", "office", "referral"]},
        {"id": "CED-203", "title": "Claims review", "text": "Cedar members may submit a claim-review request within 120 days of the explanation of benefits. The benefits office can explain the review process.", "tags": ["claim", "review", "appeal", "denial", "denied"]},
    ],
}
CLAIMS = {
    "oak": {
        "CLM-1001": {"id": "CLM-1001", "status": "In review", "next_step": "Await the fictional administrator's review."},
        "CLM-1002": {"id": "CLM-1002", "status": "Processed", "next_step": "Review the fictional explanation of benefits."},
    },
    "cedar": {
        "CLM-2001": {"id": "CLM-2001", "status": "Processed", "next_step": "Review the fictional explanation of benefits."},
    },
}
