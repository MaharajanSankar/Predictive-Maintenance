
function simulateData() {
  const temp = Math.floor(Math.random() * 100); // 0–99 °C
  const vibration = Math.floor(Math.random() * 60); // 0–59 Hz

  const tempSpan = document.getElementById("temp");
  const vibSpan = document.getElementById("vibration");
  const alertBox = document.getElementById("alert");

  tempSpan.textContent = temp;
  vibSpan.textContent = vibration;

  // Change color based on severity
  tempSpan.style.color = temp > 70 ? "#ff4d4d" : "#007bff";
  vibSpan.style.color = vibration > 40 ? "#ff4d4d" : "#007bff";

  // Show alert if thresholds exceeded
  if (temp > 70 || vibration > 40) {
    alertBox.classList.remove("hidden");
    alertBox.classList.add("alert");
  } else {
    alertBox.classList.add("hidden");
  }
}
