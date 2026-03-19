import 'package:flutter/material.dart';
import '../widgets/robot_command_button.dart';

class HeadScreen extends StatelessWidget {
  const HeadScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Visual neck indicator
          _NeckVisualizer(),
          const SectionHeader(title: 'Neck Position', color: Color(0xFF7C4DFF)),

          // Main rotation controls
          Row(
            children: const [
              Expanded(child: RobotCommandButton(
                command: 'NL', label: 'Turn Left', icon: Icons.rotate_left_rounded,
                accentColor: Color(0xFF7C4DFF), height: 80,
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'NC', label: 'Center', icon: Icons.adjust_rounded,
                accentColor: Color(0xFF00E676), height: 80,
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'NR', label: 'Turn Right', icon: Icons.rotate_right_rounded,
                accentColor: Color(0xFF7C4DFF), height: 80,
              )),
            ],
          ),

          const SectionHeader(title: 'Slight Turns', color: Color(0xFF7C4DFF)),
          Row(
            children: const [
              Expanded(child: RobotCommandButton(
                command: 'NSL', label: 'Slight Left', icon: Icons.arrow_back_ios_rounded,
                accentColor: Color(0xFF00BCD4),
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'NSR', label: 'Slight Right', icon: Icons.arrow_forward_ios_rounded,
                accentColor: Color(0xFF00BCD4),
              )),
            ],
          ),

          const SectionHeader(title: 'Gestures', color: Color(0xFF7C4DFF)),
          Row(
            children: const [
              Expanded(child: RobotCommandButton(
                command: 'NNO', label: 'Say NO', icon: Icons.cancel_rounded,
                accentColor: Color(0xFFFF1744), height: 80,
              )),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(
                command: 'NSN', label: 'Slight No', icon: Icons.remove_circle_outline_rounded,
                accentColor: Color(0xFFFF6D00), height: 80,
              )),
            ],
          ),

          const SectionHeader(title: 'Look Around', color: Color(0xFF7C4DFF)),
          RobotCommandButton(
            command: 'LA', label: 'LOOK AROUND — Scan Environment',
            icon: Icons.travel_explore_rounded,
            accentColor: Color(0xFF00E5FF), width: double.infinity, height: 64,
          ),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}

class _NeckVisualizer extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      height: 140,
      margin: const EdgeInsets.only(bottom: 4),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(16),
        color: const Color(0xFF0D1421),
        border: Border.all(color: const Color(0xFF7C4DFF).withOpacity(0.2)),
      ),
      child: CustomPaint(painter: _NeckPainter()),
    );
  }
}

class _NeckPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final cx = size.width / 2;
    final cy = size.height / 2;
    final purple = const Color(0xFF7C4DFF);
    final cyan = const Color(0xFF00E5FF);

    // Arc showing range
    final arcPaint = Paint()
      ..color = purple.withOpacity(0.12)
      ..style = PaintingStyle.fill;
    final arcRect = Rect.fromCenter(center: Offset(cx, cy + 20), width: 160, height: 160);
    canvas.drawArc(arcRect, 3.14 * 0.6, 3.14 * 0.8, true, arcPaint);

    final arcStroke = Paint()
      ..color = purple.withOpacity(0.3)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5;
    canvas.drawArc(arcRect, 3.14 * 0.6, 3.14 * 0.8, false, arcStroke);

    // Center line (current pos indicator)
    final linePaint = Paint()
      ..color = cyan.withOpacity(0.6)
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(Offset(cx, cy + 20), Offset(cx, cy - 30), linePaint);

    // Robot head shape
    final headPaint = Paint()..color = cyan.withOpacity(0.15);
    final headStroke = Paint()
      ..color = cyan.withOpacity(0.5)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5;
    final headRect = RRect.fromRectAndRadius(
      Rect.fromCenter(center: Offset(cx, cy - 44), width: 44, height: 38),
      const Radius.circular(6),
    );
    canvas.drawRRect(headRect, headPaint);
    canvas.drawRRect(headRect, headStroke);

    // Eyes
    canvas.drawCircle(Offset(cx - 9, cy - 46), 4, Paint()..color = cyan.withOpacity(0.8));
    canvas.drawCircle(Offset(cx + 9, cy - 46), 4, Paint()..color = cyan.withOpacity(0.8));

    // Range labels
    const style = TextStyle(color: Color(0xFF7C4DFF), fontSize: 10, letterSpacing: 1);
    _drawText(canvas, 'L', Offset(cx - 74, cy + 8), style);
    _drawText(canvas, 'R', Offset(cx + 68, cy + 8), style);
    _drawText(canvas, '90°', Offset(cx - 14, cy + 30), const TextStyle(color: Color(0xFF00E5FF), fontSize: 9));
  }

  void _drawText(Canvas canvas, String text, Offset offset, TextStyle style) {
    final tp = TextPainter(
      text: TextSpan(text: text, style: style),
      textDirection: TextDirection.ltr,
    )..layout();
    tp.paint(canvas, offset);
  }

  @override
  bool shouldRepaint(_) => false;
}
