let expenseChart = null;

document.addEventListener("DOMContentLoaded", () => {
    fetchDashboardData();

    const btnRefresh = document.querySelector("#btn-refresh");
    if (btnRefresh) {
        btnRefresh.addEventListener("click", fetchDashboardData);
    }

    const txForm = document.querySelector("#transaction-form");
    if (txForm) {
        txForm.addEventListener("submit", handleAddTransaction);
    }

    const catForm = document.querySelector("#category-form");
    if (catForm) {
        catForm.addEventListener("submit", handleAddCategory);
    }
});

function getCsrfToken() {
    const input = document.querySelector('#csrf-form [name="csrfmiddlewaretoken"]');
    return input ? input.value : "";
}

function showAlert(message, type = "danger") {
    const placeholder = document.querySelector("#alert-placeholder");
    if (!placeholder) return;
    placeholder.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show py-2 small" role="alert">
            ${escapeHtml(message)}
            <button type="button" class="btn-close py-2" data-bs-dismiss="alert"></button>
        </div>
    `;
}

function escapeHtml(str) {
    if (!str) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function formatCurrency(num) {
    return "$" + Number(num || 0).toLocaleString("en-US", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

function fetchDashboardData() {
    const month = document.querySelector("#filter-month").value;
    const year = document.querySelector("#filter-year").value;

    fetch(`/api/summary/?month=${encodeURIComponent(month)}&year=${encodeURIComponent(year)}`)
        .then(response => {
            if (!response.ok) throw new Error("Could not load summary data.");
            return response.json();
        })
        .then(data => {
            updateKpiCards(data);
            renderBudgetBars(data.categories);
            renderDoughnutChart(data.categories);
            renderTransactionTable(data.recent_transactions);
        })
        .catch(err => {
            showAlert(err.message, "danger");
        });
}

function updateKpiCards(data) {
    document.querySelector("#kpi-income").textContent = formatCurrency(data.total_income);
    document.querySelector("#kpi-expense").textContent = formatCurrency(data.total_expense);

    const savingsEl = document.querySelector("#kpi-savings");
    savingsEl.textContent = formatCurrency(data.net_savings);
    if (data.net_savings >= 0) {
        savingsEl.className = "h3 fw-bold text-success mt-2 mb-0";
    } else {
        savingsEl.className = "h3 fw-bold text-danger mt-2 mb-0";
    }
}

function renderBudgetBars(categories) {
    const container = document.querySelector("#budget-progress-container");
    container.innerHTML = "";

    const budgeted = categories.filter(c => c.budget > 0);
    if (budgeted.length === 0) {
        container.innerHTML = '<p class="text-muted small mb-0">No monthly budgets configured yet.</p>';
        return;
    }

    budgeted.forEach(cat => {
        let barColor = "bg-success";
        if (cat.percentage > 100) {
            barColor = "bg-danger";
        } else if (cat.percentage >= 80) {
            barColor = "bg-warning";
        }

        const cappedWidth = Math.min(cat.percentage, 100);

        const row = document.createElement("div");
        row.className = "mb-3";
        row.innerHTML = `
            <div class="d-flex justify-content-between align-items-center small mb-1">
                <span class="fw-semibold text-dark">${escapeHtml(cat.name)}</span>
                <span class="text-muted">${formatCurrency(cat.spent)} / ${formatCurrency(cat.budget)} (${cat.percentage}%)</span>
            </div>
            <div class="progress" style="height: 8px;">
                <div class="progress-bar ${barColor}" role="progressbar" style="width: ${cappedWidth}%"></div>
            </div>
        `;
        container.appendChild(row);
    });
}

function renderDoughnutChart(categories) {
    const expenseCategories = categories.filter(c => c.spent > 0);
    const canvas = document.querySelector("#expense-chart");
    const emptyMsg = document.querySelector("#chart-empty-msg");

    if (expenseCategories.length === 0) {
        if (expenseChart) {
            expenseChart.destroy();
            expenseChart = null;
        }
        canvas.classList.add("d-none");
        emptyMsg.classList.remove("d-none");
        return;
    }

    canvas.classList.remove("d-none");
    emptyMsg.classList.add("d-none");

    const labels = expenseCategories.map(c => c.name);
    const values = expenseCategories.map(c => c.spent);
    const colors = expenseCategories.map(c => c.color);

    if (expenseChart) {
        expenseChart.data.labels = labels;
        expenseChart.data.datasets[0].data = values;
        expenseChart.data.datasets[0].backgroundColor = colors;
        expenseChart.update();
        return;
    }

    const ctx = canvas.getContext("2d");
    expenseChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: colors,
                borderWidth: 2,
                borderColor: "#ffffff"
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                    labels: { boxWidth: 12, font: { size: 11 } }
                }
            }
        }
    });
}

function renderTransactionTable(transactions) {
    const tbody = document.querySelector("#tx-table-body");
    const badge = document.querySelector("#tx-count-badge");
    badge.textContent = `${transactions.length} items`;
    tbody.innerHTML = "";

    if (transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">No transactions found for this period.</td></tr>';
        return;
    }

    transactions.forEach(tx => {
        const tr = document.createElement("tr");

        const isIncome = tx.type === "INCOME";
        const sign = isIncome ? "+" : "-";
        const amountClass = isIncome ? "text-success fw-bold" : "text-danger fw-bold";

        tr.innerHTML = `
            <td class="text-nowrap">${escapeHtml(tx.date)}</td>
            <td><span class="badge badge-category" style="background-color: ${escapeHtml(tx.category_color)};">${escapeHtml(tx.category_name)}</span></td>
            <td>${escapeHtml(tx.description)}</td>
            <td class="text-end ${amountClass}">${sign}${formatCurrency(tx.amount)}</td>
            <td class="text-center">
                <button class="btn btn-outline-danger btn-sm btn-delete-tx" data-id="${tx.id}" title="Delete">&times;</button>
            </td>
        `;

        tr.querySelector(".btn-delete-tx").addEventListener("click", () => {
            deleteTransaction(tx.id);
        });

        tbody.appendChild(tr);
    });
}

function handleAddTransaction(event) {
    event.preventDefault();

    const payload = {
        type: document.querySelector("#tx-type").value,
        amount: document.querySelector("#tx-amount").value,
        description: document.querySelector("#tx-desc").value,
        category_id: document.querySelector("#tx-category").value || null,
        date: document.querySelector("#tx-date").value
    };

    fetch("/api/transactions/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrfToken()
        },
        body: JSON.stringify(payload)
    })
    .then(res => res.json().then(data => ({ status: res.status, body: data })))
    .then(({ status, body }) => {
        if (status !== 201) {
            throw new Error(body.error || "Failed to record transaction.");
        }
        document.querySelector("#tx-amount").value = "";
        document.querySelector("#tx-desc").value = "";
        showAlert("Transaction added successfully.", "success");
        fetchDashboardData();
    })
    .catch(err => showAlert(err.message, "danger"));
}

function handleAddCategory(event) {
    event.preventDefault();

    const payload = {
        name: document.querySelector("#cat-name").value,
        budget: document.querySelector("#cat-budget").value || "0",
        color: document.querySelector("#cat-color").value
    };

    fetch("/api/categories/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrfToken()
        },
        body: JSON.stringify(payload)
    })
    .then(res => res.json().then(data => ({ status: res.status, body: data })))
    .then(({ status, body }) => {
        if (status !== 200 && status !== 201) {
            throw new Error(body.error || "Failed to save category.");
        }
        document.querySelector("#cat-name").value = "";
        document.querySelector("#cat-budget").value = "";
        showAlert("Category saved.", "success");

        updateCategoryDropdown(body.category);
        fetchDashboardData();
    })
    .catch(err => showAlert(err.message, "danger"));
}

function updateCategoryDropdown(category) {
    const select = document.querySelector("#tx-category");
    let existing = select.querySelector(`option[value="${category.id}"]`);
    if (existing) {
        existing.textContent = category.name;
    } else {
        const opt = document.createElement("option");
        opt.value = category.id;
        opt.textContent = category.name;
        select.appendChild(opt);
    }
}

function deleteTransaction(id) {
    if (!confirm("Are you sure you want to delete this transaction?")) return;

    fetch(`/api/transactions/${id}/`, {
        method: "DELETE",
        headers: {
            "X-CSRFToken": getCsrfToken()
        }
    })
    .then(res => res.json().then(data => ({ status: res.status, body: data })))
    .then(({ status, body }) => {
        if (status !== 200) {
            throw new Error(body.error || "Failed to delete.");
        }
        showAlert("Transaction deleted.", "info");
        fetchDashboardData();
    })
    .catch(err => showAlert(err.message, "danger"));
}
