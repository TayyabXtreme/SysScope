import psutil
import platform
from datetime import datetime


def get_cpu_percent():
    return psutil.cpu_percent(interval=0)


def get_cpu_count():
    return psutil.cpu_count(logical=True)


def get_cpu_freq():
    freq = psutil.cpu_freq()
    if freq:
        return freq.current
    return 0.0


def get_ram_info():
    mem = psutil.virtual_memory()
    return {
        "percent": mem.percent,
        "used_gb": mem.used / (1024 ** 3),
        "total_gb": mem.total / (1024 ** 3),
        "available_gb": mem.available / (1024 ** 3),
    }


def get_disk_info():
    partitions = psutil.disk_partitions()
    disks = []
    for p in partitions:
        try:
            usage = psutil.disk_usage(p.mountpoint)
            disks.append({
                "device": p.device,
                "mountpoint": p.mountpoint,
                "percent": usage.percent,
                "used_gb": usage.used / (1024 ** 3),
                "total_gb": usage.total / (1024 ** 3),
                "free_gb": usage.free / (1024 ** 3),
            })
        except PermissionError:
            continue
    return disks


def get_network_info():
    net = psutil.net_io_counters()
    return {
        "bytes_sent_mb": net.bytes_sent / (1024 ** 2),
        "bytes_recv_mb": net.bytes_recv / (1024 ** 2),
    }


def get_boot_time():
    return datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")


def get_system_summary():
    return {
        "platform": platform.system(),
        "platform_release": platform.release(),
        "platform_version": platform.version(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "hostname": platform.node(),
    }


def get_processes(sort_by="cpu", search_query=""):
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
        try:
            info = proc.info
            if search_query and search_query.lower() not in info['name'].lower():
                continue
            processes.append({
                "pid": info['pid'],
                "name": info['name'] or "Unknown",
                "cpu_percent": info['cpu_percent'] or 0.0,
                "memory_percent": round(info['memory_percent'] or 0.0, 1),
                "status": info['status'] or "unknown",
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    if sort_by == "cpu":
        processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
    elif sort_by == "memory":
        processes.sort(key=lambda x: x['memory_percent'], reverse=True)
    elif sort_by == "name":
        processes.sort(key=lambda x: x['name'].lower())
    elif sort_by == "pid":
        processes.sort(key=lambda x: x['pid'])

    return processes


def kill_process(pid):
    try:
        proc = psutil.Process(pid)
        proc.terminate()
        return True, f"Process {pid} terminated."
    except psutil.NoSuchProcess:
        return False, f"Process {pid} not found."
    except psutil.AccessDenied:
        return False, f"Access denied to kill process {pid}."
    except Exception as e:
        return False, str(e)
