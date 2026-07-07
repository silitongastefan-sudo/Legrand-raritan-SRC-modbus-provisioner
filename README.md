# Legrand-raritan-SRC-modbus-provisioner
Python automation tool for provisioning Modbus RTU devices on a Raritan Gateway Sensor Manager


## Features

- Automatic provisioning of multiple Modbus RTU devices
- Batch creation of voltage, current, power, frequency, energy, and power factor sensors
- Automatic creation of custom sensor classes
- Automatic creation of Modbus register encodings
- Supports OVERWRITE and PURGE deployment modes
- Template-based configuration for easy expansion
- Compatible with Schneider PM5350 and similar Modbus power meters

---

## Requirements

- Python 3.10+
- Raritan Smart Rack Controller (SRC)
- Gateway Sensor Manager enabled
- RS-485 Modbus devices
- Network access to the SRC

---

## Installation

Clone the repository

```bash
git clone https://github.com/yourusername/raritan-src-provisioner.git
cd raritan-src-provisioner
```

Install the required Python package

```bash
pip install raritan
```

or install all dependencies

```bash
pip install -r requirements.txt
```

---

## Initial SRC Setup

If the SRC is brand new:

1. Connect to the SRC through the USB serial console.
2. Configure the administrator password.
3. Configure the network settings (IP address, subnet mask, gateway).
4. Verify that the Gateway Sensor Manager is enabled.
5. Access the SRC web interface and confirm that it is reachable.

---

## Modbus Wiring

Connect the RS-485 bus to the SRC Sensor Hub.

Typical installations use the blue pair inside a CAT5/CAT6 cable:

```
Blue  ------------ RS485 A (+)
Blue/White ------- RS485 B (-)
```

Verify the wiring polarity before commissioning.

---

## Configure the Script

Update the following variables:

```python
IP_ADDRESS = "192.168.x.x"
USERNAME = "admin"
PASSWORD = "password"
```

Then edit the `DEVICES_TO_PROVISION` list to match your Modbus devices.

Each device contains:

- Device ID
- Slave ID
- Device name
- Register mappings
- Sensor labels
- Register encoding

---

## Running

```bash
python provision.py
```

The script will ask for confirmation before modifying the SRC configuration.

---

## Managing Device Order

This script provisions devices automatically.

If a different display order is desired, it can be adjusted later from the SRC web interface by:

- Releasing the devices
- Re-adding or managing devices manually
- Adjusting the device order as required

---

## Deployment Modes

### OVERWRITE

Deletes existing matching devices before recreating them.

Recommended for configuration updates.

### PURGE

Deletes matching devices without recreating them.

Useful for cleanup.

---

## Project Structure

```
provision.py
├── Sensor Class Definitions
├── Modbus Encoding Definitions
├── Device Templates
├── Register Maps
└── Provisioning Engine
```

---

## Supported Measurements

- Voltage
- Current
- Active Power
- Frequency
- Energy
- Power Factor

---

## Disclaimer

This project is intended for engineers familiar with Modbus RTU and Raritan Gateway Sensor Manager.

Always back up the SRC configuration before running this tool.
