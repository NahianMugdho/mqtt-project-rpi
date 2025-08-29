import tkinter as tk
from tkinter import ttk, messagebox
from ..core.virtual_wifi import VirtualWiFi


class WiFiPanel:
    def __init__(self, parent):
        self.wifi = VirtualWiFi()
        self.frame = ttk.Frame(parent)

        # Connection status
        status_frame = ttk.LabelFrame(self.frame, text="Connection Status")
        status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.status_label = ttk.Label(status_frame, text="Not connected")
        self.status_label.pack(padx=5, pady=5)

        self.strength_label = ttk.Label(status_frame, text="Strength: 0%")
        self.strength_label.pack(padx=5, pady=5)

        # Connection form
        connect_frame = ttk.LabelFrame(self.frame, text="Connect to Wi-Fi")
        connect_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(connect_frame, text="SSID:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.ssid_var = tk.StringVar(value="MyHomeNetwork")
        self.ssid_entry = ttk.Entry(connect_frame, textvariable=self.ssid_var)
        self.ssid_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(connect_frame, text="Password:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.pass_var = tk.StringVar(value="password123")
        self.pass_entry = ttk.Entry(connect_frame, textvariable=self.pass_var, show="*")
        self.pass_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        connect_frame.columnconfigure(1, weight=1)

        # Buttons
        button_frame = ttk.Frame(connect_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="Connect", command=self.connect_wifi).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Disconnect", command=self.disconnect_wifi).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Scan", command=self.scan_wifi).pack(side=tk.LEFT, padx=5)

        # Scan results
        scan_frame = ttk.LabelFrame(self.frame, text="Available Networks")
        scan_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Create treeview for networks
        columns = ("ssid", "strength", "encryption")
        self.network_tree = ttk.Treeview(scan_frame, columns=columns, show="headings", height=6)

        self.network_tree.heading("ssid", text="SSID")
        self.network_tree.heading("strength", text="Strength")
        self.network_tree.heading("encryption", text="Encryption")

        self.network_tree.column("ssid", width=200)
        self.network_tree.column("strength", width=80)
        self.network_tree.column("encryption", width=100)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(scan_frame, orient=tk.VERTICAL, command=self.network_tree.yview)
        self.network_tree.configure(yscrollcommand=scrollbar.set)

        self.network_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Double-click to connect
        self.network_tree.bind("<Double-1>", self.on_network_select)

        # Initial scan
        self.scan_wifi()

    def connect_wifi(self):
        ssid = self.ssid_var.get()
        password = self.pass_var.get()

        if not ssid:
            messagebox.showerror("Error", "Please enter an SSID")
            return

        self.wifi.connect(ssid, password)
        self.update_status()

    def disconnect_wifi(self):
        self.wifi.disconnect()
        self.update_status()

    def scan_wifi(self):
        # Clear existing items
        for item in self.network_tree.get_children():
            self.network_tree.delete(item)

        # Get networks
        networks = self.wifi.scan()

        # Add to treeview
        for network in networks:
            self.network_tree.insert("", "end", values=(
                network["ssid"],
                f"{network['strength']}%",
                network["encryption"]
            ))

    def on_network_select(self, event):
        item = self.network_tree.selection()[0]
        ssid = self.network_tree.item(item, "values")[0]
        self.ssid_var.set(ssid)

    def update_status(self):
        status = self.wifi.status()

        if status["connected"]:
            self.status_label.config(text=f"Connected to: {status['ssid']}")
            self.strength_label.config(text=f"Strength: {status['strength']}%")
        else:
            self.status_label.config(text="Not connected")
            self.strength_label.config(text="Strength: 0%")