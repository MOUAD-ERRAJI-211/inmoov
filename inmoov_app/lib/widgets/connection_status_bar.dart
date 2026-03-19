import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';

class ConnectionStatusBar extends StatelessWidget {
  const ConnectionStatusBar({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<RobotService>(
      builder: (context, robot, _) {
        final (color, label, icon) = switch (robot.status) {
          ConnectionStatus.connected    => (const Color(0xFF00E676), 'CONNECTED', Icons.wifi_rounded),
          ConnectionStatus.connecting   => (const Color(0xFFFFD740), 'CONNECTING...', Icons.wifi_find_rounded),
          ConnectionStatus.error        => (const Color(0xFFFF1744), 'ERROR', Icons.wifi_off_rounded),
          ConnectionStatus.disconnected => (Colors.white24, 'OFFLINE — DEMO MODE', Icons.wifi_off_rounded),
        };

        return AnimatedContainer(
          duration: const Duration(milliseconds: 400),
          width: double.infinity,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
          decoration: BoxDecoration(
            color: color.withOpacity(0.08),
            border: Border(
              bottom: BorderSide(color: color.withOpacity(0.3), width: 1),
            ),
          ),
          child: Row(
            children: [
              Icon(icon, color: color, size: 13),
              const SizedBox(width: 6),
              Text(
                label,
                style: TextStyle(
                  color: color,
                  fontSize: 10,
                  fontWeight: FontWeight.w700,
                  letterSpacing: 2,
                ),
              ),
              const Spacer(),
              if (robot.status == ConnectionStatus.connected || robot.status == ConnectionStatus.error)
                Text(
                  '${robot.serverIp}:${robot.serverPort}',
                  style: TextStyle(
                    color: color.withOpacity(0.6),
                    fontSize: 10,
                    letterSpacing: 1,
                  ),
                ),
              const SizedBox(width: 8),
              Text(
                '↑ ${robot.lastCommand}',
                style: const TextStyle(
                  color: Colors.white24,
                  fontSize: 10,
                  letterSpacing: 1,
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}
