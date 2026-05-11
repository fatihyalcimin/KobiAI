import { Loader2, SendHorizontal } from "lucide-react";
import { useState } from "react";

import MessageBubble from "./MessageBubble.jsx";

export default function ChatBox({ messages, onSend, isLoading }) {
  const [input, setInput] = useState("");

  const canSend = input.trim().length > 0 && !isLoading;

  function submitMessage() {
    if (!canSend) return;
    onSend(input.trim());
    setInput("");
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      submitMessage();
    }
  }

  return (
    <section className="flex h-full w-full flex-col">
      <div className="scrollbar-thin flex-1 overflow-y-auto px-5 pb-40 pt-8">
        <div className="mx-auto flex min-h-full w-full max-w-5xl flex-col">
          {messages.length === 0 ? (
            <div className="flex flex-1 flex-col items-center justify-center text-center">
              <img
                src="/KobiPilot_Logo.png"
                alt="KobiPilot"
                className="mb-6 h-28 w-[360px] max-w-[76vw] rounded-xl object-cover object-center shadow-soft"
              />
              <p className="text-xl font-semibold text-[#26304A]">
                Operasyonlarınız hakkında bir soru sorun
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((message) => (
                <MessageBubble key={message.id} message={message} />
              ))}
              {isLoading ? (
                <div className="flex justify-start">
                  <div className="flex items-center gap-2 rounded-2xl rounded-bl-md border border-kobiborder bg-white px-4 py-3 text-sm text-slate-500 shadow-sm">
                    <Loader2 size={16} className="animate-spin" />
                    Yanıt hazırlanıyor
                  </div>
                </div>
              ) : null}
            </div>
          )}
        </div>
      </div>

      <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-white via-white to-transparent px-5 pb-6 pt-10">
        <div className="mx-auto flex max-w-5xl items-end gap-3 rounded-2xl border border-kobiborder bg-white p-3 shadow-soft">
          <textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleKeyDown}
            rows={2}
            placeholder="Sipariş, stok, kargo veya müşteri talepleri hakkında sorun..."
            className="max-h-36 min-h-[56px] flex-1 resize-none rounded-xl border-0 bg-transparent px-2 py-3 text-sm text-[#172033] outline-none placeholder:text-slate-400"
          />
          <button
            type="button"
            onClick={submitMessage}
            disabled={!canSend}
            aria-label="Mesaj gönder"
            className="grid h-12 w-12 shrink-0 place-items-center rounded-full bg-kobipurple text-white transition hover:bg-[#51399A] disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {isLoading ? <Loader2 size={20} className="animate-spin" /> : <SendHorizontal size={21} />}
          </button>
        </div>
      </div>
    </section>
  );
}
