import { Component } from "react";
import type { ReactNode } from "react";
import { Button } from "./ui";
export default class ErrorBoundary extends Component<
  { children: ReactNode },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (this.state.failed)
      return (
        <div className="empty" role="alert">
          <h1>The workspace could not render.</h1>
          <p className="muted spaced">
            Your saved projects and progress remain in the local database.
          </p>
          <Button className="spaced" onClick={() => window.location.reload()}>
            Reload workspace
          </Button>
        </div>
      );
    return this.props.children;
  }
}
