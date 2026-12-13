# MQTT security

## Concepts

Unauthenticated brokers, plaintext connections and overly broad topic permissions create security risks. TLS protects transport when correctly configured; authentication and topic authorization address different risks.

## Investigation guidelines

Traffic metadata alone cannot establish authentication failures, unauthorized topic access or message tampering. Consult broker configuration and logs.

## Recommended actions

Use authenticated clients, TLS, scoped topic permissions and isolated networks. The anonymous lab broker is not a production configuration.

## Evidence limitations

Treat this document as general guidance, not evidence that a specific incident occurred. Report missing information explicitly.

## Reference for further verification

https://mosquitto.org/documentation/
