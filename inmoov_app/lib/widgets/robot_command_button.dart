import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';

class RobotCommandButton extends StatefulWidget {
  final String command;
  final String label;
  final IconData? icon;
  final String? subtitle;
  final Color? accentColor;
  final double? width;
  final double? height;

  const RobotCommandButton({
    super.key,
    required this.command,
    required this.label,
    this.icon,
    this.subtitle,
    this.accentColor,
    this.width,
    this.height,
  });

  @override
  State<RobotCommandButton> createState() => _RobotCommandButtonState();
}

class _RobotCommandButtonState extends State<RobotCommandButton>
    with SingleTickerProviderStateMixin {
  late AnimationController _pressController;
  late Animation<double> _scaleAnim;
  bool _isPressed = false;

  @override
  void initState() {
    super.initState();
    _pressController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 100),
    );
    _scaleAnim = Tween<double>(begin: 1.0, end: 0.93).animate(
      CurvedAnimation(parent: _pressController, curve: Curves.easeOut),
    );
  }

  @override
  void dispose() {
    _pressController.dispose();
    super.dispose();
  }

  Future<void> _handleTap() async {
    HapticFeedback.mediumImpact();
    setState(() => _isPressed = true);
    _pressController.forward();
    await context.read<RobotService>().sendCommand(widget.command);
    await Future.delayed(const Duration(milliseconds: 120));
    _pressController.reverse();
    setState(() => _isPressed = false);
  }

  @override
  Widget build(BuildContext context) {
    final accent = widget.accentColor ?? const Color(0xFF00E5FF);

    return ScaleTransition(
      scale: _scaleAnim,
      child: GestureDetector(
        onTap: _handleTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 150),
          width: widget.width,
          height: widget.height ?? 72,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            color: _isPressed
                ? accent.withOpacity(0.18)
                : const Color(0xFF0D1421),
            border: Border.all(
              color: _isPressed ? accent : accent.withOpacity(0.2),
              width: 1,
            ),
            boxShadow: _isPressed
                ? [
                    BoxShadow(
                      color: accent.withOpacity(0.3),
                      blurRadius: 16,
                      spreadRadius: 1,
                    ),
                  ]
                : [],
          ),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              if (widget.icon != null)
                Icon(widget.icon, color: accent, size: 22),
              if (widget.icon != null) const SizedBox(height: 4),
              Text(
                widget.label,
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 11,
                  fontWeight: FontWeight.w700,
                  letterSpacing: 1.2,
                ),
                textAlign: TextAlign.center,
              ),
              if (widget.subtitle != null) ...[
                const SizedBox(height: 2),
                Text(
                  widget.subtitle!,
                  style: TextStyle(
                    color: accent.withOpacity(0.6),
                    fontSize: 9,
                    letterSpacing: 0.5,
                  ),
                  textAlign: TextAlign.center,
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

class SectionHeader extends StatelessWidget {
  final String title;
  final Color? color;

  const SectionHeader({super.key, required this.title, this.color});

  @override
  Widget build(BuildContext context) {
    final c = color ?? const Color(0xFF00E5FF);
    return Padding(
      padding: const EdgeInsets.fromLTRB(0, 20, 0, 12),
      child: Row(
        children: [
          Container(width: 3, height: 16,
              decoration: BoxDecoration(borderRadius: BorderRadius.circular(2), color: c)),
          const SizedBox(width: 10),
          Text(
            title.toUpperCase(),
            style: TextStyle(
              color: c,
              fontSize: 11,
              fontWeight: FontWeight.w700,
              letterSpacing: 3,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(child: Container(height: 1, color: c.withOpacity(0.12))),
        ],
      ),
    );
  }
}
