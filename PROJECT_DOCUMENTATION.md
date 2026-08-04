# PROJECT DOCUMENTATION

---

## TITLE:
**Simulation of Data Modification & Replay Attack with HMAC-SHA256 Integrity Verification in University Grade Submission System**

---

# INDEX

| SR NO | Topic | PAGE NO |
| :---: | :--- | :---: |
| **1** | Abstract | 2 |
| **2** | Introduction | 2 |
| **3** | Problem Statement | 2 |
| **4** | Objectives | 2 |
| **5** | Technologies Used | 3 |
| **6** | Software Requirements | 3 |
| **7** | System Architecture | 3 |
| **8** | Project Modules | 4 |
| **9** | Working | 4 |
| **10** | Data Modification Attack Explanation | 4 |
| **11** | Prevention Of Data Modification Attack | 5 |
| **12** | Outputs (Screenshots of Application Pages) | 6 |
| **13** | Outcome | 8 |

---

## ABSTRACT:

Information security has become a critical pillar of modern academic and institutional communication systems, as sensitive administrative and student record data are transmitted across computer networks every day. During data transmission, malicious attackers or unauthorized users may attempt to intercept and modify the original information—such as altering academic marks or grades—which leads to unauthorized privileges, compromised record integrity, and loss of institutional trust. Such an attack is classified as a **Data Modification Attack**, an **Active Attack** in Information and Network Security. Additionally, an attacker may re-submit a previously valid packet, known as a **Replay Attack**.

This project presents a **Simulation of a Data Modification Attack and Replay Protection with HMAC-SHA256 Integrity Verification** developed using Python and the Tkinter graphical user interface library. The application models a three-tier architecture comprising:
1. **Professor (Sender)**: Formulates and signs official student grade records using a shared secret session key and sequence counter.
2. **Untrusted Campus Network**: Simulates an insecure transit medium where an attacker can intercept, view, modify JSON grade payloads (e.g., changing grade `F` to `A+` or score `42` to `95`), or re-send stale packets.
3. **University Registrar (Receiver)**: Verifies the integrity and freshness of received grade packets before recording them into official student records.

The **HMAC-SHA256 (Hash-based Message Authentication Code)** algorithm is used to generate a unique, key-dependent cryptographic signature for every message. Upon receiving a packet, the Registrar independently re-computes the HMAC signature using the shared secret key and compares it against the transmitted signature. If the signatures match and the sequence number is strictly greater than the last recorded sequence, the grade record is accepted and saved. If the signature mismatches, the system flags a **Data Modification Attack** and rejects the packet. If the sequence number has already been processed, the system flags a **Replay Attack** and blocks the packet.

The project features a high-contrast professional GUI with one-click attack preset buttons, live verification stats (`VERIFIED` vs `BLOCKED`), hotkey shortcuts (`F5` and `F6`), session key rotation, and an automated Security Activity Log exportable to CSV.

---

## INTRODUCTION:

In today's digital era, large amounts of sensitive information are transmitted over local campus networks and the Internet continuously. This information includes personal details, financial records, confidential institutional data, and student academic evaluations. Ensuring the security, authenticity, and integrity of data during transmission is one of the primary challenges in Information and Network Security.

Cybersecurity threats and attacks are broadly categorized into two main classes:
- **Passive Attacks**: The attacker monitors or eavesdrops on communication to read data without altering its contents (e.g., sniffing, traffic analysis).
- **Active Attacks**: The attacker actively interferes with the communication stream by modifying, injecting, deleting, or replaying data packets.

A **Data Modification Attack** is a dangerous form of active attack in which an adversary intercepts a transmitted message and alters its payload before it reaches the intended recipient. If proper cryptographic integrity mechanisms are absent, the receiver might accept the tampered information as authentic. Furthermore, in a **Replay Attack**, an attacker captures a valid transmission sent earlier and re-transmits it later to duplicate an action unauthorizedly.

