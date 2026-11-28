# Security

## Supported versions

Only the current state of `main` receives fixes.

## Reporting a vulnerability

Please do **not** open a public issue. Report it privately via **Security → Report a vulnerability** in this repository (GitHub Private Vulnerability Reporting).

Helpful details: affected version (shown at the bottom of the web UI), which part (web UI, Pi backend, firmware), steps to reproduce, and what an attacker could achieve with it.

## Known limitations

These are documented, not vulnerabilities:

- **No login yet (until milestone 7).** That is why the server listens on `127.0.0.1` by default and cannot be reached from the network. Only set `RIFTSORT_HOST=0.0.0.0` once the login exists.
- **No HTTPS.** The machine runs on a Wi-Fi network we do not control, without a VPN. The planned password protects against casual access, not against someone reading traffic on the same network.
- **The emergency stop is hardware.** It cuts motor power directly. Software (Pi and ESP) can only report it, never replace it. Whoever changes the software must never rely on `STOP` bringing the machine to a safe halt.
- The serial link to the ESP is not secured. Anyone connected to the ESP over USB can control it.
