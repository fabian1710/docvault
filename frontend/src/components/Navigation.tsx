import { NavLink } from "react-router-dom";

const links = [
  { to: "/", label: "Dashboard" },
  { to: "/upload", label: "Upload" },
  { to: "/search", label: "Search" },
  { to: "/chat", label: "Chat" },
];

export default function Navigation() {
  return (
    <nav className="bg-white border-b px-4 py-3 flex gap-6 items-center">
      <span className="font-bold text-lg tracking-tight">DocVault</span>
      {links.map((l) => (
        <NavLink
          key={l.to}
          to={l.to}
          end={l.to === "/"}
          className={({ isActive }) =>
            isActive ? "text-blue-600 font-medium" : "text-gray-600 hover:text-gray-900"
          }
        >
          {l.label}
        </NavLink>
      ))}
    </nav>
  );
}
