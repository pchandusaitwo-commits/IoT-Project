# MQTT protocol

## Concepts

MQTT uses a publish-subscribe architecture. Clients publish to topics and brokers distribute messages to subscribers. TCP port 1883 is commonly used for unencrypted MQTT. QoS 0, 1 and 2 provide different delivery guarantees.

## Investigation guidelines

TCP acknowledgments, MQTT acknowledgments, connection setup and keepalive traffic contribute to packet counts. A packet is not necessarily a complete MQTT message.

## Recommended actions

Check broker logs, client identities, topics and connection state when available.

## Evidence limitations

Treat this document as general guidance, not evidence that a specific incident occurred. Report missing information explicitly.

## Reference for further verification

https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
