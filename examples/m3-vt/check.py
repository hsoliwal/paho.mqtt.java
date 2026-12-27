# SPDX-License-Identifier: Apache-2.0
"""Deterministic offline checks for eclipse-paho/paho.mqtt.java at 9c742c1d83e71132452e08d325e5a90d1631c302."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
import sys

HERE = Path(__file__).resolve().parent
PINNED = {
    "org.eclipse.paho.client.mqttv3/src/main/java/org/eclipse/paho/client/mqttv3/MqttMessage.java": "c9c417ea97da6d55b6f43358c8654762183b5a086d7125b2fac2e60f5a07cce2",
    "org.eclipse.paho.client.mqttv3/src/main/java/org/eclipse/paho/client/mqttv3/MqttCallback.java": "48ced9902105b0957c08f6bc6d2a5baa277d7f5cd833a8739db2fbe03e4712a4"
}

if len(sys.argv) > 2:
    raise SystemExit("Expected at most one local source root")
root = Path(sys.argv[1]) if len(sys.argv) == 2 else None
if root:
    for path, digest in PINNED.items():
        if sha256((root / path).read_bytes()).hexdigest() != digest:
            raise SystemExit("SDK file changed, review required for " + path)
    print("Pinned source match", len(PINNED))

with TemporaryDirectory() as tmp:
    work = Path(tmp)
    doubles = {
        "MqttMessage.java": """package org.eclipse.paho.client.mqttv3;
public class MqttMessage {
    private final byte[] bytes;
    private boolean retained, duplicate;
    public MqttMessage(byte[] value) { bytes = value; }
    public byte[] getPayload() { return bytes; }
    public void setRetained(boolean value) { retained = value; }
    protected void setDuplicate(boolean value) { duplicate = value; }
    public boolean isRetained() { return retained; }
    public boolean isDuplicate() { return duplicate; }
}""",
        "Check.java": """
import org.eclipse.paho.client.mqttv3.MqttMessage;
import java.nio.charset.StandardCharsets;
class Check extends MqttMessage {
    Check(String value) { super(value.getBytes(StandardCharsets.US_ASCII)); }
    public static void main(String[] args) {
        var row = new Check("TEMPERATURE_C=24.25");
        String key = "lab/air";
        assert TemperatureMessage.read(true, key, key, row).orElseThrow() == 24.25;
        assert TemperatureMessage.read(false, key, key, row).isEmpty();
        assert TemperatureMessage.read(true, key, "other", row).isEmpty();
        assert TemperatureMessage.read(true, "#", "#", row).isEmpty();
        row.setRetained(true);
        assert TemperatureMessage.read(true, key, key, row).isEmpty();
        row.setRetained(false);
        row.setDuplicate(true);
        assert TemperatureMessage.read(true, key, key, row).isEmpty();
        for (String bad : new String[]{"TEMPERATURE_C=151","TEMPERATURE_C=1;X","X".repeat(33)}) {
            assert TemperatureMessage.read(true, key, key, new Check(bad)).isEmpty();
        }
    }
}"""
    }
    for name, source in doubles.items():
        (work / name).write_text(source, encoding="utf-8")
    if root:
        sdk = next(path for path in PINNED if path.endswith("/MqttMessage.java"))
        (work / "MqttMessage.java").write_bytes((root / sdk).read_bytes())
    run(["java", "-XX:-UsePerfData", "-m", "jdk.compiler/com.sun.tools.javac.Main",
         "-d", work, *HERE.glob("*.java"), *work.glob("*.java")], check=True)
    run(["java", "-XX:-UsePerfData", "-ea", "-cp", work, "Check"], check=True)
    print("Host checks passed")
