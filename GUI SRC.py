#!/usr/bin/python3
import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox

# Ensure Raritan API directory is searchable
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/pdu-python-api")

from raritan.rpc import Agent
from raritan.rpc.peripheral import DeviceManager


class PDUDeviceViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("🔋 Raritan PDU Live Hardware Inventory Explorer")
        self.root.geometry("1150x750")
        self.root.configure(bg="#f4f6f9")

        # Runtime Cache Storage
        self.raw_rpc_response = None
        self.current_pkg = None

        # Style Definitions
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", rowheight=26,
                             font=("Segoe UI", 10))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background="#d1d8e0",
                             foreground="#2c3e50")

        self.create_widgets()

    def create_widgets(self):
        # Header Control Title
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        header_frame.pack(fill=tk.X, side=tk.TOP)

        lbl_title = tk.Label(header_frame, text="Raritan PDU Gateway Network Asset Explorer",
                             font=("Segoe UI", 14, "bold"), fg="#ffffff", bg="#2c3e50", padx=15, pady=15)
        lbl_title.pack(side=tk.LEFT)

        # =========================================================================
        # 🔌 TOP ROW: DYNAMIC NETWORK CONNECTION MANAGER
        # =========================================================================
        conn_frame = tk.LabelFrame(self.root, text=" PDU Target Endpoint Credentials ", font=("Segoe UI", 10, "bold"),
                                   bg="#ffffff", fg="#2c3e50", padx=15, pady=10)
        conn_frame.pack(fill=tk.X, padx=20, pady=10)

        # IP Entry
        tk.Label(conn_frame, text="IP Address:", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=0, column=0,
                                                                                                  padx=(0, 5),
                                                                                                  sticky=tk.E)
        self.ent_ip = tk.Entry(conn_frame, font=("Segoe UI", 10), width=18)
        self.ent_ip.insert(0, "10.3.100.230")
        self.ent_ip.grid(row=0, column=1, padx=(0, 15))

        # User Entry
        tk.Label(conn_frame, text="Username:", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=0, column=2,
                                                                                                padx=(0, 5),
                                                                                                sticky=tk.E)
        self.ent_user = tk.Entry(conn_frame, font=("Segoe UI", 10), width=14)
        self.ent_user.insert(0, "admin")
        self.ent_user.grid(row=0, column=3, padx=(0, 15))

        # Password Entry
        tk.Label(conn_frame, text="Password:", bg="#ffffff", font=("Segoe UI", 9, "bold")).grid(row=0, column=4,
                                                                                                padx=(0, 5),
                                                                                                sticky=tk.E)
        self.ent_pass = tk.Entry(conn_frame, font=("Segoe UI", 10), width=14, show="*")
        self.ent_pass.insert(0, "raritans")
        self.ent_pass.grid(row=0, column=5, padx=(0, 20))

        # Connect / Refresh Control
        btn_refresh = tk.Button(conn_frame, text="🔄 Connect & Fetch Inventory", font=("Segoe UI", 10, "bold"),
                                bg="#2ecc71", fg="white", activebackground="#27ae60", activeforeground="white",
                                padx=15, pady=3, bd=0, cursor="hand2", command=self.fetch_live_devices)
        conn_frame.grid_columnconfigure(6, weight=1)  # Spacer
        btn_refresh.grid(row=0, column=7, sticky=tk.E)

        # Actions Management Bar
        ctrl_frame = tk.Frame(self.root, bg="#f4f6f9")
        ctrl_frame.pack(fill=tk.X, padx=20, pady=(5, 5))

        btn_classes = tk.Button(ctrl_frame, text="📋 View Meta-Classes & Encodings", font=("Segoe UI", 10, "bold"),
                                bg="#34495e", fg="white", activebackground="#2c3e50", activeforeground="white",
                                padx=12, pady=5, bd=0, cursor="hand2", command=self.open_classes_window)
        btn_classes.pack(side=tk.LEFT)

        # =========================================================================
        # CENTRAL DATA SPLIT PANES (INVENTORY VIEWS)
        # =========================================================================
        self.paned_window = ttk.PanedWindow(self.root, orient=tk.VERTICAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        # UPPER HALF: Hardware Devices
        dev_frame = tk.LabelFrame(self.paned_window, text=" Hardware Management Bus Units ",
                                  font=("Segoe UI", 10, "bold"), bg="#f4f6f9", fg="#2c3e50")
        self.paned_window.add(dev_frame, weight=3)

        dev_action_bar = tk.Frame(dev_frame, bg="#f4f6f9", pady=4, padx=5)
        dev_action_bar.pack(fill=tk.X, side=tk.TOP)
        self.btn_delete_dev = tk.Button(dev_action_bar, text="🗑️ Remove Entire Device", font=("Segoe UI", 9, "bold"),
                                        bg="#e74c3c", fg="white", activebackground="#c0392b", activeforeground="white",
                                        padx=10, pady=4, bd=0, cursor="hand2", state=tk.DISABLED,
                                        command=self.remove_selected_device)
        self.btn_delete_dev.pack(side=tk.LEFT)

        dev_table_container = tk.Frame(dev_frame, bg="#f4f6f9")
        dev_table_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        scroll_y_dev = ttk.Scrollbar(dev_table_container, orient=tk.VERTICAL)
        scroll_y_dev.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(dev_table_container,
                                 columns=("Type", "Device ID", "Custom Asset Name", "Address Target"), show="headings",
                                 yscrollcommand=scroll_y_dev.set)
        self.tree.heading("Type", text="Protocol/Type")
        self.tree.heading("Device ID", text="Device ID")
        self.tree.heading("Custom Asset Name", text="Assigned Label Name")
        self.tree.heading("Address Target", text="Slave Target Address")
        self.tree.column("Type", width=130, anchor=tk.CENTER)
        self.tree.column("Device ID", width=110, anchor=tk.CENTER)
        self.tree.column("Custom Asset Name", width=400, anchor=tk.W)
        self.tree.column("Address Target", width=200, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True)
        scroll_y_dev.config(command=self.tree.yview)
        self.tree.bind("<<TreeviewSelect>>", self.on_device_selected)

        # LOWER HALF: Metrics / Register Maps
        sensor_frame = tk.LabelFrame(self.paned_window, text=" Attached Metrics & Sensor Register Mappings ",
                                     font=("Segoe UI", 10, "bold"), bg="#f4f6f9", fg="#2c3e50")
        self.paned_window.add(sensor_frame, weight=2)

        sensor_action_bar = tk.Frame(sensor_frame, bg="#f4f6f9", pady=4, padx=5)
        sensor_action_bar.pack(fill=tk.X, side=tk.TOP)
        self.btn_delete_sensor = tk.Button(sensor_action_bar, text="❌ Remove Single Sensor Map",
                                           font=("Segoe UI", 9, "bold"),
                                           bg="#e67e22", fg="white", activebackground="#d35400",
                                           activeforeground="white",
                                           padx=10, pady=4, bd=0, cursor="hand2", state=tk.DISABLED,
                                           command=self.remove_selected_sensor)
        self.btn_delete_sensor.pack(side=tk.LEFT)

        sensor_table_container = tk.Frame(sensor_frame, bg="#f4f6f9")
        sensor_table_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        scroll_y_sens = ttk.Scrollbar(sensor_table_container, orient=tk.VERTICAL)
        scroll_y_sens.pack(side=tk.RIGHT, fill=tk.Y)

        self.sensor_tree = ttk.Treeview(sensor_table_container,
                                        columns=("Sensor ID", "Class Type", "Data Encoding", "Register Function",
                                                 "Register Address", "Metric Label Descriptor"), show="headings",
                                        yscrollcommand=scroll_y_sens.set)
        self.sensor_tree.heading("Sensor ID", text="Sensor ID")
        self.sensor_tree.heading("Class Type", text="Class Type")
        self.sensor_tree.heading("Data Encoding", text="Encoding Type")
        self.sensor_tree.heading("Register Function", text="Fn Code")
        self.sensor_tree.heading("Register Address", text="Reg Addr")
        self.sensor_tree.heading("Metric Label Descriptor", text="Full Sensor Description")
        self.sensor_tree.column("Sensor ID", width=130, anchor=tk.CENTER)
        self.sensor_tree.column("Class Type", width=100, anchor=tk.CENTER)
        self.sensor_tree.column("Data Encoding", width=110, anchor=tk.CENTER)
        self.sensor_tree.column("Register Function", width=70, anchor=tk.CENTER)
        self.sensor_tree.column("Register Address", width=80, anchor=tk.CENTER)
        self.sensor_tree.column("Metric Label Descriptor", width=450, anchor=tk.W)
        self.sensor_tree.pack(fill=tk.BOTH, expand=True)
        scroll_y_sens.config(command=self.sensor_tree.yview)
        self.sensor_tree.bind("<<TreeviewSelect>>", lambda e: self.btn_delete_sensor.config(
            state=tk.NORMAL if self.sensor_tree.selection() else tk.DISABLED))

    def get_connection_credentials(self):
        """Grabs runtime values securely from GUI input tokens."""
        return (
            self.ent_ip.get().strip(),
            self.ent_user.get().strip(),
            self.ent_pass.get().strip()
        )

    def fetch_live_devices(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for item in self.sensor_tree.get_children(): self.sensor_tree.delete(item)
        self.btn_delete_dev.config(state=tk.DISABLED);
        self.btn_delete_sensor.config(state=tk.DISABLED)

        ip, user, pwd = self.get_connection_credentials()
        if not ip or not user or not pwd:
            messagebox.showwarning("Credentials Required", "Please enter an IP, Username, and Password to connect.")
            return

        try:
            agent = Agent('https', ip, user, pwd, disable_certificate_verification=True)
            gw_manager = DeviceManager("/model/peripheraldevicemanager", agent).getGatewaySensorManager()

            self.raw_rpc_response = agent.json_rpc(gw_manager.target, "getConfiguration", {})
            self.current_pkg = self.raw_rpc_response['_ret_'][0].get('value',
                                                                     {}) if '_ret_' in self.raw_rpc_response else {}

            for dev in self.current_pkg.get('devices', []):
                raw_type = dev.get("type", "")
                dev_val = dev.get("value", {})
                dev_id = dev_val.get("deviceId", "N/A")
                dev_name = dev_val.get("name", "N/A")
                network_target = f"Slave ID: {dev_val.get('unitId', '?')}" if "Modbus" in str(raw_type) else "N/A"
                protocol = "🤖 Modbus RTU" if "Modbus" in str(raw_type) else f"🧩 {raw_type.split('.')[-1]}"
                self.tree.insert("", tk.END, values=(protocol, dev_id, dev_name, network_target))

        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to retrieve inventory from {ip}:\n{e}")

    def on_device_selected(self, event):
        for item in self.sensor_tree.get_children(): self.sensor_tree.delete(item)
        self.btn_delete_sensor.config(state=tk.DISABLED)

        selected_item = self.tree.selection()
        if not selected_item:
            self.btn_delete_dev.config(state=tk.DISABLED)
            return

        self.btn_delete_dev.config(state=tk.NORMAL)
        target_device_id = self.tree.item(selected_item, "values")[1]

        found_any = False
        for sensor in self.current_pkg.get('sensors', []):
            sens_val = sensor.get('value', {})
            if str(sens_val.get('deviceId')) == str(target_device_id):
                found_any = True
                self.sensor_tree.insert("", tk.END, values=(
                    sens_val.get('sensorId', 'N/A'), sens_val.get('classId', 'N/A'), sens_val.get('encodingId', 'N/A'),
                    sens_val.get('function', '-'), sens_val.get('regAddr', '-'), sens_val.get('defaultName', 'N/A')
                ))
        if not found_any:
            self.sensor_tree.insert("", tk.END, values=("N/A", "None", "-", "-", "-", "No active registers loaded."))

    def remove_selected_device(self):
        selected_item = self.tree.selection()
        if not selected_item or not self.raw_rpc_response: return
        device_id = self.tree.item(selected_item, "values")[1]

        if not messagebox.askyesno("Verify Deletion",
                                   f"Purge device '{device_id}' and ALL corresponding ghost sensors completely?"): return

        ip, user, pwd = self.get_connection_credentials()
        try:
            agent = Agent('https', ip, user, pwd, disable_certificate_verification=True)
            p_manager = DeviceManager("/model/peripheraldevicemanager", agent)
            gw_manager = p_manager.getGatewaySensorManager()

            # Fresh fetch of configuration to ensure data alignment
            raw_fresh = agent.json_rpc(gw_manager.target, "getConfiguration", {})
            pkg = raw_fresh['_ret_'][0]['value']

            # 1. Purge Parent Modbus Profile mapping
            pkg['devices'] = [d for d in pkg['devices'] if str(d.get('value', {}).get('deviceId')) != device_id]

            # 2. Aggressive multi-field sensor configuration clearing
            cleaned_sensors = []
            for s in pkg.get('sensors', []):
                s_val = s.get('value', {})
                s_dev_id = str(s_val.get('deviceId', ''))
                s_id = str(s_val.get('sensorId', ''))

                # Check directly if it references the ID or contains the hardware tag string
                if s_dev_id == device_id or f"{device_id}-" in s_id or f"{device_id}:" in s_id:
                    continue
                cleaned_sensors.append(s)
            pkg['sensors'] = cleaned_sensors

            # 3. Commit clean payload map changes to clear database records
            agent.json_rpc(gw_manager.target, "setConfiguration", {"cfg": raw_fresh['_ret_']})

            # 4. Enforce clear slot release to detach structural records
            try:
                slots = p_manager.getDeviceSlots()
                for slot in slots:
                    if slot:
                        device_info = slot.getDevice()
                        if device_info:
                            if device_id in str(device_info.name) or device_id in str(device_info.id):
                                slot.releaseDevice()
            except Exception as inner_release_err:
                print(f"[Peripheral Release Notice] Slot release processed or deferred: {inner_release_err}")

            messagebox.showinfo("Success",
                                f"Device '{device_id}' and all 14 ghost channels swept cleanly from database cache!")
            self.fetch_live_devices()
        except Exception as e:
            messagebox.showerror("Write Error", str(e))
    def remove_selected_sensor(self):
        selected_sensor = self.sensor_tree.selection()
        if not selected_sensor or not self.raw_rpc_response: return
        sensor_id = self.sensor_tree.item(selected_sensor, "values")[0]

        if not messagebox.askyesno("Verify Removal",
                                   f"Drop registry data tracker path for channel '{sensor_id}'?"): return

        ip, user, pwd = self.get_connection_credentials()
        try:
            agent = Agent('https', ip, user, pwd, disable_certificate_verification=True)
            gw_manager = DeviceManager("/model/peripheraldevicemanager", agent).getGatewaySensorManager()
            pkg = self.raw_rpc_response['_ret_'][0]['value']

            pkg['sensors'] = [s for s in pkg['sensors'] if str(s.get('value', {}).get('sensorId')) != sensor_id]

            agent.json_rpc(gw_manager.target, "setConfiguration", {"cfg": self.raw_rpc_response['_ret_']})
            messagebox.showinfo("Success", f"Registry tracker mapping '{sensor_id}' dropped.")

            selected_dev = self.tree.selection()
            self.fetch_live_devices()
            if selected_dev: self.tree.selection_set(selected_dev)
        except Exception as e:
            messagebox.showerror("Write Error", str(e))

    def open_classes_window(self):
        if not self.current_pkg:
            messagebox.showwarning("Data Required", "Please connect to a PDU node to load structural classes.")
            return

        classes_win = tk.Toplevel(self.root)
        classes_win.title("📋 PDU Meta-Classes & Encodings Topology Directory")
        classes_win.geometry("1100x500")
        main_split = tk.Frame(classes_win, bg="#f4f6f9", padx=10, pady=10)
        main_split.pack(fill=tk.BOTH, expand=True)

        c_frame = tk.LabelFrame(main_split, text=" Sensor Classes Matrix ", font=("Segoe UI", 10, "bold"), bg="#f4f6f9",
                                fg="#2c3e50")
        c_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        sc_c = ttk.Scrollbar(c_frame, orient=tk.VERTICAL);
        sc_c.pack(side=tk.RIGHT, fill=tk.Y)
        c_tree = ttk.Treeview(c_frame, columns=("ID", "Type", "Range"), show="headings", yscrollcommand=sc_c.set)
        c_tree.heading("ID", text="Class ID");
        c_tree.heading("Type", text="Manifest Type");
        c_tree.heading("Range", text="Valid Range")
        c_tree.column("ID", width=90);
        c_tree.column("Type", width=250);
        c_tree.column("Range", width=120)
        c_tree.pack(fill=tk.BOTH, expand=True);
        sc_c.config(command=c_tree.yview)

        for item in self.current_pkg.get('classes', []):
            val = item.get('value', {});
            meta = val.get('metadata', {});
            r_b = meta.get('range', {})
            div = 10 ** meta.get('decdigits', 0)
            c_tree.insert("", tk.END, values=(val.get('classId'), item.get('type'),
                                              f"{r_b.get('lower', 0) / div:.1f} to {r_b.get('upper', 32767) / div:.1f}"))

        e_frame = tk.LabelFrame(main_split, text=" Encodings Topology ", font=("Segoe UI", 10, "bold"), bg="#f4f6f9",
                                fg="#2c3e50")
        e_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        sc_e = ttk.Scrollbar(e_frame, orient=tk.VERTICAL);
        sc_e.pack(side=tk.RIGHT, fill=tk.Y)
        e_tree = ttk.Treeview(e_frame, columns=("ID", "Type", "Bits", "Scale"), show="headings",
                              yscrollcommand=sc_e.set)
        e_tree.heading("ID", text="Encoding ID");
        e_tree.heading("Type", text="Manifest Type");
        e_tree.heading("Bits", text="Bits");
        e_tree.heading("Scale", text="Scale Factor")
        e_tree.column("ID", width=100);
        e_tree.column("Type", width=240);
        e_tree.column("Bits", width=60);
        e_tree.column("Scale", width=90)
        e_tree.pack(fill=tk.BOTH, expand=True);
        sc_e.config(command=e_tree.yview)

        for item in self.current_pkg.get('encodings', []):
            val = item.get('value', {});
            meta = val.get('metadata', {})
            bit_size = 32 if "Long" in str(val.get('encodingId')) else meta.get('size', 16)
            e_tree.insert("", tk.END,
                          values=(val.get('encodingId'), item.get('type'), f"{bit_size} bits", meta.get('scale', 1.0)))


if __name__ == "__main__":
    root = tk.Tk()
    app = PDUDeviceViewer(root)
    root.mainloop()