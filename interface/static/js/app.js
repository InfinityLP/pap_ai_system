let chart = null;
let lang = "es";

function setLang(l){
  lang = l;
}

function scanImage(){
  const file = document.getElementById("imageInput").files[0];
  const form = new FormData();
  form.append("image", file);

  fetch("/analyze-image", {
    method: "POST",
    body: form
  })
  .then(r => r.json())
  .then(preds => {
    updateTop3(preds);
    updateChart(preds);
  });
}

function updateTop3(preds){
  const box = document.getElementById("top3");
  box.innerHTML = "";

  preds.forEach((p, i) => {
    box.innerHTML += `
      <div class="flex justify-between">
        <span>${i+1}. ${p[0]}</span>
        <span class="text-primary font-bold">${(p[1]*100).toFixed(2)}%</span>
      </div>
    `;
  });
}

function updateChart(preds){
  const labels = preds.map(p => p[0]);
  const values = preds.map(p => p[1]*100);

  if(chart) chart.destroy();

  chart = new Chart(document.getElementById("chart"), {
    type: "bar",
    data: {
      labels: labels,
      datasets: [{
        data: values,
        backgroundColor: "#00f5d4"
      }]
    },
    options: {
      plugins: { legend: { display: false }},
      scales: {
        y: { beginAtZero: true, max: 100 }
      }
    }
  });
}

function sendMessage(){
  const input = document.getElementById("chatInput");
  const text = input.value;
  input.value = "";

  addChat("You", text);

  fetch("/chat", {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ text, lang, mode: "chat" })
  })
  .then(r => r.json())
  .then(d => addChat("AI", d.reply));
}

function addChat(sender, text){
  const box = document.getElementById("chatBox");
  box.innerHTML += `
    <div><b>${sender}:</b> ${text}</div>
  `;
  box.scrollTop = box.scrollHeight;
}
