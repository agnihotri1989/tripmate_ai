async function generatePlan() {
    const input = document.getElementById("userInput").value;
    const btn = document.getElementById("generateBtn");
    const loader = document.getElementById("loader");
    const resultSection = document.getElementById("resultSection");
    const planContent = document.getElementById("planContent");

    if (!input) return alert("Please enter your travel plan request!");

    // UI Update
    btn.disabled = true;
    loader.classList.remove("hidden");
    resultSection.classList.add("hidden");

    try {
        const response = await fetch("/api/travel", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: input })
        });

        const data = await response.json();
        
        if (response.ok) {
            // Markdown ko HTML mein render karein
            planContent.innerHTML = marked.parse(data.final_response);
            resultSection.classList.remove("hidden");
        } else {
            alert("Error: " + data.detail);
        }
    } catch (error) {
        alert("Server connection failed!");
    } finally {
        btn.disabled = false;
        loader.classList.add("hidden");
    }
}