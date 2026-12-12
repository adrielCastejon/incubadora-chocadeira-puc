"""Pinos e tempos. Padrão do esquemático; o .env troca sem regravar lógica."""

from infrastructure.env import get, getint

GPIO_I2C_SDA = getint("GPIO_I2C_SDA", 26)
GPIO_I2C_SCL = getint("GPIO_I2C_SCL", 27)
SHT_ADDR = getint("SHT_ADDR", 0x44)

GPIO_LAMP = getint("GPIO_LAMP", 2)
# Canal 2: as 2 ventoinhas de ar livre no mesmo relé.
GPIO_FAN_AIR = getint("GPIO_FAN_AIR", 3)
GPIO_FAN_HUM = getint("GPIO_FAN_HUM", 4)
GPIO_PAD = getint("GPIO_PAD", 5)
GPIO_SERVO = getint("GPIO_SERVO", 22)
RELAY_ACTIVE_LOW = getint("RELAY_ACTIVE_LOW", 1)
# Botoeira até o GND. -1 desliga o botão. Em teste ela gira o servo (FEAT-PAUSA comentada no main).
GPIO_BUTTON = getint("GPIO_BUTTON", 28)

SERVO_MIN_US = getint("SERVO_MIN_US", 500)
SERVO_MAX_US = getint("SERVO_MAX_US", 2400)
SERVO_MOVE_MS = getint("SERVO_MOVE_MS", 1000)

LOOP_MS = getint("LOOP_MS", 5000)
STARTUP_STEP_MS = getint("STARTUP_STEP_MS", 400)
GPIO_STAGGER_MS = getint("GPIO_STAGGER_MS", 100)
AIR_RESET_S = getint("AIR_RESET_S", 10)
AIR_RESET_GAP_S = getint("AIR_RESET_GAP_S", 300)

BUFFER_PATH = get("BUFFER_PATH", "buffer.jsonl")
BUFFER_MAX_BYTES = getint("BUFFER_MAX_BYTES", 262144)
BUFFER_BATCH = getint("BUFFER_BATCH", 8)
LOG_EVERY_S = getint("LOG_EVERY_S", 5)

# Rede do celular. WIFI_SERVER vazio: o Pico acha o computador pelo anúncio UDP.
WIFI_SSID = get("WIFI_SSID", "")
WIFI_PASSWORD = get("WIFI_PASSWORD", "")
WIFI_SERVER = get("WIFI_SERVER", "")
WIFI_PORT = getint("WIFI_PORT", 5000)
WIFI_DISCOVERY_PORT = getint("WIFI_DISCOVERY_PORT", 37020)
