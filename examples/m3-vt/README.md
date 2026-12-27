<!-- SPDX-License-Identifier: Apache-2.0 -->
# Local PAHO example

Call TemperatureMessage.read from an existing MQTT v3 messageArrived callback after authentication and per-topic consent. The filter accepts one Celsius frame and rejects retained and flagged duplicate messages. An unset duplicate flag cannot establish uniqueness. The receiving host must deduplicate stable event keys and verify event time, units and calibration before review. No connection is created.

Run `python3 check.py` with JDK 21 to exercise the policy against tiny test doubles. For an additional byte-for-byte source check, pass the path to a local [pinned checkout](https://github.com/eclipse-paho/paho.mqtt.java/tree/9c742c1d83e71132452e08d325e5a90d1631c302) as the sole argument. With the checkout, the test compiles the actual pinned MqttMessage class. The checks never install dependencies or contact a service. SDK integration and real input quality require separate qualification.
