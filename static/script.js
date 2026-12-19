// ==========================================
// AI NSE Trading Terminal
// Live Version
// ==========================================

let selectedStock = "RELIANCE-EQ";

let watchlist = [];

// ==========================================
// Fetch Watchlist
// ==========================================

async function fetchWatchlist() {

    try {

        const response = await fetch("/stock-data/all");

        const result = await response.json();

        if (!result.status) {

            console.log("Failed to load watchlist");

            return;

        }

        watchlist = result.data;

        updateWatchlist();

    }

    catch (err) {

        console.error(err);

    }

}

// ==========================================
// Update Sidebar
// ==========================================

function updateWatchlist() {

    document.querySelectorAll(".stock-card").forEach(card => {

        const symbol = card.dataset.symbol;

        const stock = watchlist.find(s => s.symbol === symbol);

        if (!stock) return;

        const price = card.querySelector(".stock-price");

        if (price) {

            price.textContent = "₹" + stock.price.toFixed(2);

        }

        const decision = card.querySelector(".stock-decision");

        if (decision) {

            decision.textContent = stock.decision;

            decision.className = "stock-decision";

            if (stock.decision.includes("BUY")) {

                decision.classList.add("buy");

            }

            else if (stock.decision.includes("SELL")) {

                decision.classList.add("sell");

            }

            else {

                decision.classList.add("hold");

            }

        }

    });

}

// ==========================================
// Fetch Single Stock
// ==========================================

async function fetchStock(symbol) {

    try {

        const response = await fetch(

            "/stock-data/" + symbol

        );

        const result = await response.json();

        if (!result.status) {

            console.log("Stock not available");

            return;

        }

        loadDashboard(result.data);

    }

    catch (err) {

        console.error(err);

    }

}

// ==========================================
// Load Dashboard
// ==========================================

function loadDashboard(stock) {

    selectedStock = stock.symbol;

    document.getElementById(

        "selectedStock"

    ).textContent = stock.symbol;

    document.getElementById(

        "currentPrice"

    ).textContent =

        "₹" + stock.price.toFixed(2);

    document.getElementById(

        "decision"

    ).textContent = stock.decision;

    document.getElementById(

        "confidence"

    ).textContent =

        stock.confidence.toFixed(1) + "%";

    document.getElementById(

        "trend"

    ).textContent = stock.trend;

    document.getElementById(

        "entry"

    ).textContent =

        "₹" + stock.entry.toFixed(2);

    document.getElementById(

        "stoploss"

    ).textContent =

        "₹" + stock.stoploss.toFixed(2);

    document.getElementById(

        "target"

    ).textContent =

        "₹" + stock.target.toFixed(2);

    document.getElementById(

        "rr"

    ).textContent =

        stock.risk_reward.toFixed(2);

    document.getElementById(

        "quantity"

    ).textContent =

        stock.quantity;

        // -----------------------------
    // Indicators
    // -----------------------------

    document.getElementById("rsi").textContent =
        stock.indicators.RSI.toFixed(2);

    document.getElementById("macd").textContent =
        stock.indicators.MACD.toFixed(2);

    document.getElementById("vwap").textContent =
        stock.indicators.VWAP.toFixed(2);

    document.getElementById("adx").textContent =
        stock.indicators.ADX.toFixed(2);

    document.getElementById("atr").textContent =
        stock.indicators.ATR.toFixed(2);

    document.getElementById("mfi").textContent =
        stock.indicators.MFI.toFixed(2);

    document.getElementById("cmf").textContent =
        stock.indicators.CMF.toFixed(2);

    document.getElementById("rv").textContent =
        stock.indicators.Relative_Volume.toFixed(2);

    // -----------------------------
    // Reasons
    // -----------------------------

    const reasonList = document.getElementById("reasonList");

    reasonList.innerHTML = "";

    let reasons = [];

    if (Array.isArray(stock.reasons)) {

        reasons = stock.reasons;

    }

    else if (stock.reason) {

        if (stock.reason && stock.reason.trim() !== "") {

            reasons = stock.reason.split(",");

        } else {

            reasons = ["No AI reasoning available"];

        }

    }

    reasons.forEach(reason => {

        const li = document.createElement("li");

        li.textContent = "✓ " + reason.trim();

        reasonList.appendChild(li);

    });

    // -----------------------------
    // Highlight Active Stock
    // -----------------------------

    document.querySelectorAll(".stock-card").forEach(card => {

        card.classList.remove("active");

        if (card.dataset.symbol === stock.symbol) {

            card.classList.add("active");

        }

    });

}

// ==========================================
// Click Events
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    document.querySelectorAll(".stock-card").forEach(card => {

        card.addEventListener("click", function () {

            selectedStock = this.dataset.symbol;

            fetchStock(selectedStock);

        });

    });

});

// ==========================================
// Live Clock
// ==========================================

// function updateClock() {

//     const clock = document.getElementById("clock");

//     if (!clock) {
//         console.error("Clock element not found!");
//         return;
//     }

//     const now = new Date();

//     clock.textContent = now.toLocaleTimeString("en-IN", {
//         hour12: false
//     });

// }
// setInterval(updateClock, 1000);

// updateClock();

// ==========================================
// Auto Refresh
// ==========================================

async function refreshDashboard() {

    await fetchWatchlist();

    await fetchStock(selectedStock);

}

// Refresh every 30 seconds

setInterval(

    refreshDashboard,

    30000

);

// ==========================================
// Initial Load
// ==========================================

window.onload = async function () {

    await fetchWatchlist();

    await fetchStock(selectedStock);

};