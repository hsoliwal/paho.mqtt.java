// SPDX-License-Identifier: Apache-2.0
import java.nio.charset.StandardCharsets;
import java.util.OptionalDouble;
import java.util.regex.Pattern;
import org.eclipse.paho.client.mqttv3.MqttMessage;

/** A local MQTT v3 messageArrived filter on one authenticated, preassigned topic. */
public final class TemperatureMessage {
    private static final Pattern FRAME = Pattern.compile("TEMPERATURE_C=(-?[0-9]{1,3}(?:[.][0-9]{1,6})?)");

    private TemperatureMessage() { }

    /** No receipt time or message ID is interpreted as a measurement time or source. */
    public static OptionalDouble read(boolean authorized, String assigned, String topic, MqttMessage message) {
        if (!authorized || assigned == null || assigned.isBlank() || !assigned.equals(topic)
                || assigned.contains("+") || assigned.contains("#") || message == null
                || message.isRetained() || message.isDuplicate()) {
            return OptionalDouble.empty();
        }
        byte[] bytes = message.getPayload();
        if (bytes == null || bytes.length > 32) {
            return OptionalDouble.empty();
        }
        var fields = FRAME.matcher(new String(bytes, StandardCharsets.US_ASCII));
        if (!fields.matches()) {
            return OptionalDouble.empty();
        }
        double value = Double.parseDouble(fields.group(1));
        return value >= -100 && value <= 150 ? OptionalDouble.of(value) : OptionalDouble.empty();
    }
}
