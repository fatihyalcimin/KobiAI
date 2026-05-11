export default function Header({ title }) {
  return (
    <header className="flex h-16 items-center border-b border-kobiborder bg-white px-5">
      <div className="flex items-center gap-4">
        <img
          src="/KobiPilot_Logo.png"
          alt="KobiPilot"
          className="h-10 w-36 rounded-md object-cover object-center"
        />
        <div className="hidden h-8 w-px bg-kobiborder md:block" />
        <h1 className="hidden text-base font-semibold md:block">{title}</h1>
      </div>
    </header>
  );
}
