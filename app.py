"""Secure Transfer Integrity Lab - an educational authenticated-message demo.

This application models a sender, an untrusted network, and a receiver.  It is
intended for classroom demonstrations only; it is not a replacement for TLS or
a production message-security protocol.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


APP_TITLE = "Secure Transfer Integrity Lab"


@dataclass
class AuditEvent:
    timestamp: str
    action: str
    result: str
    details: str


class SecureTransferLab(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.minsize(1080, 740)
        self.geometry("1280x820")
        self.configure(bg="#edf2f7")
        self.key = secrets.token_bytes(32)
        self.sequence = 1
        self.last_accepted_sequence = 0
        self.audit: list[AuditEvent] = []
        self._build_styles()
        self._build_ui()
        self._new_message()

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#edf2f7")
        style.configure("Header.TFrame", background="#102a43")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Footer.TFrame", background="#ffffff")
        style.configure("Brand.TLabel", background="#102a43", foreground="#ffffff", font=("Segoe UI", 21, "bold"))
        style.configure("HeaderText.TLabel", background="#102a43", foreground="#cbd5e1", font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#ffffff", foreground="#102a43", font=("Segoe UI", 12, "bold"))
        style.configure("Hint.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 9))
        style.configure("Meta.TLabel", background="#f8fafc", foreground="#475569", font=("Consolas", 9))
        style.configure("Status.TLabel", background="#ffffff", font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(14, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])
        style.configure("Secondary.TButton", background="#ffffff", foreground="#1e3a5f", font=("Segoe UI", 10, "bold"), padding=(12, 8), borderwidth=1)
        style.map("Secondary.TButton", background=[("active", "#e2e8f0")])
        style.configure("Action.TButton", background="#0f766e", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(14, 8), borderwidth=0)
        style.map("Action.TButton", background=[("active", "#115e59")])
        style.configure("Log.Treeview", font=("Segoe UI", 9), rowheight=25, background="#ffffff", fieldbackground="#ffffff", foreground="#334155", borderwidth=0)
        style.configure("Log.Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e2e8f0", foreground="#334155", relief="flat")
        style.map("Log.Treeview.Heading", background=[("active", "#cbd5e1")])

    def _build_ui(self) -> None:
        header = ttk.Frame(self, style="Header.TFrame", padding=(28, 20))
        header.pack(fill="x")
        ttk.Label(header, text="▣", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 18, "bold"), padding=(10, 4)).pack(side="left", padx=(0, 12))
        brand = ttk.Frame(header, style="Header.TFrame")
        brand.pack(side="left")
        ttk.Label(brand, text=APP_TITLE, style="Brand.TLabel").pack(anchor="w")
        ttk.Label(
            brand, text="Authenticated message verification dashboard", style="HeaderText.TLabel"
        ).pack(anchor="w", pady=(2, 0))
        ttk.Label(header, text="EDUCATIONAL MODE", background="#173b60", foreground="#bfdbfe", font=("Segoe UI", 9, "bold"), padding=(12, 7)).pack(side="right", pady=7)

        controls = ttk.Frame(self, style="App.TFrame", padding=(28, 16, 28, 12))
        controls.pack(fill="x")
        ttk.Button(controls, text="＋ New message", command=self._new_message, style="Secondary.TButton").pack(side="left")
        ttk.Button(controls, text="1. Sign & send", command=self._sign_and_send, style="Primary.TButton").pack(side="left", padx=8)
        ttk.Button(controls, text="2. Verify message", command=self._verify, style="Action.TButton").pack(side="left")
        ttk.Button(controls, text="Export activity", command=self._export_audit, style="Secondary.TButton").pack(side="right")
        ttk.Button(controls, text="Rotate key", command=self._rotate_key, style="Secondary.TButton").pack(side="right", padx=8)

        workspace = ttk.Frame(self, style="App.TFrame", padding=(28, 0, 28, 14))
        workspace.pack(fill="both", expand=True)
        workspace.columnconfigure((0, 1, 2), weight=1, uniform="panel")
        workspace.rowconfigure(0, weight=1)
        sender = ttk.Frame(workspace, style="Card.TFrame", padding=16)
        network = ttk.Frame(workspace, style="Card.TFrame", padding=16)
        receiver = ttk.Frame(workspace, style="Card.TFrame", padding=16)
        sender.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        network.grid(row=0, column=1, sticky="nsew", padx=8)
        receiver.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        ttk.Label(sender, text="01  SENDER", style="Section.TLabel").pack(anchor="w")
        ttk.Label(sender, text="Compose the original message to be signed.", style="Hint.TLabel").pack(anchor="w", pady=(3, 12))
        self.sender_text = tk.Text(sender, height=14, wrap="word", font=("Consolas", 10), bg="#f8fafc", fg="#1e293b", relief="flat", padx=11, pady=11, highlightthickness=1, highlightbackground="#dbe3ee")
        self.sender_text.pack(fill="both", expand=True)
        self.sender_meta = ttk.Label(sender, text="Sequence: -\nSignature: -", justify="left", style="Meta.TLabel", padding=(10, 8))
        self.sender_meta.pack(fill="x", pady=(12, 0))

        ttk.Label(network, text="02  UNTRUSTED NETWORK", style="Section.TLabel").pack(anchor="w")
        ttk.Label(network, text="Change the payload here to simulate an attack.", style="Hint.TLabel").pack(anchor="w", pady=(3, 12))
        self.network_text = tk.Text(network, height=14, wrap="word", font=("Consolas", 10), bg="#fffaf0", fg="#1e293b", relief="flat", padx=11, pady=11, highlightthickness=1, highlightbackground="#fed7aa")
        self.network_text.pack(fill="both", expand=True)
        network_buttons = ttk.Frame(network)
        network_buttons.pack(fill="x", pady=(12, 0))
        ttk.Button(network_buttons, text="Copy packet", command=self._copy_packet, style="Secondary.TButton").pack(side="left")
        ttk.Button(network_buttons, text="Replay packet", command=self._replay, style="Secondary.TButton").pack(side="left", padx=7)
        self.packet_info = ttk.Label(network, text="No packet in transit.", justify="left", style="Hint.TLabel", wraplength=300)
        self.packet_info.pack(anchor="w", pady=(10, 0))

        ttk.Label(receiver, text="03  RECEIVER", style="Section.TLabel").pack(anchor="w")
        ttk.Label(receiver, text="Receiver accepts only authentic, fresh packets.", style="Hint.TLabel").pack(anchor="w", pady=(3, 12))
        self.receiver_text = tk.Text(receiver, height=14, wrap="word", font=("Consolas", 10), bg="#f8fafc", fg="#1e293b", relief="flat", padx=11, pady=11, highlightthickness=1, highlightbackground="#dbe3ee", state="disabled")
        self.receiver_text.pack(fill="both", expand=True)
        self.status = ttk.Label(receiver, text="● WAITING FOR A MESSAGE", style="Status.TLabel", foreground="#64748b", wraplength=300, padding=(0, 12, 0, 0))
        self.status.pack(anchor="w")

        audit_frame = ttk.Frame(self, style="Footer.TFrame", padding=(18, 13, 18, 14))
        audit_frame.pack(fill="x", padx=28, pady=(0, 22))
        ttk.Label(audit_frame, text="SECURITY ACTIVITY", style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        self.audit_view = ttk.Treeview(audit_frame, columns=("time", "action", "result", "details"), show="headings", height=5, style="Log.Treeview")
        for column, title, width in (("time", "Time", 150), ("action", "Action", 165), ("result", "Result", 110), ("details", "Details", 650)):
            self.audit_view.heading(column, text=title)
            self.audit_view.column(column, width=width, anchor="w")
        self.audit_view.pack(fill="x")

    @staticmethod
    def _canonical_packet(sequence: int, message: str) -> bytes:
        return json.dumps({"message": message, "sequence": sequence}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def _signature(self, sequence: int, message: str) -> str:
        return hmac.new(self.key, self._canonical_packet(sequence, message), hashlib.sha256).hexdigest()

    def _make_packet(self) -> dict[str, object]:
        message = self.sender_text.get("1.0", "end-1c").strip()
        if not message:
            raise ValueError("Enter a message before signing it.")
        packet = {"sequence": self.sequence, "message": message, "hmac_sha256": self._signature(self.sequence, message)}
        self.sequence += 1
        return packet

    def _new_message(self) -> None:
        self.sender_text.delete("1.0", "end")
        self.sender_text.insert("1.0", "Payment request: invoice INV-2048 | amount: INR 2,500 | recipient: Campus Store")
        self.network_text.delete("1.0", "end")
        self._set_receiver("Create a signed packet, optionally change it in transit, then verify it here.")
        self.sender_meta.configure(text="Sequence: pending\nHMAC-SHA256: pending")
        self.packet_info.configure(text="No packet in transit.")
        self._set_status("Waiting for a message.", "#486581")

    def _sign_and_send(self) -> None:
        try:
            packet = self._make_packet()
        except ValueError as exc:
            messagebox.showwarning(APP_TITLE, str(exc))
            return
        pretty = json.dumps(packet, ensure_ascii=False, indent=2)
        self.network_text.delete("1.0", "end")
        self.network_text.insert("1.0", pretty)
        self.sender_meta.configure(text=f"Sequence: {packet['sequence']}\nHMAC-SHA256: {packet['hmac_sha256']}")
        self.packet_info.configure(text="Packet signed by sender. You may edit the message or sequence number to test verification.")
        self._set_receiver("Packet is in transit. Receiver has not accepted it yet.")
        self._set_status("Signed packet sent to the untrusted network.", "#1d4ed8")
        self._log("Message sent", "SIGNED", f"Sequence {packet['sequence']} signed with HMAC-SHA256")

    def _copy_packet(self) -> None:
        raw = self.network_text.get("1.0", "end-1c").strip()
        if not raw:
            messagebox.showwarning(APP_TITLE, "Create a signed packet first.")
            return
        self.clipboard_clear()
        self.clipboard_append(raw)
        self._log("Packet copied", "NOTICE", "A packet copy is available for replay testing")
        self._set_status("Packet copied. Send it again after acceptance to demonstrate replay protection.", "#92400e")

    def _replay(self) -> None:
        try:
            packet = json.loads(self.network_text.get("1.0", "end-1c"))
            self.network_text.delete("1.0", "end")
            self.network_text.insert("1.0", json.dumps(packet, ensure_ascii=False, indent=2))
            self._set_status("Packet presented again. Verify it to test replay protection.", "#92400e")
            self._log("Replay simulation", "NOTICE", f"Sequence {packet.get('sequence', '?')} submitted again")
        except json.JSONDecodeError:
            messagebox.showwarning(APP_TITLE, "The network payload must be valid JSON.")

    def _verify(self) -> None:
        raw = self.network_text.get("1.0", "end-1c").strip()
        try:
            packet = json.loads(raw)
            sequence = packet["sequence"]
            message = packet["message"]
            supplied_signature = packet["hmac_sha256"]
            if not isinstance(sequence, int) or not isinstance(message, str) or not isinstance(supplied_signature, str):
                raise ValueError("Packet fields have invalid types.")
        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            self._reject("INVALID PACKET", f"Receiver could not read a valid signed packet: {exc}")
            return

        expected_signature = self._signature(sequence, message)
        if sequence <= self.last_accepted_sequence:
            self._reject("REPLAY BLOCKED", f"Sequence {sequence} has already been accepted or is older than {self.last_accepted_sequence}.")
        elif not hmac.compare_digest(supplied_signature, expected_signature):
            self._reject("TAMPERING DETECTED", "The HMAC signature does not match this packet. The content, sequence number, or signature was changed in transit.")
        else:
            self.last_accepted_sequence = sequence
            self._set_receiver(f"Accepted packet\n\nSequence: {sequence}\n\nMessage:\n{message}\n\nIntegrity and sender authentication: verified")
            self._set_status("ACCEPTED: authenticated message received safely.", "#15803d")
            self._log("Receiver verification", "ACCEPTED", f"Sequence {sequence} passed HMAC and freshness checks")

    def _reject(self, result: str, details: str) -> None:
        self._set_receiver(f"{result}\n\n{details}\n\nThe receiver rejected the packet and did not process its message.")
        self._set_status(f"REJECTED: {result}", "#b91c1c")
        self._log("Receiver verification", result, details)

    def _rotate_key(self) -> None:
        self.key = secrets.token_bytes(32)
        self.last_accepted_sequence = 0
        self._set_status("New session key created. Old packets now fail verification.", "#1d4ed8")
        self._log("Key rotation", "COMPLETE", "Session key replaced; receiver freshness window reset")

    def _export_audit(self) -> None:
        if not self.audit:
            messagebox.showinfo(APP_TITLE, "There are no audit events to export yet.")
            return
        filename = filedialog.asksaveasfilename(title="Export security activity", defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile="secure_transfer_audit.csv")
        if not filename:
            return
        with Path(filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "action", "result", "details"])
            writer.writeheader()
            writer.writerows(asdict(event) for event in self.audit)
        self._log("Audit export", "COMPLETE", f"Saved security activity to {filename}")

    def _set_receiver(self, value: str) -> None:
        self.receiver_text.configure(state="normal")
        self.receiver_text.delete("1.0", "end")
        self.receiver_text.insert("1.0", value)
        self.receiver_text.configure(state="disabled")

    def _set_status(self, value: str, color: str) -> None:
        self.status.configure(text=f"● {value.upper()}", foreground=color)

    def _log(self, action: str, result: str, details: str) -> None:
        event = AuditEvent(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, result, details)
        self.audit.append(event)
        self.audit_view.insert("", "end", values=(event.timestamp, event.action, event.result, event.details))
        children = self.audit_view.get_children()
        if children:
            self.audit_view.see(children[-1])


if __name__ == "__main__":
    SecureTransferLab().mainloop()
