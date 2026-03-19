import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';
import '../widgets/robot_command_button.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _HeroCard(),
          const SectionHeader(title: 'Quick Expressions'),
          _ExpressionsGrid(),
          const SectionHeader(title: 'Command Log'),
          _CommandLog(),
          const SizedBox(height: 20),
        ],
      ),
    );
  }
}

class _HeroCard extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Consumer<RobotService>(
      builder: (context, robot, _) {
        return Container(
          width: double.infinity,
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(16),
            gradient: const LinearGradient(
              colors: [Color(0xFF0D1F3C), Color(0xFF0A1628)],
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
            ),
            border: Border.all(
              color: const Color(0xFF00E5FF).withOpacity(0.15),
              width: 1,
            ),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  _RobotStatusIcon(status: robot.status),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'InMoov Head v1',
                          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                            fontSize: 18,
                          ),
                        ),
                        Text(
                          robot.isConnected
                              ? 'Arduino Mega + Uno ready'
                              : 'Demo Mode — Connect in Settings',
                          style: TextStyle(
                            color: Colors.white.withOpacity(0.4),
                            fontSize: 12,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),
              // Stat chips
              Row(
                children: [
                  _StatChip(label: 'Eyes', value: 'H+V', color: const Color(0xFF00E5FF)),
                  const SizedBox(width: 8),
                  _StatChip(label: 'Neck', value: '180°', color: const Color(0xFF7C4DFF)),
                  const SizedBox(width: 8),
                  _StatChip(label: 'Jaw', value: 'Mega', color: const Color(0xFF00E676)),
                  const SizedBox(width: 8),
                  _StatChip(label: 'Wheels', value: 'Uno', color: const Color(0xFFFF6D00)),
                ],
              ),
              const SizedBox(height: 16),
              // Big HOME button
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  onPressed: () => robot.homeAll(),
                  icon: const Icon(Icons.home_rounded, size: 18),
                  label: const Text(
                    'HOME ALL SERVOS',
                    style: TextStyle(letterSpacing: 2, fontSize: 12),
                  ),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: const Color(0xFF00E5FF),
                    side: const BorderSide(color: Color(0xFF00E5FF), width: 1),
                    padding: const EdgeInsets.symmetric(vertical: 14),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(10),
                    ),
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

class _RobotStatusIcon extends StatefulWidget {
  final ConnectionStatus status;
  const _RobotStatusIcon({required this.status});

  @override
  State<_RobotStatusIcon> createState() => _RobotStatusIconState();
}

class _RobotStatusIconState extends State<_RobotStatusIcon>
    with SingleTickerProviderStateMixin {
  late AnimationController _ctrl;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 2),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final color = switch (widget.status) {
      ConnectionStatus.connected    => const Color(0xFF00E676),
      ConnectionStatus.connecting   => const Color(0xFFFFD740),
      ConnectionStatus.error        => const Color(0xFFFF1744),
      ConnectionStatus.disconnected => Colors.white24,
    };

    return AnimatedBuilder(
      animation: _ctrl,
      builder: (context, _) => Container(
        width: 52,
        height: 52,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: color.withOpacity(0.12),
          border: Border.all(color: color.withOpacity(0.4 + _ctrl.value * 0.4), width: 2),
          boxShadow: [
            BoxShadow(
              color: color.withOpacity(0.2 + _ctrl.value * 0.2),
              blurRadius: 12 + _ctrl.value * 8,
            ),
          ],
        ),
        child: Icon(Icons.precision_manufacturing_rounded, color: color, size: 26),
      ),
    );
  }
}

class _StatChip extends StatelessWidget {
  final String label;
  final String value;
  final Color color;

  const _StatChip({required this.label, required this.value, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(8),
        color: color.withOpacity(0.08),
        border: Border.all(color: color.withOpacity(0.2)),
      ),
      child: Column(
        children: [
          Text(value,
              style: TextStyle(color: color, fontSize: 11, fontWeight: FontWeight.w700)),
          Text(label,
              style: TextStyle(color: color.withOpacity(0.6), fontSize: 9, letterSpacing: 0.5)),
        ],
      ),
    );
  }
}

class _ExpressionsGrid extends StatelessWidget {
  final List<_Expr> _expressions = const [
    _Expr('GR',  'Greet',      Icons.waving_hand_rounded,    Color(0xFF00E5FF)),
    _Expr('EXC', 'Excited',    Icons.sentiment_very_satisfied_rounded, Color(0xFF00E676)),
    _Expr('ANG', 'Angry',      Icons.sentiment_very_dissatisfied_rounded, Color(0xFFFF1744)),
    _Expr('SAD', 'Sad',        Icons.sentiment_dissatisfied_rounded, Color(0xFF7C4DFF)),
    _Expr('SUR', 'Surprised',  Icons.sentiment_satisfied_alt_rounded, Color(0xFFFFD740)),
    _Expr('CON', 'Confused',   Icons.psychology_rounded,     Color(0xFFFF6D00)),
    _Expr('SUS', 'Suspicious', Icons.remove_red_eye_rounded, Color(0xFF00BCD4)),
    _Expr('DIS', 'Disagree',   Icons.thumb_down_rounded,     Color(0xFFE040FB)),
    _Expr('SPK', 'Speak Fwd',  Icons.campaign_rounded,       Color(0xFF00E5FF)),
  ];

  const _ExpressionsGrid();

  @override
  Widget build(BuildContext context) {
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        crossAxisSpacing: 10,
        mainAxisSpacing: 10,
        childAspectRatio: 1.2,
      ),
      itemCount: _expressions.length,
      itemBuilder: (context, i) {
        final e = _expressions[i];
        return RobotCommandButton(
          command: e.cmd,
          label: e.label,
          icon: e.icon,
          accentColor: e.color,
        );
      },
    );
  }
}

class _Expr {
  final String cmd, label;
  final IconData icon;
  final Color color;
  const _Expr(this.cmd, this.label, this.icon, this.color);
}

class _CommandLog extends StatelessWidget {
  const _CommandLog();

  @override
  Widget build(BuildContext context) {
    return Consumer<RobotService>(
      builder: (context, robot, _) {
        final log = robot.commandLog;
        return Container(
          width: double.infinity,
          height: 160,
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            color: const Color(0xFF060A10),
            border: Border.all(color: Colors.white.withOpacity(0.06)),
          ),
          child: log.isEmpty
              ? Center(
                  child: Text(
                    'No commands yet...',
                    style: TextStyle(color: Colors.white.withOpacity(0.2), fontSize: 12),
                  ),
                )
              : ListView.builder(
                  itemCount: log.length,
                  itemBuilder: (context, i) => Padding(
                    padding: const EdgeInsets.symmetric(vertical: 1),
                    child: Text(
                      log[i],
                      style: TextStyle(
                        fontFamily: 'monospace',
                        fontSize: 11,
                        color: log[i].contains('✓') || log[i].contains('←')
                            ? const Color(0xFF00E676)
                            : log[i].contains('✗')
                                ? const Color(0xFFFF1744)
                                : log[i].contains('→')
                                    ? const Color(0xFF00E5FF)
                                    : Colors.white38,
                      ),
                    ),
                  ),
                ),
        );
      },
    );
  }
}
