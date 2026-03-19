/*
  InMoov Wheels Controller
  ========================
  Arduino Uno + L293D Motor Driver Shield
  
  Motor A = Left  wheel  (pins 3, 4, 5)
  Motor B = Right wheel  (pins 6, 7, 9)
  
  Commands from PC relay (via Serial):
    W_FWD_<pwm>    — drive forward
    W_BWD_<pwm>    — drive backward
    W_LEFT_<pwm>   — pivot left
    W_RIGHT_<pwm>  — pivot right
    W_STOP_0       — stop all motors
    W_SPIN_<pwm>   — rotate 360° (left motor fwd, right motor bwd)
    
  pwm range: 0–255
*/

// ── Motor A (Left) ──
#define MA_IN1  4
#define MA_IN2  3
#define MA_ENA  5   // PWM

// ── Motor B (Right) ──
#define MB_IN3  7
#define MB_IN4  6
#define MB_ENB  9   // PWM

void setup() {
  Serial.begin(9600);
  pinMode(MA_IN1, OUTPUT);
  pinMode(MA_IN2, OUTPUT);
  pinMode(MA_ENA, OUTPUT);
  pinMode(MB_IN3, OUTPUT);
  pinMode(MB_IN4, OUTPUT);
  pinMode(MB_ENB, OUTPUT);
  stopAll();
  Serial.println(F("Wheels ready."));
}

// ── Motor helpers ──
void motorA(int dir, int pwm) {  // dir: 1=fwd, -1=bwd, 0=stop
  analogWrite(MA_ENA, abs(pwm));
  digitalWrite(MA_IN1, dir == 1 ? HIGH : LOW);
  digitalWrite(MA_IN2, dir == -1 ? HIGH : LOW);
}

void motorB(int dir, int pwm) {
  analogWrite(MB_ENB, abs(pwm));
  digitalWrite(MB_IN3, dir == 1 ? HIGH : LOW);
  digitalWrite(MB_IN4, dir == -1 ? HIGH : LOW);
}

void stopAll() {
  motorA(0, 0);
  motorB(0, 0);
  Serial.println(F("STOP"));
}

void loop() {
  if (!Serial.available()) return;

  String cmd = Serial.readStringUntil('\n');
  cmd.trim(); cmd.toUpperCase();

  if (!cmd.startsWith("W_")) {
    Serial.println(F("Unknown"));
    return;
  }

  // Parse: W_DIR_PWM
  int first  = cmd.indexOf('_');
  int second = cmd.indexOf('_', first + 1);
  if (first < 0 || second < 0) { Serial.println(F("Bad format")); return; }

  String dir  = cmd.substring(first + 1, second);
  int    pwm  = cmd.substring(second + 1).toInt();
  pwm = constrain(pwm, 0, 255);

  if      (dir == "FWD")   { motorA( 1, pwm); motorB( 1, pwm); Serial.println(F("FWD")); }
  else if (dir == "BWD")   { motorA(-1, pwm); motorB(-1, pwm); Serial.println(F("BWD")); }
  else if (dir == "LEFT")  { motorA(-1, pwm); motorB( 1, pwm); Serial.println(F("LEFT")); }
  else if (dir == "RIGHT") { motorA( 1, pwm); motorB(-1, pwm); Serial.println(F("RIGHT")); }
  else if (dir == "SPIN")  { motorA( 1, pwm); motorB(-1, pwm); Serial.println(F("SPIN")); }
  else if (dir == "STOP")  { stopAll(); }
  else                     { Serial.print(F("Unknown dir: ")); Serial.println(dir); }
}
