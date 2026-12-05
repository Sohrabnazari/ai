# Mobile Engineering Capability Matrix

Scope: Swift/iOS and Dart/Flutter. Android-native Kotlin and Rust are out of scope. Use only rows matching the discovered stack. Verification columns are candidates when configured: run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Build and dependencies (iOS) | *.xcodeproj/*.xcworkspace, Package.swift, Podfile, .xcconfig, schemes | Deployment target, scheme and configuration, SwiftPM vs CocoaPods, resolved versions, no signing changes | Existing xcodebuild build or swift build |
| Build and dependencies (Flutter) | pubspec.yaml, pubspec.lock, .fvmrc, analysis_options.yaml | Flutter/Dart SDK constraints, lockfile, platform folders, flavors | Existing flutter pub get and flutter build for the configured target |
| UI and architecture (Swift) | SwiftUI views, UIKit controllers, MVVM/TCA/Coordinator code | State ownership (@State, @Observable, @StateObject), main-actor isolation, view identity, accessibility labels and Dynamic Type | Existing UI and snapshot tests |
| UI and architecture (Flutter) | lib/, widgets, Riverpod/Bloc/Provider, go_router | Small widgets, side-effect-free build, state management in use, navigation, dispose lifecycle, semantics | Existing widget tests and golden tests |
| Concurrency | async/await, actors, Combine, Dart Future/Stream/Isolate | Main-actor and isolate boundaries, cancellation, no UI-thread blocking, Sendable and data-race warnings, stream subscription cleanup | Existing async tests, strict-concurrency build when configured |
| Networking and data | URLSession, Codable, dio/http, json_serializable, Core Data/SwiftData, sqflite/drift | Timeouts, retry and backoff, offline cache, decoding failures, local schema migrations, pagination | Existing tests with stubbed network and in-memory stores |
| Platform integration | Info.plist, entitlements, platform channels, plugins, push (APNs/FCM) | Permission prompts and usage strings, background modes, channel contract on both sides, deep links | Existing integration tests; manual device checks recorded as not automated |
| Testing | XCTest, Swift Testing, XCUITest, flutter_test, integration_test, mocktail | Deterministic tests, fakes at edges, no real network or clock, simulator/device destination recorded | Existing xcodebuild test, swift test, flutter test |
| Static analysis and style | SwiftLint, swift-format, analysis_options.yaml, dart format | Rules already enforced, no blanket ignores, warnings-as-errors policy | Existing swiftlint, flutter analyze, dart format --set-exit-if-changed |
| Security | Keychain, flutter_secure_storage, ATS settings, certificate pinning config | Secure token storage, TLS validation intact, no secrets in bundle or logs, biometric flows, dependency vulnerabilities | Existing security checks and dependency audit when configured |
| Performance and observability | Instruments traces, Flutter DevTools, os_log, crash reporting config | Launch time, scroll jank, memory leaks and retain cycles, image sizing, log volume and privacy | Existing performance tests and profile-mode checks when configured |
| Release and CI | fastlane, Xcode Cloud, GitHub Actions, codemagic, build flavors | Version/build numbers, flavors and environments, signing handled by CI secrets, reproducible archives | Existing lane or CI command run without publishing |

## Rules by area

### Version and OS targets
Read the deployment target and SDK constraint first. A feature that needs a newer OS needs an availability guard and a fallback, or an approved target bump.

### Platform channels (Flutter)
Change both sides of a channel together and keep the method names and payload shapes in one documented contract.

### Out of scope
Android-native Kotlin/Jetpack code and Rust are not covered. If a task needs them, say so in the completion report instead of improvising.
