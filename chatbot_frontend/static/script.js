const chatMessages = document.getElementById("chatMessages");
const messageInput = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");

function addMessage(content, sender = "bot") {
    const message = document.createElement("div");
    message.classList.add("message", sender + "-message");

    const messageContent = document.createElement("div");
    messageContent.classList.add("message-content");
    messageContent.innerText = content;

    const messageTime = document.createElement("div");
    messageTime.classList.add("message-time");
    messageTime.innerText = new Date().toLocaleTimeString();

    message.appendChild(messageContent);
    message.appendChild(messageTime);

    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
// async function sendMessage(message) {
//     const response = await fetch("http://127.0.0.1:8000/chat", {   
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ query: message })
//     });

//     const data = await response.json();
//     return data.answer;  
// }

// async function sendMessage() {
//     const text = messageInput.value.trim();
//     if (!text) return;

//     addMessage(text, "user");
//     messageInput.value = "";

//     try {
//         const response = await fetch("http://127.0.0.1:8000/chat", {  
//             method: "POST",
//             headers: { "Content-Type": "application/json" },
//             body: JSON.stringify({ message: text, session_id: "web_user" })
//         });

//         const data = await response.json();
//         addMessage(data.reply || "⚠️ No response", "bot");
//     } catch (error) {
//         addMessage("❌ Error connecting to server.", "bot");
//     }
// }

// sendButton.addEventListener("click", sendMessage);
// messageInput.addEventListener("keypress", e => {
//     if (e.key === "Enter") sendMessage();
// });
