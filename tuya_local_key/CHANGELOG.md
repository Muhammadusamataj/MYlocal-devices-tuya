# Changelog

## 4.19
- Near-live breaker load: between the breaker's V/A/W reports (every ~6-7 min) the app shows the
  average load from its own energy counter over 2.5-10 minutes ("~2.3 kW · avg 3 min"). HA
  integration 1.0.6 adds a "Power (avg)" sensor per breaker (updates every poll).
- **Compare (once tag v4.19 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.18...v4.19

## 4.18
- Energy: the whole-house total is the two floor breakers only (First + Ground Floor); Water Tank,
  Geyser, Bore Motor and the ACs are shown on their own but not added again (owner's wiring).
  "Counting since" date shown; week/month include only days since then.
- Overview "Live readings" now uses the same ledger. The old sampler read a meter plug's power DP
  without its 0.1 W scale (about 10x too high) and is retired.
- AC live power: the decoder now reads the AC's electrical report when present, and a running AC is
  asked for it directly (read-only extended-status query, at most every 30 s per AC). The last
  report is kept up to 10 minutes with its age. AC outdoor temperature is shown.
- AC on/off is one tap by default (owner's choice); Settings can turn the confirmation back on.
- **Compare (once tag v4.18 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.17...v4.18

## 4.17
- Breakers send their voltage/current/power report only every ~6-7 minutes; the last measured
  report is now shown for up to 10 minutes with its age (app rows "N min ago", HA attribute
  report_age_seconds) instead of turning unknown after 2 minutes. Integration 1.0.5.
- Phone app (client mode) picks its route per request: on the home Wi-Fi it talks to the devices
  directly; away it uses this add-on as hub. No setting change or restart when Tailscale or Wi-Fi
  changes. Energy is always read from this add-on first (its 24/7 ledger).
- **Compare (once tag v4.17 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.16...v4.17

## 4.16
- Fix: after turning an AC on/off, the button kept the old state until the next full refresh, so
  a quick second tap sent the same command again (e.g. ON instead of OFF). The state the AC itself
  confirms in the command reply is now shown immediately.
- **Compare (once tag v4.16 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.15...v4.16

## 4.15
- Faster ON/OFF confirmation on breakers: the command's confirmation read no longer asks for the
  voltage/current/power report, only the switch state.
- **Compare (once tag v4.15 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.14...v4.15

## 4.14
- Faster breaker reads: the phase_a refresh now waits at most 0.8 s instead of the 2 s connection
  timeout when a breaker has nothing new to report (breaker reads took 2-3 s each through the hub).
- **Compare (once tag v4.14 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.13...v4.14

## 4.13
- Haier AC setup: the local key may be left empty. Save the LAN IP and Wi-Fi module Device ID,
  then Haier cloud renew fetches the key (renew needs the Device ID first). Until a key is present
  the slot stays "not configured" and nothing reads or writes the AC.
- **Compare (once tag v4.13 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.12...v4.13

## 4.12
- A device whose cloud catalogue omits its main switch (seen: Bore Motor lists only child_lock)
  now shows its ON/OFF from the live read. The backend still refuses commands to DPs that are not
  in the catalogue, so nothing new can be written.
- **Compare (once tag v4.12 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.11...v4.12

## 4.11
- Fix (important): with the full Tuya catalogue (as in the HA add-on) an energy breaker lists
  prepayment_switch (DP 11) before its real switch (DP 16). The quick switch showed and would have
  toggled the prepayment switch. It now uses the same ranking as the HA integration: the real
  switch wins; prepayment, energy-reset, child-lock and similar DPs are never the ON/OFF.
- Current reported in mA is shown in amps.
- **Compare (once tag v4.11 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.10...v4.11

## 4.10
- Fix: the Smart Pilot page inside Home Assistant (sidebar) showed 0 devices. Its device reads used
  absolute /api/... URLs, which under HA ingress reach Home Assistant's own API. They are relative
  now, like every other call.
- **Compare (once tag v4.10 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.9...v4.10

## 4.9
- With AUTH_USERNAME/AUTH_PASSWORD set, the HA integration can also read per-device reachability
  diagnostics on the direct port (no keys). Set the same username/password in the integration.
- The integration (1.0.4) now finds the add-on again after an add-on update changes its
  internal address.
- **Compare (once tag v4.9 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.8...v4.9

## 4.8
- Energy breakers (First/Ground Floor, Water Tank): live voltage, current and power. A plain Tuya
  status read omits the packed phase_a report (DP 6); the read now asks for it once (read-only
  UPDATEDPS) and keeps the plain read if the device does not answer. No write path changed.
- Smart Pilot UI v1.38: one-tap everyday switches, instant commands, simpler pages, live V/A/W on
  device rows, AC on/off from Overview, Climate shows the live AC state.
- **Compare (once tag v4.8 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.7...v4.8

## 4.7
- Smart Pilot v0.5 beta: compact Home with one summary tile per device, separate detailed Haier controls, and independent Manual/Auto selections.
- Expired Haier measurements are never shown as live. Unknown secondary control states cannot trigger blind toggle commands.
- WebView/Android sources synchronized. Native Haier control and energy monitoring still need testing on physical hardware.
- **Compare (once tag v4.7 is published)**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.6...v4.7


## 4.6
- Fixed the devices screen flickering/appearing to refresh on phones and in Home Assistant ingress. Auto refresh now updates values in place and polls more slowly on mobile.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.5...v4.6

## 4.5
- Custom integration now creates sensor entities for power/energy DPs that appear in live LAN reads but are missing from the cached Tuya DP spec.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.4...v4.5

## 4.4
- Added an optional Home Assistant custom integration under `custom_components/mylocal_devices`, exposing saved devices as `switch`/`sensor` entities for automations and dashboards.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.3...v4.4

## 4.3
- Fixed **Auto scan / Scan network** returning HTTP 404 in Home Assistant ingress: device-page API calls now use ingress-relative URLs.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.2...v4.3

## 4.2
- Fixed the Home Assistant add-on build: web dependencies are now fully self-contained, so the image builds even from a cached older Dockerfile.
- The devices screen no longer refreshes repeatedly while reconnecting, and the saved ON/OFF switch stays visible.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.1...v4.2

## 4.1
- Updated TinyTuya to 1.21.1 from 1.20.
- CLI and source installations now require Python 3.10 or newer.
- Fixed unwanted focus borders in device options and setup, and table overlap in Current values.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v4.0...v4.1

## 4.0
- Redesigned the device panel with simpler navigation and setup pages.
- Added **Fix connection** for guided local troubleshooting.
- Added **Current values** to read device data over LAN and compare it with the saved cloud snapshot.
- Added redacted support report downloads.
- Added bug report and feature request forms.
- Added in-app update checks with `CHECK_FOR_UPDATES=false` to disable them.
- Restricted the Home Assistant authentication exception to trusted ingress requests.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v3.5...v4.0

## 3.5
- Added **Room** filters for the selected home, including **No room** for unassigned devices and **Unknown room** when room information is unavailable.
- Added **Status** filters for cloud status and saved LAN results.
- Added **Device category** filters with readable names for common categories.
- Filter choices are saved in your browser for each account.
- The new filters apply to device selection, change notices, and CSV export. The Filter badge also include them.
- Fixed the Filter menu shifting out of position after a refresh.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v3.4...v3.5

## 3.4
- Added home filtering and a **Clear all** action.
- Added saved device exclusions with bulk selection and restoration.
- UI improvements, code modernization, and test fixes.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v3.3...v3.4

## 3.3
- Added **Set up in…** with copyable values for `tuya-local`, `localtuya` and `tinytuya`.
- Setup now highlights missing values and unsupported protocols, with actions to scan the network, enter an IP manually, or refresh devices.
- Added a dedicated **Local network** page to review local connection problems and check a device or gateway at a local IP address.
- Local network results now show when another check is needed after a key change. Gateway connections and sub-device status are shown separately.
- The side panel's local key show/hide button now shows/hides its own local key independently of the device table.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v3.2...v3.3

## 3.2
- Sub-devices now appear under their gateway when Tuya or a network scan identifies the relationship.
- Sorting keeps gateway groups together. Searching reveals matching sub-devices with their gateway for context.
- Sub-device rows now show copyable Node IDs instead of repeating the gateway's local key. Missing Node IDs show a dash.
- The key column is labelled **Local Key / Node ID** when the account has sub-devices, and **Local Key** otherwise. Node IDs stay visible when local keys are hidden.
- The details panel keeps **Gateway local key**, **Node ID** and **UUID** separate for sub-devices.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v3.1...v3.2

## 3.1
- **Scan network** now finds Tuya Zigbee and Bluetooth gateways that Tuya lists without a local key ([#7](https://github.com/Muhammadusamataj/MYlocal-devices-tuya/issues/7)). Tuya puts such a gateway's key on its sub-devices instead and doesn't say which sub-devices belong to which gateway, so the scan recognises gateways by their category and tries the keys on your sub-devices at each address that answers.
- A gateway found this way shows its local key, marked with an asterisk because Tuya lists it on a sub-device, along with its IP and protocol version.
- When several gateways have no key, the scan can't tell which one is at which address, so they show **check needed**. The scan summary lists each address with the sub-devices whose key answered there, and a gateway's details panel has a one-click **Check** for each address. When a Check leaves one gateway, that one is checked too, so two gateways take one click. Later scans remember them, even when their IPs change. The CLI keeps no state, so it lists those addresses instead, to match against your router's client list.
- Sub-devices now get their gateway's IP and version even before the gateways are told apart. The table no longer shows a protocol version for them, since it's their gateway's. Their details panel shows it as **Gateway IP** and **Gateway protocol**, which tuya-local needs to set up a sub-device.
- The scan now asks each gateway it finds which of its sub-devices are online. A sub-device its gateway reports offline shows **offline** instead of a green **via gateway**, and no longer counts as online in the device count. In 3.0, every sub-device of a gateway that answered looked online.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v3.0...v3.1

## 3.0
- Added **Scan network**, which finds each device's local IP and protocol version (3.1, 3.3, 3.4, 3.5, and the device22 variant that tuya-local calls 3.22/3.42). Tuya's device-sharing API doesn't return a protocol version, so the app connects to each device on TCP port 6668 with its local key and tries each version in turn. It never uses broadcasts, so devices on another VLAN are found too, as long as the firewall lets the app reach port 6668 there.
- Added a Protocol column. The Status column now shows what the scan found (reachable, busy, key mismatch, unreachable, not found, or via gateway), tagged `LAN`, and falls back to the cloud's online flag for devices that haven't been scanned.
- The details panel has a Local network section with the local IP, protocol version and status, and a Check button to try a single device at an IP address.
- Scans are compared against the previous one. A changed protocol version or IP, or a device that stopped accepting its local key, is listed in the change summary, since each one breaks a local integration.
- Scan results are stored encrypted beside the device list, and are cleared along with it when you log out or log in again.
- Added a `LAN_SUBNET` setting to prefill the scan box.
- Export CSV, Scan network, Refresh and Log out moved into the header. On a narrow screen, the ones that don't fit move into a ⋮ menu.
- Log out now asks for confirmation first, since it also deletes the saved device list and scan results.
- The CLI takes `--scan 192.168.2.0/24` (your IoT VLAN or subnet) to add the same fields to its text, `--json` and `--csv` output.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v2.1...v3.0

## 2.1
- The device list is now stored on disk, so a restart or an app update shows your devices immediately instead of re-fetching them from Tuya.
- The stored list is encrypted. It contains every local key in your account, so it is written with a key kept beside it and readable only by the app. Logging out deletes both, which also makes any copy of the file that survives elsewhere permanently unreadable.
- Every refresh is now compared against the previous list. Devices added, removed, and renamed are summarised above the table, and so are local keys that changed. Changed rows are badged, and the filter matches the badge text.
- When Tuya cannot be reached, or your login has expired, the saved device list is now shown as a labelled snapshot instead of an error or the login screen. Local keys do not expire with the login, so those keys are still good. Logging out still clears everything.
- Added a `DEVICE_CACHE` setting. Set it to `off` to keep the device list in memory only, as in 2.0.
- The device list is now cached for 3 days instead of 24 hours. Click Refresh at any time to pull the current list from Tuya.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v2.0...v2.1

## 2.0
- Added a device details panel. Select a device row to see every field the device-sharing SDK returns: identity, connectivity, account ids, timestamps, every data point with its local dp id and current value, and the raw JSON record.
- Timestamps in the web UI now use your browser's timezone. The details panel also shows the UTC reading and the raw epoch. CSV export stay in UTC.
- Moved UUID, category, IP address, and last-paired time out of the device table into the details panel.
- Update `tuya-device-sharing-sdk`.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.7...v2.0

## 1.7
- `AUTH_USERNAME` and `AUTH_PASSWORD` only apply to the direct port access. These are ignored under Home Assistant ingress.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.6...v1.7

## 1.6
- Added optional username/password authentication. Set both `AUTH_USERNAME` and `AUTH_PASSWORD` to enable login.
- Cached the device list in the web UI for 24 hours. Use the Refresh button to fetch the latest list from Tuya.
- Added Home Assistant configuration for selecting the QR code scheme.
- Various other improvements and bug fixes.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.5...v1.6

## 1.5
- Fixed broken app icon for Home Assistant ingress urls
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.4...v1.5

## 1.4
- Publishing GHCR images without Buildx provenance/SBOM attestation manifests.
- Local keys are now hidden by default in the web UI. Use the eye toggle in the Local Key header to reveal or hide all keys, while copy-to-clipboard continues to copy the real key value.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.3...v1.4

## 1.3
- Fix HomeAssistant volume mount issue
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.2...v1.3

## 1.2

- Fixed Home Assistant installation.
- Added the Home Assistant app icon.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.1...v1.2

## 1.1

- Added Home Assistant app support.
- Improved web UI local-key copy behavior.
- Hardened QR login polling and session cleanup.
- **Full Changelog**: https://github.com/Muhammadusamataj/MYlocal-devices-tuya/compare/v1.0...v1.1

## 1.0

- Retrieve device localKey values using QR-code login from the Smart Life app.
- No Tuya IoT developer account, Access ID, or Access Secret required.
- Web UI for login, device listing, filtering, copying local keys, refreshing devices, logging out, and exporting CSV.
- CLI with the same QR-code login flow for terminal use.
- Session caching so repeat scans are not required until the login expires.
- Docker and Docker Compose support.
- Multi-architecture Docker images for linux/amd64 and linux/arm64.