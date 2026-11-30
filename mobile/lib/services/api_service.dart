import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  final String baseUrl;
  ApiService(this.baseUrl); // ex: "http://192.168.1.50:8000"

  Uri _u(String path) => Uri.parse('$baseUrl$path');

  Future<Map<String, dynamic>> status() async {
    final r = await http.get(_u('/status')).timeout(const Duration(seconds: 8));
    return jsonDecode(r.body) as Map<String, dynamic>;
  }

  Future<void> start() async => http.post(_u('/start'));

  Future<void> stop() async => http.post(_u('/stop'));

  Future<void> closeAll() async => http.post(_u('/close-all'));
}