This project focuses on building a practical interactive simulator in **Python (Tkinter)** to demonstrate how data modification and replay attacks take place in a **University Grade Submission System**, and how **HMAC-SHA256 cryptographic message authentication codes** paired with **monotonic sequence numbers** detect and prevent such attacks effectively.

---

## PROBLEM STATEMENT:

In digital communication networks, data is transmitted across multiple intermediary nodes between sender and receiver. During transmission over unencrypted or untrusted networks, an attacker can intercept messages and modify critical content without the knowledge of either communicating party.

In academic institutions, if a professor submits student grades to the central university registrar over a network, a student or malicious insider could intercept the packet in transit and modify a failing grade (`F`) to a top grade (`A+`). 

The core problem addressed in this project is:
> **"How can unauthorized modification and replay of transmitted digital records be detected and prevented using cryptographic integrity and authentication techniques?"**

To solve this problem, this project implements an interactive graphical simulator utilizing **HMAC-SHA256 cryptographic verification**, **sequence number tracking**, **session key rotation**, and **real-time security audit logging**.

---

## OBJECTIVES:

The main objectives of this project are:
1. To understand the fundamental concepts of **Active Attacks** vs **Passive Attacks** in Network Security.
2. To study the working mechanism of **Data Modification Attacks** and **Replay Attacks**.
3. To simulate an untrusted network environment where data payloads can be intercepted and tampered with.
4. To implement **HMAC-SHA256 (Hash-based Message Authentication Code)** signature generation and verification using Python's `hmac` and `hashlib` libraries.
5. To implement **Sequence Numbers** for detecting and blocking duplicate or stale packet replay attacks.
6. To design a professional, high-contrast, color-coded **Tkinter GUI** for clear visual demonstration.
7. To provide **One-Click Attack Presets** (Grade Tamper `F → A+`, Score Tamper `42 → 95`, Replay Packet) for instant, error-free demonstration.
8. To maintain an automated **Security Activity Audit Log** exportable to CSV format.
9. To demonstrate key rotation mechanics for resetting security sessions.

---

## TECHNOLOGY USED:

### 1. Python Programming Language (Python 3.10+)
Python is used as the primary programming language for implementing the application logic, cryptographic verification, data structures, and user interface.
* **Key Advantages**: Clean syntax, built-in security libraries (`hmac`, `hashlib`, `secrets`), lightweight runtime, cross-platform compatibility.

### 2. Tkinter Graphical User Interface
Tkinter is Python's standard GUI toolkit used to construct the interactive 3-panel dashboard.
* **Components Built**: Custom styled frames, section banners, scrollable code editors (`Text`), Treeview security logs (`ttk.Treeview`), status badges, color-coded action buttons.

### 3. HMAC-SHA256 (Hash-based Message Authentication Code)
HMAC-SHA256 combines the cryptographic Hash-SHA256 algorithm with a 256-bit secret key (`secrets.token_bytes(32)`).
* **Purpose**: Guarantees both **Data Integrity** (detecting payload changes) and **Data Authenticity** (verifying sender identity).

### 4. Built-in Python Standard Libraries
* `hmac` & `hashlib`: Cryptographic signature computation and constant-time string comparison (`hmac.compare_digest`).
* `json`: Structured canonical data formatting and network payload parsing.
* `secrets`: Cryptographically secure random key generation.
* `csv` & `pathlib`: Exporting security audit records to external CSV files.
* `dataclasses`: Clean representation of security audit events.

---

## SOFTWARE REQUIREMENTS:

| Software / Component | Purpose |
| :--- | :--- |
| **Python 3.10 or higher** | Core application runtime and standard library execution |
| **Tkinter Library** | Built-in GUI toolkit for constructing the dashboard interface |
| **hashlib & hmac Libraries** | Cryptographic SHA-256 hashing and HMAC signature generation |
| **Visual Studio Code / Antigravity IDE** | Code development, testing, and debugging environment |
| **Windows OS / macOS / Linux** | Supported host operating systems |

