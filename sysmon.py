# System Monitor

import json
import time
from datetime import datetime

import psutil
import typer
from rich import print
from rich.table import Table
from rich.panel import Panel

app = typer.Typer()


def get_size(bytes):
    """Format bytes to human-readable."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes < 1024:
            return f"{bytes:.1f}{unit}"
        bytes /= 1024
    return f"{bytes:.1f}PB"


@app.command()
def show(
    interval: int = typer.Option(1, "--interval", "-i", help="Update interval (seconds)"),
    cpu_only: bool = typer.Option(False, "--cpu", help="CPU only"),
    mem_only: bool = typer.Option(False, "--mem", help="Memory only"),
    disk_only: bool = typer.Option(False, "--disk", help="Disk only"),
    alert_cpu: int = typer.Option(90, "--alert-cpu", help="CPU alert threshold"),
    alert_mem: int = typer.Option(95, "--alert-mem", help="Memory alert threshold"),
    export: str = typer.Option(None, "--export", help="Export to JSON file"),
):
    """Monitor system resources."""
    stats = []
    
    try:
        while True:
            timestamp = datetime.now().isoformat()
            
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.5)
            cpu_freq = psutil.cpu_freq()
            cpu_info = {
                "percent": cpu_percent,
                "cores": psutil.cpu_count(),
                "freq_mhz": cpu_freq.current if cpu_freq else 0
            }
            
            # Memory
            mem = psutil.virtual_memory()
            mem_info = {
                "total": mem.total,
                "used": mem.used,
                "percent": mem.percent
            }
            
            # Disk
            disk = psutil.disk_usage("/")
            disk_info = {
                "total": disk.total,
                "used": disk.used,
                "percent": disk.percent
            }
            
            # Network
            net = psutil.net_io_counters()
            net_info = {
                "bytes_sent": net.bytes_sent,
                "bytes_recv": net.bytes_recv
            }
            
            # Collect stats
            snapshot = {
                "timestamp": timestamp,
                "cpu": cpu_info,
                "memory": mem_info,
                "disk": disk_info,
                "network": net_info
            }
            stats.append(snapshot)
            
            # Export
            if export:
                with open(export, "w") as f:
                    json.dump(stats[-1000:], f, indent=2)
            
            # Display
            if cpu_only:
                _show_cpu(cpu_info, alert_cpu)
            elif mem_only:
                _show_memory(mem_info, alert_mem)
            elif disk_only:
                _show_disk(disk_info)
            else:
                _show_all(cpu_info, mem_info, disk_info, net_info, alert_cpu, alert_mem)
            
    except KeyboardInterrupt:
        print("\n[yellow]Stopped[/]")


def _show_cpu(cpu, threshold):
    """Display CPU info."""
    color = "red" if cpu["percent"] > threshold else "green"
    bar = "█" * int(cpu["percent"] / 5) + "░" * (20 - int(cpu["percent"] / 5))
    
    print(Panel(
        f"[bold]CPU Usage[/]\n\n"
        f"[{color}]{bar}[/] {cpu['percent']}%\n\n"
        f"Cores: {cpu['cores']}\n"
        f"Frequency: {cpu['freq_mhz']:.0f} MHz",
        title="🖥️ System Monitor"
    ))


def _show_memory(mem, threshold):
    """Display memory info."""
    color = "red" if mem["percent"] > threshold else "green"
    bar = "█" * int(mem["percent"] / 5) + "░" * (20 - int(mem["percent"] / 5))
    used = get_size(mem["used"])
    total = get_size(mem["total"])
    
    print(Panel(
        f"[bold]Memory Usage[/]\n\n"
        f"[{color}]{bar}[/] {mem['percent']}%\n\n"
        f"{used} / {total}",
        title="💾 System Monitor"
    ))


def _show_disk(disk):
    """Display disk info."""
    percent = (disk["used"] / disk["total"]) * 100
    bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
    used = get_size(disk["used"])
    total = get_size(disk["total"])
    
    print(Panel(
        f"[bold]Disk Usage[/]\n\n"
        f"[green]{bar}[/] {percent:.1f}%\n\n"
        f"{used} / {total}",
        title="💿 System Monitor"
    ))


def _show_all(cpu, mem, disk, net, cpu_threshold, mem_threshold):
    """Display all stats."""
    cpu_color = "red" if cpu["percent"] > cpu_threshold else "green"
    mem_color = "red" if mem["percent"] > mem_threshold else "green"
    
    cpu_bar = "█" * int(cpu["percent"] / 5) + "░" * (20 - int(cpu["percent"] / 5))
    mem_bar = "█" * int(mem["percent"] / 5) + "░" * (20 - int(mem["percent"] / 5))
    disk_percent = (disk["used"] / disk["total"]) * 100
    disk_bar = "█" * int(disk_percent / 5) + "░" * (20 - int(disk_percent / 5))
    
    table = Table(title="🖥️ System Monitor")
    table.add_column("Resource", style="cyan")
    table.add_column("Usage", style="green")
    table.add_column("Details", style="dim")
    
    table.add_row(
        "CPU",
        f"[{cpu_color}]{cpu_bar}[/] {cpu['percent']}%",
        f"{cpu['cores']} cores @ {cpu['freq_mhz']:.0f} MHz"
    )
    table.add_row(
        "Memory",
        f"[{mem_color}]{mem_bar}[/] {mem['percent']}%",
        f"{get_size(mem['used'])} / {get_size(mem['total'])}"
    )
    table.add_row(
        "Disk",
        f"[green]{disk_bar}[/] {disk_percent:.1f}%",
        f"{get_size(disk['used'])} / {get_size(disk['total'])}"
    )
    table.add_row(
        "Network",
        f"⬆ {get_size(net['bytes_sent'])}",
        f"⬇ {get_size(net['bytes_recv'])}"
    )
    
    print(table)


if __name__ == "__main__":
    app()
