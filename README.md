# Secure Grade Submission Integrity Lab

An educational Python application demonstrating how a **University Registrar (Receiver)** detects and rejects tampered grades or replayed submissions sent by a **Professor (Sender)** over an untrusted campus network using **HMAC-SHA256** signatures and sequence numbers.

## Threat Model & What it Demonstrates

- **Professor (Sender)** signs an official student grade record using an HMAC-SHA256 session key.
- **Untrusted Campus Network**: Simulates a student or adversary attempting a **Data Modification Attack** (e.g. changing `Final Grade: F` to `Final Grade: A+` or modifying marks in transit).
- **Registrar (Receiver)** independently re-computes the HMAC-SHA256 signature using the shared secret session key before accepting the grade into student records.
- **Replay Attack Protection**: Sequence numbers ensure the Registrar rejects duplicate or out-of-order grade packets (e.g., re-submitting a passing grade from a previous term).
- **Security Audit Logging**: All actions (signing, network tampering, verification pass/fail, key rotation) are logged and exportable to CSV.

## Requirements

- Python 3.10 or later
- Tkinter (included with standard Windows Python installations)

No external packages are required.

## How to Run

```powershell
python app.py
```

## Step-by-Step Viva / Lab Demonstration

1. **Normal Flow**: Click **1. Sign & submit grade** then **2. Registrar verify grade**. The grade record is verified and accepted.
2. **Data Modification Attack**: Click **1. Sign & submit grade**. In the **Untrusted Campus Network** panel, edit `"Final Grade: F"` to `"Final Grade: A+"` or change `"Score: 42/100"` to `"Score: 95/100"`, then click **2. Registrar verify grade**. The Registrar rejects it with **TAMPERING DETECTED** because the HMAC signature fails to match.
3. **Replay Attack**: Accept a valid grade packet, click **Replay packet**, and click **2. Registrar verify grade**. The Registrar rejects it with **REPLAY BLOCKED** because the sequence number has already been processed.
4. **Session Key Rotation**: Click **Rotate session key** and attempt to verify an older packet. Verification fails because it was signed with the old secret key.

## Project Structure

```text
app.py       # GUI application and HMAC-SHA256 cryptographic verification logic
README.md    # Lab setup, threat model, and viva demonstration guide
```

## Academic & Defense Note

Include your own screenshots, observations, and test logs in your project report. This project models message integrity and authenticity concepts at the application layer without requiring complex database dependencies.
