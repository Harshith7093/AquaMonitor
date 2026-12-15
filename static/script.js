

console.log("AquaMonitor JavaScript connected successfully!");


let reportChart = null;
let dashboardChart = null;




const themeToggle = document.getElementById("themeToggle");
const savedTheme = localStorage.getItem("aquaTheme");

if (savedTheme === "dark") {
    document.body.classList.add("dark-theme");
}

function updateThemeButton() {
    if (themeToggle) {
        if (document.body.classList.contains("dark-theme")) {
            themeToggle.textContent = "☀️ Light Mode";
        } else {
            themeToggle.textContent = "🌙 Dark Mode";
        }
    }
}

updateThemeButton();

if (themeToggle) {
    themeToggle.addEventListener("click", function () {

        document.body.classList.toggle("dark-theme");

        if (document.body.classList.contains("dark-theme")) {
            localStorage.setItem("aquaTheme", "dark");
        } else {
            localStorage.setItem("aquaTheme", "light");
        }

        updateThemeButton();
        updateChartTheme();
    });
}




function updateChartTheme() {

    const isDark = document.body.classList.contains("dark-theme");

    const textColor = isDark ? "#e2e8f0" : "#334155";
    const gridColor = isDark ? "#475569" : "#e2e8f0";

    const charts = [reportChart, dashboardChart];

    charts.forEach(function (chart) {

        if (chart) {

            chart.options.plugins.legend.labels.color = textColor;

            chart.options.scales.x = {
                ...chart.options.scales.x,
                ticks: {
                    ...chart.options.scales.x?.ticks,
                    color: textColor
                },
                grid: {
                    ...chart.options.scales.x?.grid,
                    color: gridColor
                }
            };

            chart.options.scales.y = {
                ...chart.options.scales.y,
                ticks: {
                    ...chart.options.scales.y?.ticks,
                    color: textColor
                },
                grid: {
                    ...chart.options.scales.y?.grid,
                    color: gridColor
                },
                title: {
                    ...chart.options.scales.y?.title,
                    color: textColor
                }
            };

            chart.update();
        }
    });
}




const reportCanvas = document.getElementById("reportChart");

if (reportCanvas) {

    const daily = Number(reportCanvas.dataset.daily);
    const monthly = Number(reportCanvas.dataset.monthly);
    const average = Number(reportCanvas.dataset.average);

    reportChart = new Chart(reportCanvas, {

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
                backgroundColor: ["#3498db", "#2ecc71", "#f39c12"],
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




const dashboardCanvas = document.getElementById("consumptionChart");

if (dashboardCanvas) {

    dashboardChart = new Chart(dashboardCanvas, {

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




const navLinks = document.querySelectorAll(".sidebar-nav .nav-link");

const sections = document.querySelectorAll("main section[id]");


function setActiveLink(sectionId) {

    navLinks.forEach(function (link) {

        link.classList.remove("active");

        if (link.getAttribute("href") === "#" + sectionId) {
            link.classList.add("active");
        }
    });
}



navLinks.forEach(function (link) {

    link.addEventListener("click", function () {

        const sectionId = link.getAttribute("href").substring(1);

        setActiveLink(sectionId);
    });
});



const sectionObserver = new IntersectionObserver(

    function (entries) {

        entries.forEach(function (entry) {

            if (entry.isIntersecting) {
                setActiveLink(entry.target.id);
            }

        });

    },

    {
        root: null,
        rootMargin: "-20% 0px -65% 0px",
        threshold: 0
    }

);

sections.forEach(function (section) {
    sectionObserver.observe(section);
});



const currentSection = window.location.hash.substring(1);

if (currentSection && document.getElementById(currentSection)) {
    setActiveLink(currentSection);
} else {
    setActiveLink("dashboard");
}




updateChartTheme();




const printButton = document.getElementById("printReport");

if (printButton) {

    printButton.addEventListener("click", function () {
        window.print();
    });
}


const communitySelect = document.getElementById("community");
const buildingSelect = document.getElementById("building");
const unitSelect = document.getElementById("unit");

if (communitySelect && buildingSelect && unitSelect) {

    communitySelect.addEventListener("change", async function () {
        const communityId = this.value;

        buildingSelect.innerHTML = '<option value="">Select Building</option>';
        unitSelect.innerHTML = '<option value="">Select Flat</option>';

        buildingSelect.disabled = true;
        unitSelect.disabled = true;

        if (!communityId) return;

        const response = await fetch(`/get-buildings/${communityId}`);
        const buildings = await response.json();

        buildings.forEach(function (building) {
            const option = document.createElement("option");
            option.value = building.building_id;
            option.textContent = building.building_name;
            buildingSelect.appendChild(option);
        });

        buildingSelect.disabled = false;
    });

    buildingSelect.addEventListener("change", async function () {
        const buildingId = this.value;

        unitSelect.innerHTML = '<option value="">Select Flat</option>';
        unitSelect.disabled = true;

        if (!buildingId) return;

        const response = await fetch(`/get-units/${buildingId}`);
        const units = await response.json();

        units.forEach(function (unit) {
            const option = document.createElement("option");
            option.value = unit.unit_id;
            option.textContent = unit.unit_number;
            unitSelect.appendChild(option);
        });

        unitSelect.disabled = false;
    });
}