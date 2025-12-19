"""Default configuration values."""

DEFAULT_CONFIG: dict = {
    "serial": {
        "port": "/dev/ttyUSB0",
        "baudrate": 9600,
    },
    "defaults": {
        "step_voltage": 50.0,
        "min_soak_time_per_step": 300.0,
        "max_soak_time_per_step": 1800.0,
        "final_hold_time": 3600.0,
        "global_timeout": 7200.0,
        "psu_current_limit": 0.001,
    },
    "leakage_profiles": {
        "normal": {
            "160": 0.001,
            "250": 0.0008,
            "350": 0.0006,
            "450": 0.0005,
        }
    },
}
