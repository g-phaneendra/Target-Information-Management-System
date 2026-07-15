# Run this in an elevated (Run as Administrator) PowerShell window.
# Opens inbound access for the TIMS backend (8000) and frontend (4173)
# so another device on the same network can reach them.

New-NetFirewallRule -DisplayName "TIMS backend (8000)" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow
New-NetFirewallRule -DisplayName "TIMS frontend (4173)" -Direction Inbound -Protocol TCP -LocalPort 4173 -Action Allow

# Your Wi-Fi is currently on the "Public" network profile, which blocks most
# inbound traffic more aggressively than "Private" does. If this really is
# the organization's trusted internal network, change it to Private so the
# rules above are actually honored:
# Set-NetConnectionProfile -InterfaceAlias "Wi-Fi" -NetworkCategory Private

Write-Output "Firewall rules added. Verify from another device on the network:"
Write-Output "  http://192.168.1.12:4173/  (the app)"
Write-Output "  http://192.168.1.12:8000/api/entities/  (the API)"
