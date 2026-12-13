
// AquaMonitor JavaScript

console.log("AquaMonitor JavaScript connected successfully!");

// Reports - Consumption Chart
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

                data: [
                    daily,
                    monthly,
                    average
                ],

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
// Print Report
const printButton = document.getElementById("printReport");

if (printButton) {
    printButton.addEventListener("click", function () {
        window.print();
    });
}
