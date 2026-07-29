// =========================================
// Infrastructure Monitoring Dashboard
// script.js
// =========================================

// ------------------------------
// Search Running Processes
// ------------------------------

const searchInput = document.getElementById("searchInput");

if (searchInput) {

    searchInput.addEventListener("keyup", function () {

        const filter = this.value.toLowerCase();

        const rows = document.querySelectorAll("tbody tr");

        rows.forEach(function (row) {

            const text = row.innerText.toLowerCase();

            if (text.includes(filter)) {
                row.style.display = "";
            } else {
                row.style.display = "none";
            }

        });

    });

}


// ------------------------------
// Live Dashboard Update
// ------------------------------

async function updateDashboard() {

    try {

        const response = await fetch("/metrics");

        if (!response.ok) {
            throw new Error("Unable to fetch metrics");
        }

        const data = await response.json();

        // CPU
        document.getElementById("cpu").innerHTML =
            data.cpu + "%";

        // Memory
        document.getElementById("memory").innerHTML =
            data.memory + "%";

        // Disk
        document.getElementById("disk").innerHTML =
            data.disk + "%";

        // Network
        document.getElementById("sent").innerHTML =
            data.sent + " MB";

        document.getElementById("received").innerHTML =
            data.received + " MB";

        // Update Progress Bars

        const progressBars = document.querySelectorAll(".progress-bar");

        if (progressBars.length >= 3) {

            progressBars[0].style.width = data.cpu + "%";
            progressBars[0].innerHTML = data.cpu + "%";

            progressBars[1].style.width = data.memory + "%";
            progressBars[1].innerHTML = data.memory + "%";

            progressBars[2].style.width = data.disk + "%";
            progressBars[2].innerHTML = data.disk + "%";

        }

        // Update Chart

        if (typeof systemChart !== "undefined") {

            systemChart.data.datasets[0].data = [

                data.cpu,
                data.memory,
                data.disk

            ];

            systemChart.update();

        }

    }

    catch (error) {

        console.error("Dashboard Update Error:", error);

    }

}


// ------------------------------
// Refresh Every 5 Seconds
// ------------------------------

updateDashboard();

setInterval(updateDashboard, 5000);