---

## SYSTEM ARCHITECTURE:

```text
+-------------------------------------------------------------------------+
|                         PROFESSOR (SENDER)                              |
|  - Prepares Grade Message: "Student STU-8841 | CS301 | Grade: F"          |
|  - Assigns Monotonic Sequence Number (#1, #2, #3...)                    |
|  - Signs packet with Shared Secret Key using HMAC-SHA256                 |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                     UNTRUSTED CAMPUS NETWORK                            |
|  - Transmits JSON Packet: {"sequence": 1, "message": "...", "hmac": ".."}  |
|  - ATTACKER INTERCEPTION & MANIPULATION:                                |
|    * Tamper Grade: Alters "Grade: F" -> "Grade: A+"                     |
|    * Tamper Score: Alters "Score: 42" -> "Score: 95"                   |
|    * Replay Attack: Re-transmits an old accepted packet                 |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                     REGISTRAR (RECEIVER)                                |
|  1. Parse JSON Packet & Extract Sequence, Message, HMAC Signature       |
|  2. Check Sequence Freshness: Is Sequence > Last Recorded Sequence?     |
|  3. Compute Expected HMAC = HMAC_SHA256(SecretKey, Canonical(Packet))  |
|  4. Constant-Time Signature Comparison (hmac.compare_digest)           |
+-------------------------------------------------------------------------+
                                    |
                 +------------------+------------------+
                 |                                     |
                 v                                     v
   [ Signatures Match & Fresh ]          [ Mismatch OR Stale Sequence ]
                 |                                     |
                 v                                     v
    ✅ ACCEPTED & RECORDED                 ❌ REJECTED & LOGGED
 (Grade saved into student file)        (Data Modification / Replay Alert)
```

---

## SYSTEM ARCHITECTURE COMPONENTS:

1. **Sender Module (Professor)**: Formulates student evaluation records, attaches sequence numbers, and generates HMAC-SHA256 signatures using a 256-bit secret session key.
2. **Untrusted Network Module**: Represents the transmission channel where packets reside in transit. Allows simulating data modification (payload alteration) and packet replay attacks.
3. **HMAC Cryptographic Engine**: Computes canonical JSON representations (`{"message": "...", "sequence": N}`) and calculates SHA-256 HMAC digest values.
4. **Verification & Receiver Module (Registrar)**: Compares incoming signatures with locally computed signatures and verifies sequence monotonicity.
5. **Security Audit Log Module**: Records all events (signing, tampering, acceptance, rejection, key rotation) with timestamps, tags, and CSV export functionality.

---

## PROJECT MODULES:

### Module 1: Sender Module (Professor)
The Professor enters official student grade information.
* **Example Original Message**:
  `Grade Record: Student STU-2024-8841 (Alex Johnson) | Course: CS301 Cryptography | Final Grade: F | Score: 42/100`
* The system canonicalizes the payload, assigns sequence `#1`, and attaches an HMAC signature:
  `hmac_sha256: 8f9a2b7e...`

### Module 2: Data Modification & Replay Attack Module
Simulates an adversary on the untrusted campus network.
* **Attack Scenario A (Grade Tampering)**: Attacker edits `"Final Grade: F"` to `"Final Grade: A+"`.
* **Attack Scenario B (Score Tampering)**: Attacker edits `"Score: 42/100"` to `"Score: 95/100"`.
* **Attack Scenario C (Replay Attack)**: Attacker captures a previously verified packet and re-submits it again.

### Module 3: HMAC-SHA256 Generation & Verification Module
Uses Python's `hmac.new(key, msg, hashlib.sha256).hexdigest()` to compute a 64-character hexadecimal signature. The receiver uses `hmac.compare_digest()` to prevent timing side-channel attacks.

