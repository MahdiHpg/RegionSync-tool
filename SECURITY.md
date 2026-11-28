# Security Policy

## Scope & System Privileges

RegionSync modifies Windows regional settings (`tzutil`, `Set-WinHomeLocation`, `Set-Culture`) and optionally registers a startup entry (`Task Scheduler` or `HKCU\...\Run`). Because changing the Windows system timezone requires elevated privileges, the packaged binary requests UAC elevation only when invoked by the user.

## Reporting a Vulnerability

If you discover a security issue (such as unsafe command injection in PowerShell/subprocess calls or privilege escalation bugs), please open a private security advisory on GitHub or contact the maintainer via [mahdi-hp.ir](https://mahdi-hp.ir/).

Please do not disclose unpatched vulnerabilities publicly before a fix is released.
