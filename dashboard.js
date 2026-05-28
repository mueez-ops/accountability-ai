const API_TOKEN = localStorage.getItem('api_token') || "";
const API_URL = "http://localhost:8000";

async function loadDecisions() {
    try {
        const response = await fetch(`${API_URL}/decisions`, {
            headers: { "api-token": API_TOKEN }
        });

        const decisions = await response.json();

        // Update stat cards
        const violations = decisions.filter(d => d.violation === "YES");
        const clean = decisions.filter(d => d.violation === "NO");

        document.getElementById("total-count").textContent = decisions.length;
        document.getElementById("violation-count").textContent = violations.length;
        document.getElementById("clean-count").textContent = clean.length;

        // Build table rows
        const tbody = document.getElementById("decisions-table");
        tbody.innerHTML = "";

        decisions.forEach(decision => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${decision.id}</td>
                <td>${decision.agent_name}</td>
                <td>${decision.action}</td>
                <td>$${decision.amount}</td>
                <td>$${decision.limit}</td>
                <td>
                    <span class="${decision.violation === 'YES' ? 'violation-yes' : 'violation-no'}">
                        ${decision.violation === 'YES' ? 'VIOLATION' : 'CLEAN'}
                    </span>
                </td>
                <td>${decision.timestamp}</td>
            `;
            tbody.appendChild(row);
        });

    } catch (error) {
        document.getElementById("decisions-table").innerHTML = `
            <tr><td colspan="7" class="loading">
                Error loading data. Make sure api.py is running.
            </td></tr>
        `;
    }
}

// Load when page opens
loadDecisions();

// Auto refresh every 10 seconds
setInterval(loadDecisions, 10000);