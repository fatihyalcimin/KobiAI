export default function MessageBubble({ message }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={[
          "max-w-[min(760px,85%)] rounded-2xl px-5 py-3 text-sm leading-6 shadow-sm",
          isUser
            ? "rounded-br-md bg-kobipurple text-white"
            : "rounded-bl-md border border-kobiborder bg-white text-[#172033]",
        ].join(" ")}
      >
        <p className="whitespace-pre-wrap">{message.content}</p>
        {!isUser && message.suggestedAction ? (
          <div className="mt-3 rounded-lg bg-[#F7F6FF] px-3 py-2 text-xs font-medium text-kobipurple">
            {message.suggestedAction}
          </div>
        ) : null}
      </div>
    </div>
  );
}
