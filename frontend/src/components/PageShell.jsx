export default function PageShell({ title, subtitle, children }) {
  return (
    <section className="scrollbar-thin h-full w-full overflow-y-auto px-5 py-8">
      <div className="mx-auto w-full max-w-6xl">
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-kobinavy">{title}</h2>
          <p className="mt-1 text-sm font-medium text-slate-500">{subtitle}</p>
        </div>
        {children}
      </div>
    </section>
  );
}
