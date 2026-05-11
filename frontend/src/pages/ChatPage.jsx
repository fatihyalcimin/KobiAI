import { useState } from "react";

import { sendChatMessage } from "../api/client.js";
import ChatBox from "../components/ChatBox.jsx";

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSend(content) {
    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
    };

    setMessages((current) => [...current, userMessage]);
    setIsLoading(true);

    try {
      const history = messages
        .slice(-8)
        .map(({ role, content: messageContent }) => ({ role, content: messageContent }));
      const response = await sendChatMessage(content, history);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer,
          intent: response.intent,
          answerSource: response.answer_source,
          model: response.model,
        },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: error.message || "KobiPilot API bağlantısı kurulamadı.",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  return <ChatBox messages={messages} onSend={handleSend} isLoading={isLoading} />;
}
