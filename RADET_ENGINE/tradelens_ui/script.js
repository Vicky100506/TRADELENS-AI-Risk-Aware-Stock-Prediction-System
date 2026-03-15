let chart = null;

/* =========================
API CONFIG
========================= */

const API_BASE_URL = "http://127.0.0.1:8000";


/* =========================
RUN PREDICTION
========================= */

async function runPrediction(){

const tickerInput = document.getElementById("symbolInput");
const ticker = tickerInput.value.trim().toUpperCase();

const predictionText = document.getElementById("predictionText");
const predictionIcon = document.getElementById("predictionIcon");

const volatilityEl = document.getElementById("volatility");
const maxddEl = document.getElementById("maxdd");
const cvarEl = document.getElementById("cvar");

const regimeEl = document.getElementById("regime");
const regimeConfidenceEl = document.getElementById("regimeConfidence");

const explanationEl = document.getElementById("explanation");

const signalBar = document.getElementById("signalBar");

const loading = document.getElementById("loading");


/* =========================
VALIDATION
========================= */

if(!ticker){
alert("Please enter a stock ticker");
return;
}


/* =========================
RESET UI
========================= */

loading.classList.remove("hidden");

predictionText.innerText = "-";
predictionIcon.innerText = "-";

volatilityEl.innerText = "-";
maxddEl.innerText = "-";
cvarEl.innerText = "-";

regimeEl.innerText = "-";
regimeConfidenceEl.innerText = "";

explanationEl.innerText = "Running AI model...";

signalBar.style.width = "0%";


try{

/* =========================
API CALL
========================= */

const response = await fetch(`${API_BASE_URL}/predict`,{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({ticker:ticker})
});

const data = await response.json();

loading.classList.add("hidden");


/* =========================
API ERROR
========================= */

if(!response.ok){

predictionText.innerText="INVALID";
predictionIcon.innerText="⚠";

explanationEl.innerText =
data.detail || "Invalid ticker symbol";

return;

}

console.log("Prediction Response:",data);


/* =========================
PREDICTION
========================= */

predictionText.classList.remove("buy","sell","hold");

if(data.prediction==="BUY"){

predictionText.innerText="BUY";
predictionText.classList.add("buy");
predictionIcon.innerText="↑";

}

else if(data.prediction==="SELL"){

predictionText.innerText="SELL";
predictionText.classList.add("sell");
predictionIcon.innerText="↓";

}

else{

predictionText.innerText="HOLD";
predictionText.classList.add("hold");
predictionIcon.innerText="→";

}


/* =========================
SIGNAL STRENGTH
========================= */

let confidence=data.confidence||0.5;

const percent=Math.round(confidence*100);

signalBar.style.width=percent+"%";


/* =========================
RISK METRICS
========================= */

if(data.risk){

volatilityEl.innerText=
Number(data.risk.volatility).toFixed(4);

maxddEl.innerText=
Number(data.risk.max_drawdown).toFixed(3);

if(data.risk.cvar){
cvarEl.innerText=
Number(data.risk.cvar).toFixed(3);
}

}


/* =========================
MARKET REGIME
========================= */

regimeEl.innerText=data.regime||"-";

regimeConfidenceEl.innerText=
"Confidence: "+Number(data.regime_confidence||0).toFixed(2);


/* =========================
EXPLANATION
========================= */

if(data.explanation){

explanationEl.innerText=
data.explanation.explanation_summary;

}


/* =========================
CHART
========================= */

createChart();

}

catch(error){

console.error("Prediction failed:",error);

loading.classList.add("hidden");

predictionText.innerText="ERROR";
predictionIcon.innerText="⚠";

explanationEl.innerText=
"Cannot connect to backend. Make sure FastAPI server is running.";

}

}



/* =========================
CREATE MINI CHART
========================= */

function createChart(){

const ctx=document.getElementById("miniChart").getContext("2d");

if(chart){
chart.destroy();
}

/* Smooth synthetic trend */

const base=100;

const dataPoints=[
base+Math.random()*2,
base+Math.random()*4,
base+Math.random()*3,
base+Math.random()*6,
base+Math.random()*8
];

chart=new Chart(ctx,{

type:"line",

data:{

labels:["Mon","Tue","Wed","Thu","Fri"],

datasets:[{

data:dataPoints,

borderColor:"#00FFA3",

borderWidth:2,

tension:0.4,

pointRadius:0,

fill:false

}]

},

options:{

responsive:true,

maintainAspectRatio:false,

plugins:{
legend:{display:false}
},

scales:{
x:{display:false},
y:{display:false}
}

}

});

}