import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:async';

enum ConnectionStatus { disconnected, connecting, connected, error }

class RobotService extends ChangeNotifier {
  String _serverIp = '192.168.1.100';
  int _serverPort = 8080;
  ConnectionStatus _status = ConnectionStatus.disconnected;
  String _lastCommand = '—';
  String _lastResponse = '—';
  bool _isTalking = false;
  final List<String> _commandLog = [];

  // Getters
  String get serverIp => _serverIp;
  int get serverPort => _serverPort;
  ConnectionStatus get status => _status;
  String get lastCommand => _lastCommand;
  String get lastResponse => _lastResponse;
  bool get isTalking => _isTalking;
  List<String> get commandLog => List.unmodifiable(_commandLog);
  bool get isConnected => _status == ConnectionStatus.connected;

  String get serverUrl => 'http://$_serverIp:$_serverPort';

  void updateServer(String ip, int port) {
    _serverIp = ip;
    _serverPort = port;
    _status = ConnectionStatus.disconnected;
    notifyListeners();
  }

  Future<bool> testConnection() async {
    _status = ConnectionStatus.connecting;
    notifyListeners();
    try {
      final response = await http
          .get(Uri.parse('$serverUrl/ping'))
          .timeout(const Duration(seconds: 3));
      if (response.statusCode == 200) {
        _status = ConnectionStatus.connected;
        _addLog('✓ Connected to $_serverIp:$_serverPort');
        notifyListeners();
        return true;
      }
    } catch (e) {
      // Try alternate — some servers just accept any request
      try {
        final response = await http
            .post(
              Uri.parse('$serverUrl/command'),
              headers: {'Content-Type': 'application/json'},
              body: jsonEncode({'cmd': 'PING'}),
            )
            .timeout(const Duration(seconds: 3));
        if (response.statusCode == 200 || response.statusCode == 204) {
          _status = ConnectionStatus.connected;
          _addLog('✓ Connected to $_serverIp:$_serverPort');
          notifyListeners();
          return true;
        }
      } catch (_) {}
    }
    _status = ConnectionStatus.error;
    _addLog('✗ Cannot reach $_serverIp:$_serverPort');
    notifyListeners();
    return false;
  }

  Future<bool> sendCommand(String cmd) async {
    _lastCommand = cmd;
    _addLog('→ $cmd');
    notifyListeners();

    if (_status != ConnectionStatus.connected) {
      // In demo mode — still update UI
      _lastResponse = '[DEMO] Command queued: $cmd';
      _addLog('⚠ Demo mode — not sent');
      notifyListeners();
      return false;
    }

    try {
      final response = await http
          .post(
            Uri.parse('$serverUrl/command'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'cmd': cmd}),
          )
          .timeout(const Duration(seconds: 5));

      _lastResponse = response.body.isNotEmpty ? response.body : 'OK';
      _addLog('← ${_lastResponse.trim()}');
      notifyListeners();
      return response.statusCode == 200;
    } catch (e) {
      _lastResponse = 'Error: $e';
      _addLog('✗ Error: $e');
      _status = ConnectionStatus.error;
      notifyListeners();
      return false;
    }
  }

  Future<void> startTalking() async {
    _isTalking = true;
    notifyListeners();
    await sendCommand('JT');
  }

  Future<void> stopTalking() async {
    _isTalking = false;
    notifyListeners();
    await sendCommand('S');
  }

  Future<void> homeAll() async {
    await sendCommand('HOME');
  }

  void _addLog(String entry) {
    final time = DateTime.now();
    final ts = '${time.hour.toString().padLeft(2, '0')}:${time.minute.toString().padLeft(2, '0')}:${time.second.toString().padLeft(2, '0')}';
    _commandLog.insert(0, '[$ts] $entry');
    if (_commandLog.length > 50) _commandLog.removeLast();
  }

  void clearLog() {
    _commandLog.clear();
    notifyListeners();
  }
}
