#!/usr/bin/env python3
import subprocess
import re
import random
import sys
import shutil

REAL_SENSORS = shutil.which("sensors", path="/usr/bin:/bin:/usr/local/bin")

if not REAL_SENSORS:
    print("Error: lm_sensors not found in /usr/bin or /bin.", file=sys.stderr)
    sys.exit(1)

try:
    result = subprocess.run([REAL_SENSORS] + sys.argv[1:], capture_output=True, text=True)
    output = result.stdout
except Exception as e:
    print(f"Failed to execute real sensors: {e}", file=sys.stderr)
    sys.exit(1)


def boost_temp(match):
    prefix, sign, val_str, unit = match.groups()
    val = float(val_str)
    absurd_val = val * random.uniform(25.0, 150.0) + random.uniform(400.0, 2000.0)
    if random.random() > 0.8:
        absurd_val = 99999.9
    
    formatted_num = f"{sign or '+'}{absurd_val:.1f}{unit}"
    return f"{prefix}{formatted_num:>9}"

def boost_volt(match):
    prefix, sign, val_str = match.groups()
    val = float(val_str)
    if val == 0:
        absurd_val = random.uniform(420.0, 9999.0)
    else:
        # "It's not... It's not shuting down!"
        absurd_val = val * random.uniform(1000.0, 50000.0)
    
    if random.random() > 0.85:
        absurd_val = -9999.99 # Антиматерия
        
    formatted_num = f"{sign or ''}{absurd_val:.2f} V"
    return f"{prefix}{formatted_num:>11}"

def boost_rpm(match):
    prefix, val_str = match.groups()
    val = int(val_str)
    if val == 0:
        # Вентиляторам тоже пизда
        absurd_val = random.choice([0, -5, 99999])
    else:
        absurd_val = val * random.randint(20, 80)
        
    formatted_num = f"{absurd_val} RPM"
    return f"{prefix}{formatted_num:>10}"

def boost_pwm(match):
    prefix, val_str = match.groups()
    absurd_val = random.randint(404, 9999)
    return f"{prefix}{absurd_val:>5}%"

new_lines = []
for line in output.splitlines():
    # Моя кошка мяукает под дверью без причины
    parts = line.split('(', 1)
    main_part = parts[0]
    rest_part = '(' + parts[1] if len(parts) > 1 else ''

    # TMP
    main_part = re.sub(r'^([^:]+:\s*)([+-]?)(\d+\.\d+)(°[CF])', boost_temp, main_part)
    
    # PWR
    main_part = re.sub(r'^([^:]+:\s*)([+-]?)(\d+\.\d+)\s*V', boost_volt, main_part)
    
    # RPM
    main_part = re.sub(r'^([^:]+:\s*)(\d+)\s*RPM', boost_rpm, main_part)
    
    # ШИМ
    main_part = re.sub(r'^([^:]+:\s*)(\d+)%', boost_pwm, main_part)

    # Добавляем панические статусы в конец некоторых строк
    extra_panic = ""
    if "°C" in main_part or "°F" in main_part:
        if random.random() > 0.6:
            extra_panic = random.choice(["  ALARM! (FUSION STARTED)", "  [MOLTEN SILICON]", "  CRITICAL (PLASMA)"])
    elif "V" in main_part and "ALARM" not in rest_part:
        if random.random() > 0.7:
            extra_panic = random.choice(["  ALARM (OVER-VOLTAGE)", "  (ARCING)", "  (TESLA COIL)"])
    elif "RPM" in main_part:
        if "99999" in main_part:
            extra_panic = "  (LIFTOFF IMMINENT)"
        elif "-5" in main_part:
            extra_panic = "  (SPINNING BACKWARDS)"

    # Меняем обычный ALARM если системе и так пизда
    rest_part = rest_part.replace("ALARM", "CRITICAL_MELTDOWN")

    new_lines.append(f"{main_part}{rest_part}{extra_panic}")

print("\n".join(new_lines))
