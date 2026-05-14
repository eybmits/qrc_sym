Subject: IBM Quantum Open Plan 180-minute promotion not available despite >20 min usage

Category/topic: Account / Billing and usage / Qiskit Runtime / IBM Quantum Open Plan promotion
Severity: Low / Severity 4

Hello IBM Cloud / IBM Quantum Support,

I am trying to opt in to the IBM Quantum Open Plan one-time promotion for 180 minutes over 12 months. The IBM Quantum Platform side panel says the requirements are:

1. An upgraded non-trial account
2. 20 minutes of Open Plan usage over the past 12 months

The UI shows the requirements list, but at the bottom of the panel it reports:

"You are not yet eligible to receive this promotion."

Could you please check why the `open_refresh` promotion is not available for my account, or whether the account still needs to be marked/upgraded differently?

Observed account / usage state:

- IBM Quantum Platform instance name: open-instance
- Plan: Open Plan
- Pricing type shown by Qiskit Runtime: free
- Backend access includes: ibm_fez, ibm_marrakesh, ibm_kingston
- Qiskit Runtime account/channel: ibm_quantum_platform
- Open Plan usage reported by Qiskit Runtime: 1678 seconds (~28 minutes), so above the 20-minute threshold
- Usage limit still reported by Qiskit Runtime: 600 seconds
- Usage remaining: 0 seconds
- Usage limit reached: true

Relevant API observations:

- `QiskitRuntimeService.usage()` reports `usage_consumed_seconds=1678`, `usage_limit_seconds=600`, and `usage_limit_reached=True`.
- The IBM Quantum Platform promotion endpoint for my account returns an empty promotions list:

  GET /api/v1/accounts/<account-id>/promotions
  Response:
  {"promotions": []}

- The Open Plan request panel is reachable at:
  https://quantum.cloud.ibm.com/instances?modal=open_plan_request_time

- The panel itself displays the requirement text, but the submit action is disabled and the UI says I am not yet eligible.

Recent Open Plan jobs that consumed runtime:

- d82qidugbeec73am5bh0 — DONE
- d82qienoha1c73bltst0 — DONE
- d82qif6gbeec73am5bj0 — DONE
- d82qifugbeec73am5bk0 — DONE
- d82qigfoha1c73bltt10 — DONE
- d82qih7oha1c73bltt20 — QUEUED at time of checking
- d82qihg0bvlc73d2l6f0 — QUEUED at time of checking

What I expected:

After exceeding 20 minutes of Open Plan usage, the `open_refresh` promotion should become available so that I can accept the terms and request the 180-minute one-time allotment.

What happened instead:

The account still shows the old 600-second Open Plan limit, and the promotion endpoint returns no available promotion.

Could you please verify whether:

1. The account is recognized as an upgraded non-trial account for the Open Plan promotion.
2. The 20-minute usage threshold has been counted correctly.
3. The `open_refresh` promotion can be enabled for this account, or whether any account/billing setting is missing.

Please let me know if you need the full account CRN or screenshots; I can provide them through the secure support case interface.

Thank you.
