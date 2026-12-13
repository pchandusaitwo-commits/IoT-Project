# Large payload and packet size anomalies

## Concepts

Increased packet size or mean packet size may indicate larger application messages, protocol overhead or changes in traffic composition. TCP segmentation means captured packet length is not the same as MQTT payload length.

## Investigation guidelines

Compare bytes per second, packet rate and mean packet size. Confirm application message sizes using authorized broker or protocol evidence. Do not infer exfiltration solely from large packets.

## Recommended actions

Review expected message formats and appropriate broker message-size limits.

## Evidence limitations

Treat this document as general guidance, not evidence that a specific incident occurred. Report missing information explicitly.

## Reference for further verification

https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
