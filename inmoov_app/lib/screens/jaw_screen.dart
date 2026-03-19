import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';
import '../widgets/robot_command_button.dart';

class JawScreen extends StatelessWidget {
  const JawScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _JawVisualizer(),
          const SectionHeader(title: 'Jaw Position', color: Color(0xFF00E676)),
          Row(
            children: const [
              Expanded(child: RobotCommandButton(
                command: 'JO', label: 'Open', subtitle: 'angle: 120°',
                icon: Icons.keyboard_arrow_down_rounded,
                accentColor: Color(0xFF00E676), height: 84,
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'JH', label: 'Half', subtitle: 'angle: 95°',
                icon: Icons.keyboard_arrow_right_rounded,
                accentColor: Color(0xFFFFD740), height: 84,
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'JC', label: 'Close', subtitle: 'angle: 65°',
                icon: Icons.keyboard_arrow_up_rounded,
                accentColor: Color(0xFFFF6D00), height: 84,
              )),
            ],
          ),

          const SectionHeader(title: 'Talk Modes', color: Color(0xFF00E676)),
          _TalkSection(),

          const SectionHeader(title: 'Jaw Actions', color: Color(0xFF00E676)),
          Row(
            children: const [
              Expanded(child: RobotCommandButton(
                command: 'JCH', label: 'Chatter', icon: Icons.fast_forward_rounded,
                accentColor: Color(0xFFE040FB), height: 80,
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'SUR', label: 'Surprised', icon: Icons.sentiment_very_satisfied_rounded,
                accentColor: Color(0xFFFFD740), height: 80,
              )),
            ],
          ),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}

class _JawVisualizer extends StatefulWidget {
  @override
  State<_JawVisualizer> createState() => _JawVisualizerState();
}

class _JawVisualizerState extends State<_JawVisualizer> with SingleTickerProviderStateMixin {
  late AnimationController _ctrl;
  late Animation<double> _anim;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(seconds: 2))
      ..repeat(reverse: true);
    _anim = Tween<double>(begin: 0, end: 0.3).animate(
      CurvedAnimation(parent: _ctrl, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      height: 130,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(16),
        color: const Color(0xFF0D1421),
        border: Border.all(color: const Color(0xFF00E676).withOpacity(0.2)),
      ),
      child: AnimatedBuilder(
        animation: _anim,
        builder: (context, _) => CustomPaint(
          painter: _JawPainter(openAmount: _anim.value),
        ),
      ),
    );
  }
}

class _JawPainter extends CustomPainter {
  final double openAmount;
  const _JawPainter({required this.openAmount});

  @override
  void paint(Canvas canvas, Size size) {
    final cx = size.width / 2;
    final cy = size.height / 2;
    final green = const Color(0xFF00E676);
    final cyan = const Color(0xFF00E5FF);

    // Upper jaw (skull)
    final upperPath = Path();
    upperPath.addRRect(RRect.fromRectAndRadius(
      Rect.fromLTWH(cx - 40, cy - 45 - openAmount * 5, 80, 36),
      const Radius.circular(8),
    ));
    canvas.drawPath(upperPath, Paint()..color = cyan.withOpacity(0.12));
    canvas.drawPath(
        upperPath,
        Paint()
          ..color = cyan.withOpacity(0.4)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.5);

    // Lower jaw
    final lowerPath = Path();
    lowerPath.addRRect(RRect.fromRectAndRadius(
      Rect.fromLTWH(cx - 35, cy - 2 + openAmount * 40, 70, 24),
      const Radius.circular(6),
    ));
    canvas.drawPath(lowerPath, Paint()..color = green.withOpacity(0.12));
    canvas.drawPath(
        lowerPath,
        Paint()
          ..color = green.withOpacity(0.5)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.5);

    // Gap indicator
    final gap = openAmount * 40;
    if (gap > 2) {
      final gapPaint = Paint()
        ..color = green.withOpacity(0.15)
        ..style = PaintingStyle.fill;
      canvas.drawRect(Rect.fromLTWH(cx - 35, cy - 3, 70, gap + 5), gapPaint);

      // Gap text
      final tp = TextPainter(
        text: TextSpan(
          text: gap < 5 ? 'CLOSED' : gap < 20 ? 'HALF' : 'OPEN',
          style: TextStyle(color: green, fontSize: 10, fontWeight: FontWeight.w700, letterSpacing: 2),
        ),
        textDirection: TextDirection.ltr,
      )..layout();
      tp.paint(canvas, Offset(cx - tp.width / 2, cy + 50));
    }

    // Servo angle label
    final angle = (65 + openAmount / 0.3 * 55).toInt();
    final tp2 = TextPainter(
      text: TextSpan(
        text: '$angle°',
        style: const TextStyle(color: Color(0xFF00E676), fontSize: 11, letterSpacing: 1),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    tp2.paint(canvas, Offset(20, cy - 10));
  }

  @override
  bool shouldRepaint(_JawPainter old) => old.openAmount != openAmount;
}

class _TalkSection extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Consumer<RobotService>(
      builder: (context, robot, _) {
        return Column(
          children: [
            // Talk loop
            GestureDetector(
              onTap: robot.isTalking ? robot.stopTalking : robot.startTalking,
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 200),
                width: double.infinity,
                height: 70,
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(12),
                  color: robot.isTalking
                      ? const Color(0xFF00E676).withOpacity(0.15)
                      : const Color(0xFF0D1421),
                  border: Border.all(
                    color: robot.isTalking
                        ? const Color(0xFF00E676)
                        : const Color(0xFF00E676).withOpacity(0.2),
                    width: robot.isTalking ? 1.5 : 1,
                  ),
                  boxShadow: robot.isTalking
                      ? [BoxShadow(color: const Color(0xFF00E676).withOpacity(0.25), blurRadius: 16)]
                      : [],
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(
                      robot.isTalking ? Icons.stop_circle_rounded : Icons.play_circle_rounded,
                      color: const Color(0xFF00E676),
                      size: 28,
                    ),
                    const SizedBox(width: 12),
                    Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          robot.isTalking ? 'STOP TALKING' : 'START TALK LOOP',
                          style: const TextStyle(
                            color: Colors.white,
                            fontWeight: FontWeight.w700,
                            fontSize: 13,
                            letterSpacing: 1.5,
                          ),
                        ),
                        Text(
                          robot.isTalking ? 'Jaw cycling — tap to stop' : 'Jaw open/close loop',
                          style: TextStyle(
                            color: const Color(0xFF00E676).withOpacity(0.6),
                            fontSize: 11,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}