### Module 4: Sequence Monotonicity Module
Tracks `last_accepted_sequence`. If an incoming packet's sequence number is `<= last_accepted_sequence`, it is identified as a **Replay Attack** and rejected.

### Module 5: Security Activity & Analytics Log Module
Displays real-time execution statistics (`VERIFIED` vs `BLOCKED`), highlights activity logs with color tags (`ACCEPTED`, `TAMPERED`, `REJECTED`, `REPLAY`), and exports structured CSV logs.

---

## WORKING OF PROJECT:

### Step 1: Formulate & Sign Grade Record
The Professor clicks **1. Sign & Submit Grade [F5]**. The system creates a signed JSON packet:
```json
{
  "sequence": 1,
  "message": "Grade Record: Student STU-2024-8841 (Alex Johnson) | Course: CS301 Cryptography | Final Grade: F | Score: 42/100",
  "hmac_sha256": "3a4b9c1d8e..."
}
```

### Step 2: Transmit Through Network
The packet enters Panel 2 (**Untrusted Campus Network**).

### Step 3: Simulate Attack (Optional)
The user can click an attack button:
- **`⚡ Tamper (F ➔ A+)`**: Alters payload string to `"Final Grade: A+"` without updating signature.
- **`⚡ Tamper (Score 95)`**: Alters payload string to `"Score: 95/100"`.
- **`🔄 Replay Packet`**: Presents an already processed packet sequence again.

### Step 4: Registrar Verification
The Registrar clicks **2. Registrar Verify Grade [F6]**:
1. Checks sequence freshness.
2. Re-computes expected HMAC signature.
3. Compares signatures.

### Step 5: Display Decision & Audit Log
- **If Unmodified**: Status displays `✅ ACCEPTED: Grade record authenticated and saved by Registrar.`
- **If Modified**: Status displays `❌ REJECTED: TAMPERING DETECTED! HMAC Signature Mismatch.`
- **If Replayed**: Status displays `⚠️ REJECTED: REPLAY BLOCKED! Duplicate Sequence Packet.`

---

## ATTACK EXPLANATION:

### 1. Data Modification Attack
An active attack where an adversary alters data content during transit. Because HMAC depends on both the key and the message content, changing even a single character in the message completely invalidates the signature unless the attacker knows the secret key.

* **Original Payload**: `Final Grade: F` ➔ `HMAC: 3a4b9c...`
* **Tampered Payload**: `Final Grade: A+` ➔ `Expected HMAC: f8e7d6...` (Received: `3a4b9c...`)
* **Result**: `Expected HMAC != Received HMAC` ➔ **ATTACK BLOCKED**.

### 2. Replay Attack
An active attack where a valid signed packet is re-sent by an adversary at a later time.
* **First Transmission**: `Sequence: #1` ➔ `ACCEPTED` (Last Recorded sequence becomes `1`).
* **Replay Transmission**: `Sequence: #1` ➔ `Sequence 1 <= Last Recorded 1` ➔ **REPLAY BLOCKED**.

---

## PREVENTION OF DATA MODIFICATION ATTACKS:

1. **HMAC (Hash-based Message Authentication Codes)**: Ensures both message authenticity and integrity using a shared secret key.
2. **Sequence Numbers & Timestamps**: Prevents replay attacks by enforcing monotonically increasing packet identifiers.
3. **Session Key Rotation**: Periodically generating new session keys (`secrets.token_bytes(32)`) limits the exposure window of any key.
4. **Digital Signatures (Public Key Cryptography)**: Provides non-repudiation using RSA / ECC asymmetric keys.
5. **Transport Layer Security (TLS/HTTPS)**: Encrypts network traffic to prevent eavesdropping and tampering at the network layer.

---

## 12. OUTPUT & TEST SCENARIO DEMONSTRATION

The application provides an interactive, visual 5-step operational demonstration of grade record transmission, attack simulation, and Registrar integrity verification:

