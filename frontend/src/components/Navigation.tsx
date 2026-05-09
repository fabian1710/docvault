import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Upload,
  Search,
  MessageSquare,
  FlaskConical,
} from "lucide-react";

const navItems = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/upload", label: "Upload", icon: Upload },
  { to: "/search", label: "Search", icon: Search },
  { to: "/chat", label: "Chat", icon: MessageSquare },
  { to: "/design-system", label: "Style Guide", icon: FlaskConical },
];

export default function Navigation() {
  return (
    <nav
      className="flex-none flex flex-col"
      style={{
        width: "248px",
        minHeight: "100vh",
        backgroundColor: "#FFFFFF",
        borderRight: "2px solid #0A0A0A",
      }}
    >
      {/* Brand */}
      <div
        className="px-6 py-6"
        style={{ borderBottom: "2px solid #0A0A0A" }}
      >
        <div className="flex items-baseline gap-2">
          <div
            className="font-display"
            style={{
              fontSize: "1.5rem",
              fontWeight: 700,
              letterSpacing: "-0.02em",
              color: "#0A0A0A",
            }}
          >
            DocVault
          </div>
          <span
            style={{
              display: "inline-block",
              width: "8px",
              height: "8px",
              backgroundColor: "#E84A4A",
              border: "1.5px solid #0A0A0A",
            }}
          />
        </div>
        <div className="eyebrow mt-1.5" style={{ color: "#525252" }}>
          Document System
        </div>
      </div>

      {/* Nav items */}
      <div className="flex-1 py-6 px-3 flex flex-col gap-2.5">
        {navItems.map((item) => (
          <NavLink key={item.to} to={item.to} end={item.to === "/"}>
            {({ isActive }) => (
              <div className="relative" style={{ paddingTop: "8px" }}>
                {/* Folder tab ear — uniform position, no playful stagger */}
                <div
                  style={{
                    position: "absolute",
                    top: 0,
                    left: "12px",
                    width: "44px",
                    height: "8px",
                    backgroundColor: isActive ? "#0A0A0A" : "#FAFAF7",
                    border: "2px solid #0A0A0A",
                    borderBottom: "none",
                  }}
                />

                {/* Tab body */}
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "12px",
                    padding: "10px 14px",
                    backgroundColor: isActive ? "#0A0A0A" : "#FAFAF7",
                    color: isActive ? "#FFFFFF" : "#0A0A0A",
                    border: "2px solid #0A0A0A",
                    cursor: "pointer",
                    transition: "background-color 80ms ease, color 80ms ease",
                  }}
                  onMouseEnter={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.backgroundColor = "#F1F0EC";
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.backgroundColor = "#FAFAF7";
                    }
                  }}
                >
                  <item.icon size={15} style={{ flexShrink: 0 }} />
                  <span
                    style={{
                      fontFamily: '"Inter", sans-serif',
                      fontSize: "0.8125rem",
                      fontWeight: isActive ? 600 : 500,
                      letterSpacing: "0",
                    }}
                  >
                    {item.label}
                  </span>
                  {isActive && (
                    <span
                      style={{
                        marginLeft: "auto",
                        width: "6px",
                        height: "6px",
                        backgroundColor: "#E84A4A",
                        flexShrink: 0,
                      }}
                    />
                  )}
                </div>
              </div>
            )}
          </NavLink>
        ))}
      </div>

      {/* Footer */}
      <div
        className="px-5 py-4"
        style={{ borderTop: "2px solid #0A0A0A" }}
      >
        <div className="eyebrow" style={{ color: "#A3A3A3" }}>
          v0.1.0 · 2026
        </div>
      </div>
    </nav>
  );
}
