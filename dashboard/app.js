const source = window.TASK3_DATA;

const filters = {
  segment: document.getElementById("segmentFilter"),
  category: document.getElementById("categoryFilter"),
  channel: document.getElementById("channelFilter"),
  status: document.getElementById("statusFilter"),
  month: document.getElementById("monthFilter"),
};

const formatter = new Intl.NumberFormat("en-IN", {
  maximumFractionDigits: 0,
});

const moneyFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

function uniqueSorted(values) {
  return [...new Set(values.filter(Boolean))].sort((a, b) => String(a).localeCompare(String(b)));
}

function fillSelect(select, values, label) {
  select.innerHTML = "";
  const all = document.createElement("option");
  all.value = "All";
  all.textContent = `All ${label}`;
  select.appendChild(all);
  values.forEach((value) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    select.appendChild(option);
  });
}

function setupFilters() {
  fillSelect(filters.segment, uniqueSorted(source.customers.map((row) => row.segment)), "segments");
  fillSelect(filters.category, uniqueSorted(source.transactions.map((row) => row.product_category)), "categories");
  fillSelect(filters.channel, uniqueSorted(source.transactions.map((row) => row.sales_channel)), "channels");
  fillSelect(filters.status, uniqueSorted(source.transactions.map((row) => row.order_status)), "statuses");
  fillSelect(filters.month, uniqueSorted(source.transactions.map((row) => row.order_month)), "months");

  Object.values(filters).forEach((select) => {
    select.addEventListener("change", render);
  });
}

function selectedValue(select) {
  return select.value || "All";
}

function filteredTransactions() {
  const segment = selectedValue(filters.segment);
  const category = selectedValue(filters.category);
  const channel = selectedValue(filters.channel);
  const status = selectedValue(filters.status);
  const month = selectedValue(filters.month);

  return source.transactions.filter((row) => {
    return (
      (segment === "All" || row.segment === segment) &&
      (category === "All" || row.product_category === category) &&
      (channel === "All" || row.sales_channel === channel) &&
      (status === "All" || row.order_status === status) &&
      (month === "All" || row.order_month === month)
    );
  });
}

function customerRollup(rows) {
  const map = new Map();
  rows.forEach((row) => {
    const item = map.get(row.customer_id) || {
      customer_id: row.customer_id,
      customer_name: row.customer_name,
      segment: row.segment,
      orders: 0,
      delivered_orders: 0,
      returned_orders: 0,
      cancelled_orders: 0,
      realized_sales: 0,
      booked_sales: 0,
      categories: new Map(),
    };
    item.orders += 1;
    item.delivered_orders += row.order_status === "Delivered" ? 1 : 0;
    item.returned_orders += row.order_status === "Returned" ? 1 : 0;
    item.cancelled_orders += row.order_status === "Cancelled" ? 1 : 0;
    item.realized_sales += Number(row.realized_sales || 0);
    item.booked_sales += Number(row.net_sales || 0);
    item.categories.set(row.product_category, (item.categories.get(row.product_category) || 0) + 1);
    map.set(row.customer_id, item);
  });

  return [...map.values()].map((item) => {
    const primary = [...item.categories.entries()].sort((a, b) => b[1] - a[1])[0];
    return {
      ...item,
      avg_order_value: item.orders ? item.booked_sales / item.orders : 0,
      delivery_rate: item.orders ? item.delivered_orders / item.orders : 0,
      risk_rate: item.orders ? (item.returned_orders + item.cancelled_orders) / item.orders : 0,
      primary_category: primary ? primary[0] : "Unknown",
    };
  });
}

function groupBy(rows, key, valueKey) {
  const map = new Map();
  rows.forEach((row) => {
    const name = row[key] || "Unknown";
    map.set(name, (map.get(name) || 0) + Number(row[valueKey] || 0));
  });
  return [...map.entries()].map(([name, value]) => ({ name, value }));
}

function countBy(rows, key) {
  const map = new Map();
  rows.forEach((row) => {
    const name = row[key] || "Unknown";
    map.set(name, (map.get(name) || 0) + 1);
  });
  return [...map.entries()].map(([name, value]) => ({ name, value }));
}

