# System Monitor

Real-time system resource monitoring.

## Features

- 📊 CPU, Memory, Disk, Network
- 🌡️ Temperature monitoring (where available)
- 📈 Historical graphs (text-based)
- 🔔 Alert thresholds
- 📉 Export to JSON/CSV

## Usage

```bash
# Quick overview
sysmon

# Continuous monitoring
sysmon --interval 5

# Show specific metrics
sysmon --cpu-only
sysmon --mem-only

# With alerts
sysmon --alert-cpu 90 --alert-mem 95

# Export data
sysmon --export system_stats.json
```

## Install

```bash
pip install system-monitor
```

## Options

| Option | Description |
|--------|-------------|
| `--interval` | Update interval in seconds |
| `--cpu-only` | Show CPU only |
| `--mem-only` | Show memory only |
| `--disk-only` | Show disk only |
| `--export` | Export to file |
| `--alert-cpu` | CPU alert threshold (%) |
| `--alert-mem` | Memory alert threshold (%) |

## License

MIT
