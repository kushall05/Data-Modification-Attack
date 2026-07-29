# Secure Transfer Integrity Lab

An original educational Python project that demonstrates how a receiver can reject tampered and replayed messages using **HMAC-SHA256** and sequence numbers.

## What it demonstrates

- Sender signs a structured message with an HMAC-SHA256 session key.
- The network panel is deliberately untrusted: edit the JSON to simulate a data-modification attempt.
- The receiver independently verifies the HMAC before accepting the message.
- Sequence numbers allow the receiver to reject a valid packet that is sent again (a replay attack).
- A security activity log can be exported as CSV.

This is a classroom simulation. Real applications should use established secure protocols such as HTTPS/TLS and managed authentication systems.

## Requirements

- Python 3.10 or later
- Tkinter (included with standard Windows Python installations)

No external packages are required.

## Run

```powershell
python app.py
```

## Suggested demonstration

1. Select **Sign & send** and then **Verify at receiver**. The message is accepted.
2. Sign another message, edit `amount` in the network JSON, and verify. It is rejected because the signature no longer matches.
3. Send and accept a packet, then use **Replay last packet** and verify it again. It is rejected because the sequence number has already been used.
4. Use **Rotate session key** and verify an old packet. It is rejected because it was signed with the old key.

## Project structure

```text
app.py       # Tkinter application and cryptographic verification logic
README.md    # Setup and project explanation
```

## Academic note

Use the documentation in your own words and include your own screenshots, observations, and test cases. This project is designed as an independent implementation rather than a rewritten copy of another student's work.
