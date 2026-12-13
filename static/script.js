
// AquaMonitor JavaScript

console.log("AquaMonitor JavaScript connected successfully!");


// ======================================
// 1. REPORTS - CONSUMPTION CHART
// ======================================

const reportCanvas = document.getElementById("reportChart");

if (reportCanvas) {

    const daily = Number(reportCanvas.dataset.daily);
    const monthly = Number(reportCanvas.dataset.monthly);
    const average = Number(reportCanvas.dataset.average);

    new Chart(reportCanvas, {
        type: "bar",

        data: {
            labels: [
                "Daily Consumption",
                "Monthly Consumption",
                "Average Consumption"
            ],

            datasets: [{
                label: "Water Consumption (Litres)",

                data: [daily, monthly, average],

                backgroundColor: [
                    "#3498db",
                    "#2ecc71",
                    "#f39c12"
                ],

                borderWidth: 1
            }]
        },

        options: {
            responsive: true,

            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: "Water Consumption (Litres)"
                    }
                }
            }
        }
    });
}


// ======================================
// 2. DASHBOARD - CONSUMPTION CHART
// ======================================

const dashboardCanvas = document.getElementById("consumptionChart");

if (dashboardCanvas) {

    new Chart(dashboardCanvas, {
        type: "bar",

        data: {
            labels: [
                "Buildings",
                "Units",
                "Meters",
                "Leak Alerts",
                "Open Tickets"
            ],

            datasets: [{
                label: "Dashboard Statistics",

                data: [
                    Number(document.getElementById("totalBuildings").textContent),
                    Number(document.getElementById("totalUnits").textContent),
                    Number(document.getElementById("totalMeters").textContent),
                    Number(document.getElementById("totalAlerts").textContent),
                    Number(document.getElementById("totalTickets").textContent)
                ],

                backgroundColor: [
                    "#3498db",
                    "#2ecc71",
                    "#f39c12",
                    "#e74c3c",
                    "#9b59b6"
                ],

                borderWidth: 1
            }]
        },

        options: {
            responsive: true,

            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}


// ======================================
// 3. PRINT REPORT
// ======================================

const printButton = document.getElementById("printReport");

if (printButton) {

    printButton.addEventListener("click", function () {
        window.print();
    });
}
