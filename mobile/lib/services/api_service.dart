import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  final String baseUrl;
  final String apiKey;
  ApiService(this.baseUrl, this.apiKey); // ex: ("http://192.168.1.50:8000", "votre_cle")

  Uri _u(String path) => Uri.parse('$baseUrl$path');

  Map<String, String> get _headers => {'X-API-Key': apiKey};

  Future<Map<String, dynamic>> status() async {
    final r = await http.get(_u('/status'), headers: _headers)
        .timeout(const Duration(seconds: 8));
    if (r.statusCode == 401) {
      throw Exception('Clé API invalide');
    }
    return jsonDecode(r.body) as Map<String, dynamic>;
  }

  Future<void> start() async =>
      http.post(_u('/start'), headers: _headers);

  Future<void> stop() async =>
      http.post(_u('/stop'), headers: _headers);

  Future<void> closeAll() async =>
      http.post(_u('/close-all'), headers: _headers);

  Future<bool> ping() async {
    try {
      final r = await http.get(_u('/ping'), headers: _headers)
          .timeout(const Duration(seconds: 5));
      return r.statusCode == 200;
    } catch (_) {
      return false;
    }
  }
}
