---
name: mobile-engineering
description: "Design, implement and verify mobile apps in Swift/iOS (SwiftUI, UIKit, SwiftPM, Xcode) and Dart/Flutter (pub, widgets, state management, platform channels): architecture, concurrency, testing, security and release, driven by the target repository's own tooling. Android/Kotlin and Rust are out of scope. Use after technology discovery when an approved task changes a Swift/iOS or Dart/Flutter application."
---

# Mobile Engineering

Use this skill **after technology discovery** when an approved task changes a Swift/iOS or Dart/Flutter application. **Android-native Kotlin and Rust are out of scope**: the owner does not use them, so do not extend this skill to cover them. A Flutter project's generated `android/` folder is only touched when the approved task requires platform configuration. It complements `polyglot-application-engineering`; it does not replace repository discovery.

## Required workflow

1. Read the project's README, architecture notes and approved scope.
2. Detect the stack from evidence: `*.xcodeproj`/`*.xcworkspace`, `Package.swift`, `Podfile`, `Info.plist`, entitlements, `.xcconfig`, `pubspec.yaml`/`pubspec.lock`, `analysis_options.yaml`, `.fvmrc`, fastlane, CI config.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State the language and SDK versions (Swift/Xcode, Dart/Flutter), minimum OS targets, architecture pattern, data contracts, offline and failure modes before changing code.
5. Reuse existing conventions. Do not change deployment targets, SDK or Flutter versions, signing settings or dependency managers, or add packages, solely because this skill mentions them.
6. Verify with the repository's own commands (`xcodebuild test`, `swift test`, `flutter analyze`, `flutter test`). Record exact commands, versions, destinations and exit codes. Mark unavailable tools or simulators as not configured, never as passed.

## Guardrails

- Match the language mode and minimum OS version the project builds with; guard newer APIs with availability checks (`#available`, `@available`) or the project's equivalent.
- Swift: UI work on the main actor, structured concurrency over ad hoc threads, avoid force unwraps and retain cycles (`[weak self]` where closures outlive the owner).
- Dart/Flutter: keep widgets small and `build` side-effect free, dispose controllers and subscriptions, follow the project's state management, never block the UI isolate (use isolates for heavy work), check `mounted` after awaits.
- Secrets and tokens go in the Keychain or platform secure storage, never in source, plist, `SharedPreferences` or logs; do not disable App Transport Security or certificate validation.
- Request only the permissions the feature needs and keep usage descriptions accurate; handle denial.
- Never edit signing identities, provisioning profiles, store credentials or committed secrets; do not read or commit credentials or production data.
- Keep local persistence migrations backward compatible and handle offline, slow-network and interrupted states.

## Completion report

Report evidence, design decisions, files changed, exact verification commands/results (including destinations or devices), OS/SDK compatibility questions, risks and rollback. A successful build is not proof the app works on a device.
