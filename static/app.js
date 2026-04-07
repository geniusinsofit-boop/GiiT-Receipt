function setText(id, text) {
  document.getElementById(id).textContent = text;
}

function formatAmount(value) {
  return Number(value).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function calculateMarkup(event) {
  event.preventDefault();
  const cost = Number(document.getElementById("markup-cost").value);
  const rate = Number(document.getElementById("markup-rate").value);
  if (isNaN(cost) || isNaN(rate)) return;
  const markupAmount = cost * (rate / 100);
  const price = cost + markupAmount;
  setText("markup-result", `Price: UGX ${formatAmount(price)} | Markup: UGX ${formatAmount(markupAmount)} (${formatAmount(rate)}%)`);
}

function calculateForecast(event) {
  event.preventDefault();
  const revenue = Number(document.getElementById("forecast-revenue").value);
  const growth = Number(document.getElementById("forecast-growth").value) / 100;
  const months = Number(document.getElementById("forecast-months").value);
  if (isNaN(revenue) || isNaN(growth) || isNaN(months)) return;
  let rows = "";
  let value = revenue;
  for (let i = 1; i <= months; i++) {
    value = value * (1 + growth);
    rows += `<div class=\"forecast-row\"><span>Month ${i}</span><span>UGX ${formatAmount(value)}</span></div>`;
  }
  document.getElementById("forecast-result").innerHTML = rows;
}

function generateInvoice(event) {
  event.preventDefault();
  const type = document.getElementById("estimate-type").value;
  const client = document.getElementById("estimate-client").value.trim();
  const item = document.getElementById("estimate-item").value.trim();
  const qty = Number(document.getElementById("estimate-qty").value);
  const unit = Number(document.getElementById("estimate-unit").value);
  const total = qty * unit;
  if (!client || !item || isNaN(qty) || isNaN(unit)) return;
  document.getElementById("estimate-result").innerHTML = `
    <strong>${type} Preview</strong>
    <div class=\"invoice-preview\">
      <div><strong>Client:</strong> ${client}</div>
      <div><strong>Item:</strong> ${item}</div>
      <div><strong>Quantity:</strong> ${qty}</div>
      <div><strong>Unit Price:</strong> UGX ${formatAmount(unit)}</div>
      <div><strong>Total:</strong> UGX ${formatAmount(total)}</div>
    </div>`;
}

function calculateGst(event) {
  event.preventDefault();
  const amount = Number(document.getElementById("gst-amount").value);
  const rate = Number(document.getElementById("gst-rate").value) / 100;
  if (isNaN(amount) || isNaN(rate)) return;
  const cgst = amount * rate / 2;
  const sgst = amount * rate / 2;
  const total = amount + amount * rate;
  setText("gst-result", `CGST: UGX ${formatAmount(cgst)} | SGST: UGX ${formatAmount(sgst)} | Total: UGX ${formatAmount(total)}`);
}

function calculateVat(event) {
  event.preventDefault();
  const amount = Number(document.getElementById("vat-amount").value);
  const rate = Number(document.getElementById("vat-rate").value) / 100;
  const mode = document.getElementById("vat-mode").value;
  if (isNaN(amount) || isNaN(rate)) return;
  if (mode === "exclusive") {
    const vat = amount * rate;
    setText("vat-result", `VAT: UGX ${formatAmount(vat)} | Total: UGX ${formatAmount(amount + vat)}`);
  } else {
    const net = amount / (1 + rate);
    const vat = amount - net;
    setText("vat-result", `Net: UGX ${formatAmount(net)} | VAT: UGX ${formatAmount(vat)}`);
  }
}

function calculatePayroll(event) {
  event.preventDefault();
  const gross = Number(document.getElementById("paycheck-gross").value);
  const taxRate = Number(document.getElementById("paycheck-tax").value) / 100;
  const deductions = Number(document.getElementById("paycheck-deductions").value);
  if (isNaN(gross) || isNaN(taxRate) || isNaN(deductions)) return;
  const tax = gross * taxRate;
  const net = gross - tax - deductions;
  setText("paycheck-result", `Tax: UGX ${formatAmount(tax)} | Deductions: UGX ${formatAmount(deductions)} | Net Pay: UGX ${formatAmount(net)}`);
}

function calculateFlatRateVat(event) {
  event.preventDefault();
  const turnover = Number(document.getElementById("flatrate-turnover").value);
  const rate = Number(document.getElementById("flatrate-rate").value) / 100;
  if (isNaN(turnover) || isNaN(rate)) return;
  const vatDue = turnover * rate;
  setText("flatrate-result", `Flat rate VAT due: UGX ${formatAmount(vatDue)}`);
}

function calculateCorpTax(event) {
  event.preventDefault();
  const profit = Number(document.getElementById("corp-profit").value);
  const rate = Number(document.getElementById("corp-rate").value) / 100;
  if (isNaN(profit) || isNaN(rate)) return;
  const tax = profit * rate;
  setText("corp-result", `Corporation tax: UGX ${formatAmount(tax)} | Net profit: UGX ${formatAmount(profit - tax)}`);
}

function calculateFurlough(event) {
  event.preventDefault();
  const hours = Number(document.getElementById("furlough-hours").value);
  const wage = Number(document.getElementById("furlough-wage").value);
  const percent = Number(document.getElementById("furlough-percent").value) / 100;
  if (isNaN(hours) || isNaN(wage) || isNaN(percent)) return;
  const claim = hours * wage * percent;
  setText("furlough-result", `Claim amount: UGX ${formatAmount(claim)}`);
}

function calculateIncomeTax(event) {
  event.preventDefault();
  const salary = Number(document.getElementById("incometax-salary").value);
  if (isNaN(salary)) return;
  const basic = Math.min(salary, 3000000);
  const higher = Math.min(Math.max(salary - 3000000, 0), 3000000);
  const additional = Math.max(salary - 6000000, 0);
  const tax = basic * 0.1 + higher * 0.2 + additional * 0.3;
  setText("incometax-result", `Estimated tax: UGX ${formatAmount(tax)} | Net income: UGX ${formatAmount(salary - tax)}`);
}

function calculateProjectEstimate(event) {
  event.preventDefault();
  const hours = Number(document.getElementById("estimate-hours").value);
  const rate = Number(document.getElementById("estimate-rate").value);
  const expenses = Number(document.getElementById("estimate-expenses").value);
  const margin = Number(document.getElementById("estimate-margin").value) / 100;
  if (isNaN(hours) || isNaN(rate) || isNaN(expenses) || isNaN(margin)) return;
  const cost = hours * rate + expenses;
  const price = cost / (1 - margin);
  setText("projectestimate-result", `Total cost: UGX ${formatAmount(cost)} | Suggested price: UGX ${formatAmount(price)}`);
}

function previewW9(event) {
  event.preventDefault();
  const name = document.getElementById("w9-name").value.trim();
  const tin = document.getElementById("w9-tin").value.trim();
  const address = document.getElementById("w9-address").value.trim();
  if (!name || !tin || !address) return;
  document.getElementById("w9-result").innerHTML = `Name: ${name}<br>Address: ${address}<br>TIN: ${tin}`;
}

function previewPayslip(event) {
  event.preventDefault();
  const name = document.getElementById("payslip-name").value.trim();
  const gross = Number(document.getElementById("payslip-gross").value);
  const deductions = Number(document.getElementById("payslip-deductions").value);
  if (!name || isNaN(gross) || isNaN(deductions)) return;
  const net = gross - deductions;
  document.getElementById("payslip-result").innerHTML = `Employee: ${name}<br>Gross: UGX ${formatAmount(gross)}<br>Deductions: UGX ${formatAmount(deductions)}<br>Net: UGX ${formatAmount(net)}`;
}

function calculateNps(event) {
  event.preventDefault();
  const promoters = Number(document.getElementById("nps-promoters").value);
  const passives = Number(document.getElementById("nps-passives").value);
  const detractors = Number(document.getElementById("nps-detractors").value);
  const total = promoters + passives + detractors;
  if (total === 0) return;
  const score = ((promoters - detractors) / total) * 100;
  setText("nps-result", `NPS: ${Math.round(score)} | Promoters: ${promoters}, Passives: ${passives}, Detractors: ${detractors}`);
}

function calculateEps(event) {
  event.preventDefault();
  const profit = Number(document.getElementById("eps-profit").value);
  const shares = Number(document.getElementById("eps-shares").value);
  if (isNaN(profit) || isNaN(shares) || shares === 0) return;
  const eps = profit / shares;
  setText("eps-result", `EPS: UGX ${formatAmount(eps)}`);
}

function calculateGratuity(event) {
  event.preventDefault();
  const salary = Number(document.getElementById("gratuity-salary").value);
  const years = Number(document.getElementById("gratuity-years").value);
  if (isNaN(salary) || isNaN(years)) return;
  const gratuity = years * salary * 0.05;
  setText("gratuity-result", `Estimated gratuity: UGX ${formatAmount(gratuity)}`);
}

function calculateBonus(event) {
  event.preventDefault();
  const salary = Number(document.getElementById("bonus-salary").value);
  const rate = Number(document.getElementById("bonus-rate").value) / 100;
  if (isNaN(salary) || isNaN(rate)) return;
  const bonus = salary * rate;
  setText("bonus-result", `Bonus: UGX ${formatAmount(bonus)}`);
}

function calculateHra(event) {
  event.preventDefault();
  const salary = Number(document.getElementById("hra-salary").value);
  const hra = Number(document.getElementById("hra-amount").value);
  const rent = Number(document.getElementById("hra-rent").value);
  const city = document.getElementById("hra-city").value;
  if (isNaN(salary) || isNaN(hra) || isNaN(rent)) return;
  const percent = city === "metro" ? 0.5 : 0.4;
  const exempt = Math.min(hra, rent - salary * 0.1, salary * percent);
  setText("hra-result", `HRA exempt: UGX ${formatAmount(Math.max(exempt, 0))}`);
}

function bindForm(id, handler) {
  const form = document.getElementById(id);
  if (form) {
    form.addEventListener("submit", handler);
  }
}

function downloadResult(featureId, title) {
  const result = document.getElementById(`${featureId}-result`);
  if (!result) return;
  const text = result.innerText.trim();
  if (!text) return;
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `${title.replace(/\s+/g, "_")}.txt`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

function printResult(featureId) {
  const result = document.getElementById(`${featureId}-result`);
  if (!result) return;
  const printWindow = window.open("", "Print", "width=800,height=600");
  if (!printWindow) return;
  printWindow.document.write(`<!doctype html><html><head><title>Print ${featureId}</title><style>body{font-family:Arial,Helvetica,sans-serif;padding:24px;}pre{white-space:pre-wrap;font-size:14px;}</style></head><body><pre>${result.innerText}</pre></body></html>`);
  printWindow.document.close();
  printWindow.focus();
  printWindow.print();
}

function setActiveTool(toolId) {
  const cards = document.querySelectorAll(".tool-card");
  const placeholder = document.getElementById("tool-placeholder");
  let found = false;

  cards.forEach(card => {
    if (card.id === toolId) {
      card.classList.add("active-tool");
      found = true;
    } else {
      card.classList.remove("active-tool");
    }
  });

  if (placeholder) {
    placeholder.style.display = found ? "none" : "block";
  }

  document.querySelectorAll(".sidebar-section a, .sidebar-nav a").forEach(link => {
    link.classList.toggle("active", link.hash === `#${toolId}`);
  });
}

function handleHashChange() {
  const hash = window.location.hash.replace("#", "");
  if (hash) {
    setActiveTool(hash);
  }
}

function loadReceiptSettings() {
  const saved = localStorage.getItem("giit_receipt_settings");
  if (saved) {
    const settings = JSON.parse(saved);
    Object.keys(settings).forEach(key => {
      const input = document.getElementById(key);
      if (input) {
        input.value = settings[key];
      }
    });
  }
}

function saveReceiptSettings() {
  const logoFile = document.getElementById("logo")?.files[0];
  const settings = {
    copies: document.getElementById("copies")?.value || "1",
    font_type: document.getElementById("font_type")?.value || "Arial",
    font_size: document.getElementById("font_size")?.value || "12",
    font_color: document.getElementById("font_color")?.value || "#0f172a",
  };

  if (logoFile) {
    const reader = new FileReader();
    reader.onload = (e) => {
      settings.logo_base64 = e.target.result;
      localStorage.setItem("giit_receipt_settings", JSON.stringify(settings));
    };
    reader.readAsDataURL(logoFile);
  } else {
    localStorage.setItem("giit_receipt_settings", JSON.stringify(settings));
  }
}

function bindReceiptSettingsForm() {
  const settingsForm = document.getElementById("receipt-settings-form");
  if (settingsForm) {
    const applyBtn = settingsForm.querySelector("button[type='button']");
    if (applyBtn) {
      applyBtn.addEventListener("click", (e) => {
        e.preventDefault();
        saveReceiptSettings();
        const copyCount = document.getElementById("copies")?.value || "1";
        const fontSize = document.getElementById("font_size")?.value || "12";
        const fontColor = document.getElementById("font_color")?.value || "#0f172a";
        alert(`Settings applied:\n• Copies: ${copyCount}\n• Font Size: ${fontSize}pt\n• Font Color: ${fontColor}`);
      });
    }
    loadReceiptSettings();
  }
}

window.addEventListener("DOMContentLoaded", () => {
  bindForm("markup-form", calculateMarkup);
  bindForm("forecast-form", calculateForecast);
  bindForm("estimate-form", generateInvoice);
  bindForm("gst-form", calculateGst);
  bindForm("vat-form", calculateVat);
  bindForm("paycheck-form", calculatePayroll);
  bindForm("flatrate-form", calculateFlatRateVat);
  bindForm("corp-form", calculateCorpTax);
  bindForm("furlough-form", calculateFurlough);
  bindForm("incometax-form", calculateIncomeTax);
  bindForm("projectestimate-form", calculateProjectEstimate);
  bindForm("w9-form", previewW9);
  bindForm("payslip-form", previewPayslip);
  bindForm("nps-form", calculateNps);
  bindForm("eps-form", calculateEps);
  bindForm("gratuity-form", calculateGratuity);
  bindForm("bonus-form", calculateBonus);
  bindForm("hra-form", calculateHra);

  const toolIds = [
    "markup",
    "forecast",
    "invoice-estimate",
    "gst",
    "vat",
    "paycheck",
    "flatrate",
    "corp",
    "furlough",
    "incometax",
    "projectestimate",
    "w9",
    "payslip",
    "nps",
    "eps",
    "gratuity",
    "bonus",
    "hra",
  ];

  toolIds.forEach(id => {
    const download = document.getElementById(`download-${id}`);
    const printBtn = document.getElementById(`print-${id}`);
    if (download) {
      download.addEventListener("click", () => downloadResult(id, document.title || id));
    }
    if (printBtn) {
      printBtn.addEventListener("click", () => printResult(id));
    }
  });

  bindReceiptSettingsForm();
  handleHashChange();
});

window.addEventListener("hashchange", handleHashChange);
