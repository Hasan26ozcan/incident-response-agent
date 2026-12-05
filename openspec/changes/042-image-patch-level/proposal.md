# 042 - Container images stay at the current Debian patch level (Stage 22i)

Trivy failed both images on six HIGH OpenSSL findings (3.5.9 installed, 3.5.10 fixed). The two Dockerfiles now run
`apt-get upgrade` during the build instead of upgrading a hand-kept list of packages, so the next published fix does not
break CI again. hadolint DL3005 is ignored deliberately; the reason is written next to the line.

Verification: CI image scans (Trivy, fixed findings only). Not verified locally: no Docker daemon in the authoring environment.
