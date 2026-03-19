import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';
import '../widgets/robot_command_button.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  late TextEditingController _ipCtrl;
  late TextEditingController _portCtrl;
  bool _testing = false;

  @override
  void initState() {
    super.initState();
    final robot = context.read<RobotService>();
    _ipCtrl = TextEditingController(text: robot.serverIp);
    _portCtrl = TextEditingController(text: robot.serverPort.toString());
  }

  @override
  void dispose() {
    _ipCtrl.dispose();
    _portCtrl.dispose();
    super.dispose();
  }

  Future<void> _testConnection() async {
    final robot = context.read<RobotService>();
    robot.updateServer(_ipCtrl.text.trim(), int.tryParse(_portCtrl.text) ?? 8080);
    setState(() => _testing = true);
    await robot.testConnection();
    setState(() => _testing = false);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF080C14),
      appBar: AppBar(
        backgroundColor: const Color(0xFF080C14),
        title: Text(
          'SETTINGS',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(fontSize: 16),
        ),
        iconTheme: const IconThemeData(color: Color(0xFF00E5FF)),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Connection card
            _SettingsCard(
              title: 'PC Server Connection',
              subtitle: 'Commands are sent via HTTP to a Python/Node server running on your PC, which relays them to Arduino via Serial.',
              color: const Color(0xFF00E5FF),
              child: Column(
                children: [
                  _InputField(
                    label: 'Server IP Address',
                    hint: '192.168.1.100',
                    controller: _ipCtrl,
                    icon: Icons.computer_rounded,
                  ),
                  const SizedBox(height: 12),
                  _InputField(
                    label: 'Port',
                    hint: '8080',
                    controller: _portCtrl,
                    icon: Icons.settings_ethernet_rounded,
                    keyboardType: TextInputType.number,
                  ),
                  const SizedBox(height: 16),
                  SizedBox(
                    width: double.infinity,
                    child: Consumer<RobotService>(
                      builder: (context, robot, _) {
                        final color = switch (robot.status) {
                          ConnectionStatus.connected    => const Color(0xFF00E676),
                          ConnectionStatus.error        => const Color(0xFFFF1744),
                          _                             => const Color(0xFF00E5FF),
                        };
                        return ElevatedButton.icon(
                          onPressed: _testing ? null : _testConnection,
                          icon: _testing
                              ? const SizedBox(
                                  width: 16, height: 16,
                                  child: CircularProgressIndicator(strokeWidth: 2),
                                )
                              : Icon(Icons.wifi_find_rounded, size: 18, color: const Color(0xFF080C14)),
                          label: Text(
                            _testing ? 'Testing...' : 'Test Connection',
                            style: const TextStyle(
                              color: Color(0xFF080C14),
                              fontWeight: FontWeight.w700,
                              letterSpacing: 1.5,
                            ),
                          ),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: color,
                            padding: const EdgeInsets.symmetric(vertical: 14),
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(10),
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 20),

            _SettingsCard(
              title: 'Setup Guide',
              subtitle: '',
              color: const Color(0xFF7C4DFF),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  _SetupStep(n: 1, text: 'Upload the Arduino sketch to your Mega via USB'),
                  _SetupStep(n: 2, text: 'Run the Python relay server on your PC:\n  python server.py --port 8080'),
                  _SetupStep(n: 3, text: 'Connect your phone to the same WiFi as the PC'),
                  _SetupStep(n: 4, text: 'Enter the PC\'s local IP above and test connection'),
                  _SetupStep(n: 5, text: 'For wheels: upload wheels.ino to Arduino Uno'),
                ],
              ),
            ),

            const SizedBox(height: 20),

            _SettingsCard(
              title: 'Danger Zone',
              subtitle: '',
              color: const Color(0xFFFF1744),
              child: Column(
                children: [
                  Consumer<RobotService>(
                    builder: (context, robot, _) => OutlinedButton.icon(
                      onPressed: () { robot.clearLog(); },
                      icon: const Icon(Icons.delete_sweep_rounded, size: 16),
                      label: const Text('Clear Command Log'),
                      style: OutlinedButton.styleFrom(
                        foregroundColor: const Color(0xFFFF1744),
                        side: const BorderSide(color: Color(0xFFFF1744)),
                        minimumSize: const Size(double.infinity, 44),
                      ),
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 40),

            Center(
              child: Column(
                children: [
                  Text(
                    'INMOOV CONTROLLER',
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      fontSize: 13, letterSpacing: 4,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'v1.0 · Arduino Mega + Uno · Open Source',
                    style: TextStyle(color: Colors.white.withOpacity(0.2), fontSize: 11),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }
}

class _SettingsCard extends StatelessWidget {
  final String title, subtitle;
  final Color color;
  final Widget child;

  const _SettingsCard({
    required this.title,
    required this.subtitle,
    required this.color,
    required this.child,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(14),
        color: const Color(0xFF0D1421),
        border: Border.all(color: color.withOpacity(0.2)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title.toUpperCase(),
            style: TextStyle(
              color: color,
              fontSize: 11,
              fontWeight: FontWeight.w700,
              letterSpacing: 2,
            ),
          ),
          if (subtitle.isNotEmpty) ...[
            const SizedBox(height: 6),
            Text(
              subtitle,
              style: TextStyle(
                color: Colors.white.withOpacity(0.35),
                fontSize: 12,
                height: 1.5,
              ),
            ),
          ],
          const SizedBox(height: 16),
          child,
        ],
      ),
    );
  }
}

class _InputField extends StatelessWidget {
  final String label, hint;
  final TextEditingController controller;
  final IconData icon;
  final TextInputType? keyboardType;

  const _InputField({
    required this.label,
    required this.hint,
    required this.controller,
    required this.icon,
    this.keyboardType,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: TextStyle(
            color: Colors.white.withOpacity(0.5),
            fontSize: 11,
            letterSpacing: 1,
          ),
        ),
        const SizedBox(height: 6),
        TextField(
          controller: controller,
          keyboardType: keyboardType,
          style: const TextStyle(color: Colors.white, fontSize: 14),
          decoration: InputDecoration(
            hintText: hint,
            hintStyle: TextStyle(color: Colors.white.withOpacity(0.2)),
            prefixIcon: Icon(icon, color: const Color(0xFF00E5FF), size: 18),
            filled: true,
            fillColor: const Color(0xFF060A10),
            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(8),
              borderSide: BorderSide(color: Colors.white.withOpacity(0.1)),
            ),
            enabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(8),
              borderSide: BorderSide(color: Colors.white.withOpacity(0.1)),
            ),
            focusedBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(8),
              borderSide: const BorderSide(color: Color(0xFF00E5FF)),
            ),
            contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
          ),
        ),
      ],
    );
  }
}

class _SetupStep extends StatelessWidget {
  final int n;
  final String text;
  const _SetupStep({required this.n, required this.text});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 22,
            height: 22,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: const Color(0xFF7C4DFF).withOpacity(0.15),
              border: Border.all(color: const Color(0xFF7C4DFF).withOpacity(0.4)),
            ),
            child: Center(
              child: Text(
                '$n',
                style: const TextStyle(
                  color: Color(0xFF7C4DFF),
                  fontSize: 10,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              text,
              style: TextStyle(
                color: Colors.white.withOpacity(0.6),
                fontSize: 12,
                height: 1.5,
                fontFamily: 'monospace',
              ),
            ),
          ),
        ],
      ),
    );
  }
}
