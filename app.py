"""Secure Grade Submission Integrity Lab - an educational authenticated-message demo.

This application models a Professor (sender), an untrusted campus network,
and a University Registrar (receiver). It demonstrates HMAC-SHA256 integrity
verification and sequence-number replay protection against data-modification attacks.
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


APP_TITLE = "Secure Grade Submission Integrity Lab"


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
        self.minsize(1180, 820)
        self.geometry("1360x880")
        self.configure(bg="#f1f5f9")
        self.key = secrets.token_bytes(32)
        self.sequence = 1
        self.last_accepted_sequence = 0
        self.passed_count = 0
        self.blocked_count = 0
        self.audit: list[AuditEvent] = []
        
        self._build_styles()
        self._build_ui()
        self._bind_hotkeys()
        self._new_message()

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#f1f5f9")
        style.configure("Header.TFrame", background="#0f172a")
        style.configure("Guide.TFrame", background="#1e1b4b", padding=10)
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Footer.TFrame", background="#ffffff")
        style.configure("Brand.TLabel", background="#0f172a", foreground="#ffffff", font=("Segoe UI", 20, "bold"))
        style.configure("HeaderText.TLabel", background="#0f172a", foreground="#94a3b8", font=("Segoe UI", 10))
        style.configure("GuideText.TLabel", background="#1e1b4b", foreground="#a5f3fc", font=("Segoe UI", 10, "bold"))
        style.configure("Section1.TLabel", background="#eff6ff", foreground="#1e40af", font=("Segoe UI", 11, "bold"))
        style.configure("Section2.TLabel", background="#fffbe6", foreground="#9a3412", font=("Segoe UI", 11, "bold"))
        style.configure("Section3.TLabel", background="#ecfdf5", foreground="#065f46", font=("Segoe UI", 11, "bold"))
        style.configure("Hint.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 9))
        style.configure("Meta.TLabel", background="#0f172a", foreground="#38bdf8", font=("Consolas", 9, "bold"))
        style.configure("Status.TLabel", background="#ffffff", font=("Segoe UI", 11, "bold"))
        
        # Color-coded Buttons
        style.configure("Primary.TButton", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(14, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])
        
        style.configure("Action.TButton", background="#059669", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=(14, 8), borderwidth=0)
        style.map("Action.TButton", background=[("active", "#047857")])

        style.configure("Attack.TButton", background="#e11d48", foreground="#ffffff", font=("Segoe UI", 9, "bold"), padding=(8, 6), borderwidth=0)
        style.map("Attack.TButton", background=[("active", "#be123c")])

        style.configure("Replay.TButton", background="#d97706", foreground="#ffffff", font=("Segoe UI", 9, "bold"), padding=(8, 6), borderwidth=0)
        style.map("Replay.TButton", background=[("active", "#b45309")])

        style.configure("Secondary.TButton", background="#ffffff", foreground="#1e293b", font=("Segoe UI", 9, "bold"), padding=(9, 6), borderwidth=1)
        style.map("Secondary.TButton", background=[("active", "#e2e8f0")])

        style.configure("Log.Treeview", font=("Segoe UI", 9), rowheight=26, background="#ffffff", fieldbackground="#ffffff", foreground="#334155", borderwidth=0)
        style.configure("Log.Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#1e293b", foreground="#ffffff", relief="flat")
        style.map("Log.Treeview.Heading", background=[("active", "#334155")])

    def _build_ui(self) -> None:
        # Header Banner
        header = ttk.Frame(self, style="Header.TFrame", padding=(28, 16))
        header.pack(fill="x")
        ttk.Label(header, text="🎓", background="#2563eb", foreground="#ffffff", font=("Segoe UI", 20, "bold"), padding=(10, 4)).pack(side="left", padx=(0, 12))
        brand = ttk.Frame(header, style="Header.TFrame")
        brand.pack(side="left")
        ttk.Label(brand, text=APP_TITLE, style="Brand.TLabel").pack(anchor="w")
        ttk.Label(
            brand, text="University Registrar HMAC-SHA256 & Replay Protection Security Portal", style="HeaderText.TLabel"
        ).pack(anchor="w", pady=(2, 0))
        
        header_right = ttk.Frame(header, style="Header.TFrame")
        header_right.pack(side="right")
        
        self.stat_label = ttk.Label(header_right, text="📊 VERIFIED: 0  |  BLOCKED: 0", background="#1e293b", foreground="#f8fafc", font=("Segoe UI", 9, "bold"), padding=(10, 5))
        self.stat_label.pack(anchor="e", pady=(0, 4))
        
        ttk.Label(header_right, text="🔒 SESSION KEY: ACTIVE (HMAC-SHA256)", background="#064e3b", foreground="#6ee7b7", font=("Segoe UI", 9, "bold"), padding=(10, 5)).pack(anchor="e")

        # Visual Demo Guide Ribbon
        guide = ttk.Frame(self, style="Guide.TFrame")
        guide.pack(fill="x", padx=28, pady=(10, 0))
        guide_text = "💡 QUICK DEMO GUIDE:  Step 1 ➔ Click '1. Sign & Submit Grade' (F5)   |   Step 2 ➔ (Optional) Click Attack Button   |   Step 3 ➔ Click '2. Registrar Verify Grade' (F6)"
        ttk.Label(guide, text=guide_text, style="GuideText.TLabel").pack(anchor="w", padx=10)

        # Main Action Controls Bar
        controls = ttk.Frame(self, style="App.TFrame", padding=(28, 12, 28, 10))
        controls.pack(fill="x")
        ttk.Button(controls, text="＋ Reset New Grade", command=self._new_message, style="Secondary.TButton").pack(side="left")
        ttk.Button(controls, text="1. Sign & Submit Grade [F5]", command=self._sign_and_send, style="Primary.TButton").pack(side="left", padx=8)
        ttk.Button(controls, text="2. Registrar Verify Grade [F6]", command=self._verify, style="Action.TButton").pack(side="left")
        ttk.Button(controls, text="📥 Export Audit Log (CSV)", command=self._export_audit, style="Secondary.TButton").pack(side="right")
        ttk.Button(controls, text="🔑 Rotate Secret Key", command=self._rotate_key, style="Secondary.TButton").pack(side="right", padx=8)

        # 3-Panel Workspace
        workspace = ttk.Frame(self, style="App.TFrame", padding=(28, 0, 28, 10))
        workspace.pack(fill="both", expand=True)
        workspace.columnconfigure((0, 1, 2), weight=1, uniform="panel")
        workspace.rowconfigure(0, weight=1)
        sender = ttk.Frame(workspace, style="Card.TFrame", padding=16)
        network = ttk.Frame(workspace, style="Card.TFrame", padding=16)
        receiver = ttk.Frame(workspace, style="Card.TFrame", padding=16)
        sender.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        network.grid(row=0, column=1, sticky="nsew", padx=8)
        receiver.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        # Panel 1: Professor (Sender)
        panel1_hdr = ttk.Frame(sender, style="Card.TFrame")
        panel1_hdr.pack(fill="x", pady=(0, 8))
        ttk.Label(panel1_hdr, text="  01 | PROFESSOR (SENDER)  ", style="Section1.TLabel", padding=(6, 4)).pack(side="left")
        ttk.Label(sender, text="Compose official grade record to sign with secret key.", style="Hint.TLabel").pack(anchor="w", pady=(0, 8))
        
        self.sender_text = tk.Text(sender, height=11, wrap="word", font=("Consolas", 10), bg="#f8fafc", fg="#0f172a", relief="flat", padx=11, pady=11, highlightthickness=1, highlightbackground="#93c5fd")
        self.sender_text.pack(fill="both", expand=True)
        self.sender_meta = ttk.Label(sender, text="Sequence: -\nHMAC-SHA256: -", justify="left", style="Meta.TLabel", padding=(10, 8))
        self.sender_meta.pack(fill="x", pady=(10, 0))

        # Panel 2: Untrusted Campus Network
        panel2_hdr = ttk.Frame(network, style="Card.TFrame")
        panel2_hdr.pack(fill="x", pady=(0, 8))
        ttk.Label(panel2_hdr, text="  02 | UNTRUSTED CAMPUS NETWORK  ", style="Section2.TLabel", padding=(6, 4)).pack(side="left")
        ttk.Label(network, text="Simulate a student intercepting & modifying the payload.", style="Hint.TLabel").pack(anchor="w", pady=(0, 8))
        
        self.network_text = tk.Text(network, height=9, wrap="word", font=("Consolas", 10), bg="#fffbe6", fg="#7c2d12", relief="flat", padx=11, pady=11, highlightthickness=1, highlightbackground="#fde68a")
        self.network_text.pack(fill="both", expand=True)
        
        # Attack Buttons Box
        attack_title = ttk.Label(network, text="⚡ SIMULATE ATTACKS (ONE-CLICK):", style="Hint.TLabel", font=("Segoe UI", 9, "bold"), foreground="#dc2626")
        attack_title.pack(anchor="w", pady=(8, 4))
        
        attack_btn_box = ttk.Frame(network, style="Card.TFrame")
        attack_btn_box.pack(fill="x")
        ttk.Button(attack_btn_box, text="⚡ Tamper (F ➔ A+)", command=self._attack_tamper_grade, style="Attack.TButton").pack(side="left", padx=(0, 3))
        ttk.Button(attack_btn_box, text="⚡ Tamper (Score 95)", command=self._attack_tamper_score, style="Attack.TButton").pack(side="left", padx=3)
        ttk.Button(attack_btn_box, text="🔄 Replay Packet", command=self._replay, style="Replay.TButton").pack(side="left", padx=(3, 0))

        self.packet_info = ttk.Label(network, text="No grade packet in transit.", justify="left", style="Hint.TLabel", wraplength=320)
        self.packet_info.pack(anchor="w", pady=(8, 0))

        # Panel 3: Registrar (Receiver)
        panel3_hdr = ttk.Frame(receiver, style="Card.TFrame")
        panel3_hdr.pack(fill="x", pady=(0, 8))
        ttk.Label(panel3_hdr, text="  03 | REGISTRAR (RECEIVER)  ", style="Section3.TLabel", padding=(6, 4)).pack(side="left")
        ttk.Label(receiver, text="Registrar checks HMAC & sequence before recording grade.", style="Hint.TLabel").pack(anchor="w", pady=(0, 8))
        
        self.receiver_text = tk.Text(receiver, height=11, wrap="word", font=("Consolas", 10), bg="#f8fafc", fg="#0f172a", relief="flat", padx=11, pady=11, highlightthickness=1, highlightbackground="#6ee7b7", state="disabled")
        self.receiver_text.pack(fill="both", expand=True)
        
        self.status_frame = tk.Frame(receiver, bg="#f1f5f9", padx=12, pady=10)
        self.status_frame.pack(fill="x", pady=(10, 0))
        self.status = tk.Label(self.status_frame, text="● WAITING FOR GRADE RECORD", font=("Segoe UI", 10, "bold"), bg="#f1f5f9", fg="#64748b", wraplength=310, anchor="w", justify="left")
        self.status.pack(fill="x")

        # Security Activity Audit Log
        audit_frame = ttk.Frame(self, style="Footer.TFrame", padding=(18, 10, 18, 12))
        audit_frame.pack(fill="x", padx=28, pady=(0, 16))
        ttk.Label(audit_frame, text="SECURITY ACTIVITY LOG", style="Section1.TLabel", padding=(4, 2)).pack(anchor="w", pady=(0, 6))
        
        self.audit_view = ttk.Treeview(audit_frame, columns=("time", "action", "result", "details"), show="headings", height=4, style="Log.Treeview")
        for column, title, width in (("time", "Timestamp", 150), ("action", "Action", 160), ("result", "Status Result", 140), ("details", "Security Audit Log Details", 660)):
            self.audit_view.heading(column, text=title)
            self.audit_view.column(column, width=width, anchor="w")
        self.audit_view.pack(fill="x")
        
        # Configure row color tags for treeview
        self.audit_view.tag_configure("SIGNED", background="#eff6ff", foreground="#1e40af")
        self.audit_view.tag_configure("TAMPERED", background="#fff1f2", foreground="#be123c")
        self.audit_view.tag_configure("ACCEPTED", background="#f0fdf4", foreground="#15803d")
        self.audit_view.tag_configure("REJECTED", background="#fef2f2", foreground="#b91c1c")
        self.audit_view.tag_configure("REPLAY", background="#fffbeb", foreground="#b45309")
        self.audit_view.tag_configure("KEY", background="#e0e7ff", foreground="#4338ca")

    def _bind_hotkeys(self) -> None:
        self.bind("<F5>", lambda e: self._sign_and_send())
        self.bind("<F6>", lambda e: self._verify())

    def _update_stats(self) -> None:
        self.stat_label.configure(text=f"📊 VERIFIED: {self.passed_count}  |  BLOCKED: {self.blocked_count}")

    @staticmethod
    def _canonical_packet(sequence: int, message: str) -> bytes:
        return json.dumps({"message": message, "sequence": sequence}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def _signature(self, sequence: int, message: str) -> str:
        return hmac.new(self.key, self._canonical_packet(sequence, message), hashlib.sha256).hexdigest()

    def _make_packet(self) -> dict[str, object]:
        message = self.sender_text.get("1.0", "end-1c").strip()
        if not message:
            raise ValueError("Enter a grade record message before signing it.")
        packet = {"sequence": self.sequence, "message": message, "hmac_sha256": self._signature(self.sequence, message)}
        self.sequence += 1
        return packet

    def _new_message(self) -> None:
        self.sender_text.delete("1.0", "end")
        self.sender_text.insert("1.0", "Grade Record: Student STU-2024-8841 (Alex Johnson) | Course: CS301 Cryptography | Final Grade: F | Score: 42/100")
        self.network_text.delete("1.0", "end")
        self._set_receiver("Ready. Click '1. Sign & Submit Grade' (F5) to send an authenticated packet.")
        self.sender_meta.configure(text="Sequence: pending\nHMAC-SHA256: pending")
        self.packet_info.configure(text="No grade packet in transit.")
        self._set_status("● WAITING FOR GRADE RECORD", "#f1f5f9", "#64748b")

    def _sign_and_send(self) -> None:
        try:
            packet = self._make_packet()
        except ValueError as exc:
            messagebox.showwarning(APP_TITLE, str(exc))
            return
        pretty = json.dumps(packet, ensure_ascii=False, indent=2)
        self.network_text.delete("1.0", "end")
        self.network_text.insert("1.0", pretty)
        self.sender_meta.configure(text=f"Sequence: #{packet['sequence']}\nHMAC-SHA256: {packet['hmac_sha256'][:28]}...")
        self.packet_info.configure(text="Grade packet signed with HMAC. Now click '2. Registrar Verify Grade' (F6) OR use an attack button.")
        self._set_receiver("Grade packet in transit. Registrar waiting for verification call.")
        self._set_status("● SIGNED: Grade record signed with secret key & sent.", "#dbeafe", "#1d4ed8")
        self._log("Grade record sent", "SIGNED", f"Sequence #{packet['sequence']} signed with HMAC-SHA256 key", tag="SIGNED")

    def _attack_tamper_grade(self) -> None:
        raw = self.network_text.get("1.0", "end-1c").strip()
        if not raw:
            messagebox.showwarning(APP_TITLE, "Sign and submit a grade packet first.")
            return
        try:
            packet = json.loads(raw)
            if "message" in packet and isinstance(packet["message"], str):
                if "Grade: F" in packet["message"]:
                    packet["message"] = packet["message"].replace("Grade: F", "Grade: A+")
                else:
                    packet["message"] += " [Tampered: Grade changed to A+]"
                pretty = json.dumps(packet, ensure_ascii=False, indent=2)
                self.network_text.delete("1.0", "end")
                self.network_text.insert("1.0", pretty)
                self.packet_info.configure(text="⚠️ ATTACK EXECUTED: Grade altered from 'F' to 'A+' in network! HMAC signature was NOT updated.")
                self._set_status("⚠️ ATTACK SIMULATED: Grade tampered to A+. Click Verify to test Registrar detection.", "#fef3c7", "#b45309")
                self._log("Attack Simulation", "TAMPERED", "Modified grade payload to 'A+' without updating secret HMAC signature", tag="TAMPERED")
        except json.JSONDecodeError:
            messagebox.showwarning(APP_TITLE, "The network payload must be valid JSON.")

    def _attack_tamper_score(self) -> None:
        raw = self.network_text.get("1.0", "end-1c").strip()
        if not raw:
            messagebox.showwarning(APP_TITLE, "Sign and submit a grade packet first.")
            return
        try:
            packet = json.loads(raw)
            if "message" in packet and isinstance(packet["message"], str):
                if "42/100" in packet["message"]:
                    packet["message"] = packet["message"].replace("42/100", "95/100")
                else:
                    packet["message"] += " [Tampered: Score changed to 95/100]"
                pretty = json.dumps(packet, ensure_ascii=False, indent=2)
                self.network_text.delete("1.0", "end")
                self.network_text.insert("1.0", pretty)
                self.packet_info.configure(text="⚠️ ATTACK EXECUTED: Score altered from 42 to 95 in network! HMAC signature was NOT updated.")
                self._set_status("⚠️ ATTACK SIMULATED: Score tampered to 95. Click Verify to test Registrar detection.", "#fef3c7", "#b45309")
                self._log("Attack Simulation", "TAMPERED", "Modified score payload to '95/100' without updating secret HMAC signature", tag="TAMPERED")
        except json.JSONDecodeError:
            messagebox.showwarning(APP_TITLE, "The network payload must be valid JSON.")

    def _replay(self) -> None:
        try:
            packet = json.loads(self.network_text.get("1.0", "end-1c"))
            self.network_text.delete("1.0", "end")
            self.network_text.insert("1.0", json.dumps(packet, ensure_ascii=False, indent=2))
            self.packet_info.configure(text="🔄 REPLAY SIMULATION: Re-submitting existing packet to test Registrar sequence memory.")
            self._set_status("🔄 REPLAY SIMULATION: Click '2. Registrar Verify Grade' to test replay protection.", "#fef3c7", "#b45309")
            self._log("Replay simulation", "REPLAY", f"Sequence #{packet.get('sequence', '?')} re-submitted", tag="REPLAY")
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
            self._reject("INVALID PACKET", f"Registrar could not read a valid signed grade packet: {exc}")
            return

        expected_signature = self._signature(sequence, message)
        if sequence <= self.last_accepted_sequence:
            self.blocked_count += 1
            self._update_stats()
            self._reject("REPLAY BLOCKED", f"Sequence #{sequence} has already been recorded (Last recorded: #{self.last_accepted_sequence}). Duplicate packet rejected!", tag="REPLAY")
        elif not hmac.compare_digest(supplied_signature, expected_signature):
            self.blocked_count += 1
            self._update_stats()
            self._reject("TAMPERING DETECTED", "HMAC Signature Mismatch! Grade payload was modified in transit. Attack blocked!", tag="REJECTED")
        else:
            self.last_accepted_sequence = sequence
            self.passed_count += 1
            self._update_stats()
            self._set_receiver(f"✅ GRADE RECORD VERIFIED & SAVED BY REGISTRAR!\n\nSequence: #{sequence}\n\nAccepted Content:\n{message}\n\nHMAC Signature: VALID ✅\nProfessor Authentication: VERIFIED ✅")
            self._set_status("✅ ACCEPTED: Grade record authenticated and saved by Registrar.", "#dcfce7", "#15803d")
            self._log("Registrar verification", "ACCEPTED", f"Sequence #{sequence} passed HMAC and replay freshness checks", tag="ACCEPTED")

    def _reject(self, result: str, details: str, tag: str = "REJECTED") -> None:
        if "TAMPERING" in result:
            icon = "❌"
            bg_col = "#fee2e2"
            fg_col = "#b91c1c"
        else:
            icon = "⚠️"
            bg_col = "#fef3c7"
            fg_col = "#b45309"
        self._set_receiver(f"{icon} {result}\n\n{details}\n\nThe Registrar REJECTED the grade packet. It was NOT saved to student records.")
        self._set_status(f"{icon} REJECTED: {result}", bg_col, fg_col)
        self._log("Registrar verification", result, details, tag=tag)

    def _rotate_key(self) -> None:
        self.key = secrets.token_bytes(32)
        self.last_accepted_sequence = 0
        self._set_status("🔑 KEY ROTATED: New session key generated. Old packets will fail verification.", "#e0e7ff", "#4338ca")
        self._log("Key rotation", "COMPLETE", "Session key replaced; Registrar sequence memory reset", tag="KEY")

    def _export_audit(self) -> None:
        if not self.audit:
            messagebox.showinfo(APP_TITLE, "There are no security log events to export yet.")
            return
        filename = filedialog.asksaveasfilename(title="Export security activity", defaultextension=".csv", filetypes=[("CSV file", "*.csv")], initialfile="grade_submission_security_audit.csv")
        if not filename:
            return
        with Path(filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "action", "result", "details"])
            writer.writeheader()
            writer.writerows(asdict(event) for event in self.audit)
        self._log("Audit export", "COMPLETE", f"Saved security activity to {filename}", tag="KEY")

    def _set_receiver(self, value: str) -> None:
        self.receiver_text.configure(state="normal")
        self.receiver_text.delete("1.0", "end")
        self.receiver_text.insert("1.0", value)
        self.receiver_text.configure(state="disabled")

    def _set_status(self, value: str, bg_color: str, fg_color: str) -> None:
        self.status_frame.configure(bg=bg_color)
        self.status.configure(text=value, bg=bg_color, fg=fg_color)

    def _log(self, action: str, result: str, details: str, tag: str = "SIGNED") -> None:
        event = AuditEvent(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, result, details)
        self.audit.append(event)
        self.audit_view.insert("", "end", values=(event.timestamp, event.action, event.result, event.details), tags=(tag,))
        children = self.audit_view.get_children()
        if children:
            self.audit_view.see(children[-1])


if __name__ == "__main__":
    SecureTransferLab().mainloop()
