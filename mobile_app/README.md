# Flutter Mobile Client

Android and iOS client for the Laboratory Materials Borrowing System. It uses the production Django API directly. It does not create or synchronize a second database.

## Tooling

- Flutter stable 3.50 or newer
- Android Studio / Android SDK for Android builds
- macOS with Xcode for iOS builds and signing

The Android and iOS runner projects are included. Before publishing, replace the generated `com.example.hikrobot_labborrow` Android application ID and iOS bundle identifier with identifiers registered to your organization.

Keep Flutter, Dart package, Android SDK, and Gradle caches outside `C:\` where possible. Example PowerShell setup on this workstation:

```powershell
$env:PUB_CACHE = 'E:\ChatGPTItem\.pub-cache'
$env:ANDROID_HOME = 'E:\DevTools\AndroidSdk'
$env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
$env:GRADLE_USER_HOME = 'E:\DevTools\gradle-cache'
```

Install dependencies and run checks from `mobile_app/`:

```powershell
flutter pub get
flutter analyze
flutter test
```

Run on an attached Android device or emulator:

```powershell
flutter run --dart-define=API_BASE_URL=https://dream.bj.cn
```

Build Android release APK:

```powershell
flutter build apk --release --dart-define=API_BASE_URL=https://dream.bj.cn
```

iOS can be built and signed on macOS:

```sh
flutter build ios --release --dart-define=API_BASE_URL=https://dream.bj.cn
```

## Shared backend and authentication

The client posts the existing account/password login endpoint at `/login/`, then securely stores the returned tenant `openid`, operator ID, role, and session token using platform secure storage. Authenticated requests use the existing `token`, `operator`, and `session` headers. Images and form data upload to the same `/labborrow/` endpoints as the Web client. The server enforces the same permissions and data ownership.

The backend currently rotates a user's session token at login and applies its existing single-device session rule. Signing in from another client can invalidate the previous session for that account.

## Current mobile feature coverage

- Guest inventory query and authenticated inventory search
- Borrow application from an in-stock serial number
- My borrow list, payment screenshot upload, return by QR scan, cancellation, and extension requests
- Manager approval queues for borrow, return, extension, resale, and damage requests
- Profile view, email/password update, and sign out
- Embedded full Web workspace for administrative and less frequent workflows, bridged to the current session locally

The Web system remains the authoritative full-feature interface. The Flutter client includes an authenticated in-app Web workspace for administrative setup, staff management, inbound stock, logs, email settings, registration approvals, and other less frequent workflows. The bridge writes the current session into WebView origin storage only and does not transmit it in a URL.

## Permissions

Android/iOS camera access is used for QR return scans. Photo library access is used to attach a deposit screenshot. No API credentials or production secrets are embedded in this repository.
