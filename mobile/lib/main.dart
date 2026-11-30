import 'dart:async';
import 'package:flutter/material.dart';
import 'services/api_service.dart';

void main() => runApp(const GhostFxApp());

class GhostFxApp extends StatelessWidget {
  const GhostFxApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Ghost FX',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF00E5A0), brightness: Brightness.dark,
        ),
        useMaterial3: true,
      ),
      home: const ServerScreen(),
    );
  }
}

class ServerScreen extends StatefulWidget {
  const ServerScreen({super.key});
  @override
  State<ServerScreen> createState() => _ServerScreenState();
}

class _ServerScreenState extends State<ServerScreen> {
  final _controller = TextEditingController(text: 'http://');

  void _connect() {
    final url = _controller.text.trim();
    if (url.isEmpty || !url.startsWith('http')) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Entrez une URL valide (http://ip:8000)')),
      );
      return;
    }
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => DashboardScreen(baseUrl: url)),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Ghost FX — Connexion')),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.trading_bots, size: 80, color: Color(0xFF00E5A0)),
            const SizedBox(height: 24),
            const Text('Adresse du serveur du robot',
                style: TextStyle(fontSize: 16)),
            const SizedBox(height: 12),
            TextField(
              controller: _controller,
              decoration: const InputDecoration(
                hintText: 'http://ip-de-votre-vps:8000',
                border: OutlineInputBorder(),
              ),
              keyboardType: TextInputType.url,
            ),
            const SizedBox(height: 24),
            FilledButton.icon(
              onPressed: _connect,
              icon: const Icon(Icons.link),
              label: const Text('Se connecter'),
            ),
          ],
        ),
      ),
    );
  }
}

class DashboardScreen extends StatefulWidget {
  final String baseUrl;
  const DashboardScreen({super.key, required this.baseUrl});
  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  late final ApiService _api = ApiService(widget.baseUrl);
  Timer? _timer;
  Map<String, dynamic>? _status;
  String? _error;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _refresh();
    _timer = Timer.periodic(const Duration(seconds: 5), (_) => _refresh());
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _refresh() async {
    try {
      final s = await _api.status();
      setState(() { _status = s; _error = null; });
    } catch (_) {
      setState(() => _error = 'Serveur injoignable');
    }
  }

  Future<void> _action(Future<void> Function() fn) async {
    setState(() => _busy = true);
    try {
      await fn();
    } catch (_) {}
    await _refresh();
    setState(() => _busy = false);
  }

  @override
  Widget build(BuildContext context) {
    final s = _status;
    final running = s?['running'] == true;
    final balance = (s?['balance'] as num?)?.toDouble();
    final equity = (s?['equity'] as num?)?.toDouble();
    final floating = (s?['total_floating_pnl'] as num?)?.toDouble();
    final positions = (s?['open_positions'] as List?) ?? [];

    return Scaffold(
      appBar: AppBar(
        title: const Text('Ghost FX'),
        actions: [
          IconButton(onPressed: _refresh, icon: const Icon(Icons.refresh)),
        ],
      ),
      body: _error != null && s == null
          ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
          : RefreshIndicator(
              onRefresh: _refresh,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  _statusCard(running, s?['message']?.toString() ?? ''),
                  const SizedBox(height: 16),
                  Row(children: [
                    Expanded(child: _kpiCard('Balance', balance)),
                    const SizedBox(width: 12),
                    Expanded(child: _kpiCard('Equity', equity)),
                  ]),
                  const SizedBox(height: 12),
                  _pnlCard(floating),
                  const SizedBox(height: 16),
                  _buttons(running),
                  const SizedBox(height: 24),
                  Text('Positions ouvertes (${positions.length})',
                      style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 8),
                  if (positions.isEmpty)
                    const Card(child: ListTile(
                      leading: Icon(Icons.check_circle, color: Color(0xFF00E5A0)),
                      title: Text('Aucune position ouverte'),
                    ))
                  else
                    ...positions.map((p) => _positionTile(p as Map<String, dynamic>)),
                ],
              ),
            ),
    );
  }

  Widget _statusCard(bool running, String message) {
    return Card(
      color: running ? const Color(0xFF0A2E22) : const Color(0xFF2E1515),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Icon(
              running ? Icons.play_circle : Icons.pause_circle,
              color: running ? const Color(0xFF00E5A0) : Colors.redAccent,
              size: 40,
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(running ? 'Robot ACTIF' : 'Robot ARRÊTÉ',
                      style: const TextStyle(
                          fontSize: 18, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 4),
                  Text(message, style: const TextStyle(fontSize: 12)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _kpiCard(String label, double? value) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(label, style: const TextStyle(fontSize: 12, color: Colors.grey)),
            const SizedBox(height: 4),
            Text(
              value == null ? '—' : value.toStringAsFixed(2) + ' \$',
              style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
          ],
        ),
      ),
    );
  }

  Widget _pnlCard(double? floating) {
    if (floating == null) return const SizedBox.shrink();
    final positive = floating >= 0;
    return Card(
      color: positive ? const Color(0xFF0A2E22) : const Color(0xFF2E1515),
      child: ListTile(
        leading: Icon(
          positive ? Icons.trending_up : Icons.trending_down,
          color: positive ? const Color(0xFF00E5A0) : Colors.redAccent,
        ),
        title: Text('P&L flottant'),
        trailing: Text(
          (positive ? '+' : '') + floating.toStringAsFixed(2) + ' \$',
          style: TextStyle(
            fontSize: 18, fontWeight: FontWeight.bold,
            color: positive ? const Color(0xFF00E5A0) : Colors.redAccent,
          ),
        ),
      ),
    );
  }

  Widget _buttons(bool running) {
    return Row(
      children: [
        Expanded(
          child: FilledButton.icon(
            onPressed: _busy ? null : () => _action(_api.stop),
            icon: const Icon(Icons.stop),
            label: const Text('Arrêter'),
            style: FilledButton.styleFrom(
              backgroundColor: Colors.redAccent,
              foregroundColor: Colors.white,
            ),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: FilledButton.icon(
            onPressed: _busy ? null : () => _action(_api.start),
            icon: const Icon(Icons.play_arrow),
            label: const Text('Démarrer'),
          ),
        ),
      ],
    );
  }

  Widget _positionTile(Map<String, dynamic> p) {
    final profit = (p['profit'] as num).toDouble();
    final isBuy = p['type'] == 'buy';
    return Card(
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: isBuy ? const Color(0xFF00E5A0) : Colors.redAccent,
          child: Icon(isBuy ? Icons.arrow_upward : Icons.arrow_downward,
              color: Colors.white),
        ),
        title: Text('${p['symbol']} — ${p['type'].toString().toUpperCase()} '
            '${(p['volume'] as num).toStringAsFixed(2)} lots'),
        subtitle: Text('Entrée: ${(p['open_price'] as num).toStringAsFixed(5)}  '
            'SL: ${(p['sl'] as num).toStringAsFixed(5)}  '
            'TP: ${(p['tp'] as num).toStringAsFixed(5)}'),
        trailing: Text(
          (profit >= 0 ? '+' : '') + profit.toStringAsFixed(2) + ' \$',
          style: TextStyle(
            fontWeight: FontWeight.bold,
            color: profit >= 0 ? const Color(0xFF00E5A0) : Colors.redAccent,
          ),
        ),
      ),
    );
  }
}
