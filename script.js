// ============================================================
// script.js
// Handles form validation and sending data to the Python backend
// ============================================================

// The URL of our Python backend server (see app.py).
// The lightweight server listens on port 8000 by default.
const BACKEND_URL = "http://localhost:8000/submit";

// Grab references to all the elements we need, once, at the top.
const form = document.getElementById("contactForm");
const nameInput = document.getElementById("name");
const emailInput = document.getElementById("email");
const messageInput = document.getElementById("message");

const nameError = document.getElementById("nameError");
const emailError = document.getElementById("emailError");
const messageError = document.getElementById("messageError");

const statusMessage = document.getElementById("statusMessage");

const submitBtn = document.getElementById("submitBtn");
const clearBtn = document.getElementById("clearBtn");


// ------------------------------------------------------------
// Helper: a simple regular expression to check email format.
// This checks for a pattern like "something@something.something"
// ------------------------------------------------------------
function isValidEmail(email) {
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailPattern.test(email);
}


// ------------------------------------------------------------
// Helper: show an error message under a field and mark it invalid
// ------------------------------------------------------------
function showError(inputElement, errorElement, message) {
    inputElement.classList.add("invalid");
    errorElement.textContent = message;
}


// ------------------------------------------------------------
// Helper: clear the error message and "invalid" styling for a field
// ------------------------------------------------------------
function clearError(inputElement, errorElement) {
    inputElement.classList.remove("invalid");
    errorElement.textContent = "";
}


// ------------------------------------------------------------
// Main validation function.
// Checks Name, Email, and Message fields.
// Returns true if everything is valid, false otherwise.
// ------------------------------------------------------------
function validateForm() {
    let isValid = true;

    // Trim removes extra spaces from the start/end of the text
    const nameValue = nameInput.value.trim();
    const emailValue = emailInput.value.trim();
    const messageValue = messageInput.value.trim();

    // --- Validate Name ---
    if (nameValue === "") {
        showError(nameInput, nameError, "Name is required.");
        isValid = false;
    } else if (nameValue.length < 2) {
        showError(nameInput, nameError, "Name must be at least 2 characters.");
        isValid = false;
    } else {
        clearError(nameInput, nameError);
    }

    // --- Validate Email ---
    if (emailValue === "") {
        showError(emailInput, emailError, "Email is required.");
        isValid = false;
    } else if (!isValidEmail(emailValue)) {
        showError(emailInput, emailError, "Please enter a valid email address.");
        isValid = false;
    } else {
        clearError(emailInput, emailError);
    }

    // --- Validate Message ---
    if (messageValue === "") {
        showError(messageInput, messageError, "Message is required.");
        isValid = false;
    } else if (messageValue.length < 10) {
        showError(messageInput, messageError, "Message must be at least 10 characters.");
        isValid = false;
    } else {
        clearError(messageInput, messageError);
    }

    return isValid;
}


// ------------------------------------------------------------
// Sends the validated form data to the Python backend using fetch().
// ------------------------------------------------------------
async function sendToBackend(data) {
    try {
        const response = await fetch(BACKEND_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error("Server responded with an error.");
        }

        return true; // success
    } catch (error) {
        // This usually happens if the Python server isn't running,
        // or there's a network/CORS issue.
        console.error("Error sending data to backend:", error);
        return false;
    }
}


// ------------------------------------------------------------
// Handles the Submit button click.
// ------------------------------------------------------------
submitBtn.addEventListener("click", async function () {
    // First, run validation. Stop here if anything is invalid.
    const formIsValid = validateForm();
    if (!formIsValid) {
        statusMessage.textContent = "Please fix the errors above before submitting.";
        statusMessage.className = "status-message error";
        return;
    }

    // Collect the form data into a simple object
    const formData = {
        name: nameInput.value.trim(),
        email: emailInput.value.trim(),
        message: messageInput.value.trim()
    };

    // Disable the button briefly to avoid double-submits
    submitBtn.disabled = true;
    statusMessage.textContent = "Submitting...";
    statusMessage.className = "status-message";

    // Send the data to our Python backend
    const success = await sendToBackend(formData);

    submitBtn.disabled = false;

    if (success) {
        // Show the required alert popup
        alert("Thank you! Your message has been submitted successfully.");

        statusMessage.textContent = "Message sent successfully!";
        statusMessage.className = "status-message success";

        // Reset the form fields after a successful submit
        form.reset();
    } else {
        statusMessage.textContent =
            "Something went wrong. Please make sure the server is running and try again.";
        statusMessage.className = "status-message error";
    }
});


// ------------------------------------------------------------
// Handles the Clear button click.
// Resets all fields and removes any error/status messages.
// ------------------------------------------------------------
clearBtn.addEventListener("click", function () {
    form.reset();

    clearError(nameInput, nameError);
    clearError(emailInput, emailError);
    clearError(messageInput, messageError);

    statusMessage.textContent = "";
    statusMessage.className = "status-message";
});
