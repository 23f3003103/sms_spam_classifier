const form = document.querySelector("#classifier-form");
const messageInput = document.querySelector("#message");
const charCount = document.querySelector("#char-count");
const checkButton = document.querySelector("#check-button");
const result = document.querySelector("#result");
const resultIcon = document.querySelector("#result-icon");
const resultKicker = document.querySelector("#result-kicker");
const resultTitle = document.querySelector("#result-title");
const resultDetail = document.querySelector("#result-detail");
const confidence = document.querySelector("#confidence");
const confidenceValue = document.querySelector("#confidence-value");

messageInput.addEventListener("input", () => {
  charCount.textContent = `${messageInput.value.length} / 5000`;
});

document.querySelectorAll(".example-chip").forEach((button) => {
  button.addEventListener("click", () => {
    messageInput.value = button.dataset.message;
    messageInput.dispatchEvent(new Event("input"));
    messageInput.focus();
    result.hidden = true;
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!form.reportValidity()) return;

  if (!messageInput.value.trim()) {
    result.className = "result is-error";
    resultIcon.textContent = "!";
    resultKicker.textContent = "Unable to check";
    resultTitle.textContent = "Message is empty";
    resultDetail.textContent = "Enter a message to check.";
    confidence.hidden = true;
    result.hidden = false;
    return;
  }

  checkButton.disabled = true;
  checkButton.querySelector("span:first-child").textContent = "Checking...";
  result.hidden = true;

  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: messageInput.value }),
    });
    const contentType = response.headers.get("content-type") || "";
    const data = contentType.includes("application/json")
      ? await response.json()
      : null;

    if (!response.ok) {
      throw new Error(data?.error || `The message could not be checked (HTTP ${response.status}).`);
    }
    if (!data) {
      throw new Error("The server returned an unexpected response.");
    }

    const isSpam = data.prediction === "spam";
    result.className = `result${isSpam ? " is-spam" : ""}`;
    resultIcon.textContent = isSpam ? "!" : "✓";
    resultKicker.textContent = isSpam ? "Potential spam" : "Looks safe";
    resultTitle.textContent = data.label;
    resultDetail.textContent = isSpam
      ? "This message has patterns commonly found in spam."
      : "This message looks like a regular text.";
    confidenceValue.textContent = `${Math.round(data.confidence * 100)}%`;
    confidence.hidden = false;
    result.hidden = false;
  } catch (error) {
    result.className = "result is-error";
    resultIcon.textContent = "!";
    resultKicker.textContent = "Unable to check";
    resultTitle.textContent = "Something went wrong";
    resultDetail.textContent = error.message;
    confidence.hidden = true;
    result.hidden = false;
  } finally {
    checkButton.disabled = false;
    checkButton.querySelector("span:first-child").textContent = "Check message";
  }
});
