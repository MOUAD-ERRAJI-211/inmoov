import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/robot_service.dart';
import '../widgets/connection_status_bar.dart';
import 'eyes_screen.dart';
import 'head_screen.dart';
import 'jaw_screen.dart';
import 'expressions_screen.dart';
import 'wheels_screen.dart';
import 'settings_screen.dart';
import 'dashboard_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> with TickerProviderStateMixin {
  int _currentIndex = 0;
  late AnimationController _glowController;

  final List<_NavItem> _navItems = [
    _NavItem(icon: Icons.dashboard_rounded, label: 'Dashboard'),
    _NavItem(icon: Icons.remove_red_eye_rounded, label: 'Eyes'),
    _NavItem(icon: Icons.face_rounded, label: 'Head'),
    _NavItem(icon: Icons.record_voice_over_rounded, label: 'Jaw'),
    _NavItem(icon: Icons.theater_comedy_rounded, label: 'Expressions'),
    _NavItem(icon: Icons.directions_car_rounded, label: 'Wheels'),
  ];

  final List<Widget> _screens = [
    const DashboardScreen(),
    const EyesScreen(),
    const HeadScreen(),
    const JawScreen(),
    const ExpressionsScreen(),
    const WheelsScreen(),
  ];

  @override
  void initState() {
    super.initState();
    _glowController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 2),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _glowController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF080C14),
      appBar: _buildAppBar(),
      body: Column(
        children: [
          const ConnectionStatusBar(),
          Expanded(
            child: AnimatedSwitcher(
              duration: const Duration(milliseconds: 300),
              transitionBuilder: (child, anim) => FadeTransition(
                opacity: anim,
                child: SlideTransition(
                  position: Tween<Offset>(
                    begin: const Offset(0, 0.03),
                    end: Offset.zero,
                  ).animate(anim),
                  child: child,
                ),
              ),
              child: KeyedSubtree(
                key: ValueKey(_currentIndex),
                child: _screens[_currentIndex],
              ),
            ),
          ),
        ],
      ),
      bottomNavigationBar: _buildBottomNav(),
    );
  }

  PreferredSizeWidget _buildAppBar() {
    return AppBar(
      backgroundColor: const Color(0xFF080C14),
      elevation: 0,
      centerTitle: false,
      title: Row(
        children: [
          AnimatedBuilder(
            animation: _glowController,
            builder: (context, _) {
              return Container(
                width: 10,
                height: 10,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: const Color(0xFF00E5FF),
                  boxShadow: [
                    BoxShadow(
                      color: const Color(0xFF00E5FF).withOpacity(
                        0.4 + _glowController.value * 0.6,
                      ),
                      blurRadius: 8 + _glowController.value * 8,
                      spreadRadius: 1 + _glowController.value * 2,
                    ),
                  ],
                ),
              );
            },
          ),
          const SizedBox(width: 10),
          Text(
            'INMOOV',
            style: Theme.of(context).textTheme.displayMedium?.copyWith(
              fontSize: 22,
              letterSpacing: 6,
              color: Colors.white,
            ),
          ),
          const SizedBox(width: 4),
          Text(
            'CTRL',
            style: Theme.of(context).textTheme.displayMedium?.copyWith(
              fontSize: 22,
              letterSpacing: 6,
              color: const Color(0xFF00E5FF),
            ),
          ),
        ],
      ),
      actions: [
        IconButton(
          icon: const Icon(Icons.settings_rounded, color: Color(0xFF00E5FF)),
          onPressed: () {
            Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => const SettingsScreen()),
            );
          },
        ),
        IconButton(
          icon: const Icon(Icons.home_rounded, color: Color(0xFF00E5FF)),
          onPressed: () {
            context.read<RobotService>().homeAll();
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(
                content: Text('Homing all servos...'),
                backgroundColor: Color(0xFF0D1421),
                duration: Duration(seconds: 2),
              ),
            );
          },
          tooltip: 'Home All',
        ),
        const SizedBox(width: 4),
      ],
    );
  }

  Widget _buildBottomNav() {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xFF0D1421),
        border: Border(
          top: BorderSide(
            color: const Color(0xFF00E5FF).withOpacity(0.15),
            width: 1,
          ),
        ),
      ),
      child: SafeArea(
        child: SizedBox(
          height: 64,
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: List.generate(_navItems.length, (i) {
              final isActive = i == _currentIndex;
              return GestureDetector(
                onTap: () => setState(() => _currentIndex = i),
                behavior: HitTestBehavior.opaque,
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 200),
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(12),
                    color: isActive
                        ? const Color(0xFF00E5FF).withOpacity(0.1)
                        : Colors.transparent,
                  ),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        _navItems[i].icon,
                        color: isActive
                            ? const Color(0xFF00E5FF)
                            : Colors.white.withOpacity(0.3),
                        size: 22,
                      ),
                      const SizedBox(height: 2),
                      Text(
                        _navItems[i].label,
                        style: TextStyle(
                          fontSize: 9,
                          fontWeight: FontWeight.w600,
                          letterSpacing: 0.5,
                          color: isActive
                              ? const Color(0xFF00E5FF)
                              : Colors.white.withOpacity(0.3),
                        ),
                      ),
                    ],
                  ),
                ),
              );
            }),
          ),
        ),
      ),
    );
  }
}

class _NavItem {
  final IconData icon;
  final String label;
  const _NavItem({required this.icon, required this.label});
}
