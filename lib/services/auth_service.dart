import 'api_client.dart';

class AuthService {
  static Future<Map<String, dynamic>> register({
    required String username,
    required String email,
    required String password,
    String? displayName,
  }) async {
    final body = {
      'username': username,
      'email': email,
      'password': password,
    };
    if (displayName != null) body['display_name'] = displayName;

    final result = await ApiClient.post('/auth/register', body: body);
    ApiClient.setToken(result['access_token']);
    return result;
  }

  static Future<Map<String, dynamic>> login({
    required String username,
    required String password,
  }) async {
    final result = await ApiClient.post('/auth/login', body: {
      'username': username,
      'password': password,
    });
    ApiClient.setToken(result['access_token']);
    return result;
  }

  static Future<Map<String, dynamic>> getMe() async {
    return await ApiClient.get('/auth/me');
  }

  static Future<Map<String, dynamic>> updateProfile({
    String? displayName,
    String? email,
  }) async {
    final body = <String, dynamic>{};
    if (displayName != null) body['display_name'] = displayName;
    if (email != null) body['email'] = email;
    return await ApiClient.put('/auth/me', body: body);
  }

  static void logout() {
    ApiClient.clearToken();
  }

  static bool get isLoggedIn => ApiClient.token != null;
}
