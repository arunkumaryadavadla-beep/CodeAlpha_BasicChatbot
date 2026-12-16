
"use strict";

// =====================================
// 1. HTML ELEMENTS
// =====================================

const chatMessages = document.getElementById("chatMessages");
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const newChatButton = document.getElementById("newChat");
const chatHistory = document.getElementById("chatHistory");
const sendButton = document.getElementById("sendButton");


// =====================================
// 2. WALLPAPER IMAGES
// =====================================

const wallpapers = [
    "https://images.unsplash.com/photo-1470770841072-f978cf4d019e?w=1600",
    "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=1600",
    "https://images.unsplash.com/photo-1518837695005-2083093ee35b?w=1600",
    "https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?w=1600",
    "https://images.unsplash.com/photo-1500534623283-312aade485b7?w=1600",
    "https://images.unsplash.com/photo-1472214103451-9374bd1c798e?w=1600"
];

let activeChatId = null;
let wallpaperIndex = 0;
let sendingMessage = false;


// =====================================
// 3. WALLPAPER FUNCTIONS
// =====================================

function changeWallpaper() {
    wallpaperIndex = (wallpaperIndex + 1) % wallpapers.length;

    chatMessages.style.backgroundImage =
        `url("${wallpapers[wallpaperIndex]}")`;
}


function resetWallpaper() {
    wallpaperIndex = 0;

    chatMessages.style.backgroundImage =
        `url("${wallpapers[wallpaperIndex]}")`;
}


// =====================================
// 4. SCROLL FUNCTION
// =====================================

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// =====================================
// 5. DISPLAY MESSAGE
// =====================================

function addMessage(sender, message) {
    const messageDiv = document.createElement("div");

    messageDiv.classList.add("message", sender);
    messageDiv.textContent = message;

    chatMessages.appendChild(messageDiv);

    scrollToBottom();
}


// =====================================
// 6. WELCOME MESSAGE
// =====================================

function showWelcome() {
    chatMessages.innerHTML = "";

    addMessage(
        "bot",
        "Hello! Welcome to your chatbot. How can I help you?"
    );
}


// =====================================
// 7. LOAD SIDEBAR CHAT HISTORY
// =====================================

async function loadChatHistory() {
    try {
        const response = await fetch("/chats");

        if (!response.ok) {
            throw new Error("Unable to load chats");
        }

        const chats = await response.json();

        chatHistory.innerHTML = "";

        if (chats.length === 0) {
            chatHistory.textContent = "No previous chats";
            return;
        }

        chats.forEach(chat => {
            const item = document.createElement("div");
            item.className = "history-item";

            if (chat.id === activeChatId) {
                item.classList.add("active");
            }

            // Chat title
            const title = document.createElement("span");
            title.className = "history-name";
            title.textContent = chat.title;

            title.addEventListener("click", () => {
                openPreviousChat(chat.id);
            });

            // Delete button
            const deleteButton = document.createElement("button");
            deleteButton.className = "delete-chat";
            deleteButton.type = "button";
            deleteButton.textContent = "×";
            deleteButton.title = "Delete chat";
            deleteButton.setAttribute("aria-label", "Delete chat");

            deleteButton.addEventListener("click", event => {
                event.stopPropagation();
                deleteChat(chat.id);
            });

            item.appendChild(title);
            item.appendChild(deleteButton);

            chatHistory.appendChild(item);
        });

    } catch (error) {
        console.error("History loading error:", error);
        chatHistory.textContent = "Unable to load history";
    }
}


// =====================================
// 8. CREATE NEW CHAT
// =====================================

async function createNewChat() {
    try {
        const response = await fetch("/new_chat", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok || !data.chat_id) {
            throw new Error(data.error || "Chat creation failed");
        }

        activeChatId = data.chat_id;

        showWelcome();
        resetWallpaper();

        userInput.value = "";

        await loadChatHistory();

        userInput.focus();

    } catch (error) {
        console.error("New chat error:", error);
        alert("Unable to create new chat. Please try again.");
        throw error;
    }
}


