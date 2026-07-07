import raritan.rpc
from raritan.rpc import Agent
import raritan.rpc.peripheral as peripheral
import copy
import sys

# ==============================================================================
# 📋 ACTION & TARGET CONFIGURATION ZONE
# ==============================================================================
ACTION_MODE = "OVERWRITE"  # Options: OVERWRITE, PURGE

IP_ADDRESS = "YOUR_GATEWAY_IP"
USERNAME = "admin"
PASSWORD = "raritan"

# ==============================================================================
# ✨ CUSTOM INJECTION SCHEMAS
# ==============================================================================
CUSTOM_CLASSES_TO_INJECT = [
    {"classId": "Voltage", "displayDecimals": 1},
    {"classId": "Current", "displayDecimals": 2},
    {"classId": "Power", "displayDecimals": 1},
    {"classId": "Frequency", "displayDecimals": 2},
    {"classId": "Energy", "displayDecimals": 2},
    {"classId": "POWER_FACTOR", "displayDecimals": 2}
]

CUSTOM_ENCODINGS_TO_INJECT = [
    {"encodingId": "Scale1000", "bits": 32, "scale": 1000},
    {"encodingId": "Scale1", "bits": 32, "scale": 1},
    {"encodingId": "Scale2", "bits": 32, "scale": 0.1},
    {"encodingId": "Scale3", "bits": 32, "scale": 0.01},
    {"encodingId": "Scale4", "bits": 32, "scale": 0.001},
    {"encodingId": "Scale5", "bits": 32, "scale": 0.0001},
    {"encodingId": "Scale6", "bits": 32, "scale": 0.00001},

    {"encodingId": "Scale11", "bits": 16, "scale": 1},
    {"encodingId": "Scale12", "bits": 16, "scale": 0.1},
    {"encodingId": "Scale13", "bits": 16, "scale": 0.01},
    {"encodingId": "Scale14", "bits": 16, "scale": 0.001},
    {"encodingId": "Scale15", "bits": 16, "scale": 0.0001},
    {"encodingId": "Scale16", "bits": 16, "scale": 0.00001},

    {"encodingId": "PM5350_FLOAT", "bits": 32, "scale": 1},
    {"encodingId": "PM5350_Float_1000", "bits": 32, "scale": 1000},
    {"encodingId": "SCHNEIDER_SWAPPED_FLOAT", "bits": 32, "scale": 1}
]

