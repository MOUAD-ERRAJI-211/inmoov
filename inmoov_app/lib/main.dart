import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import 'services/robot_service.dart';
import 'screens/home_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
    DeviceOrientation.portraitDown,
  ]);
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.light,
    ),
  );
  runApp(
    ChangeNotifierProvider(
      create: (_) => RobotService(),
      child: const InMoovApp(),
    ),
  );
}

class InMoovApp extends StatelessWidget {
  const InMoovApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'InMoov Controller',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF080C14),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF00E5FF),
          secondary: Color(0xFF7C4DFF),
          surface: Color(0xFF0D1421),
          error: Color(0xFFFF1744),
        ),
        textTheme: GoogleFonts.rajdhaniTextTheme(
          ThemeData.dark().textTheme,
        ).copyWith(
          displayLarge: GoogleFonts.orbitron(
            color: Colors.white,
            fontWeight: FontWeight.w900,
          ),
          displayMedium: GoogleFonts.orbitron(
            color: Colors.white,
            fontWeight: FontWeight.w700,
          ),
          headlineMedium: GoogleFonts.orbitron(
            color: const Color(0xFF00E5FF),
            fontWeight: FontWeight.w600,
          ),
        ),
      ),
      home: const HomeScreen(),
    );
  }
}