function kpis(rows, customers) {
  const orders = rows.length;
  const realizedSales = rows.reduce((sum, row) => sum + Number(row.realized_sales || 0), 0);
  const bookedSales = rows.reduce((sum, row) => sum + Number(row.net_sales || 0), 0);
  const delivered = rows.filter((row) => row.order_status === "Delivered").length;
  const failed = orders - delivered;
  const repeatCustomers = customers.filter((row) => row.orders >= 2).length;
  return [
    {
      label: "Total Orders",
      value: formatter.format(orders),
      note: `${formatter.format(customers.length)} customers`,
    },
    {
      label: "Realized Sales",
      value: moneyFormatter.format(realizedSales),
      note: "Delivered orders only",
    },
    {
      label: "Avg Order Value",
      value: moneyFormatter.format(orders ? bookedSales / orders : 0),
      note: "Booked net sales average",
    },
    {
      label: "Delivery Rate",
      value: `${orders ? ((delivered / orders) * 100).toFixed(1) : "0.0"}%`,
      note: `${formatter.format(delivered)} delivered`,
    },
    {
      label: "Repeat Rate",
      value: `${customers.length ? ((repeatCustomers / customers.length) * 100).toFixed(1) : "0.0"}%`,
      note: `${formatter.format(failed)} return/cancel orders`,
    },
  ];
}

function renderKpis(rows, customers) {
  const grid = document.getElementById("kpiGrid");
  grid.innerHTML = kpis(rows, customers)
    .map(
      (item) => `
        <article class="kpi-card">
          <span>${item.label}</span>
          <strong>${item.value}</strong>
          <em>${item.note}</em>
        </article>
      `,
    )
    .join("");
}

function drawLineChart(container, rows) {
  const monthly = groupBy(rows, "order_month", "realized_sales").sort((a, b) => a.name.localeCompare(b.name));
  if (!monthly.length) {
    container.innerHTML = '<div class="empty">No data for selected filters</div>';
    return;
  }

  const width = 640;
  const height = 270;
  const pad = { top: 18, right: 20, bottom: 42, left: 58 };
  const max = Math.max(...monthly.map((d) => d.value), 1);
  const step = monthly.length > 1 ? (width - pad.left - pad.right) / (monthly.length - 1) : 1;
  const points = monthly.map((d, i) => {
    const x = pad.left + i * step;
    const y = height - pad.bottom - (d.value / max) * (height - pad.top - pad.bottom);
    return { ...d, x, y };
  });
  const path = points.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Monthly realized sales line chart">
      <line x1="${pad.left}" y1="${height - pad.bottom}" x2="${width - pad.right}" y2="${height - pad.bottom}" stroke="#d8dee8" />
      <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${height - pad.bottom}" stroke="#d8dee8" />
      <path d="${path}" fill="none" stroke="#245c9a" stroke-width="4" />
      ${points
        .map(
          (p) => `
          <circle cx="${p.x}" cy="${p.y}" r="5" fill="#237653">
            <title>${p.name}: ${moneyFormatter.format(p.value)}</title>
          </circle>
          <text x="${p.x}" y="${height - 18}" text-anchor="middle" class="axis-label">${p.name.slice(5)}</text>
        `,
        )
        .join("")}
      <text x="${pad.left}" y="14" class="chart-label">${moneyFormatter.format(max)}</text>
    </svg>
  `;
}

function drawBarChart(container, rows, key, valueKey, color = "#245c9a") {
  const data = groupBy(rows, key, valueKey)
    .sort((a, b) => b.value - a.value)
    .slice(0, 8);
  if (!data.length) {
    container.innerHTML = '<div class="empty">No data for selected filters</div>';
    return;
  }

  const width = 640;
  const rowHeight = 34;
  const height = Math.max(230, data.length * rowHeight + 46);
  const labelWidth = 150;
  const max = Math.max(...data.map((d) => d.value), 1);

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Bar chart">
      ${data
        .map((d, i) => {
          const y = 24 + i * rowHeight;
          const barWidth = ((width - labelWidth - 92) * d.value) / max;
          return `
            <text x="0" y="${y + 18}" class="bar-label">${d.name}</text>
            <rect x="${labelWidth}" y="${y}" width="${barWidth}" height="22" rx="4" fill="${color}">
              <title>${d.name}: ${moneyFormatter.format(d.value)}</title>
            </rect>
            <text x="${labelWidth + barWidth + 8}" y="${y + 16}" class="chart-label">${moneyFormatter.format(d.value)}</text>
          `;
        })
        .join("")}
    </svg>
  `;
}

