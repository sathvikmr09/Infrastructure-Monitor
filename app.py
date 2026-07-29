from flask import Flask, render_template, jsonify
import psutil
import socket
import platform
from datetime import datetime

app = Flask(__name__)


# ----------------------------------------
# Helper Function
# ----------------------------------------

def get_status(value):

    if value < 50:
        return "Healthy ✅"

    elif value < 80:
        return "Warning ⚠️"

    else:
        return "Critical 🔴"


# ----------------------------------------
# Home Page
# ----------------------------------------

@app.route("/")
def home():

    # ------------------------
    # Server Information
    # ------------------------

    hostname = socket.gethostname()

    try:
        ip_address = socket.gethostbyname(hostname)
    except:
        ip_address = "Unavailable"

    operating_system = (
        platform.system()
        + " "
        + platform.release()
    )

    # ------------------------
    # CPU
    # ------------------------

    cpu_usage = psutil.cpu_percent(interval=1)

    cpu_status = get_status(cpu_usage)

    # ------------------------
    # Memory
    # ------------------------

    memory = psutil.virtual_memory()

    memory_usage = memory.percent

    total_memory = round(
        memory.total / (1024 ** 3),
        2
    )

    available_memory = round(
        memory.available / (1024 ** 3),
        2
    )

    memory_status = get_status(memory_usage)

    # ------------------------
    # Disk
    # ------------------------

    disk = psutil.disk_usage("/")

    disk_usage = disk.percent

    total_disk = round(
        disk.total / (1024 ** 3),
        2
    )

    free_disk = round(
        disk.free / (1024 ** 3),
        2
    )

    disk_status = get_status(disk_usage)

    # ------------------------
    # Network
    # ------------------------

    network = psutil.net_io_counters()

    bytes_sent = round(
        network.bytes_sent / (1024 ** 2),
        2
    )

    bytes_received = round(
        network.bytes_recv / (1024 ** 2),
        2
    )

    # ------------------------
    # Uptime
    # ------------------------

    boot_time = datetime.fromtimestamp(
        psutil.boot_time()
    )

    uptime = datetime.now() - boot_time

    # ------------------------
    # Running Processes
    # ------------------------

    process_list = []

    for process in psutil.process_iter(
        ['pid', 'name', 'cpu_percent']
    ):

        try:

            process_list.append({

                "pid": process.info["pid"],

                "name": process.info["name"],

                "cpu": process.info["cpu_percent"]

            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            pass

    process_list = sorted(

        process_list,

        key=lambda x: x["cpu"],

        reverse=True

    )[:10]

    return render_template(

        "index.html",

        hostname=hostname,

        ip_address=ip_address,

        operating_system=operating_system,

        cpu_usage=cpu_usage,

        cpu_status=cpu_status,

        memory_usage=memory_usage,

        total_memory=total_memory,

        available_memory=available_memory,

        memory_status=memory_status,

        disk_usage=disk_usage,

        total_disk=total_disk,

        free_disk=free_disk,

        disk_status=disk_status,

        bytes_sent=bytes_sent,

        bytes_received=bytes_received,

        uptime=str(uptime).split(".")[0],

        processes=process_list
    )
# ----------------------------------------
# Live Metrics API
# ----------------------------------------

@app.route("/metrics")
def metrics():

    cpu = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory().percent

    disk = psutil.disk_usage("/").percent

    network = psutil.net_io_counters()

    sent = round(
        network.bytes_sent / (1024 ** 2),
        2
    )

    received = round(
        network.bytes_recv / (1024 ** 2),
        2
    )

    return jsonify({

        "cpu": cpu,

        "memory": memory,

        "disk": disk,

        "sent": sent,

        "received": received

    })


# ----------------------------------------
# Run Flask App
# ----------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )