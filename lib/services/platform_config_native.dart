import 'dart:io' show Platform;

/// Native (Android / iOS / desktop) host resolver
String getPlatformHost() {
  if (Platform.isAndroid) return '10.0.2.2'; // Android emulator → host machine
  return '127.0.0.1'; // iOS simulator / macOS / Windows / Linux
}