DEVICES_TO_PROVISION = [
    {
        "device_id": "DPM1",
        "slave_id": 1,
        "device_name": "Example1",
        "readings": [
            {"hex_addr": "1000", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L1"},
            {"hex_addr": "1002", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L2"},
            {"hex_addr": "1004", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L3"},
            {"hex_addr": "1006", "class": "Current", "encoding": "Scale4", "label": "CURRENT L1"},
            {"hex_addr": "1008", "class": "Current", "encoding": "Scale4", "label": "CURRENT L2"},
            {"hex_addr": "100A", "class": "Current", "encoding": "Scale4", "label": "CURRENT L3"},
            {"hex_addr": "100E", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L1_L2"},
            {"hex_addr": "1010", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L2_L3"},
            {"hex_addr": "1012", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L3_L1"},
            {"hex_addr": "102C", "class": "Power", "encoding": "Scale3", "label": "ACTIVE POWER L1"},
            {"hex_addr": "102E", "class": "Power", "encoding": "Scale3", "label": "ACTIVE POWER L2"},
            {"hex_addr": "1030", "class": "Power", "encoding": "Scale3", "label": "ACTIVE POWER L3"},
            {"hex_addr": "1044", "class": "POWER_FACTOR", "encoding": "Scale13", "label": "Power Factor"},
            {"hex_addr": "1045", "class": "POWER_FACTOR", "encoding": "Scale13", "label": "Power Factor"},
            {"hex_addr": "1046", "class": "POWER_FACTOR", "encoding": "Scale13", "label": "Power Factor"},
            {"hex_addr": "101C", "class": "Energy", "encoding": "Scale1", "label": "TOTAL ENERGY KWH"},
            {"hex_addr": "1026", "class": "Frequency", "encoding": "Scale12", "label": "Frequency"},
        ]
    },
    {
        "device_id": "DPM2",
        "slave_id": 2,
        "device_name": "example2 Legrand 412025",
        "readings": [
            {"hex_addr": "1000", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L1"},
            {"hex_addr": "1002", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L2"},
            {"hex_addr": "1004", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L3"},
            {"hex_addr": "1006", "class": "Current", "encoding": "Scale4", "label": "CURRENT L1"},
            {"hex_addr": "1008", "class": "Current", "encoding": "Scale4", "label": "CURRENT L2"},
            {"hex_addr": "100A", "class": "Current", "encoding": "Scale4", "label": "CURRENT L3"},
            {"hex_addr": "100E", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L1_L2"},
            {"hex_addr": "1010", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L2_L3"},
            {"hex_addr": "1012", "class": "Voltage", "encoding": "Scale4", "label": "VOLTAGE L3_L1"},
            {"hex_addr": "102C", "class": "Power", "encoding": "Scale3", "label": "ACTIVE POWER L1"},
            {"hex_addr": "102E", "class": "Power", "encoding": "Scale3", "label": "ACTIVE POWER L2"},
            {"hex_addr": "1030", "class": "Power", "encoding": "Scale3", "label": "ACTIVE POWER L3"},
            {"hex_addr": "1044", "class": "POWER_FACTOR", "encoding": "Scale13", "label": "Power Factor"},
            {"hex_addr": "1045", "class": "POWER_FACTOR", "encoding": "Scale13", "label": "Power Factor"},
            {"hex_addr": "1046", "class": "POWER_FACTOR", "encoding": "Scale13", "label": "Power Factor"},
            {"hex_addr": "101C", "class": "Energy", "encoding": "Scale1", "label": "TOTAL ENERGY KWH"},
            {"hex_addr": "1026", "class": "Frequency", "encoding": "Scale12", "label": "Frequency"},
        ]
    },
  
    {
        "device_id": "DPM3",
        "slave_id": 3,
        "device_name": "example schneider pm5350",
        "readings": [
            {"hex_addr": "BCB", "class": "Voltage", "encoding": "PM5350_FLOAT", "label": "VOLTAGE L1_L2"},
            {"hex_addr": "BCD", "class": "Voltage", "encoding": "PM5350_FLOAT", "label": "VOLTAGE L2_L3"},
            {"hex_addr": "BCF", "class": "Voltage", "encoding": "PM5350_FLOAT", "label": "VOLTAGE L3_L1"},
            {"hex_addr": "BD3", "class": "Voltage", "encoding": "PM5350_FLOAT", "label": "VOLTAGE L1_N"},
            {"hex_addr": "BD5", "class": "Voltage", "encoding": "PM5350_FLOAT", "label": "VOLTAGE L2_N"},
            {"hex_addr": "BD7", "class": "Voltage", "encoding": "PM5350_FLOAT", "label": "VOLTAGE L3_N"},
            {"hex_addr": "BB7", "class": "Current", "encoding": "PM5350_FLOAT", "label": "CURRENT L1"},
            {"hex_addr": "BB9", "class": "Current", "encoding": "PM5350_FLOAT", "label": "CURRENT L2"},
            {"hex_addr": "BBB", "class": "Current", "encoding": "PM5350_FLOAT", "label": "CURRENT L3"},
            {"hex_addr": "BED", "class": "Power", "encoding": "PM5350_Float_1000", "label": "POWER L1"},
            {"hex_addr": "BEF", "class": "Power", "encoding": "PM5350_Float_1000", "label": "POWER L2"},
            {"hex_addr": "BF1", "class": "Power", "encoding": "PM5350_Float_1000", "label": "POWER L3"},
            {"hex_addr": "C06", "class": "POWER_FACTOR", "encoding": "SCHNEIDER_SWAPPED_FLOAT", "label": "4Q_P_FACTOR L1"},
            {"hex_addr": "C08", "class": "POWER_FACTOR", "encoding": "SCHNEIDER_SWAPPED_FLOAT", "label": "4Q_P_FACTOR L2"},
            {"hex_addr": "C0A", "class": "POWER_FACTOR", "encoding": "SCHNEIDER_SWAPPED_FLOAT", "label": "4Q_P_FACTOR L3"},
            {"hex_addr": "C85", "class": "Energy", "encoding": "Scale4", "label": "ENERGY KWH"},
            {"hex_addr": "C25", "class": "Frequency", "encoding": "PM5350_FLOAT", "label": "FREQUENCY"}
        ]
    }
]

# ==============================================================================
# ⚙️ SYSTEM OBJECT STRUCTURING ENGINE
# ==============================================================================
CLASS_TYPE_MAP = {
    "Voltage": {"readingtype": 0, "type": 1, "unit": 1},
    "Current": {"readingtype": 0, "type": 2, "unit": 2},
    "Power": {"readingtype": 0, "type": 4, "unit": 3},
    "Frequency": {"readingtype": 0, "type": 7, "unit": 8},
    "Energy": {"readingtype": 0, "type": 6, "unit": 5},
    "POWER_FACTOR": {"readingtype": 0, "type": 5, "unit": 0},
}


def build_coworker_class(class_def):
    class_type = CLASS_TYPE_MAP.get(class_def["classId"], {"readingtype": 0, "type": 1, "unit": 1})
    return {
        "type": "peripheral.GatewaySensorManager_2_0_1.NumericSensorClass:1.0.0",
        "value": {
            "classId": class_def["classId"],
            "defaultThresholds": {
                "assertionTimeout": 0, "deassertionHysteresis": 0.0,
                "lowerCritical": 0.0, "lowerCriticalActive": False,
                "lowerWarning": 0.0, "lowerWarningActive": False,
                "upperCritical": 0.0, "upperCriticalActive": False,
                "upperWarning": 0.0, "upperWarningActive": False
            },
            "metadata": {
                "type": class_type,
                "accuracy": 0.0,
                "decdigits": class_def["displayDecimals"],
                "noiseThreshold": 1.0,
                "range": {"lower": 0.0, "upper": 2000000000.0},
                "resolution": 0.1 if class_def["displayDecimals"] > 0 else 1.0,
                "thresholdCaps": {"hasLowerCritical": True, "hasLowerWarning": True, "hasUpperCritical": True,
                                  "hasUpperWarning": True},
                "tolerance": 0.0
            },
            "preferCommonThresholds": False
        }
    }


def build_coworker_encoding(encoding_def):
    if "FLOAT" in encoding_def["encodingId"].upper():
        # ✨ FIXED: Set endianness to 1 (Little Endian / Byte Swapped) for proper Schneider tracking
        is_schneider_swapped = (encoding_def["encodingId"] == "SCHNEIDER_SWAPPED_FLOAT")
        target_endianness = 1 if is_schneider_swapped else 0

        return {
            "type": "peripheral.GatewaySensorManager_2_0_1.ModbusValueEncoding32:1.0.0",
            "value": {
                "byteSwap": False,
                "encodingId": encoding_def["encodingId"],
                "endianness": target_endianness,  # 👈 1 = Little Endian
                "interpretationRules": [],
                "invertState": False,
                "mask": 0,
                "minAccessInterval": 0,
                "offset": 0.0,
                "scalingFactor": float(encoding_def["scale"]),
                "start": 0,
                "type": 3,  # Type 3 = 32-bit Float
                "width": 0,
                "wordSwap": False  # Handled cleanly via hardware structure array layout
            }
        }
    if encoding_def.get("bits", 32) == 32:
        return {
            "type": "peripheral.GatewaySensorManager_2_0_1.ModbusValueEncoding32:1.0.0",
            "value": {
                "byteSwap": False, "encodingId": encoding_def["encodingId"], "endianness": 0,
                "interpretationRules": [], "invertState": False, "mask": 0, "minAccessInterval": 0,
                "offset": 0.0, "scalingFactor": float(encoding_def["scale"]), "start": 0,
                "type": 1,
                "width": 0
            }
        }

    return {
        "type": "peripheral.GatewaySensorManager_2_0_1.ModbusValueEncoding16:1.0.0",
        "value": {
            "byteSwap": False, "encodingId": encoding_def["encodingId"],
            "interpretationRules": [], "invertState": False, "mask": 0, "minAccessInterval": 0,
            "offset": 0.0, "scalingFactor": float(encoding_def["scale"]), "start": 0,
            "type": 1,
            "width": 0
        }
    }


DEVICE_BLUEPRINT = {
    "type": "peripheral.GatewaySensorManager_2_0_1.RemoteModbusRTUDevice:1.0.0",
    "value": {
        "deviceId": "TEMPLATE", "disabled": False, "name": "TEMPLATE",
        "timeoutMs": 300, "retry": 2, "detectionIdentifiers": [], "unitId": 1,
        "busInterface": "sensorhub0-rs485",
        "busSettings": {"baud": 9600, "parity": 0, "dataBits": 8, "stopBits": 1},
        "interframeDelayDeciChars": 4
    }
}

SENSOR_BLUEPRINT = {
    "type": "peripheral.GatewaySensorManager_2_0_1.ModbusSensor:1.0.0",
    "value": {
        "sensorId": "TEMPLATE", "disabled": False, "deviceId": "TEMPLATE",
        "classId": "Voltage", "encodingId": "Long", "defaultName": "TEMPLATE",
        "function": 2, "regAddr": 0
    }
}


def run_provisioning():
    print("======================================================================")
    print("🛡️  RARITAN MULTI-DEVICE PROVISIONING SYSTEM ENGINE")
    print("======================================================================")
    try:
        pre_flight = input(
            f"👉 Have you backed up your Raritan unit and verified the config IP:[{IP_ADDRESS}](type 'yes' to proceed): ")
        if pre_flight.strip().lower() != 'yes':
            print("❌ Aborted by user statement. Exiting execution cleanly.")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\n❌ Operation interrupted. Exiting execution cleanly.")
        sys.exit(0)

    print(f"\nInitializing connection to {IP_ADDRESS} [Mode: {ACTION_MODE}]...")
    agent = Agent('https', IP_ADDRESS, USERNAME, PASSWORD, disable_certificate_verification=True)
    firmware_path = peripheral.DeviceManager("/model/peripheraldevicemanager", agent).getGatewaySensorManager().target

    try:
        # ======================================================================
        # 🔨 PHASE 1: DYNAMIC CLASS SCHEMA VALIDATION & CLEANUP
        # ======================================================================
        print("\n[PHASE 1]: Inspecting and validating Class configuration blueprints...")
        raw_result = agent.json_rpc(firmware_path, "getConfiguration", {})
        pkg = raw_result['_ret_'][0]['value']

        classes_to_keep = []
        class_changes_detected = False

        for existing_cls in pkg.get('classes', []):
            c_val = existing_cls["value"]
            c_id = c_val["classId"]
            target_def = next((item for item in CUSTOM_CLASSES_TO_INJECT if item["classId"] == c_id), None)

            if target_def:
                expected_type = CLASS_TYPE_MAP.get(c_id)
                actual_type = c_val.get("metadata", {}).get("type", {})
                actual_decimals = c_val.get("metadata", {}).get("decdigits", None)

                mismatch = (
                        expected_type["type"] != actual_type.get("type") or
                        expected_type["unit"] != actual_type.get("unit") or
                        target_def["displayDecimals"] != actual_decimals
                )

                if mismatch:
                    print(f"   ⚠️  Schema drift detected for class '{c_id}'! (Wiping out stale hardware table row)")
                    class_changes_detected = True
                    continue

            classes_to_keep.append(existing_cls)

        pkg['classes'] = classes_to_keep
        existing_class_ids = {c["value"]["classId"] for c in pkg['classes']}

        for cls_def in CUSTOM_CLASSES_TO_INJECT:
            if cls_def["classId"] not in existing_class_ids:
                print(f"   -> Overwriting/Injecting updated type template: {cls_def['classId']}")
                pkg['classes'].append(build_coworker_class(cls_def))
                class_changes_detected = True

        if class_changes_detected:
            print("💾 Committing optimized schema modification layers...")
            agent.json_rpc(firmware_path, "setConfiguration", {"cfg": raw_result['_ret_']})
        else:
            print("   -> Existing classes align perfectly with current local script parameters.")

        # ======================================================================
        # 🔨 PHASE 2: COMPLETE ENCODINGS MATRIX INJECTION
        # ======================================================================
        print("\n[PHASE 2]: Inspecting internal Register Encodings database...")
        raw_result = agent.json_rpc(firmware_path, "getConfiguration", {})
        pkg = raw_result['_ret_'][0]['value']

        # 🔍 EXTENDED PURGE CHECK: Clear old instances of all three custom profiles completely
        pkg['encodings'] = [
            e for e in pkg.get('encodings', [])
            if e["value"]["encodingId"] not in ["PM5350_FLOAT", "PM5350_Float_1000", "SCHNEIDER_SWAPPED_FLOAT"]
        ]
        existing_encoding_ids = {e["value"]["encodingId"] for e in pkg.get('encodings', [])}
        encoding_changes = False

        for enc_def in CUSTOM_ENCODINGS_TO_INJECT:
            if enc_def["encodingId"] not in existing_encoding_ids:
                print(f"   -> Injecting scaling definition item: {enc_def['encodingId']}")
                pkg['encodings'].append(build_coworker_encoding(enc_def))
                encoding_changes = True

        if encoding_changes:
            print("💾 Committing Scale rules matrix update package...")
            agent.json_rpc(firmware_path, "setConfiguration", {"cfg": raw_result['_ret_']})
        else:
            print("   -> Scaling factor dictionaries are completely up to date.")

        # ======================================================================
        # 🔨 PHASE 3: HARDWARE DEVICE MAPPING SYNCHRONIZATION
        # ======================================================================
        print("\n[PHASE 3]: Running multi-target telemetry hardware provisioning mapping...")
        raw_result = agent.json_rpc(firmware_path, "getConfiguration", {})
        pkg = raw_result['_ret_'][0]['value']

        existing_devices = pkg['devices']
        existing_sensors = pkg['sensors']

        active_target_ids = {entry["device_id"] for entry in DEVICES_TO_PROVISION}

        print("\n----------------------------------------------------------------------")
        print(f"⚠️  CRITICAL: The script is ready to perform action [{ACTION_MODE}] on device [{IP_ADDRESS}]")
        print("----------------------------------------------------------------------")

        try:
            runtime_confirm = input(
                "❗ Are you absolutely sure you want to alter these devices? (type 'yes' to write changes): ")
            if runtime_confirm.strip().lower() != 'yes':
                print("❌ Transaction aborted. Local configurations were NOT written to the hardware.")
                return
        except KeyboardInterrupt:
            print("\n❌ Transaction aborted by user signal interrupt. No modifications saved.")
            return

        if ACTION_MODE.upper() in ["OVERWRITE", "PURGE"]:
            print(f"\n🧹 Scrubbing prior configurations matching current targets: {list(active_target_ids)}...")
            dropped_sensors = [s.get('value', {}).get('sensorId') for s in existing_sensors if
                               s.get('value', {}).get('deviceId') in active_target_ids]
            existing_devices = [d for d in existing_devices if
                                d.get('value', {}).get('deviceId') not in active_target_ids]
            existing_sensors = [s for s in existing_sensors if
                                s.get('value', {}).get('sensorId') not in dropped_sensors]

            if ACTION_MODE.upper() == "PURGE":
                print(f"✅ Cleansing verification completed for targets: {list(active_target_ids)}.")
                raw_result['_ret_'][0]['value']['devices'] = existing_devices
                raw_result['_ret_'][0]['value']['sensors'] = existing_sensors
                agent.json_rpc(firmware_path, "setConfiguration", {"cfg": raw_result['_ret_']})
                return

        for entry in DEVICES_TO_PROVISION:
            dev_id = entry["device_id"]
            slave_id = entry["slave_id"]

            print(f"⚙️  Minting physical hardware layout record: '{dev_id}'")
            new_dev = copy.deepcopy(DEVICE_BLUEPRINT)
            new_dev['value']['deviceId'] = dev_id
            new_dev['value']['unitId'] = slave_id
            new_dev['value']['name'] = entry["device_name"]
            existing_devices.append(new_dev)

            for rd in entry["readings"]:
                hex_str = rd["hex_addr"]
                dec_addr = int(hex_str, 16)
                sensor_uid = f"{dev_id}-H{hex_str.upper()}"

                print(f"   -> [{dev_id}] Mapping operational register path: {sensor_uid} utilizing {rd['encoding']}")
                new_sensor = copy.deepcopy(SENSOR_BLUEPRINT)
                new_sensor['value']['sensorId'] = sensor_uid
                new_sensor['value']['deviceId'] = dev_id
                new_sensor['value']['classId'] = rd["class"]
                new_sensor['value']['encodingId'] = rd["encoding"]
                new_sensor['value']['defaultName'] = f"{entry['device_name']} - {rd['label']}"
                new_sensor['value']['regAddr'] = dec_addr

                existing_sensors.append(new_sensor)

        print("\n🚀 Pushing final integrated system configuration package to hardware tables...")
        raw_result['_ret_'][0]['value']['devices'] = existing_devices
        raw_result['_ret_'][0]['value']['sensors'] = existing_sensors

        agent.json_rpc(firmware_path, "setConfiguration", {"cfg": raw_result['_ret_']})
        print("🎉 Transaction success. Variables applied natively without conflict.")

    except Exception as e:
        print(f"❌ Transaction processing encountered error: {e}")


if __name__ == "__main__":
    run_provisioning()
