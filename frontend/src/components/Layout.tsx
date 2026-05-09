import { ReactNode } from "react";
import Navigation from "./Navigation";

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen" style={{ backgroundColor: "#FAFAF7" }}>
      <Navigation />
      <main
        className="flex-1 overflow-auto"
        style={{
          backgroundColor: "#FAFAF7",
          minHeight: "100vh",
        }}
      >
        <div className="px-12 py-10 max-w-6xl">{children}</div>
      </main>
    </div>
  );
}