function drawSegmentChart(container, customers) {
  const data = countBy(customers, "segment").sort((a, b) => b.value - a.value);
  if (!data.length) {
    container.innerHTML = '<div class="empty">No data for selected filters</div>';
    return;
  }

  const width = 640;
  const rowHeight = 38;
  const height = Math.max(210, data.length * rowHeight + 34);
  const labelWidth = 190;
  const max = Math.max(...data.map((d) => d.value), 1);
  const colors = ["#245c9a", "#237653", "#a86610", "#b33737"];

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Customer segment mix bar chart">
      ${data
        .map((d, i) => {
          const y = 20 + i * rowHeight;
          const barWidth = ((width - labelWidth - 80) * d.value) / max;
          return `
            <text x="0" y="${y + 18}" class="bar-label">${d.name}</text>
            <rect x="${labelWidth}" y="${y}" width="${barWidth}" height="24" rx="4" fill="${colors[i % colors.length]}"></rect>
            <text x="${labelWidth + barWidth + 8}" y="${y + 17}" class="chart-label">${d.value}</text>
          `;
        })
        .join("")}
    </svg>
  `;
}

function renderFinding(rows, customers) {
  const box = document.getElementById("findingBox");
  if (!rows.length || !customers.length) {
    box.innerHTML = '<div class="empty">No data for selected filters</div>';
    return;
  }
  const segmentRevenue = groupBy(rows, "segment", "realized_sales").sort((a, b) => b.value - a.value);
  const categoryRevenue = groupBy(rows, "product_category", "realized_sales").sort((a, b) => b.value - a.value);
  const riskCustomers = customers
    .map((c) => ({ ...c, risk: c.risk_rate || 0 }))
    .sort((a, b) => b.risk - a.risk);
  const topSegment = segmentRevenue[0];
  const topCategory = categoryRevenue[0];
  const risky = riskCustomers[0];

  box.innerHTML = `
    <p><strong>${topSegment.name}</strong> currently leads the filtered view with <strong>${moneyFormatter.format(topSegment.value)}</strong> in realized sales.</p>
    <p><strong>${topCategory.name}</strong> is the strongest category in this view.</p>
    <p><strong>${risky.customer_name}</strong> has the highest return/cancel risk among visible customers at <strong>${(risky.risk * 100).toFixed(1)}%</strong>.</p>
  `;
}

function renderCustomerTable(customers) {
  const table = document.getElementById("customerTable");
  const rows = customers.sort((a, b) => b.realized_sales - a.realized_sales).slice(0, 10);
  table.innerHTML = rows
    .map(
      (row) => `
        <tr>
          <td>${row.customer_name}</td>
          <td>${row.segment}</td>
          <td class="numeric">${formatter.format(row.orders)}</td>
          <td class="numeric">${moneyFormatter.format(row.realized_sales)}</td>
          <td class="numeric">${(row.delivery_rate * 100).toFixed(1)}%</td>
          <td class="numeric">${(row.risk_rate * 100).toFixed(1)}%</td>
          <td>${row.primary_category}</td>
        </tr>
      `,
    )
    .join("");
}

function renderDefinitions() {
  const grid = document.getElementById("definitionGrid");
  grid.innerHTML = source.kpiDefinitions
    .map(
      (item) => `
        <article class="definition-card">
          <h3>${item.name}</h3>
          <code>${item.formula}</code>
          <p>${item.rationale}</p>
        </article>
      `,
    )
    .join("");
}

function render() {
  const rows = filteredTransactions();
  const customers = customerRollup(rows);

  document.getElementById("datasetMeta").textContent = `${source.meta.rowCount} transactions | ${source.meta.customerCount} customers | ${source.meta.dateRange}`;
  document.getElementById("rowCount").textContent = `${formatter.format(rows.length)} rows`;

  renderKpis(rows, customers);
  drawLineChart(document.getElementById("monthlyChart"), rows);
  drawBarChart(document.getElementById("categoryChart"), rows, "product_category", "realized_sales", "#237653");
  drawSegmentChart(document.getElementById("segmentChart"), customers);
  renderFinding(rows, customers);
  renderCustomerTable(customers);
  renderDefinitions();
}

function resetFilters() {
  Object.values(filters).forEach((select) => {
    select.value = "All";
  });
  render();
}

function exportCsv() {
  const rows = filteredTransactions();
  if (!rows.length) return;
  const columns = [
    "transaction_id",
    "order_date",
    "customer_id",
    "customer_name",
    "segment",
    "product_category",
    "product_name",
    "quantity",
    "net_sales",
    "realized_sales",
    "order_status",
    "sales_channel",
  ];
  const csv = [
    columns.join(","),
    ...rows.map((row) =>
      columns
        .map((column) => {
          const value = row[column] ?? "";
          return `"${String(value).replaceAll('"', '""')}"`;
        })
        .join(","),
    ),
  ].join("\n");

  const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "task3_filtered_transactions.csv";
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

document.getElementById("resetFilters").addEventListener("click", resetFilters);
document.getElementById("downloadCsv").addEventListener("click", exportCsv);

setupFilters();
render();
