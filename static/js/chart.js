document.getElementById("uploadBtn").addEventListener("click", async function () {

  const fileInput = document.getElementById("fileInput");
  const statusMsg = document.getElementById("statusMsg");
  const legend    = document.getElementById("legend");

  // Check a file was selected
  if (!fileInput.files.length) {
    statusMsg.textContent = "Please select a fastqc_data.txt file first.";
    statusMsg.className   = "status error";
    return;
  }

  statusMsg.textContent = "Uploading and parsing...";
  statusMsg.className   = "status";

  // Send file to Flask
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  let data;
  try {
    const response = await fetch("/api/parse", {
      method: "POST",
      body:   formData,
    });
    data = await response.json();
  } catch (err) {
    statusMsg.textContent = "Network error. Make sure Flask is running.";
    statusMsg.className   = "status error";
    return;
  }

  // Handle errors from Flask
  if (data.error) {
    statusMsg.textContent = "Error: " + data.error;
    statusMsg.className   = "status error";
    return;
  }

  statusMsg.textContent = `Parsed ${data.length} base positions successfully.`;
  statusMsg.className   = "status";
  legend.style.display  = "flex";

  // Extract arrays for Plotly
  const positions = data.map(d => d.position);
  const means     = data.map(d => d.mean);
  const medians   = data.map(d => d.median);
  const q1s       = data.map(d => d.lower_quartile);
  const q3s       = data.map(d => d.upper_quartile);

  // Build hover text
  const hoverText = data.map(d =>
    `<b>Position:</b> ${d.position}<br>` +
    `<b>Mean:</b> ${d.mean.toFixed(2)}<br>` +
    `<b>Median:</b> ${d.median.toFixed(2)}<br>` +
    `<b>Q1:</b> ${d.lower_quartile.toFixed(2)}<br>` +
    `<b>Q3:</b> ${d.upper_quartile.toFixed(2)}<br>` +
    `<b>Status:</b> ${d.quality_status.toUpperCase()}<br>` +
    `<b>Error Probability:</b> ${d.error_probability}<br>` +
    `<b>Recommendation:</b> ${d.recommendation}`
  );

  // Trace 1 — Mean quality bars
  const barTrace = {
    type:        "bar",
    name:        "Mean Quality",
    x:           positions,
    y:           means,
    text:        hoverText,
    hoverinfo:   "text",
    marker: {
      color: means.map(m =>
        m >= 30 ? "#4a90d9" : m >= 20 ? "#ffaa00" : "#ff4444"
      ),
      opacity: 0.85,
    },
  };

  // Trace 2 — Median line
  const medianTrace = {
    type:      "scatter",
    mode:      "lines",
    name:      "Median",
    x:         positions,
    y:         medians,
    hoverinfo: "skip",
    line: { color: "#ff0000", width: 2 },
  };

  // Trace 3 — Lower Quartile line
  const q1Trace = {
    type:      "scatter",
    mode:      "lines",
    name:      "Lower Quartile (Q1)",
    x:         positions,
    y:         q1s,
    hoverinfo: "skip",
    line: { color: "#ffaa00", width: 2, dash: "dot" },
  };

  // Trace 4 — Upper Quartile line
  const q3Trace = {
    type:      "scatter",
    mode:      "lines",
    name:      "Upper Quartile (Q3)",
    x:         positions,
    y:         q3s,
    hoverinfo: "skip",
    line: { color: "#00cc66", width: 2, dash: "dot" },
  };

  // Trace 5 — Q30 threshold
  const q30Trace = {
    type:      "scatter",
    mode:      "lines",
    name:      "Q30 Threshold",
    x:         [positions[0], positions[positions.length - 1]],
    y:         [30, 30],
    hoverinfo: "skip",
    line: { color: "#ff0066", width: 1.5, dash: "dash" },
  };

  // Trace 6 — Q20 threshold
  const q20Trace = {
    type:      "scatter",
    mode:      "lines",
    name:      "Q20 Threshold",
    x:         [positions[0], positions[positions.length - 1]],
    y:         [20, 20],
    hoverinfo: "skip",
    line: { color: "#ff6600", width: 1.5, dash: "dash" },
  };

  // Layout
  const layout = {
    paper_bgcolor: "#1a1d2e",
    plot_bgcolor:  "#1a1d2e",
    font:          { color: "#e0e0e0", size: 12 },
    margin:        { t: 40, r: 30, b: 80, l: 60 },
    showlegend:    false,
    xaxis: {
      title:     "Base Position",
      color:     "#aaaaaa",
      gridcolor: "#2a2d3e",
      tickangle: -45,
    },
    yaxis: {
      title: "Phred Quality Score",
      color: "#aaaaaa",
      gridcolor: "#2a2d3e",
      range: [0, 42],
    },
    hoverlabel: {
      bgcolor:   "#1a1d2e",
      bordercolor: "#4a90d9",
      font: { color: "#ffffff", size: 12 },
    },
  };

  Plotly.newPlot("chart", [barTrace, medianTrace, q1Trace, q3Trace, q30Trace, q20Trace], layout);
});