### Output Scenario 1: Initial System State (System Ready / Idle)
- **Description**: The application launches in a clean idle state with all three panels initialized.
- **Panel Status**:
  - *Professor (Sender)*: Displays default grade record (`Student STU-2024-8841 | CS301 | Grade: F | Score: 42/100`).
  - *Untrusted Network*: No packet in transit.
  - *Registrar (Receiver)*: `● WAITING FOR GRADE RECORD`.
- **Security Audit Log**: Log table initialized.

### Output Scenario 2: Grade Record Signing & Transmission (Sequence #1)
- **Action**: Professor clicks `1. Sign & Submit Grade [F5]`.
- **System Operation**: Calculates HMAC-SHA256 signature for Sequence `#1` using secret key.
- **Audit Log Entry**: `[SIGNED] Grade record sent | Sequence #1 signed with HMAC-SHA256 key`.

### Output Scenario 3: Transmitting Packet in Insecure Medium (Sequence #2)
- **Action**: Professor signs Sequence `#2`.
- **Network Panel View**: Transmits structured JSON packet:
  ```json
  {
    "sequence": 2,
    "message": "Grade Record: Student STU-2024-8841 (Alex Johnson) | Course: CS301 Cryptography | Final Grade: F | Score: 42/100",
    "hmac_sha256": "ce5e151a015ea1437da2569577b773ff054eb77de84f8b66efe65a5fa73b5049"
  }
  ```
- **Registrar Status**: `● SIGNED: Grade record signed with secret key & sent.`

### Output Scenario 4: Attack Simulation (Data Modification Attack F ➔ A+)
- **Action**: Attacker clicks `⚡ Tamper (F ➔ A+)` in the Untrusted Campus Network panel.
- **Network Modification**: Payload string is altered from `Final Grade: F` to `Final Grade: A+`. Crucially, the HMAC signature remains unchanged (`ce5e151a...`), simulating an unauthorized in-flight change.
- **System Warning**: `⚠️ ATTACK EXECUTED: Grade altered from 'F' to 'A+' in network! HMAC signature was NOT updated.`
- **Audit Log Entry**: `[TAMPERED] Attack Simulation | Modified grade payload to 'A+' without updating secret HMAC signature`.

### Output Scenario 5: Registrar Verification & Attack Rejection
- **Action**: Registrar clicks `2. Registrar Verify Grade [F6]`.
- **Cryptographic Verification**:
  1. Registrar re-computes HMAC over received message (`Final Grade: A+`).
  2. Compares expected digest vs received digest (`ce5e151a...`).
  3. Detects HMAC Mismatch (`Expected != Received`).
- **Registrar Decision Output**:
  - `❌ TAMPERING DETECTED: HMAC Signature Mismatch! Grade payload was modified in transit. Attack blocked!`
  - Status Banner: Red `❌ REJECTED: TAMPERING DETECTED`.
- **Audit Log Entry**: `[TAMPERING DETECTED] Registrar verification | HMAC Signature Mismatch! Grade payload was modified in transit. Attack blocked!`.

---

## 13. OUTCOME & CONCLUSION

The project successfully demonstrates the concept of a **Data Modification Attack** and **Replay Attack** within an active Information and Network Security context. The developed Python/Tkinter application provides a hands-on, practical simulation of how cryptographic techniques protect sensitive university grade records from unauthorized tampering and replay attempts.

### Key Achievements:
- Successfully implemented **HMAC-SHA256 cryptographic verification** for message integrity and origin authentication.
- Successfully implemented **sequence number memory** for replay attack prevention.
- Developed an interactive, color-coded, professional 3-panel Tkinter GUI with one-click attack triggers and live verification analytics (`VERIFIED` vs `BLOCKED`).
- Implemented real-time security audit logging with tagged rows and CSV log export functionality.
- Provided a clear academic understanding of how cryptographic hash functions and message authentication codes safeguard digital communication.

---
