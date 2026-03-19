import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';
import '../widgets/robot_command_button.dart';

class EyesScreen extends StatefulWidget {
  const EyesScreen({super.key});

  @override
  State<EyesScreen> createState() => _EyesScreenState();
}

class _EyesScreenState extends State<EyesScreen> {
  // Joystick state
  Offset _joystickOffset = Offset.zero;
  bool _isDragging = false;
  static const double _radius = 70.0;
  String? _lastJoyCmd;

  void _onJoystickMove(DragUpdateDetails details, RobotService robot) {
    setState(() {
      _joystickOffset += details.delta;
      final dist = _joystickOffset.distance;
      if (dist > _radius) {
        _joystickOffset = _joystickOffset / dist * _radius;
      }
    });

    // Determine direction and send command
    final dx = _joystickOffset.dx;
    final dy = _joystickOffset.dy;
    String? cmd;

    if (dy < -30 && dx.abs() < 30) cmd = 'EU';
    else if (dy > 30 && dx.abs() < 30) cmd = 'ED';
    else if (dx < -30 && dy.abs() < 30) cmd = 'EL';
    else if (dx > 30 && dy.abs() < 30) cmd = 'ER';
    else if (dx < -20 && dy < -20) cmd = 'ETL';
    else if (dx > 20 && dy < -20) cmd = 'ETR';
    else if (dx < -20 && dy > 20) cmd = 'EBL';
    else if (dx > 20 && dy > 20) cmd = 'EBR';

    if (cmd != null && cmd != _lastJoyCmd) {
      _lastJoyCmd = cmd;
      robot.sendCommand(cmd);
    }
  }

  void _onJoystickEnd(RobotService robot) {
    setState(() {
      _joystickOffset = Offset.zero;
      _isDragging = false;
      _lastJoyCmd = null;
    });
    robot.sendCommand('EC');
  }

  @override
  Widget build(BuildContext context) {
    final robot = context.watch<RobotService>();

    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Joystick section
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(24),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(16),
              gradient: const LinearGradient(
                colors: [Color(0xFF0D1F3C), Color(0xFF0A1628)],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
              border: Border.all(
                color: const Color(0xFF00E5FF).withOpacity(0.15),
              ),
            ),
            child: Column(
              children: [
                Text(
                  'EYE JOYSTICK',
                  style: TextStyle(
                    color: const Color(0xFF00E5FF),
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 3,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Drag to move • Release to center',
                  style: TextStyle(color: Colors.white.withOpacity(0.3), fontSize: 11),
                ),
                const SizedBox(height: 24),
                Center(
                  child: _Joystick(
                    offset: _joystickOffset,
                    radius: _radius,
                    isDragging: _isDragging,
                    onDragStart: (_) => setState(() => _isDragging = true),
                    onDragUpdate: (d) => _onJoystickMove(d, robot),
                    onDragEnd: (_) => _onJoystickEnd(robot),
                  ),
                ),
              ],
            ),
          ),

          const SectionHeader(title: 'Eye Positions'),
          GridView.count(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            crossAxisCount: 3,
            crossAxisSpacing: 10,
            mainAxisSpacing: 10,
            childAspectRatio: 1.3,
            children: const [
              RobotCommandButton(command: 'ETL', label: 'Top Left',  icon: Icons.north_west, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'EU',  label: 'Up',        icon: Icons.north_rounded, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'ETR', label: 'Top Right', icon: Icons.north_east, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'EL',  label: 'Left',      icon: Icons.west_rounded, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'EC',  label: 'Center',    icon: Icons.radio_button_checked, accentColor: Color(0xFF00E676)),
              RobotCommandButton(command: 'ER',  label: 'Right',     icon: Icons.east_rounded, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'EBL', label: 'Bot Left',  icon: Icons.south_west, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'ED',  label: 'Down',      icon: Icons.south_rounded, accentColor: Color(0xFF00E5FF)),
              RobotCommandButton(command: 'EBR', label: 'Bot Right', icon: Icons.south_east, accentColor: Color(0xFF00E5FF)),
            ],
          ),

          const SectionHeader(title: 'Eye Animations'),
          Row(
            children: const [
              Expanded(child: RobotCommandButton(command: 'EDA', label: 'Dart Around', icon: Icons.blur_on_rounded, accentColor: Color(0xFFFF6D00))),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(command: 'ERC', label: 'Eye Roll',    icon: Icons.rotate_left_rounded, accentColor: Color(0xFFE040FB))),
              SizedBox(width: 10),
              Expanded(child: RobotCommandButton(command: 'ECC', label: 'Force Center',icon: Icons.gps_fixed_rounded, accentColor: Color(0xFF00E676))),
            ],
          ),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}

class _Joystick extends StatelessWidget {
  final Offset offset;
  final double radius;
  final bool isDragging;
  final Function(DragStartDetails) onDragStart;
  final Function(DragUpdateDetails) onDragUpdate;
  final Function(DragEndDetails) onDragEnd;

  const _Joystick({
    required this.offset,
    required this.radius,
    required this.isDragging,
    required this.onDragStart,
    required this.onDragUpdate,
    required this.onDragEnd,
  });

  @override
  Widget build(BuildContext context) {
    final base = radius * 2 + 30;
    return GestureDetector(
      onPanStart: onDragStart,
      onPanUpdate: onDragUpdate,
      onPanEnd: onDragEnd,
      child: SizedBox(
        width: base,
        height: base,
        child: CustomPaint(
          painter: _JoystickPainter(offset: offset, radius: radius, isDragging: isDragging),
        ),
      ),
    );
  }
}

class _JoystickPainter extends CustomPainter {
  final Offset offset;
  final double radius;
  final bool isDragging;

  const _JoystickPainter({required this.offset, required this.radius, required this.isDragging});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final accent = const Color(0xFF00E5FF);

    // Outer ring
    canvas.drawCircle(
      center,
      radius + 15,
      Paint()
        ..color = accent.withOpacity(0.06)
        ..style = PaintingStyle.fill,
    );
    canvas.drawCircle(
      center,
      radius + 15,
      Paint()
        ..color = accent.withOpacity(0.25)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.5,
    );

    // Cross hairs
    final hairPaint = Paint()
      ..color = accent.withOpacity(0.15)
      ..strokeWidth = 1;
    canvas.drawLine(center - Offset(radius + 10, 0), center + Offset(radius + 10, 0), hairPaint);
    canvas.drawLine(center - Offset(0, radius + 10), center + Offset(0, radius + 10), hairPaint);

    // Knob
    final knobCenter = center + offset;
    canvas.drawCircle(
      knobCenter,
      22,
      Paint()
        ..color = accent.withOpacity(isDragging ? 0.25 : 0.12)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8),
    );
    canvas.drawCircle(
      knobCenter,
      20,
      Paint()..color = isDragging ? accent.withOpacity(0.9) : accent.withOpacity(0.7),
    );
    canvas.drawCircle(
      knobCenter,
      20,
      Paint()
        ..color = Colors.white.withOpacity(0.15)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.5,
    );
    // Inner dot
    canvas.drawCircle(knobCenter, 6, Paint()..color = Colors.white.withOpacity(0.6));
  }

  @override
  bool shouldRepaint(_JoystickPainter old) =>
      old.offset != offset || old.isDragging != isDragging;
}
