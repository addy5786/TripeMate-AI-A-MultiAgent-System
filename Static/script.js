
const userInput = document.getElementById("userinput");

const planBtn = document.getElementById("planBtn");
const btnText = document.getElementById("btnText");

const errorMessage = document.getElementById("errorMessage");

const loadingSection = document.getElementById("loadingSection");
const resultSection = document.getElementById("resultSection");

const responseContent = document.getElementById("responseContent");
const callInfo = document.getElementById("callInfo");

const charCount = document.getElementById("charCount");

// Keep the same thread ID for follow-up conversations
let threadId = localStorage.getItem("tripmate_thread");

if (!threadId) {
    threadId = crypto.randomUUID();
    localStorage.setItem("tripmate_thread", threadId);
}


// Character counter
userInput.addEventListener("input", function () {
    charCount.textContent = `${userInput.value.length} characters`;
});


// Travel Planner Function
async function travelPlanner() {

    const input = userInput.value.trim();

    // Validate empty input
    if (!input) {
        errorMessage.textContent = "Please enter your travel requirements.";
        userInput.focus();
        return;
    }

    // Reset previous messages
    errorMessage.textContent = "";
    resultSection.classList.add("hidden");
    loadingSection.classList.remove("hidden");

    planBtn.disabled = true;
    btnText.textContent = "Planning your trip...";

    try {

        // Send request to FastAPI
        const response = await fetch("/travel-planner", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                userinput: input,
                thread: threadId
            })

        });

        const data = await response.json();

        // Check API response
        if (!response.ok || !data.success) {

            const detail = data.detail;

            const message =
                typeof detail === "string"
                    ? detail
                    : detail?.message || data.message ||
                      "Unable to plan your trip.";

            throw new Error(message);
        }

        // Display AI response safely as text
        responseContent.textContent = data.response;

        callInfo.textContent =
            `AI calls: ${data.llm_calls ?? "N/A"} | Thread: ${data.thread_id}`;

        // Show results
        resultSection.classList.remove("hidden");

        // Scroll to results
        resultSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }

    catch (error) {

        errorMessage.textContent =
            error.message || "Something went wrong. Please try again.";

    }

    finally {

        loadingSection.classList.add("hidden");

        planBtn.disabled = false;
        btnText.textContent = "Plan My Trip";

    }
}


// Copy AI generated itinerary
async function copyResponse() {

    try {
        await navigator.clipboard.writeText(
            responseContent.textContent
        );

        document.getElementById("copyBtn").textContent = "Copied!";

        setTimeout(() => {
            document.getElementById("copyBtn").textContent = "Copy Plan";
        }, 2000);

    } catch (error) {
        errorMessage.textContent = "Unable to copy the itinerary.";
    }
}
