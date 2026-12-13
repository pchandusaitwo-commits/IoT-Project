# High-rate traffic

## Concepts

Elevated packets per second may reflect frequent telemetry, retries, bursts or unwanted traffic. Sustained increases in bytes per second can accompany increased packet rates.

## Investigation guidelines

Compare several windows with a device-specific baseline. Check broker load, connection logs and whether other devices are affected. High rate alone does not prove denial of service.

## Recommended actions

Review publishing configuration, investigate retries and consider authorized rate limits if appropriate.

## Evidence limitations

Treat this document as general guidance, not evidence that a specific incident occurred. Report missing information explicitly.

## Reference for further verification

https://csrc.nist.gov/pubs/sp/800/94/final
