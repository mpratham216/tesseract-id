import { Component, useState, type ReactNode } from "react";
import { Logo } from "../components/ui/logo";
import { EchoPage } from "../features/verify-echo/EchoPage";

// Keeps the header when the page content throws.
class PageBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <p role="alert">This page could not be shown. Reload to try again.</p>
    ) : (
      this.props.children
    );
  }
}

function Header() {
  // public/motion-pref.js has already applied the saved choice.
  const [still, setStill] = useState(() => document.documentElement.hasAttribute("data-still"));
  const action = still ? "Play motion" : "Pause motion";

  function toggle() {
    setStill(!still);
    document.documentElement.toggleAttribute("data-still", !still);
    try {
      localStorage.setItem("motion", still ? "on" : "off");
    } catch {
      // Storage is blocked: the choice holds for this page only.
    }
  }

  return (
    <header className="flex min-h-12 items-stretch justify-between border-b border-line bg-surface-sunken">
      <span className="flex items-center pl-4 max-md:pl-2">
        <Logo still={still} />
      </span>
      {/* Hidden where nothing can move, as r16. */}
      <button
        type="button"
        aria-label={action}
        title={action}
        onClick={toggle}
        className="flex min-w-10 cursor-pointer items-center justify-center border-l border-line px-4 focus-visible:outline-3 focus-visible:-outline-offset-3 focus-visible:outline-focus motion-reduce:hidden print:hidden"
      >
        <svg viewBox="0 0 16 16" width="16" height="16" fill="currentColor" aria-hidden="true">
          <path d={still ? "M3 1.5L14 8L3 14.5Z" : "M3 2H6.5V14H3ZM9.5 2H13V14H9.5Z"} />
        </svg>
      </button>
    </header>
  );
}

export function App() {
  return (
    <>
      <Header />
      <main>
        <h1>Tesseract</h1>
        <PageBoundary>
          <EchoPage />
        </PageBoundary>
      </main>
    </>
  );
}
