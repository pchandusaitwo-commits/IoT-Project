# False positives and uncertainty

## Concepts

A false positive occurs when benign activity is classified as abnormal. Startup traffic, reconnects, legitimate bursts, software changes and training distribution differences can cause alerts.

## Investigation guidelines

Review multiple windows and independent evidence. The security test endpoint may generate authorized abnormal traffic. A model trained on lab scenarios may not generalize to production networks.

## Recommended actions

Record analyst feedback, evaluate on independent sessions and avoid changing thresholds without validation.

## Evidence limitations

Treat this document as general guidance, not evidence that a specific incident occurred. Report missing information explicitly.

## Reference for further verification

https://csrc.nist.gov/pubs/sp/800/94/final
