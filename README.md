<!-- SPDX-License-Identifier: MIT -->
# WTDW CPS & Flasher

The codeplug editor and firmware flasher for the Baofeng DM-32UV running the
[WTDW DM-32 firmware](https://github.com/SillySmoll/DM32-nxdn-p25_WTNDW), as an Android app that talks to the
radio's programming cable through a USB OTG adapter. The same pages are the WTDW website,
**https://sillysmoll.github.io/WTDW-CPS-Android/en/**, for Chrome or Edge on a computer or Chrome on Android.

## Install on Android

1. Download **WTDW-CPS-Flasher.apk** from the [latest app release](../../releases/tag/app-latest) on the phone.
2. Open it. Android asks to allow installing apps from your browser or file manager the first time.
3. Plug the programming cable into the phone with a USB OTG adapter (USB-C or micro-USB to USB-A), then open the
   app. When Android asks to let the app use the cable, allow it.

Android 8.0 or later. Files the app saves (codeplugs, backups) go to **Download/WTDW**.

## What it does

| Page | Does |
|---|---|
| Flasher | Back up, install, update and restore the radio's firmware. Installs the latest WTDW DM-32 release. |
| Codeplug editor | Read and write channels, zones, contacts, trunked systems, keys and the DMR ID database; open and save files. |

Both have a practice mode with a simulated radio: `en/flash/#sim=dm32` and `en/codeplug/#sim`.

The DMR voice codec is never included. The flasher takes it from the radio or from the stock Baofeng firmware file
you select, as RadioFoundry does.

## Updates

- **Firmware:** Actions > *Sync firmware* checks the WTDW firmware repository every hour and installs a new release
  in the app.
- **App:** every push to `main` builds the APK (Actions > *Android app*) and replaces it on the `app-latest` release.
- **Website:** every push to `main` and every firmware sync publishes the site (Actions > *Website*).

## Build it yourself

With JDK 17 and the Android SDK (API 36): `cd android && ./gradlew assembleDebug`. The APK is at
`android/app/build/outputs/apk/debug/app-debug.apk`. The build copies the site into the APK.

## Credits

Based on [DM32 Web CPS & Flasher](https://github.com/donttellmeimcute/dm32-web-cps-flasher) by lyra XE1POC and the
[RadioFoundry](https://github.com/radiofoundry/radiofoundry) web flasher and codeplug editor. MIT License: see
[LICENSE](LICENSE) and [NOTICE](NOTICE).
