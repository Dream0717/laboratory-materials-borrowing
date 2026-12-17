# Mobile clients

This branch `app/mobile` contains two clients for the existing Laboratory Materials Borrowing System.

- `mobile_app/` is the Flutter Android/iOS client.
- `wechat_miniprogram/` is the native WeChat Mini Program.
- Both call the production Django API at `https://dream.bj.cn` and share the Web system's database, accounts, role checks, and uploads. They do not introduce a mobile-only backend or duplicate database.
- The Web application remains on `main`. Mobile development and releases are isolated on this branch.

See [Flutter setup and coverage](mobile_app/README.md) and [WeChat DevTools configuration](wechat_miniprogram/README.md).

## Existing single-device session behavior

The server rotates a user's session token on every successful login. Logging into the mobile client may end the previous session for the same account on Web or another device. This behavior comes from the shared backend and is not changed here.

## Build limitations

Android can be built with Flutter, JDK, and Android SDK. iOS release builds and signing require macOS and Xcode. A valid organization-owned WeChat Mini Program AppID and approved server domains are required for WeChat upload and release. No AppID secret, AppSecret, account password, SSH key, or server environment values are stored in these sources.
