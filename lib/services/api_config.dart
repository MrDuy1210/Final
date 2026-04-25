// Conditional import: web uses stub (localhost), native uses dart:io Platform
import 'platform_config.dart'
    if (dart.library.io) 'platform_config_native.dart';

class ApiConfig {
  static String get baseUrl => 'http://${getPlatformHost()}:8000/api/v1';
  static String get uploadBaseUrl => 'http://${getPlatformHost()}:8000/uploads';
}
