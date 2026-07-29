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
        self.minsize(1000, 700)
        self.geometry("1160x780")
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
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#102a43")
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground="#486581")
        style.configure("Status.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build_ui(self) -> None:
        header = ttk.Frame(self, padding=(22, 18, 22, 8))
        header.pack(fill="x")
        ttk.Label(header, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Educational simulation of authenticated integrity, tampering, and replay detection.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        controls = ttk.Frame(self, padding=(22, 0, 22, 10))
        controls.pack(fill="x")
        ttk.Button(controls, text="New signed message", command=self._new_message, style="Accent.TButton").pack(side="left")
        ttk.Button(controls, text="Sign & send", command=self._sign_and_send).pack(side="left", padx=8)
        ttk.Button(controls, text="Verify at receiver", command=self._verify).pack(side="left")
        ttk.Button(controls, text="Export audit log", command=self._export_audit).pack(side="right")
        ttk.Button(controls, text="Rotate session key", command=self._rotate_key).pack(side="right", padx=8)

        panes = ttk.Panedwindow(self, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=22, pady=(0, 12))
        sender = ttk.Labelframe(panes, text="1. Sender", padding=12)
        network = ttk.Labelframe(panes, text="2. Untrusted network", padding=12)
        receiver = ttk.Labelframe(panes, text="3. Receiver", padding=12)
        panes.add(sender, weight=1)
        panes.add(network, weight=1)
        panes.add(receiver, weight=1)

        ttk.Label(sender, text="Message to authenticate").pack(anchor="w")
        self.sender_text = tk.Text(sender, height=13, wrap="word", font=("Consolas", 10))
        self.sender_text.pack(fill="both", expand=True, pady=(4, 10))
        self.sender_meta = ttk.Label(sender, text="Sequence: -\nSignature: -", justify="left")
        self.sender_meta.pack(anchor="w")

        ttk.Label(network, text="Edit this payload to simulate tampering").pack(anchor="w")
        self.network_text = tk.Text(network, height=13, wrap="word", font=("Consolas", 10))
        self.network_text.pack(fill="both", expand=True, pady=(4, 10))
        network_buttons = ttk.Frame(network)
        network_buttons.pack(fill="x")
        ttk.Button(network_buttons, text="Copy signed packet", command=self._copy_packet).pack(side="left")
        ttk.Button(network_buttons, text="Replay last packet", command=self._replay).pack(side="left", padx=7)
        self.packet_info = ttk.Label(network, text="No packet in transit.", justify="left")
        self.packet_info.pack(anchor="w", pady=(10, 0))

        ttk.Label(receiver, text="Verification outcome").pack(anchor="w")
        self.receiver_text = tk.Text(receiver, height=13, wrap="word", font=("Consolas", 10), state="disabled")
        self.receiver_text.pack(fill="both", expand=True, pady=(4, 10))
        self.status = ttk.Label(receiver, text="Waiting for a message.", style="Status.TLabel", foreground="#486581", wraplength=280)
        self.status.pack(anchor="w")

        audit_frame = ttk.Labelframe(self, text="Security activity", padding=8)
        audit_frame.pack(fill="x", padx=22, pady=(0, 20))
        self.audit_view = ttk.Treeview(audit_frame, columns=("time", "action", "result", "details"), show="headings", height=7)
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
        self.status.configure(text=value, foreground=color)

    def _log(self, action: str, result: str, details: str) -> None:
        event = AuditEvent(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, result, details)
        self.audit.append(event)
        self.audit_view.insert("", "end", values=(event.timestamp, event.action, event.result, event.details))
        children = self.audit_view.get_children()
        if children:
            self.audit_view.see(children[-1])


if __name__ == "__main__":
    SecureTransferLab().mainloop()
