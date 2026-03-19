import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';
import '../widgets/robot_command_button.dart';

class WheelsScreen extends StatefulWidget {
  const WheelsScreen({super.key});

  @override
  State<WheelsScreen> createState() => _WheelsScreenState();
}

class _WheelsScreenState extends State<WheelsScreen> {
  String _activeDir = '';
  int _speed = 200; // PWM 0-255

  // Commands for Arduino Uno + L293D
  // Format: W_<DIR>_<SPEED>
  void _sendWheel(String dir, RobotService robot) {
    final cmd = 'W_${dir}_$_speed';
    robot.sendCommand(cmd);
    setState(() => _activeDir = dir);
  }

  void _stopWheels(RobotService robot) {
    robot.sendCommand('W_STOP_0');
    setState(() => _activeDir = '');
  }

  @override
  Widget build(BuildContext context) {
    final robot = context.watch<RobotService>();

    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Info banner
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(12),
              color: const Color(0xFFFF6D00).withOpacity(0.08),
              border: Border.all(color: const Color(0xFFFF6D00).withOpacity(0.3)),
            ),
            child: Row(
              children: [
                const Icon(Icons.info_outline_rounded, color: Color(0xFFFF6D00), size: 18),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    'Arduino Uno + L293D — Commands: W_FWD/BWD/LEFT/RIGHT/STOP_<PWM>',
                    style: TextStyle(
                      color: Colors.white.withOpacity(0.6),
                      fontSize: 11,
                      height: 1.4,
                    ),
                  ),
                ),
              ],
            ),
          ),

          const SectionHeader(title: 'Speed Control', color: Color(0xFFFF6D00)),
          Row(
            children: [
              Text(
                'PWM: $_speed',
                style: const TextStyle(
                  color: Color(0xFFFF6D00),
                  fontWeight: FontWeight.w700,
                  letterSpacing: 1,
                ),
              ),
              Expanded(
                child: SliderTheme(
                  data: SliderThemeData(
                    activeTrackColor: const Color(0xFFFF6D00),
                    inactiveTrackColor: const Color(0xFFFF6D00).withOpacity(0.15),
                    thumbColor: const Color(0xFFFF6D00),
                    overlayColor: const Color(0xFFFF6D00).withOpacity(0.1),
                    trackHeight: 3,
                  ),
                  child: Slider(
                    value: _speed.toDouble(),
                    min: 80,
                    max: 255,
                    divisions: 35,
                    onChanged: (v) => setState(() => _speed = v.toInt()),
                  ),
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(6),
                  color: const Color(0xFFFF6D00).withOpacity(0.1),
                ),
                child: Text(
                  _speed > 200 ? 'FAST' : _speed > 140 ? 'MED' : 'SLOW',
                  style: const TextStyle(color: Color(0xFFFF6D00), fontSize: 10, letterSpacing: 1),
                ),
              ),
            ],
          ),

          const SectionHeader(title: 'Drive Controls', color: Color(0xFFFF6D00)),

          // D-pad
          _DPad(
            activeDir: _activeDir,
            speed: _speed,
            onSend: _sendWheel,
            onStop: _stopWheels,
          ),

          const SectionHeader(title: 'Quick Actions', color: Color(0xFFFF6D00)),
          Row(
            children: [
              Expanded(
                child: GestureDetector(
                  onTap: () => _stopWheels(robot),
                  child: Container(
                    height: 70,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(12),
                      color: const Color(0xFFFF1744).withOpacity(0.12),
                      border: Border.all(color: const Color(0xFFFF1744), width: 1.5),
                    ),
                    child: const Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.stop_circle_rounded, color: Color(0xFFFF1744), size: 28),
                        SizedBox(height: 4),
                        Text(
                          'STOP',
                          style: TextStyle(
                            color: Color(0xFFFF1744),
                            fontWeight: FontWeight.w900,
                            fontSize: 13,
                            letterSpacing: 3,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: RobotCommandButton(
                  command: 'W_SPIN_$_speed',
                  label: 'Spin 360',
                  icon: Icons.rotate_right_rounded,
                  accentColor: const Color(0xFFE040FB),
                  height: 70,
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}

class _DPad extends StatelessWidget {
  final String activeDir;
  final int speed;
  final Function(String, RobotService) onSend;
  final Function(RobotService) onStop;

  const _DPad({
    required this.activeDir,
    required this.speed,
    required this.onSend,
    required this.onStop,
  });

  @override
  Widget build(BuildContext context) {
    final robot = context.read<RobotService>();

    return Center(
      child: SizedBox(
        width: 220,
        height: 220,
        child: Stack(
          alignment: Alignment.center,
          children: [
            // Background ring
            Container(
              width: 220,
              height: 220,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: const Color(0xFF0D1421),
                border: Border.all(
                  color: const Color(0xFFFF6D00).withOpacity(0.15),
                  width: 1,
                ),
              ),
            ),

            // Forward
            Positioned(
              top: 10,
              child: _DPadBtn(
                icon: Icons.keyboard_arrow_up_rounded,
                label: 'FWD',
                isActive: activeDir == 'FWD',
                onPressed: () => onSend('FWD', robot),
                onReleased: () => onStop(robot),
              ),
            ),
            // Backward
            Positioned(
              bottom: 10,
              child: _DPadBtn(
                icon: Icons.keyboard_arrow_down_rounded,
                label: 'BWD',
                isActive: activeDir == 'BWD',
                onPressed: () => onSend('BWD', robot),
                onReleased: () => onStop(robot),
              ),
            ),
            // Left
            Positioned(
              left: 10,
              child: _DPadBtn(
                icon: Icons.keyboard_arrow_left_rounded,
                label: 'LEFT',
                isActive: activeDir == 'LEFT',
                onPressed: () => onSend('LEFT', robot),
                onReleased: () => onStop(robot),
              ),
            ),
            // Right
            Positioned(
              right: 10,
              child: _DPadBtn(
                icon: Icons.keyboard_arrow_right_rounded,
                label: 'RIGHT',
                isActive: activeDir == 'RIGHT',
                onPressed: () => onSend('RIGHT', robot),
                onReleased: () => onStop(robot),
              ),
            ),

            // Center status
            Container(
              width: 64,
              height: 64,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: activeDir.isEmpty
                    ? const Color(0xFF0D1421)
                    : const Color(0xFFFF6D00).withOpacity(0.2),
                border: Border.all(
                  color: activeDir.isEmpty
                      ? Colors.white12
                      : const Color(0xFFFF6D00),
                  width: 1,
                ),
              ),
              child: Icon(
                activeDir.isEmpty ? Icons.stop_rounded : Icons.directions_car_rounded,
                color: activeDir.isEmpty ? Colors.white24 : const Color(0xFFFF6D00),
                size: 24,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DPadBtn extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool isActive;
  final VoidCallback onPressed;
  final VoidCallback onReleased;

  const _DPadBtn({
    required this.icon,
    required this.label,
    required this.isActive,
    required this.onPressed,
    required this.onReleased,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTapDown: (_) { HapticFeedback.mediumImpact(); onPressed(); },
      onTapUp: (_) => onReleased(),
      onTapCancel: onReleased,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 100),
        width: 60,
        height: 60,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(12),
          color: isActive
              ? const Color(0xFFFF6D00).withOpacity(0.25)
              : const Color(0xFF131B2A),
          border: Border.all(
            color: isActive ? const Color(0xFFFF6D00) : Colors.white.withOpacity(0.1),
            width: isActive ? 1.5 : 1,
          ),
          boxShadow: isActive
              ? [BoxShadow(color: const Color(0xFFFF6D00).withOpacity(0.3), blurRadius: 12)]
              : [],
        ),
        child: Icon(
          icon,
          color: isActive ? const Color(0xFFFF6D00) : Colors.white38,
          size: 32,
        ),
      ),
    );
  }
}
