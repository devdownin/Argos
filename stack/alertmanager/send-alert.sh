#!/bin/sh
# Posts one firing alert to Alertmanager. Alertmanager notifies Argos Supervisor after group_wait, then again after
# repeat_interval: the first delivery opens an investigation, the next ones are duplicates of it.
set -eu
AM=${ALERTMANAGER_URL:-http://alertmanager:9093}
alert='[{"labels":{"alertname":"KafkaConsumerLag","topic":"orders-events","consumergroup":"billing","severity":"critical"},
         "annotations":{"summary":"Consumer group billing is falling behind on orders-events"}}]'
curl -fsS -X POST -H 'Content-Type: application/json' --data "$alert" "$AM/api/v2/alerts"
echo "Alert posted to $AM. Argos Supervisor receives it within a few seconds; the repeat after 1 minute is a duplicate."
echo "Check: curl -H 'Authorization: Bearer <KEX_AGENT_API_KEY>' http://localhost:8081/api/agent/investigations"
