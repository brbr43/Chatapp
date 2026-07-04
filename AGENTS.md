# scholar_chat

A cross-platform Flutter (Dart) real-time chat app backed by Firebase Auth + Cloud Firestore.
Entry point `lib/main.dart`; auth screens in `lib/pages/`; chat reads/writes the Firestore
`masseg` collection. Standard Flutter commands apply (see below); there is no Makefile or
custom script.

## Cursor Cloud specific instructions

Environment is pre-provisioned by the startup update script; the notes below are durable,
non-obvious caveats for running/testing this app in the Cloud VM.

### Toolchain
- Flutter **3.24.5** (Dart 3.5.4) is installed at `/opt/flutter` and added to `PATH` via
  `~/.bashrc`. If `flutter` is not found in a fresh non-login shell, run
  `export PATH="$PATH:/opt/flutter/bin"`.
- `pubspec.yaml` declares a stale `sdk: ">=2.15.1 <3.0.0"` constraint that does not match the
  installed Dart 3.5.4, but `flutter pub get` still resolves cleanly against the committed
  `pubspec.lock` (which pins Dart `>=3.3.0`). Do not "fix" the constraint.

### Commands
- Install deps: `flutter pub get`
- Lint / static analysis: `flutter analyze` (uses `analysis_options.yaml`; currently clean)
- Tests: `flutter test` — there is **no `test/` directory**, so this reports "Test directory
  not found" (there are no automated tests to run).
- Run (dev): `flutter run -d web-server --web-hostname 0.0.0.0 --web-port 8080 --web-renderer html`
  then open Chrome (installed) at `http://localhost:8080`.

### Running the app — important gotchas
- **Web is the only viable GUI target in Cloud.** No `/dev/kvm`, so an Android emulator is not
  usable. Linux desktop builds/runs (GTK/ninja/clang toolchain is installed) but
  `lib/firebase_options.dart` has **no Linux config**, so `Firebase.initializeApp` throws at
  startup on Linux — do not use it for the Firebase flow.
- **Web build blocker (pre-existing app bug):** `lib/pages/Register_page.dart` contains a stray
  `import 'dart:ffi';` (annotated `// ignore: unused_import`). `dart:ffi` is unavailable on web,
  so `dart2js`/`flutter build web`/`flutter run` on web **fails** until that dead import is
  commented out. It is a no-op import; comment it out temporarily to run the web target (revert
  before committing, since app code should stay unmodified).
- **Use the LOGIN flow, not Register, to reach the chat.** The Register screen calls
  `Navigator.pushNamed(context, ChatPaags.id)` **without** `arguments: email`, so the chat
  page's `email` (the message `id`) is null; sending a message then writes a doc with `id: null`,
  which crashes `Masseg.fromjason` (`Null is not a subtype of String`) on the Firestore stream
  and poisons the shared `masseg` collection for all clients. The Login screen passes
  `arguments: email` correctly, so logging in and sending a message works. If the collection gets
  poisoned, delete the offending doc, e.g.:
  `curl -X DELETE "https://firestore.googleapis.com/v1/projects/chat-app-68c09/databases/(default)/documents/masseg/<DOC_ID>"`.
- **Firebase is the committed live project `chat-app-68c09`** (config in `firebase_options.dart`);
  no secrets are required. Firestore rules are open (unauthenticated REST read/write works), which
  is handy for inspecting/cleaning test data.

### Headless rendering limitation (not an app bug)
Chrome runs on a software-GL virtual display here. A Flutter web tab (debug **or** release,
CanvasKit **or** HTML renderer) loses its GPU/WebGL context roughly ~3s after interaction stops,
turning the tab black with a white Flutter boot cube. The app is fully functional while active —
capture screenshots/video during interaction, and expect a black "cube" frame once the tab sits
idle. Firestore persistence can always be confirmed independently via the Firestore REST API.