// =====================================
// 9. OPEN PREVIOUS CHAT
// =====================================

async function openPreviousChat(chatId) {
    if (sendingMessage) return;

    try {
        const selectResponse = await fetch(
            `/select_chat/${encodeURIComponent(chatId)}`,
            { method: "POST" }
        );

        if (!selectResponse.ok) {
            throw new Error("Unable to select chat");
        }

        const response = await fetch(
            `/history/${encodeURIComponent(chatId)}`
        );

        if (!response.ok) {
            throw new Error("Unable to load chat messages");
        }

        const messages = await response.json();

        activeChatId = chatId;

        chatMessages.innerHTML = "";

        if (messages.length === 0) {
            showWelcome();
        } else {
            messages.forEach(msg => {
                addMessage(msg.sender, msg.message);
            });
        }

        resetWallpaper();

        await loadChatHistory();

        scrollToBottom();
        userInput.focus();

    } catch (error) {
        console.error("Open chat error:", error);
        alert("Unable to open this chat. Please try again.");
    }
}


// =====================================
// 10. DELETE INDIVIDUAL CHAT
// =====================================

async function deleteChat(chatId) {
    if (sendingMessage) return;

    const confirmed = confirm(
        "Are you sure you want to permanently delete this chat?"
    );

    if (!confirmed) return;

    try {
        const response = await fetch(
            `/delete_chat/${encodeURIComponent(chatId)}`,
            { method: "DELETE" }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Delete failed");
        }

        // If the active chat was deleted
        if (activeChatId === chatId) {
            activeChatId = data.new_chat_id;

            if (!activeChatId) {
                await createNewChat();
                return;
            }

            showWelcome();
            resetWallpaper();
        }

        await loadChatHistory();

    } catch (error) {
        console.error("Delete error:", error);
        alert("Unable to delete chat. Please try again.");
    }
}


// =====================================
// 11. SEND MESSAGE
// =====================================

chatForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    if (sendingMessage) return;

    const message = userInput.value.trim();

    if (!message) return;

    sendingMessage = true;
    sendButton.disabled = true;

    try {
        // Create a chat if one is not selected
        if (!activeChatId) {
            await createNewChat();
        }

        const chatIdToSend = activeChatId;

        userInput.value = "";

        changeWallpaper();

        // Display user's message
        addMessage("user", message);

        // Send to Flask backend
        const response = await fetch("/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message,
                chat_id: chatIdToSend
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Message sending failed");
        }

        // Display chatbot response
        addMessage("bot", data.reply);

        // Update sidebar
        await loadChatHistory();

        scrollToBottom();

    } catch (error) {
        console.error("Send message error:", error);

        addMessage(
            "bot",
            "Sorry! Something went wrong. Please try again."
        );

        // Restore the text if sending failed
        if (!userInput.value) {
            userInput.value = message;
        }

    } finally {
        sendingMessage = false;
        sendButton.disabled = false;
        userInput.focus();
    }
});


// =====================================
// 12. NEW CHAT BUTTON
// =====================================

newChatButton.addEventListener("click", async function() {
    if (sendingMessage) return;

    await createNewChat();
});


// =====================================
// 13. INITIALIZE CHATBOT
// =====================================

async function initializeChat() {
    resetWallpaper();

    try {
        const response = await fetch("/history");

        if (!response.ok) {
            throw new Error("Unable to load current chat");
        }

        const data = await response.json();

        activeChatId = data.chat_id;

        // If there is no current chat, create one
        if (!activeChatId) {
            await createNewChat();
            return;
        }

        chatMessages.innerHTML = "";

        if (data.messages && data.messages.length > 0) {
            data.messages.forEach(msg => {
                addMessage(msg.sender, msg.message);
            });
        } else {
            showWelcome();
        }

        await loadChatHistory();

        scrollToBottom();

    } catch (error) {
        console.error("Initialization error:", error);
        alert("Unable to load chatbot. Please restart the Flask server.");
    }
}


// =====================================
// 14. START APPLICATION
// =====================================

initializeChat();
