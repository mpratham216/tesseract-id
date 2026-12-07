import { useState } from "react";
import { verifySnapshot, type Echo, type Snapshot } from "../../api/generated";
import { Button } from "../../components/ui/button";
import { Panel } from "../../components/ui/panel";

type State = { step: "idle" | "sending" | "failed" } | { step: "done"; echo: Echo };

const message = {
  idle: "",
  sending: "Sending…",
  failed: "Could not get a reply for this file.",
  done: "Reply received.",
};

export function EchoPage() {
  const [file, setFile] = useState<File>();
  const [state, setState] = useState<State>({ step: "idle" });
  const sending = state.step === "sending";

  async function send(file: File) {
    setState({ step: "sending" });
    try {
      const { data } = await verifySnapshot({
        // The file's bytes, never parsed here: the platform's strict check must see them as they are.
        body: (await file.arrayBuffer()) as unknown as Snapshot,
        bodySerializer: null,
        throwOnError: true,
      });
      // The type is not checked at runtime, and an object rendered as a count would blank the whole console.
      if (
        typeof data.irVersion !== "string" ||
        Object.prototype.toString.call(data.counts) !== "[object Object]" ||
        !Object.values(data.counts).every(Number.isFinite)
      )
        throw new Error("not an echo");
      setState({ step: "done", echo: data });
    } catch {
      setState({ step: "failed" });
    }
  }

  return (
    <>
      <div className="my-4 flex flex-wrap items-end gap-3">
        <label className="flex flex-col gap-1">
          Snapshot file (JSON)
          <input
            type="file"
            accept=".json,application/json"
            disabled={sending}
            className="min-h-8 max-w-full focus-visible:outline-3 focus-visible:outline-focus"
            onChange={(e) => {
              setFile(e.target.files?.[0]);
              setState({ step: "idle" });
            }}
          />
        </label>
        <Button disabled={!file || sending} onClick={() => file && send(file)}>
          Send
        </Button>
      </div>
      <p role="status" aria-live="polite" className="mb-3">
        {message[state.step]}
      </p>
      {state.step === "done" && (
        <Panel title="Snapshot echo">
          <p>
            IR version <span>{state.echo.irVersion}</span>
          </p>
          <table className="mt-2 text-left">
            <caption className="text-left text-text-muted">Entity counts</caption>
            <thead>
              <tr>
                <th scope="col" className="pr-5">
                  Entity type
                </th>
                <th scope="col">Count</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(state.echo.counts).map(([type, count]) => (
                <tr key={type} className="border-t border-line">
                  <th scope="row" className="pr-5 font-normal">
                    {type}
                  </th>
                  <td>{count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      )}
    </>
  );
}
