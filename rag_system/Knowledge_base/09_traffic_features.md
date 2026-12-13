# IoTGuard traffic feature interpretation

## Concepts

The lab uses five-second feature windows. packets_per_second is observed source packet count divided by five; bytes_per_second is observed source bytes divided by five. packet_size is the latest captured packet length; mean_packet_size is the average captured packet length. unique_destinations counts distinct destination IPs. protocol_code represents the IP protocol number. is_new_destination indicates a newly observed destination. failed_delivery_ratio is unavailable in the current extractor.

## Investigation guidelines

Compare features with device-specific expectations. MQTT publish intervals are not packet rates. Broker-link capture does not reveal all network activity. The Random Forest score is a model estimate, not a calibrated certainty of compromise.

## Recommended actions

Use the saved model feature list, preserve raw observations and report unavailable measurements explicitly.

## Evidence limitations

Treat this document as general guidance, not evidence that a specific incident occurred. Report missing information explicitly.

## Reference for further verification

Local IoTGuard implementation (project-specific reference)
